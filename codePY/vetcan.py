import math
from common import cross, dedupe, normalize, reset_counter


def _sort_hull_points(points):
    """Sắp các điểm trên biên theo chiều ngược kim đồng hồ (CCW) quanh trọng tâm."""
    if len(points) < 3:
        return points
    cx = sum(p[0] for p in points) / len(points)
    cy = sum(p[1] for p in points) / len(points)
    return sorted(points, key=lambda p: (math.atan2(p[1] - cy, p[0] - cx), (p[0] - cx) ** 2 + (p[1] - cy) ** 2))

 
def _is_all_collinear(points):
    """Hàm phụ: Kiểm tra xem tất cả các điểm có thẳng hàng không."""
    if len(points) < 3:
        return True
    p0, p1 = points[0], points[1]
    for i in range(2, len(points)):
        if cross(p0, p1, points[i]) != 0:
            return False
    return True


def _remove_collinear(poly):
    """Bỏ các điểm nằm giữa cạnh (thẳng hàng với 2 điểm kề) của đa giác CCW."""
    m = len(poly)
    if m < 3:
        return poly
    return [poly[i] for i in range(m)
            if cross(poly[i - 1], poly[i], poly[(i + 1) % m]) != 0]


def hull(points, keep_collinear=False):
    """Thuật toán vét cạn tìm bao lồi (Brute Force). Độ phức tạp O(n^3)."""
    # 0. Reset bộ đếm mỗi lần chạy (Quy ước 7)
    reset_counter()

    # 1. Loại bỏ điểm trùng (Quy ước 4)
    points = dedupe(points)
    n = len(points)

    # 2. Xử lý trường hợp ít hơn 3 điểm (Quy ước 6)
    if n < 3:
        return normalize(points)

    # 3. Xử lý trường hợp tất cả thẳng hàng (Quy ước 6)
    if _is_all_collinear(points):
        if keep_collinear:
            return normalize(points)                       # Giữ tất cả
        return normalize([min(points), max(points)])       # Chỉ giữ 2 đầu mút

    hull_points = []

    # 4. Thuật toán vét cạn: Duyệt mọi cặp điểm (p1, p2)
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            p1, p2 = points[i], points[j]

            left_count = 0
            right_count = 0
            collinear_count = 0

            # Kiểm tra tất cả các điểm còn lại (p3) so với đường thẳng p1-p2
            for k in range(n):
                if k == i or k == j:
                    continue
                val = cross(p1, p2, points[k])
                if val > 0:
                    left_count += 1
                elif val < 0:
                    right_count += 1
                else:
                    collinear_count += 1

            # 5. p1 nằm trên biên bao lồi nếu mọi điểm còn lại nằm cùng một phía
            #    của đường thẳng p1-p2 (tính cả điểm thẳng hàng).
            #    Dùng chung cho cả 2 chế độ; điểm giữa cạnh sẽ được lọc ở bước 7.
            if (left_count + collinear_count == n - 2) or (right_count + collinear_count == n - 2):
                hull_points.append(p1)
                break                      # p1 đã chắc chắn nằm trên biên

    # 6. Loại trùng và sắp các điểm biên theo CCW
    hull_points = dedupe(hull_points)
    hull_points = _sort_hull_points(hull_points)

    # 7. Chỉ giữ đỉnh thật nếu keep_collinear=False
    if not keep_collinear:
        hull_points = _remove_collinear(hull_points)

    # 8. Chuẩn hóa kết quả trước khi return (Quy ước 3)
    return normalize(hull_points)


# --- Chạy thử nhanh ---
if __name__ == "__main__":
    test_points = [(0, 0), (1, 1), (2, 0), (1, 0), (1, 2)]
    print("Kết quả vét cạn (không lấy điểm thẳng hàng):", hull(test_points, keep_collinear=False))
    print("Kết quả vét cạn (có lấy điểm thẳng hàng):  ", hull(test_points, keep_collinear=True))
    square = [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2), (1, 2), (0, 2), (0, 1), (1, 1)]
    print("Hình vuông có điểm giữa cạnh:", hull(square))   # [(0,0), (2,0), (2,2), (0,2)]

    # Ví dụ A-F đã chạy tay trong báo cáo: C nằm bên trong nên bị bỏ
    from common import get_counter
    diem = [(0, 0), (4, 1), (2, 2), (5, 4), (2, 5), (0, 3)]
    print("Ví dụ A-F:", hull(diem), "| số lần gọi cross():", get_counter())