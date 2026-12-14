from collections import deque
import time


class Board:
    """Màn hình hiển thị tối đa 6 đơn hàng gần nhất tại bếp Jollibee."""

    def __init__(self, maxlen=6):
        self.orders = deque(maxlen=maxlen)
        self.next_id = 1


def make_board():
    """Tạo màn hình mẫu ban đầu gồm 5 đơn hàng (JB001 đến JB005)."""
    board = Board(maxlen=6)
    initial_dishes = [
        "Gà giòn 2 miếng",
        "Mì Ý sốt bò",
        "Burger tôm",
        "Gà giòn 1 miếng",
        "Kem sundae",
    ]
    for dish in initial_dishes:
        add_order(board, dish)
    return board


def board_lines(board):
    """Trả về danh sách chuỗi hiển thị các đơn đang có trên màn hình."""
    if not board.orders:
        return ["Màn hình đang trống."]
    return [f"{code} | {dish}" for code, dish in board.orders]


def add_order(board, raw_dish):
    """
    Thêm một đơn mới vào màn hình bếp.
    Trả về tuple (success: bool, message: str, evicted_code: str | None).
    """
    if not isinstance(raw_dish, str):
        return False, "Lỗi: Tên món không hợp lệ.", None

    dish = raw_dish.strip()
    if len(dish) == 0:
        return False, "Lỗi: Tên món không được để trống.", None
    if len(dish) > 50:
        return False, "Lỗi: Tên món không được vượt quá 50 ký tự.", None

    # Kiểm tra trước khi thêm: nếu màn hình đã đủ 6 đơn, đơn ở đầu trái sẽ bị đẩy ra
    evicted_code = None
    if board.orders.maxlen is not None and len(board.orders) == board.orders.maxlen:
        evicted_code = board.orders[0][0]

    code = f"JB{board.next_id:03d}"
    board.next_id += 1
    board.orders.append((code, dish))

    return True, f"Đã thêm {code}: {dish}.", evicted_code


def finish_order(board, raw_code):
    """
    Đánh dấu bếp đã làm xong một đơn theo mã và xóa khỏi màn hình.
    Trả về tuple (success: bool, message: str).
    """
    if len(board.orders) == 0:
        return False, "Lỗi: Màn hình đang trống."

    if not isinstance(raw_code, str):
        return False, "Lỗi: Mã đơn không hợp lệ."

    code = raw_code.strip().upper()
    if not code:
        return False, "Lỗi: Mã đơn không được để trống."

    target_order = None
    for order in board.orders:
        if order[0] == code:
            target_order = order
            break

    if target_order is None:
        return False, f"Lỗi: Không tìm thấy đơn {code} trên màn hình."

    # Với màn hình tối đa 6 đơn, remove() duyệt tối đa 6 phần tử nên chạy tức thì O(1)
    board.orders.remove(target_order)
    return True, f"Đã hoàn thành đơn {code}."


def keep_last_del(total_items, n):
    """Giữ n phần tử gần nhất bằng list và xóa đầu mảng bằng del items[0] khi đầy."""
    items = []
    for i in range(total_items):
        items.append(i)
        if len(items) > n:
            del items[0]
    return items


def keep_last_slice(total_items, n):
    """Giữ n phần tử gần nhất bằng list và cắt lát items[-n:] sau mỗi lần thêm."""
    items = []
    for i in range(total_items):
        items.append(i)
        if len(items) > n:
            items = items[-n:]
    return items


def keep_last_deque(total_items, n):
    """Giữ n phần tử gần nhất bằng collections.deque(maxlen=n), không tự xóa thủ công."""
    items = deque(maxlen=n)
    for i in range(total_items):
        items.append(i)
    return list(items)


def benchmark_keep_last(total_items=20_000, window_sizes=(1_000, 2_000, 4_000)):
    """Đo thời gian thực thi (ms) của ba cách giữ n phần tử gần nhất."""
    results = []
    for n in window_sizes:
        t0 = time.perf_counter()
        keep_last_del(total_items, n)
        del_ms = (time.perf_counter() - t0) * 1000.0

        t1 = time.perf_counter()
        keep_last_slice(total_items, n)
        slice_ms = (time.perf_counter() - t1) * 1000.0

        t2 = time.perf_counter()
        keep_last_deque(total_items, n)
        deque_ms = (time.perf_counter() - t2) * 1000.0

        results.append((n, round(del_ms, 1), round(slice_ms, 1), round(deque_ms, 1)))
    return results