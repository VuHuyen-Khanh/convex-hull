"""
common.py - module dùng chung cho cả 4 thuật toán bao lồi (vét cạn, Jarvis, Graham, QuickHull).
QUY ƯỚC CHUNG:
1. Điểm là tuple số nguyên (x, y).
2. Mọi thuật toán có chữ ký:  hull(points, keep_collinear=False)
3. Kết quả: list các đỉnh bao lồi, ngược chiều kim đồng hồ (CCW), bắt đầu từ điểm thấp nhất bên trái (x nhỏ nhất, hòa thì y nhỏ nhất).
Dùng normalize() trước khi return để mọi thuật toán cho cùng định dạng.
4. Điểm trùng nhau: bị loại trước khi tính (dùng dedupe()).
5. keep_collinear=False: chỉ giữ đỉnh "thật" của bao lồi.
   keep_collinear=True : giữ cả điểm nằm trên cạnh bao (LeetCode 587 cần cái này).
6. n < 3 hoặc tất cả thẳng hàng: trả về các điểm đầu mút (xem normalize()).
7. Mọi phép kiểm tra hướng phải gọi cross() để bộ đếm đúng.
"""
# Tích có hướng + bộ đếm phép toán cơ bản
_cross_count = 0

def reset_counter():
    """Đặt bộ đếm về 0 (gọi trước mỗi lần chạy thuật toán)."""
    global _cross_count
    _cross_count = 0

def get_counter():
    """Số lần cross() đã được gọi từ lần reset gần nhất."""
    return _cross_count

def cross(o, a, b):
    """ Tích có hướng của vector OA và OB.
      > 0 : o -> a -> b rẽ trái (ngược chiều kim đồng hồ)
      < 0 : rẽ phải
      = 0 : ba điểm thẳng hàng
    Dùng số nguyên nên không có sai số số thực."""

    global _cross_count
    _cross_count += 1
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

# Tiền xử lý và chuẩn hóa kết quả

def dedupe(points):
    """Loại điểm trùng, trả về list tuple đã sắp xếp theo (x, y)."""
    return sorted(set(tuple(p) for p in points))


def _signed_area2(poly):
    """2 lần diện tích có dấu (dương nếu CCW). Không đếm vào bộ đếm."""
    s = 0
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        s += x1 * y2 - x2 * y1
    return s


def normalize(hull):
    """ Đưa kết quả của mọi thuật toán về cùng một dạng:
    CCW, bắt đầu từ điểm nhỏ nhất theo (x, y). Dùng để so khớp 2 kết quả."""
    hull = [tuple(p) for p in hull]
    if len(hull) < 3:
        return sorted(hull)
    if _signed_area2(hull) < 0:      # đang theo chiều kim đồng hồ -> đảo lại
        hull.reverse()
    start = hull.index(min(hull))
    return hull[start:] + hull[:start]


def sort_ccw(points):
    """
    - Sắp xếp các điểm nằm trên biên một đa giác lồi theo thứ tự CCW.
    - Dùng cho thuật toán chỉ tìm ra tập đỉnh (vét cạn, QuickHull).
    - Chia theo đường thẳng nối điểm trái nhất A và phải nhất B: 
    nửa dưới đi từ A sang B (x tăng), nửa trên đi từ B về A (x giảm).
    Không gọi cross() nên không làm sai bộ đếm.
    """
    pts = sorted(set(tuple(p) for p in points))
    if len(pts) < 3:
        return pts
    a, b = pts[0], pts[-1]

    def side(p):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])

    # pts đã sắp theo (x, y) tăng dần. A thấp nhất ở cạnh dọc bên trái,
    # B cao nhất ở cạnh dọc bên phải, nên:
    #   nửa dưới (gồm A, B) đi theo (x, y) tăng -> lên dần ở cạnh dọc phải
    #   nửa trên đi theo (x, y) giảm -> xuống dần ở cạnh dọc trái
    #   điểm nằm trên chính đoạn AB thuộc về nửa còn lại đang rỗng.

    below = [p for p in pts if side(p) < 0]
    above = [p for p in pts if side(p) > 0]
    on_ab = [p for p in pts if side(p) == 0 and p != a and p != b]
    lower = [a] + below + ([] if below else on_ab) + [b]
    lower.sort()
    upper = above + (on_ab if below else [])
    upper.sort(reverse=True)
    return normalize(lower + upper)


def is_convex_ccw(poly, strict=True):
    """Kiểm tra đa giác có lồi và CCW không (dùng trong test, không đếm)."""
    n = len(poly)
    if n < 3:
        return True
    for i in range(n):
        o, a, b = poly[i], poly[(i + 1) % n], poly[(i + 2) % n]
        c = (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
        if c < 0 or (strict and c == 0):
            return False
    return True


def same_hull(h1, h2):
    """So sánh 2 bao lồi sau khi chuẩn hóa."""
    return normalize(h1) == normalize(h2)

# Chạy thử: python common.py

if __name__ == "__main__":
    reset_counter()
    print(cross((0, 0), (1, 0), (1, 1)))    # 1  -> rẽ trái
    print(cross((0, 0), (1, 0), (1, -1)))   # -1 -> rẽ phải
    print(cross((0, 0), (1, 1), (2, 2)))    # 0  -> thẳng hàng
    print("số lần gọi cross:", get_counter())  # 3

    print(dedupe([(1, 1), (0, 0), (1, 1)]))    # [(0, 0), (1, 1)]
    # Hình vuông, liệt kê theo chiều kim đồng hồ, bắt đầu từ điểm khác
    print(normalize([(1, 1), (1, 0), (0, 0), (0, 1)]))
    # -> [(0, 0), (1, 0), (1, 1), (0, 1)]
