from functools import cmp_to_key
from os import name
from common import cross, dedupe, normalize, reset_counter

def dist2(a, b):
    # Bình phương khoảng cách a-b, chỉ dùng để so xa/gần
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2

def sort_by_angle(points, p0):
    #Sắp xếp điểm theo góc quanh p0, ngược chiều kim đồng hồ
    def compare(a, b):
        c = cross(p0, a, b)
        if c > 0:
            return -1 #a đứng trước b
        if c < 0:
            return 1 #b đứng trước a
        return dist2(p0, a) - dist2(p0, b) #cùng góc: điểm gần đứng trước

    return sorted(points, key=cmp_to_key(compare))

def hull(points, keep_collinear=False):
    reset_counter() #Bộ đếm về 0
    points = dedupe(points) #Bỏ điểm trùng, sx theo (x, y)
    n = len(points)

    if n < 3:
        return normalize(points)

    #Tất cả thẳng hàng: giữ 2 đầu mút hoặc giữ hết nếu keep_collinear
    p_a, p_b = points[0], points[1]
    if all(cross(p_a, p_b, p) == 0 for p in points[2:]):
        if keep_collinear:
            return normalize(points)
        return normalize([min(points), max(points)])

    p0 = points[0] #Điểm gốc - trái dưới nhất
    rest = sort_by_angle(points[1:], p0)

    #Điểm thẳng hàng ở cạnh cuối (quay về p0) phải đi từ xa về gần
    if keep_collinear:
        i = len(rest) - 1
        while i > 0 and cross(p0, rest[i - 1], rest[-1]) == 0:
            i -= 1
        rest[i:] = rest[i:][::-1] #Đảo ngược đoạn thẳng hàng cuối

    stack = [p0]
    for p in rest:
        while len(stack) >= 2:
            turn = cross(stack[-2], stack[-1], p)
            if turn < 0 or (turn == 0 and not keep_collinear):
                stack.pop() #Rẽ phải hoặc thẳng hàng mà k giữ -> bỏ
            else:
                break #Rẽ trái -> dừng
        stack.append(p) #Thêm điểm mới

    return normalize(stack)


if __name__ == "__main__":
    # Ví dụ đã tính tay: A B C D E F
    diem = [(0, 0), (4, 1), (2, 2), (5, 4), (2, 5), (0, 3)]
    print("Bao loi:", hull(diem))
    # Mong đợi: [(0, 0), (4, 1), (5, 4), (2, 5), (0, 3)]

    diem2 = [(0, 0), (1, 0), (2, 0), (2, 2), (0, 2)]
    print("Bo diem thang hang:", hull(diem2))
    # Mong đợi: [(0, 0), (2, 0), (2, 2), (0, 2)]
    print("Giu diem thang hang:", hull(diem2, keep_collinear=True))
    # Mong đợi: [(0, 0), (1, 0), (2, 0), (2, 2), (0, 2)]