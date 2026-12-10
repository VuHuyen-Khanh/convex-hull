import csv
import math
import os
import statistics
from collections import defaultdict

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

RESULTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results')

ALGORITHMS = ["Vet can", "Jarvis", "Graham", "QuickHull"]
FILE_NAMES = {"Vet can": "vetcan", "Jarvis": "jarvis", "Graham": "graham", "QuickHull": "quickhull"}
DIST_TITLES = {"random": "Trong hình vuông", "disk": "Trong hình tròn", "circle": "Trên đường tròn"}
COLORS = {"random": "tab:blue", "disk": "tab:orange", "circle": "tab:green"}

# Hàm độ phức tạp lý thuyết f(n, h) của từng giải thuật
THEORY = {
    "Vet can": (lambda n, h: n ** 3, "n³"),
    "Jarvis": (lambda n, h: n * h, "n·h"),
    "Graham": (lambda n, h: n * math.log2(n), "n log n"),
    "QuickHull": (lambda n, h: n * math.log2(n), "n log n"),
}


def load_results():
    """Đọc CSV, gom các lần chạy: (giải thuật, phân bố, n) -> danh sách (thời gian, số phép)
    và lưu số đỉnh h của từng bộ test."""
    runs = defaultdict(list)
    hull_size = {}
    with open(os.path.join(RESULTS_DIR, 'benchmark_results.csv')) as f:
        for row in csv.DictReader(f):
            key = (row["Thuat_Toan"], row["Phan_Bo"], int(row["So_Diem_n"]))
            runs[key].append((float(row["Thoi_Gian_Chay_s"]), int(row["So_Phep_Toan_cross"])))
            hull_size[key] = int(row["So_Dinh_h"])
    return runs, hull_size


def series(runs, name, dist_type, column):
    """Trả về (danh sách n, trung bình, độ lệch chuẩn). column: 0 = thời gian, 1 = số phép toán"""
    ns = sorted(n for (a, d, n) in runs if a == name and d == dist_type)
    means, stds = [], []
    for n in ns:
        values = [r[column] for r in runs[(name, dist_type, n)]]
        means.append(statistics.mean(values))
        stds.append(statistics.stdev(values) if len(values) > 1 else 0.0)
    return ns, means, stds


def theory_curve(name, ns, hs, values):
    """Đường lý thuyết c·f(n): hằng số c khớp theo bình phương tối thiểu trên thang log
    (c = trung bình nhân của values / f(n))."""
    f, label = THEORY[name]
    fs = [f(n, h) for n, h in zip(ns, hs)]
    c = math.exp(statistics.mean(math.log(v / x) for v, x in zip(values, fs)))
    return [c * x for x in fs], label, c


def write_summary(runs, hull_size):
    """Ghi bảng tổng hợp: trung bình và độ lệch chuẩn của 5 lần chạy."""
    path = os.path.join(RESULTS_DIR, 'summary.csv')
    with open(path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["Thuat_Toan", "Phan_Bo", "So_Diem_n", "So_Dinh_h", "So_Lan_Chay",
                         "TB_Thoi_Gian_s", "Do_Lech_Chuan_s", "TB_So_Phep_cross", "Do_Lech_Chuan_cross"])
        for name in ALGORITHMS:
            for dist_type in DIST_TITLES:
                ns, t, t_std = series(runs, name, dist_type, 0)
                _, ops, ops_std = series(runs, name, dist_type, 1)
                for i, n in enumerate(ns):
                    key = (name, dist_type, n)
                    writer.writerow([name, dist_type, n, hull_size[key], len(runs[key]),
                                     f"{t[i]:.6f}", f"{t_std[i]:.6f}", f"{ops[i]:.0f}", f"{ops_std[i]:.0f}"])
    print("Đã lưu", path)


def save(fig, filename):
    fig.tight_layout()
    path = os.path.join(RESULTS_DIR, filename)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print("Đã lưu", path)


def plot_each_algorithm(runs, hull_size):
    """Đồ thị riêng từng giải thuật: thời gian (trái) và số phép toán (phải).
    Điểm đo là trung bình 5 lần chạy, thanh sai số là độ lệch chuẩn,
    đường nét đứt là đường lý thuyết c·f(n) cùng màu."""
    for name in ALGORITHMS:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8))
        for dist_type, title in DIST_TITLES.items():
            color = COLORS[dist_type]
            ns, t, t_std = series(runs, name, dist_type, 0)
            _, ops, _ = series(runs, name, dist_type, 1)
            hs = [hull_size[(name, dist_type, n)] for n in ns]

            ax1.errorbar(ns, t, yerr=t_std, fmt='o-', color=color, capsize=3, label=title)
            theo_t, label, _ = theory_curve(name, ns, hs, t)
            ax1.plot(ns, theo_t, '--', color=color, alpha=0.7, label=f"Lý thuyết c·{label}")

            ax2.plot(ns, ops, 'o-', color=color, label=title)
            theo_ops, label, _ = theory_curve(name, ns, hs, ops)
            ax2.plot(ns, theo_ops, '--', color=color, alpha=0.7, label=f"Lý thuyết c·{label}")

        ax1.set_title(f"{name}: thời gian chạy")
        ax1.set_ylabel("Thời gian (giây)")
        ax2.set_title(f"{name}: số phép toán cross()")
        ax2.set_ylabel("Số phép cross() (lần)")
        for ax in (ax1, ax2):
            ax.set_xscale('log')
            ax.set_yscale('log')
            ax.set_xlabel("Kích thước bộ test n (điểm)")
            ax.grid(True, alpha=0.3)
            ax.legend(fontsize=8)
        save(fig, f"plot_{FILE_NAMES[name]}.png")


def plot_compare(runs, column, ylabel, filename):
    """Đồ thị so sánh chung 4 giải thuật, mỗi phân bố một ô"""
    fig, axes = plt.subplots(1, 3, figsize=(16, 5), sharey=True)
    for ax, (dist_type, title) in zip(axes, DIST_TITLES.items()):
        for name in ALGORITHMS:
            ns, values, stds = series(runs, name, dist_type, column)
            if column == 0:
                ax.errorbar(ns, values, yerr=stds, fmt='o-', capsize=3, label=name)
            else:
                ax.plot(ns, values, 'o-', label=name)
        ax.set_xscale('log')
        ax.set_yscale('log')
        ax.set_title(title)
        ax.set_xlabel("Kích thước bộ test n (điểm)")
        ax.grid(True, alpha=0.3)
        ax.legend()
    axes[0].set_ylabel(ylabel)
    save(fig, filename)


if __name__ == "__main__":
    runs, hull_size = load_results()
    write_summary(runs, hull_size)
    plot_each_algorithm(runs, hull_size)
    plot_compare(runs, 0, "Thời gian (giây)", "plot_compare_time.png")
    plot_compare(runs, 1, "Số phép cross() (lần)", "plot_compare_cross.png")