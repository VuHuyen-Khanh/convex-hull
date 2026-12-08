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
├── tests/               # Bộ dữ liệu test sinh sẵn (random_n1000.json, circle_n5000.json, ...)
├── results/             # Số liệu thô (CSV) và đồ thị (PNG)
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
python plot.py                                 # 4. Vẽ đồ thị -> results/plot_*.png
```

## 4. Kết quả sinh ra

| Thư mục | Nội dung |
|---|---|
| `tests/` | Bộ test, tên tệp `<loại>_n<kích thước>.json`. Loại: `random` (trong hình vuông), `disk` (trong hình tròn), `circle` (trên đường tròn), `edge_*` (trường hợp biên). n = 10 đến 50000. Seed cố định 2026 |
| `results/benchmark_results.csv` | Số liệu thô: mỗi bộ test chạy 5 lần, mỗi lần một dòng (thời gian và số phép `cross()`) |
| `results/plot_*.png` | Đồ thị thời gian và số phép toán theo n: từng giải thuật và so sánh chung |


