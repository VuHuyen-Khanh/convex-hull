import unittest
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../codePY')))
from graham import hull

class TestGraham(unittest.TestCase):

    def test_square(self):
        points = [(0, 0), (1, 0), (1, 1), (0, 1)]
        expected = [(0, 0), (1, 0), (1, 1), (0, 1)]  # Bắt đầu từ (0,0) và đi CCW
        self.assertEqual(hull(points), expected)

    def test_collinear_points(self):
        points = [(0, 0), (1, 1), (2, 2), (3, 3)]
        expected = [(0, 0), (3, 3)]  # Chỉ trả về 2 đầu mút
        self.assertEqual(hull(points), expected)

    def test_keep_collinear(self):
        points = [(0, 0), (1, 0), (2, 0), (2, 2), (0, 2)]
        # Có điểm (1,0) nằm giữa cạnh đáy
        expected_with_collinear = [(0, 0), (1, 0), (2, 0), (2, 2), (0, 2)]
        expected_without_collinear = [(0, 0), (2, 0), (2, 2), (0, 2)]
        self.assertEqual(hull(points, keep_collinear=True), expected_with_collinear)
        self.assertEqual(hull(points, keep_collinear=False), expected_without_collinear)

    def test_duplicates(self):
        points = [(0, 0), (1, 1), (0, 0), (1, 1), (0, 1), (1, 0)]
        expected = [(0, 0), (1, 0), (1, 1), (0, 1)]
        self.assertEqual(hull(points), expected)

    def test_empty(self):
        # Không có điểm nào
        self.assertEqual(hull([]), [])

    def test_one_and_two_points(self):
        # Ít hơn 3 điểm: trả lại đúng các điểm đó
        self.assertEqual(hull([(5, 5)]), [(5, 5)])
        self.assertEqual(hull([(3, 4), (1, 2)]), [(1, 2), (3, 4)])

    def test_all_same_point(self):
        # Tất cả các điểm trùng nhau -> chỉ còn 1 điểm
        self.assertEqual(hull([(2, 2)] * 5), [(2, 2)])

    def test_all_collinear_keep(self):
        # Tất cả thẳng hàng + keep_collinear=True: giữ hết các điểm
        points = [(2, 2), (0, 0), (3, 3), (1, 1)]
        self.assertEqual(hull(points, keep_collinear=True), [(0, 0), (1, 1), (2, 2), (3, 3)])

    def test_vertical_line(self):
        # Thẳng hàng theo đường dọc (x giống nhau)
        points = [(0, 0), (0, 3), (0, 1), (0, 2)]
        self.assertEqual(hull(points), [(0, 0), (0, 3)])

    def test_point_inside(self):
        # (1,1) nằm trong tam giác -> phải bị loại
        points = [(0, 0), (4, 0), (0, 4), (1, 1)]
        self.assertEqual(hull(points), [(0, 0), (4, 0), (0, 4)])

    def test_example_by_hand(self):
        # Ví dụ A-F đã tính tay: C bị bỏ
        points = [(0, 0), (4, 1), (2, 2), (5, 4), (2, 5), (0, 3)]
        self.assertEqual(hull(points), [(0, 0), (4, 1), (5, 4), (2, 5), (0, 3)])

    def test_keep_collinear_last_edge(self):
        # (0,1) nằm trên cạnh cuối (quay về điểm gốc)
        # Đây là chỗ Graham dễ sai nhất khi keep_collinear=True
        points = [(0, 0), (2, 0), (2, 2), (0, 2), (0, 1)]
        self.assertEqual(hull(points, keep_collinear=True), [(0, 0), (2, 0), (2, 2), (0, 2), (0, 1)])
        self.assertEqual(hull(points), [(0, 0), (2, 0), (2, 2), (0, 2)])

    def test_square_with_mids(self):
        # Hình vuông có điểm giữa mỗi cạnh + điểm ở tâm
        points = [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2), (1, 2), (0, 2), (0, 1), (1, 1)]
        self.assertEqual(hull(points), [(0, 0), (2, 0), (2, 2), (0, 2)])
        self.assertEqual(hull(points, keep_collinear=True), [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2), (1, 2), (0, 2), (0, 1)])

    def test_negative_coordinates(self):
        # Tọa độ âm vẫn phải đúng
        points = [(-3, -3), (3, -3), (3, 3), (-3, 3), (0, 0), (-1, 2)]
        self.assertEqual(hull(points), [(-3, -3), (3, -3), (3, 3), (-3, 3)])

    def test_input_not_changed(self):
        # hull() không được làm thay đổi danh sách đầu vào
        points = [(3, 3), (0, 0), (3, 0), (0, 3), (1, 1)]
        copy = list(points)
        hull(points)
        self.assertEqual(points, copy)

if __name__ == '__main__':
    unittest.main()
