import unittest
from utils import greet_user, double_number, square_number
class TestUtils(unittest.TestCase):
    def test_greet_user(self):
        self.assertEqual(greet_user("Alice"), "Hello, Alice!")
        
    def test_double_number(self):
        self.assertEqual(double_number(4), 8)
        self.assertEqual(double_number(0), 0)

    def test_square_number(self):
        self.assertEqual(square_number(5), 25)
        self.assertEqual(square_number(4), 16)

if __name__ == "__main__":
    unittest.main()