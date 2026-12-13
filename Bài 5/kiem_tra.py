import logging
import unittest
from chong_phieu import SlipStack

# Cấu hình log hiển thị thời gian, mức độ và nội dung chi tiết từng bước test
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


class TestSlipStack(unittest.TestCase):
    def setUp(self):
        self.slips = SlipStack()
        logger.info("=== Bắt đầu test: %s ===", self._testMethodName)

    def tearDown(self):
        logger.info("=== Kết thúc test: %s ===\n", self._testMethodName)

    def test_single_slip(self):
        logger.info("Đẩy 1 phiếu 'PX01' vào chồng...")
        self.slips.push("PX01")
        logger.info("Trạng thái sau push: size=%d, peek='%s'", self.slips.size(), self.slips.peek())

        self.assertEqual(self.slips.size(), 1)
        self.assertFalse(self.slips.is_empty())
        self.assertEqual(self.slips.peek(), "PX01")

        popped = self.slips.pop()
        logger.info("Lấy phiếu ra: pop()='%s' -> is_empty=%s, size=%d", popped, self.slips.is_empty(), self.slips.size())

        self.assertEqual(popped, "PX01")
        self.assertTrue(self.slips.is_empty())
        self.assertEqual(self.slips.size(), 0)
        logger.info("[PASS] Chồng 1 phiếu hoạt động chính xác.")

    def test_pop_empty_stack(self):
        logger.info("Kiểm tra gọi pop() trên chồng rỗng (size=%d)...", self.slips.size())
        with self.assertRaisesRegex(IndexError, "ngăn xếp rỗng") as ctx:
            self.slips.pop()
        logger.info("[PASS] Bắt đúng ngoại lệ IndexError: '%s'", ctx.exception)

    def test_push_after_pop_all(self):
        logger.info("Bước 1: Đẩy 'PX01' rồi pop() hết về rỗng...")
        self.slips.push("PX01")
        popped_first = self.slips.pop()
        logger.info("Đã lấy '%s', is_empty=%s", popped_first, self.slips.is_empty())
        self.assertEqual(popped_first, "PX01")
        self.assertTrue(self.slips.is_empty())

        logger.info("Bước 2: Đẩy tiếp 'PX02' sau khi chồng đã rỗng...")
        self.slips.push("PX02")
        logger.info("Trạng thái mới: size=%d, peek='%s'", self.slips.size(), self.slips.peek())
        self.assertEqual(self.slips.size(), 1)
        self.assertEqual(self.slips.peek(), "PX02")

        popped_second = self.slips.pop()
        logger.info("Lấy nốt '%s' -> is_empty=%s", popped_second, self.slips.is_empty())
        self.assertEqual(popped_second, "PX02")
        self.assertTrue(self.slips.is_empty())
        logger.info("[PASS] Push sau khi pop hết không làm hỏng liên kết head.")

    def test_consecutive_peeks(self):
        logger.info("Đẩy lần lượt 'PX01' và 'PX02'...")
        self.slips.push("PX01")
        self.slips.push("PX02")

        peek_1 = self.slips.peek()
        peek_2 = self.slips.peek()
        logger.info("Kết quả peek lần 1: '%s' | peek lần 2: '%s' | size hiện tại: %d", peek_1, peek_2, self.slips.size())

        self.assertEqual(peek_1, "PX02")
        self.assertEqual(peek_2, "PX02")
        self.assertEqual(self.slips.size(), 2)
        logger.info("[PASS] Hai lần peek liên tiếp không làm thay đổi đỉnh và kích thước chồng.")


if __name__ == "__main__":
    unittest.main(verbosity=2)