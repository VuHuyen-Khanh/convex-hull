import time
import csv
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'codePY')))
import vetcan
import quickhull
import graham
import jarvis

from common import reset_counter, get_counter, same_hull
from dLTest import load_from_json, file_name, DISTRIBUTIONS

# Kết quả đo lưu trong thư mục results/
RESULTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results')

REPEAT = 5  # Mỗi bộ test chạy 5 lần, ghi lại tất cả các lần

# Đề yêu cầu ít nhất 8 mức kích thước cho mỗi giải thuật
n_vetcan = [10, 20, 30, 50, 70, 100, 150, 200] # O(n^3) -> chỉ chạy n nhỏ (8 mức)
n_jarvis = [10, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 50000] # 10 mức
n_jarvis_circle = [10, 50, 100, 200, 500, 1000, 2000, 5000] # Trên đường tròn Jarvis là O(n^2) (8 mức)
n_graham = [10, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 50000] # 10 mức
n_quickhull = [10, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 50000] # 10 mức

def measure(name, module, n, dist_type, results):
    """Chạy 1 giải thuật trên 1 bộ test repeat lần, mỗi lần ghi 1 dòng."""
    points = load_from_json(file_name(dist_type, n))  # Cùng bộ test cho mọi giải thuật
    for run in range(1, REPEAT + 1):
        start_time = time.perf_counter()
        reset_counter()
        hull_points = module.hull(points)
        end_time = time.perf_counter()

        time_taken = end_time - start_time
        cross_count = get_counter()
        h = len(hull_points)

        results.append([name, dist_type, n, h, run, time_taken, cross_count])
    print(f"{name} - {dist_type} - n={n}: h={h}, {time_taken:.4f}s, {cross_count} crosses")
    return hull_points


def run_benchmark():
    results = []
    for dist_type in DISTRIBUTIONS:
        print(f"\n=== Phân bố: {dist_type} ===")
        answers = {}  # Kết quả của giải thuật đầu tiên, để kiểm tra chéo
        plan = [
            ("Vet can", vetcan, n_vetcan),
            ("Jarvis", jarvis, n_jarvis_circle if dist_type == "circle" else n_jarvis),
            ("Graham", graham, n_graham),
            ("QuickHull", quickhull, n_quickhull),
        ]
        for name, module, sizes in plan:
            for n in sizes:
                hull_points = measure(name, module, n, dist_type, results)
                # Kiểm tra chéo: mọi giải thuật phải ra cùng một bao lồi
                if n in answers and not same_hull(hull_points, answers[n]):
                    raise AssertionError(f"{name} ra kết quả khác! ({dist_type}, n={n})")
                answers.setdefault(n, hull_points)

    os.makedirs(RESULTS_DIR, exist_ok=True)
    path = os.path.join(RESULTS_DIR, 'benchmark_results.csv')
    with open(path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["Thuat_Toan", "Phan_Bo", "So_Diem_n", "So_Dinh_h",
                         "Lan_Chay", "Thoi_Gian_Chay_s", "So_Phep_Toan_cross"])
        writer.writerows(results)
    print(f"\nĐã lưu {len(results)} dòng số liệu vào {path}")


if __name__ == "__main__":
    run_benchmark()
