# Đề 13. Bao lồi của tập điểm

Cho n điểm trên mặt phẳng. Tìm đa giác lồi nhỏ nhất chứa tất cả các điểm.

## 1. Giải thuật

| Giải thuật | File | Độ phức tạp |
|---|---|---|
| Vét cạn | `codePY/vetcan.py` | O(n³) |
| Jarvis march | `codePY/jarvis.py` | O(nh), h là số đỉnh của bao lồi |
| Graham scan | `codePY/graham.py` | O(n log n) |
| QuickHull | `codePY/quickhull.py` | Trung bình O(n log n), xấu nhất O(n²) |

Mọi giải thuật có cùng cách gọi `hull(points, keep_collinear=False)` và trả về các đỉnh bao lồi theo chiều ngược kim đồng hồ. 
Quy ước chung và bộ đếm phép toán `cross()` nằm trong `codePY/common.py`.

## 2. Cấu trúc thư mục

```
convex-hull/
├── codePY/
│   ├── common.py        # Quy ước chung, hàm cross() và bộ đếm phép toán
│   ├── vetcan.py        # Vét cạn
│   ├── jarvis.py        # Jarvis march
│   ├── graham.py        # Graham scan
│   ├── quickhull.py     # QuickHull
│   └── dLTest.py        # Script sinh bộ test 
├── codeTest/            # Bộ kiểm thử tính đúng 
│   ├── test_vetcan.py
│   ├── test_jarvis.py
│   ├── test_graham.py
│   └── test_quickhull.py
├── tests/               # Bộ dữ liệu test sinh sẵn 
├── results/             # Số liệu thô (CSV) và đồ thị (PNG)
├── input/               # File đầu vào mẫu cho main.py (vidu_A_F.txt, random_10k.txt)
├── output/              # Kết quả main.py ghi ra, mỗi file đầu vào một thư mục
├── main.py              # Đọc file điểm, chạy cả 4 giải thuật một lần, ghi kết quả ra output/
├── gen_input.py         # Sinh file đầu vào cỡ bất kỳ (10.000, 1.000.000 điểm...)
├── benchmark.py         # Script đo thời gian và số phép toán
├── plot.py              # Script vẽ đồ thị từ số liệu
└── README.md
```

## 3. Cách chạy

Cần Python 3.8 trở lên và thư viện matplotlib để vẽ đồ thị:

```bash
pip install matplotlib
```

Chạy các lệnh sau ở thư mục gốc `convex-hull/`, theo đúng thứ tự:

```bash
python -m unittest discover -s codeTest -t .   # 1. Kiểm thử tính đúng 
python codePY/dLTest.py                        # 2. Sinh bộ test vào tests/
python benchmark.py                            # 3. Đo đạc -> results/benchmark_results.csv 
python plot.py                                 # 4. Vẽ đồ thị -> results/plot_*.png, results/summary.csv
```
Chạy riêng từng giải thuật trên ví dụ A-F (ví dụ chạy tay trong báo cáo), in bao lồi và số lần gọi `cross()`:

```bash
python codePY/vetcan.py      # 62
python codePY/jarvis.py      # 20
python codePY/graham.py      # 17
python codePY/quickhull.py   # 14
```

## 4. Kết quả sinh ra

| Thư mục | Nội dung |
|---|---|
| `tests/` | Bộ test, tên tệp `<loại>_n<kích thước>.json`. Loại: `random` (trong hình vuông), `disk` (trong hình tròn), `circle` (trên đường tròn), `edge_*` (trường hợp biên). 14 mức n: 10, 20, 30, 50, 70, 100, 150, 200, 500, 1000, 2000, 5000, 10000, 50000. Seed cố định 2026 |
| `results/benchmark_results.csv` | Số liệu thô: mỗi bộ test chạy 5 lần, mỗi lần một dòng (thời gian và số phép `cross()`) |
| `results/summary.csv` | Bảng tổng hợp: trung bình và độ lệch chuẩn của 5 lần chạy cho từng (giải thuật, phân bố, n) |
| `results/plot_*.png` | Đồ thị thời gian và số phép toán theo n: từng giải thuật (có thanh độ lệch chuẩn và đường lý thuyết c·f(n) nét đứt) và so sánh chung |

Mức n đo cho từng giải thuật (mỗi giải thuật ít nhất 8 mức): Vét cạn 8 mức (10 đến 200); Jarvis, Graham, QuickHull 10 mức (10 đến 50000); riêng Jarvis trên đường tròn 8 mức (10 đến 5000) vì khi đó Jarvis là O(n²).


