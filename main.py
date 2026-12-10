import csv
import json
import os
import sys
import threading
import time

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'codePY'))
import vetcan
import jarvis
import graham
import quickhull
from common import get_counter, same_hull

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output')

# Giới hạn để không treo máy 
MAX_N_VETCAN = 500             # vét cạn ~ n^3 phép: n = 500 -> khoảng 1,25.10^8 phép 
MAX_PHEP_JARVIS = 10 ** 8      # Jarvis ~ n*h phép: quá 10^8 phép 

# Thứ tự chạy: Graham trước (luôn O(n log n)) để biết h, từ đó quyết định có chạy Jarvis không
GIAI_THUAT = [("Graham", graham), ("QuickHull", quickhull), ("Jarvis", jarvis), ("Vet can", vetcan)]


def so_hoc(chuoi):
    """Đổi chuỗi thành số: số nguyên nếu được, nếu không thì số thực."""
    try:
        return int(chuoi)
    except ValueError:
        return float(chuoi)


def doc_file(duong_dan):
    """Đọc file điểm, trả về list tuple (x, y) số nguyên."""
    if duong_dan.lower().endswith('.json'):
        with open(duong_dan, encoding='utf-8') as f:
            return [(p[0], p[1]) for p in json.load(f)]

    diem = []
    so_n = None
    with open(duong_dan, encoding='utf-8-sig') as f:
        for so_dong, dong in enumerate(f, 1):
            phan = dong.replace(',', ' ').replace(';', ' ').split()
            if not phan:
                continue
            try:
                so = [so_hoc(x) for x in phan]
            except ValueError:
                continue                       # bỏ dòng tiêu đề "x,y"
            if len(so) == 1 and so_n is None and not diem:
                so_n = so[0]                   # dòng đầu là n
            elif len(so) >= 2:
                diem.append((so[0], so[1]))
            else:
                raise ValueError(f"Dòng {so_dong} không đúng định dạng 'x y': {dong.strip()}")
    if so_n is not None and so_n != len(diem):
        print(f"  Cảnh báo: dòng đầu ghi n = {so_n} nhưng đọc được {len(diem)} điểm, dùng {len(diem)} điểm.")
    return diem


def ghi_bao_loi(duong_dan, ten, n, ket_qua, thoi_gian, so_phep):
    with open(duong_dan, 'w', encoding='utf-8') as f:
        f.write(f"# Giai thuat: {ten}\n# n = {n}, h = {len(ket_qua)}, thoi gian = {thoi_gian:.6f} s, so phep cross() = {so_phep}\n")
        f.write(f"{len(ket_qua)}\n")
        f.write("\n".join(f"{x} {y}" for x, y in ket_qua))
        f.write("\n")


def chay(duong_dan, giu_thang_hang, khong_gioi_han):
    ten_file = os.path.splitext(os.path.basename(duong_dan))[0]
    thu_muc = os.path.join(OUTPUT_DIR, ten_file)
    os.makedirs(thu_muc, exist_ok=True)

    t0 = time.perf_counter()
    diem = doc_file(duong_dan)
    n = len(diem)
    print(f"Đọc {n} điểm từ {duong_dan} trong {time.perf_counter() - t0:.2f} s")

    bang = []          # mỗi dòng: tên, h, thời gian, số phép, trạng thái, ghi chú
    cac_ket_qua = {}
    h_tham_khao = None
    for ten, module in GIAI_THUAT:
        # Kiểm tra trước để không chạy những trường hợp quá lâu
        if ten == "Vet can" and n > MAX_N_VETCAN and not khong_gioi_han:
            bang.append([ten, "", "", "", "Bo qua", f"n = {n} > {MAX_N_VETCAN}: O(n^3) can khoang {n}^3 phep"])
            print(f"  {ten}: bỏ qua (n quá lớn cho O(n^3))")
            continue
        if ten == "Jarvis" and h_tham_khao is not None and n * h_tham_khao > MAX_PHEP_JARVIS and not khong_gioi_han:
            bang.append([ten, "", "", "", "Bo qua", f"n*h = {n}*{h_tham_khao} > 10^8: O(nh) qua lau"])
            print(f"  {ten}: bỏ qua (n*h = {n * h_tham_khao} quá lớn)")
            continue

        print(f"  {ten}: đang chạy...", end="", flush=True)
        bat_dau = time.perf_counter()
        ket_qua = module.hull(diem, keep_collinear=giu_thang_hang)   # hull() tự đặt lại bộ đếm
        thoi_gian = time.perf_counter() - bat_dau
        so_phep = get_counter()
        print(f" xong {thoi_gian:.3f} s, h = {len(ket_qua)}")

        if h_tham_khao is None:
            h_tham_khao = len(ket_qua)
        cac_ket_qua[ten] = ket_qua
        ghi_bao_loi(os.path.join(thu_muc, ten.replace(" ", "").lower() + ".txt"), ten, n, ket_qua, thoi_gian, so_phep)
        bang.append([ten, len(ket_qua), f"{thoi_gian:.6f}", so_phep, "OK", ""])

    # Kiểm tra chéo: mọi giải thuật đã chạy phải ra cùng một bao lồi
    ds = list(cac_ket_qua.values())
    giong_nhau = all(same_hull(ds[0], k) for k in ds[1:])

    with open(os.path.join(thu_muc, 'report.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(["Giai_Thuat", "So_Diem_n", "So_Dinh_h", "Thoi_Gian_s", "So_Phep_cross", "Trang_Thai", "Ghi_Chu"])
        for d in bang:
            w.writerow([d[0], n] + d[1:])

    with open(os.path.join(thu_muc, 'report.txt'), 'w', encoding='utf-8') as f:
        f.write(f"File dau vao: {duong_dan}\nSo diem n = {n}; giu diem thang hang: {'co' if giu_thang_hang else 'khong'}\n\n")
        f.write(f"{'Giai thuat':<12}{'h':>10}{'Thoi gian (s)':>16}{'So phep cross()':>18}  Trang thai\n")
        for d in bang:
            f.write(f"{d[0]:<12}{str(d[1]):>10}{str(d[2]):>16}{str(d[3]):>18}  {d[4]} {d[5]}\n")
        f.write(f"\nKiem tra cheo: {len(ds)} giai thuat da chay cho {'CUNG MOT' if giong_nhau else 'KHAC NHAU'} bao loi\n")

    print(f"Kiểm tra chéo: {'các giải thuật cho cùng một bao lồi' if giong_nhau else 'CÓ KẾT QUẢ KHÁC NHAU'}")
    print(f"Kết quả đã ghi vào thư mục: {thu_muc}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Cách dùng: python main.py <file_đầu_vào> [--thang-hang] [--khong-gioi-han]")
        sys.exit(1)
    # QuickHull đệ quy: tăng giới hạn đệ quy và kích thước stack để không lỗi khi n rất lớn
    sys.setrecursionlimit(10 ** 6)
    try:
        threading.stack_size(128 * 1024 * 1024)   # Windows chỉ cho phép dưới 256 MB
    except ValueError:
        pass                                      # hệ điều hành không cho đổi thì dùng mặc định
    t = threading.Thread(target=chay, args=(sys.argv[1], "--thang-hang" in sys.argv[2:], "--khong-gioi-han" in sys.argv[2:]))
    t.start()
    t.join()
