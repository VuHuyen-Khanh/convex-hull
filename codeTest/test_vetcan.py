import unittest
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../codePY')))
from vetcan import hull

class TestBruteForce(unittest.TestCase):
    
    def test_square(self):
        points = [(0, 0), (1, 0), (1, 1), (0, 1)]
        expected = [(0, 0), (1, 0), (1, 1), (0, 1)] # Bắt đầu từ (0,0) và đi CCW
        self.assertEqual(hull(points), expected)

    def test_collinear_points(self):
        points = [(0, 0), (1, 1), (2, 2), (3, 3)]
        expected = [(0, 0), (3, 3)] # Chỉ trả về 2 đầu mút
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

    def test_few_points(self):
        self.assertEqual(hull([]), []) # Không có điểm
        self.assertEqual(hull([(5, 5)]), [(5, 5)]) # 1 điểm
        self.assertEqual(hull([(3, 4), (1, 2)]), [(1, 2), (3, 4)]) # 2 điểm

    def test_vertical_line(self):
        points = [(0, 0), (0, 3), (0, 1), (0, 2)]
        expected = [(0, 0), (0, 3)] # Thẳng hàng theo đường dọc: chỉ 2 đầu mút
        self.assertEqual(hull(points), expected)

    def test_point_inside(self):
        points = [(0, 0), (10, 0), (5, 10), (5, 3), (4, 2), (6, 2)]
        expected = [(0, 0), (10, 0), (5, 10)] # Các điểm bên trong tam giác bị loại
        self.assertEqual(hull(points), expected)

    def test_square_with_mids(self):
        points = [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2), (1, 2), (0, 2), (0, 1), (1, 1)]
        # Hình vuông có điểm giữa mỗi cạnh + 1 điểm ở tâm
        expected_with_collinear = [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2), (1, 2), (0, 2), (0, 1)]
        expected_without_collinear = [(0, 0), (2, 0), (2, 2), (0, 2)]

        self.assertEqual(hull(points, keep_collinear=True), expected_with_collinear)
        self.assertEqual(hull(points, keep_collinear=False), expected_without_collinear)

    def test_one_corner_with_collinear(self):
        points = [(0, 0), (1, 0), (2, 0), (0, 1), (0, 2), (3, 3)]
        # Đỉnh (0,0) có điểm thẳng hàng trên cả 2 cạnh kề -> vẫn phải là đỉnh
        expected = [(0, 0), (2, 0), (3, 3), (0, 2)]
        self.assertEqual(hull(points), expected)
        
    def test_example_by_hand(self):
        points = [(0, 0), (4, 1), (2, 2), (5, 4), (2, 5), (0, 3)]
        expected = [(0, 0), (4, 1), (5, 4), (2, 5), (0, 3)] # Ví dụ A-F tính tay: C bị bỏ
        self.assertEqual(hull(points), expected)

if __name__ == '__main__':
    unittest.main()