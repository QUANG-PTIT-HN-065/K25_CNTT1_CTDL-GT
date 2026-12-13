import time
import unittest
from xem_gan_day import RecentlyViewed


class TestRecentlyViewed(unittest.TestCase):
    def test_1_basic_order_and_maxlen(self):
        rv = RecentlyViewed(3)
        rv.view("SP01")
        rv.view("SP02")
        rv.view("SP03")
        rv.view("SP04")
        self.assertEqual(rv.items(), ["SP04", "SP03", "SP02"])

    def test_2_revisit_existing_moves_to_front(self):
        rv = RecentlyViewed(3)
        for code in ("SP01", "SP02", "SP03", "SP04", "SP02"):
            rv.view(code)
        self.assertEqual(rv.items(), ["SP02", "SP04", "SP03"])
        self.assertEqual(len(rv.items()), 3)

    def test_3_normalize_and_ignore_blank(self):
        rv = RecentlyViewed(3)
        rv.view(" sp01 ")
        rv.view("SP01")
        rv.view("   ")
        rv.view("")
        self.assertEqual(rv.items(), ["SP01"])

    def test_4_limit_one(self):
        rv = RecentlyViewed(1)
        rv.view("SP01")
        self.assertEqual(rv.items(), ["SP01"])
        rv.view("SP02")
        self.assertEqual(rv.items(), ["SP02"])
        rv.view("sp02")
        self.assertEqual(rv.items(), ["SP02"])

    def test_5_change_limit_decrease_and_increase(self):
        rv = RecentlyViewed(4)
        for code in ("SP01", "SP02", "SP03", "SP04"):
            rv.view(code)

        rv.set_limit(2)
        self.assertEqual(rv.items(), ["SP04", "SP03"])

        rv.set_limit(3)
        self.assertEqual(rv.items(), ["SP04", "SP03"])
        rv.view("SP05")
        self.assertEqual(rv.items(), ["SP05", "SP04", "SP03"])

    def test_6_invalid_limit_on_init_and_set_limit(self):
        for bad_limit in (0, -1, 2.5, "3", None, True, False):
            with self.assertRaisesRegex(ValueError, "Giới hạn phải là số nguyên dương"):
                RecentlyViewed(bad_limit)

        rv = RecentlyViewed(3)
        rv.view("SP01")
        rv.view("SP02")
        for bad_limit in (0, -5, 1.5, "2", False):
            with self.assertRaisesRegex(ValueError, "Giới hạn phải là số nguyên dương"):
                rv.set_limit(bad_limit)
        # Danh sách cũ phải được bảo toàn khi set_limit báo lỗi
        self.assertEqual(rv.items(), ["SP02", "SP01"])

    def test_7_clear_history(self):
        rv = RecentlyViewed(2)
        rv.view("SP01")
        rv.view("SP02")
        rv.clear()
        self.assertEqual(rv.items(), [])

        rv.view("SP03")
        rv.view("SP04")
        rv.view("SP05")
        self.assertEqual(rv.items(), ["SP05", "SP04"])

    def test_8_performance_200k_views(self):
        rv = RecentlyViewed(20)
        start = time.perf_counter()
        for i in range(200_000):
            rv.view(f"SP{i % 35:02d}")
        elapsed = time.perf_counter() - start

        self.assertLess(elapsed, 2.0)
        self.assertEqual(len(rv.items()), 20)
        self.assertEqual(len(set(rv.items())), 20)


if __name__ == "__main__":
    unittest.main(verbosity=2)