from common import cross, dedupe, normalize, reset_counter

def _dist2(a,b):
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2

def _between(a, b, p):
    """p (đã biết thẳng hàng với a, b) có nằm trong đoạn ab không."""
    return (min(a[0], b[0]) <= p[0] <= max(a[0], b[0])
            and min(a[1], b[1]) <= p[1] <= max(a[1], b[1]))

def hull(points, keep_collinear=False):
    """Bao lồi bằng Jarvis March. Xem quy ước trong common.py."""
    reset_counter()
    points = dedupe(points)
    n = len(points)
    if n < 3:
        return normalize(points)

    start = points[0] # nhỏ nhất theo (x, y)
    vertices = []
    p = start
    while True:
        vertices.append(p)
        q = points[0] if points[0] != p else points[1]
        for r in points:
            if r == p or r == q:
                continue
            c = cross(p, q, r)
            # r nằm bên phải p->q, hoặc thẳng hàng nhưng xa hơn -> chọn r
            if c < 0 or (c == 0 and _dist2(p, r) > _dist2(p, q)):
                q = r
        p = q
        if p == start:
            break

    if len(vertices) == 2: # tất cả thẳng hàng
        return normalize(points if keep_collinear else vertices)
    if not keep_collinear:
        return normalize(vertices)

    result = []
    h = len(vertices)
    for i in range(h):
        a, b = vertices[i], vertices[(i + 1) % h]
        result.append(a)
        mids = [p for p in points
                if p != a and p != b and cross(a, b, p) == 0 and _between(a, b, p)]
        mids.sort(key=lambda p: _dist2(a, p))
        result.extend(mids)
    return normalize(result)


if __name__ == "__main__":
    pts = [(0, 0), (1, 1), (2, 0), (1, 0), (1, 2)]
    print("Jarvis (bỏ thẳng hàng):", hull(pts))
    print("Jarvis (giữ thẳng hàng):", hull(pts, keep_collinear=True))
    
    # Ví dụ A-F đã chạy tay trong báo cáo: C nằm bên trong nên bị bỏ
    from common import get_counter
    diem = [(0, 0), (4, 1), (2, 2), (5, 4), (2, 5), (0, 3)]
    print("Ví dụ A-F:", hull(diem), "| số lần gọi cross():", get_counter())
