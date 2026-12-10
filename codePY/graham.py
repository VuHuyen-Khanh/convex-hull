from functools import cmp_to_key

from common import cross, dedupe, normalize, reset_counter


def _dist2(a, b):
    # Bình phương khoảng cách a-b, chỉ dùng để so xa/gần
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def _sort_by_angle(points, p0):
    # Sắp xếp điểm theo góc quanh p0, ngược chiều kim đồng hồ
    def compare(a, b):
        c = cross(p0, a, b)
        if c > 0:
            return -1  # a đứng trước b
        if c < 0:
            return 1   # b đứng trước a
        return _dist2(p0, a) - _dist2(p0, b)  # cùng góc: điểm gần đứng trước

    return sorted(points, key=cmp_to_key(compare))


def hull(points, keep_collinear=False):
    """Thuật toán Graham Scan tìm bao lồi. Độ phức tạp O(n log n)."""
    reset_counter()          # Bộ đếm về 0
    points = dedupe(points)  # Bỏ điểm trùng, sắp theo (x, y)
    n = len(points)

    if n < 3:
        return normalize(points)

    # Tất cả thẳng hàng: giữ 2 đầu mút, hoặc giữ hết nếu keep_collinear
    p_a, p_b = points[0], points[1]
    if all(cross(p_a, p_b, p) == 0 for p in points[2:]):
        if keep_collinear:
            return normalize(points)
        return normalize([min(points), max(points)])

    p0 = points[0]  # Điểm gốc - trái dưới nhất
    rest = _sort_by_angle(points[1:], p0)

    # Điểm thẳng hàng ở cạnh cuối (quay về p0) phải đi từ xa về gần
    if keep_collinear:
        i = len(rest) - 1
        while i > 0 and cross(p0, rest[i - 1], rest[-1]) == 0:
            i -= 1
        rest[i:] = rest[i:][::-1]  # Đảo ngược đoạn thẳng hàng cuối

    stack = [p0]
    for p in rest:
        while len(stack) >= 2:
            turn = cross(stack[-2], stack[-1], p)
            if turn < 0 or (turn == 0 and not keep_collinear):
                stack.pop()  # Rẽ phải, hoặc thẳng hàng mà không giữ -> bỏ
            else:
                break # Rẽ trái -> dừng
        stack.append(p) # Thêm điểm mới

    return normalize(stack)


if __name__ == "__main__":
    
    # Ví dụ A-F đã chạy tay trong báo cáo: C nằm bên trong nên bị bỏ
    from common import get_counter
    diem = [(0, 0), (4, 1), (2, 2), (5, 4), (2, 5), (0, 3)]
    print("Ví dụ A-F:", hull(diem), "| số lần gọi cross():", get_counter())