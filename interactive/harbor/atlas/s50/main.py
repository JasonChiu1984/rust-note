import unittest


class StockTest(unittest.TestCase):
    def test_remaining(self):
        got = 10 - 3
        self.assertEqual(got, 7)


if __name__ == "__main__":
    unittest.main(verbosity=2)
