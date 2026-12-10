import json
import math
import os
import random

# Bộ test lưu trong thư mục tests/ ở thư mục gốc project 
TESTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tests")

SEED = 2026  # Seed cố định 
# Các kích thước bộ test 
SIZES = [10, 20, 30, 50, 70, 100, 150, 200, 500, 1000, 2000, 5000, 10000, 50000]
# Các loại dữ liệu theo yêu cầu của đề
DISTRIBUTIONS = ["random", "disk", "circle"]

def generate_random_points(n, max_val=100000):
    """Sinh n điểm ngẫu nhiên (x, y) trong hình vuông [-max_val, max_val]"""
    return [(random.randint(-max_val, max_val), random.randint(-max_val, max_val)) for _ in range(n)]

def generate_disk_points(n, r=100000):
    """Sinh n điểm ngẫu nhiên trong hình tròn bán kính r (h ~ n^(1/3))"""
    points = []
    while len(points) < n:
        x, y = random.randint(-r, r), random.randint(-r, r)
        if x * x + y * y <= r * r:  # chỉ lấy điểm nằm trong hình tròn
            points.append((x, y))
    return points

def generate_circle_points(n, r=10 ** 9):
    """Sinh n điểm trên đường tròn (h ~ n, trường hợp xấu nhất của Jarvis).
    Bán kính lớn để khi làm tròn về số nguyên các điểm vẫn nằm trên biên."""
    points = []
    for _ in range(n):
        t = random.uniform(0, 2 * math.pi)
        points.append((round(r * math.cos(t)), round(r * math.sin(t))))
    return points

GENERATORS = {
    "random": generate_random_points,
    "disk": generate_disk_points,
    "circle": generate_circle_points,
}

def generate_edge_cases():
    """Sinh các trường hợp biên (ít điểm, thẳng hàng, trùng nhau)"""
    cases = {
        "empty": [],
        "one_point": [(5, 5)],
        "two_points": [(1, 2), (3, 4)],
        "collinear": [(0, 0), (1, 1), (2, 2), (3, 3), (4, 4)],
        "duplicates": [(0, 0), (1, 1), (0, 0), (1, 1), (2, 2)],
        "vertical": [(0, 0), (0, 3), (0, 1), (0, 2)],
        "square_duplicates": [(0, 0), (1, 1), (0, 0), (1, 1), (0, 1), (1, 0)],
        "square_with_mids": [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2), (1, 2), (0, 2), (0, 1), (1, 1)],
        "triangle_inside": [(0, 0), (10, 0), (5, 10), (5, 3), (4, 2), (6, 2)],
    }
    return cases

def file_name(dist_type, n):
    """Tên tệp ghi rõ loại dữ liệu và kích thước, VD: circle_n5000"""
    return f"{dist_type}_n{n}"

def save_to_json(data, filename):
    """Lưu dữ liệu ra file JSON trong tests/"""
    with open(os.path.join(TESTS_DIR, f"{filename}.json"), "w") as f:
        json.dump(data, f)

def load_from_json(filename):
    """Đọc lại file JSON. JSON lưu điểm thành list [x, y] nên đổi lại về tuple."""
    path = os.path.join(TESTS_DIR, f"{filename}.json")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Chưa có {path}. Hãy chạy: python codePY/dLTest.py")
    with open(path) as f:
        return [tuple(p) for p in json.load(f)]

def generate_all():
    random.seed(SEED)
    os.makedirs(TESTS_DIR, exist_ok=True)

    # Các trường hợp biên
    for name, points in generate_edge_cases().items():
        save_to_json(points, f"edge_{name}")

    # Bộ test theo từng loại dữ liệu và kích thước
    for dist_type in DISTRIBUTIONS:
        for n in SIZES:
            points = GENERATORS[dist_type](n)
            save_to_json(points, file_name(dist_type, n))
            print(f"Đã sinh {file_name(dist_type, n)}.json")

if __name__ == "__main__":
    generate_all()
    print(f"Đã sinh xong dữ liệu vào thư mục '{TESTS_DIR}'")
