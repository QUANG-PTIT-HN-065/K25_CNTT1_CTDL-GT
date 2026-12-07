"""Tối ưu dọn danh sách đơn hàng cuối ngày của GrabMerchant tại chỗ (O(n))."""

import time


def is_cancelled(status):
    """Kiểm tra trạng thái đơn có phải đã hủy hay không (Có sẵn)."""
    return isinstance(status, str) and status.strip().upper() == "CANCELLED"


def remove_cancelled(orders):
    """Xóa tại chỗ mọi đơn đã hủy, giữ thứ tự các đơn còn lại; trả về số đơn đã xóa."""
    total_orders = len(orders)
    write_idx = 0

    # Kỹ thuật hai con trỏ (Two Pointers): duyệt đúng 1 lần O(n) qua danh sách,
    # ghi đè các đơn hợp lệ lên đầu mảng để tránh chi phí dịch chuyển O(n^2) của remove().
    for read_idx in range(total_orders):
        order = orders[read_idx]
        if not is_cancelled(order[1]):
            orders[write_idx] = order
            write_idx += 1

    # Cắt bỏ phần tử thừa ở cuối list tại chỗ: tốn O(n - write_idx) thao tác,
    # không làm thay đổi độ phức tạp tổng thể O(n) và giữ nguyên tham chiếu list.
    del orders[write_idx:]

    return total_orders - write_idx


def keep_last(orders, k):
    """Chỉ giữ tại chỗ k đơn cuối list theo đúng thứ tự; trả về số đơn đã bỏ."""
    total_orders = len(orders)

    # Xử lý các trường hợp biên của k
    if k >= total_orders:
        return 0

    if k <= 0:
        orders.clear()
        return total_orders

    offset = total_orders - k

    # Dời k phần tử cuối lên đầu mảng theo chiều tăng của chỉ số đích i (O(k)).
    # Do offset > 0 nên (offset + i) > i luôn đúng, đảm bảo không ghi đè dữ liệu chưa đọc.
    for i in range(k):
        orders[i] = orders[offset + i]

    # Xóa tại chỗ phần dư sau chỉ số k (O(n - k))
    del orders[k:]

    return offset


def cleanup_message(orders, k):
    """Dọn đơn hủy, giữ k đơn mới nhất và trả về chuỗi thông báo tổng hợp."""
    cancelled_count = remove_cancelled(orders)
    old_count = keep_last(orders, k)
    return f"Đã xóa {cancelled_count} đơn hủy, bỏ {old_count} đơn cũ, còn {len(orders)} đơn."


if __name__ == "__main__":
    # Kịch bản chạy thử 1: Danh sách 7 đơn có đơn hủy đứng liền nhau
    sample_orders = [
        ("GF1", "DONE"),
        ("GF2", "CANCELLED"),
        ("GF3", " cancelled "),
        ("GF4", "DONE"),
        ("GF5", "PENDING"),
        ("GF6", "Cancelled"),
        ("GF7", "DONE"),
    ]
    original_ref = sample_orders

    removed = remove_cancelled(sample_orders)
    print(f"Xóa đơn hủy: {removed} | {sample_orders}")

    dropped = keep_last(sample_orders, 3)
    print(f"Giữ 3 đơn mới nhất: {dropped} | {sample_orders}")
    print(f"Vẫn là cùng một list: {sample_orders is original_ref}")

    # Kịch bản chạy thử 2: Hiệu năng 200.000 đơn trong < 1 giây
    large_orders = [
        (f"GF{i}", "CANCELLED" if i % 3 == 0 else "DONE")
        for i in range(200_000)
    ]
    start_time = time.perf_counter()
    msg = cleanup_message(large_orders, 1000)
    elapsed = time.perf_counter() - start_time

    print(f"{msg} | đơn đầu: {large_orders[0][0]}")