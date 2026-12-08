import csv
import os
from collections import defaultdict

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

RESULTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results')

ALGORITHMS = ["Vet can", "Jarvis", "Graham", "QuickHull"]
FILE_NAMES = {"Vet can": "vetcan", "Jarvis": "jarvis", "Graham": "graham", "QuickHull": "quickhull"}
DIST_TITLES = {"random": "Trong hình vuông", "disk": "Trong hình tròn", "circle": "Trên đường tròn"}


def load_results():
    """Đọc CSV, gom các lần chạy: (giải thuật, phân bố, n) -> danh sách (thời gian, số phép)"""
    runs = defaultdict(list)
    with open(os.path.join(RESULTS_DIR, 'benchmark_results.csv')) as f:
        for row in csv.DictReader(f):
            key = (row["Thuat_Toan"], row["Phan_Bo"], int(row["So_Diem_n"]))
            runs[key].append((float(row["Thoi_Gian_Chay_s"]), int(row["So_Phep_Toan_cross"])))
    return runs


def series(runs, name, dist_type, column):
    """Trả về (danh sách n, giá trị trung bình). column: 0 = thời gian, 1 = số phép toán"""
    ns = sorted(n for (a, d, n) in runs if a == name and d == dist_type)
    values = [sum(r[column] for r in runs[(name, dist_type, n)]) / len(runs[(name, dist_type, n)])
              for n in ns]
    return ns, values


def save(fig, filename):
    fig.tight_layout()
    path = os.path.join(RESULTS_DIR, filename)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print("Đã lưu", path)


def plot_each_algorithm(runs):
    """Đồ thị riêng từng giải thuật: thời gian (trái) và số phép toán (phải)"""
    for name in ALGORITHMS:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5))
        for dist_type, title in DIST_TITLES.items():
            ns, t = series(runs, name, dist_type, 0)
            _, ops = series(runs, name, dist_type, 1)
            ax1.loglog(ns, t, 'o-', label=title)
            ax2.loglog(ns, ops, 'o-', label=title)
        ax1.set_title(f"{name}: thời gian chạy")
        ax1.set_ylabel("Thời gian (giây)")
        ax2.set_title(f"{name}: số phép toán cross()")
        ax2.set_ylabel("Số phép cross()")
        for ax in (ax1, ax2):
            ax.set_xlabel("Kích thước bộ test n")
            ax.grid(True, alpha=0.3)
            ax.legend()
        save(fig, f"plot_{FILE_NAMES[name]}.png")


def plot_compare(runs, column, ylabel, filename):
    """Đồ thị so sánh chung 4 giải thuật, mỗi phân bố một ô"""
    fig, axes = plt.subplots(1, 3, figsize=(16, 5), sharey=True)
    for ax, (dist_type, title) in zip(axes, DIST_TITLES.items()):
        for name in ALGORITHMS:
            ns, values = series(runs, name, dist_type, column)
            ax.loglog(ns, values, 'o-', label=name)
        ax.set_title(title)
        ax.set_xlabel("Kích thước bộ test n")
        ax.grid(True, alpha=0.3)
        ax.legend()
    axes[0].set_ylabel(ylabel)
    save(fig, filename)


if __name__ == "__main__":
    runs = load_results()
    plot_each_algorithm(runs)
    plot_compare(runs, 0, "Thời gian (giây)", "plot_compare_time.png")
    plot_compare(runs, 1, "Số phép cross()", "plot_compare_cross.png")
