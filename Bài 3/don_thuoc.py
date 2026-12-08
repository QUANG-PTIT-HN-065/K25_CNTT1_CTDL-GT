"""Module xử lý nghiệp vụ dọn danh sách đơn hàng online Pharmacity."""


def make_orders():
    """Trả về danh sách 9 đơn hàng mẫu ban đầu."""
    return [
        ["PC1001", "MOI", 50000],
        ["PC1002", "MOI", 120000],
        ["PC1003", "HUY", 80000],
        ["PC1003", "MOI", 80000],
        ["PC1003", "MOI", 80000],
        ["PC1004", "MOI", 45000],
        ["PC1005", "MOI", 200000],
        ["PC1005", "MOI", 200000],
        ["PC1006", "HUY", 30000],
    ]


def is_valid_order_id(order_id):
    """Kiểm tra mã đơn hợp lệ: bắt đầu bằng 'PC' theo sau là đúng 4 chữ số."""
    if not isinstance(order_id, str):
        return False
    code = order_id.strip().upper()
    return len(code) == 6 and code.startswith("PC") and code[2:].isdigit()


def add_order(orders, order_id, amount):
    """Thêm đơn hàng mới vào cuối danh sách."""
    code = order_id.strip().upper()
    orders.append([code, "MOI", amount])


def cancel_order(orders, order_id):
    """Chuyển trạng thái mọi đơn khớp mã đang 'MOI' sang 'HUY'. Trả về số đơn đã hủy."""
    code = order_id.strip().upper()
    cancelled_count = 0
    for order in orders:
        if order[0] == code and order[1] == "MOI":
            order[1] = "HUY"
            cancelled_count += 1
    return cancelled_count


def compact(orders):
    """Dồn các đơn 'MOI' lên đầu danh sách tại chỗ, giữ nguyên thứ tự.

    Trả về tuple (so_don_moi, so_lan_gan).
    """
    write_idx = 0
    assign_count = 0
    for read_idx in range(len(orders)):
        if orders[read_idx][1] == "MOI":
            orders[write_idx] = orders[read_idx]
            write_idx += 1
            assign_count += 1
    return write_idx, assign_count


def drop_cancelled(orders):
    """Xóa toàn bộ đơn 'HUY' tại chỗ trong một lượt. Trả về số đơn đã bỏ."""
    original_len = len(orders)
    valid_count, _ = compact(orders)
    del orders[valid_count:]
    return original_len - valid_count


def merge_duplicates(orders):
    """Gộp các đơn trùng mã liền nhau tại chỗ, giữ đơn đầu mỗi nhóm.

    Trả về số đơn trùng đã gộp.
    """
    total = len(orders)
    if total <= 1:
        return 0

    write_idx = 1
    for read_idx in range(1, total):
        # Chỉ giữ lại nếu mã đơn khác với đơn đứng ngay trước nhóm đã ghi
        if orders[read_idx][0] != orders[write_idx - 1][0]:
            orders[write_idx] = orders[read_idx]
            write_idx += 1

    del orders[write_idx:]
    return total - write_idx


def reverse_in_place(orders):
    """Đảo ngược danh sách đơn hàng tại chỗ bằng hai chỉ số đối xứng."""
    left_idx = 0
    right_idx = len(orders) - 1
    while left_idx < right_idx:
        orders[left_idx], orders[right_idx] = orders[right_idx], orders[left_idx]
        left_idx += 1
        right_idx -= 1