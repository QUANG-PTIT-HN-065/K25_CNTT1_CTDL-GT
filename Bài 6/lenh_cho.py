import sys
import time


class Node:
    """Đại diện cho một lệnh chuyển tiền chờ xử lý trong danh sách liên kết đơn."""

    def __init__(self, code, account, amount):
        self.code = code
        self.account = account
        self.amount = amount
        self.next = None


def money(amount):
    """Định dạng số tiền nguyên thành chuỗi có dấu chấm phân cách và hậu tố 'đ'."""
    return f"{amount:,}".replace(",", ".") + "đ"


class LinkedList:
    """Danh sách liên kết đơn quản lý hàng đợi lệnh chuyển tiền chờ xử lý (FIFO)."""

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0
        self.next_id = 1

    def add_last(self, account, amount):
        """Thêm một lệnh mới vào cuối hàng đợi trong O(1), trả về mã lệnh."""
        code = f"LC{self.next_id:04d}"
        self.next_id += 1
        new_node = Node(code, account, amount)

        if self.tail is None:
            # Danh sách đang trống: node mới là cả head và tail
            self.head = new_node
            self.tail = new_node
        else:
            # Nối trực tiếp vào sau tail hiện tại
            self.tail.next = new_node
            self.tail = new_node

        self.size += 1
        return code

    def remove_first(self):
        """Lấy và xóa lệnh ở đầu hàng đợi trong O(1), trả về Node bị lấy (hoặc None)."""
        if self.head is None:
            return None

        removed_node = self.head
        self.head = self.head.next
        if self.head is None:
            # Đã lấy hết node cuối cùng -> đưa tail về None
            self.tail = None

        removed_node.next = None
        self.size -= 1
        return removed_node

    def process_k(self, k):
        """Xử lý tối đa k lệnh theo thứ tự FIFO, trả về danh sách các Node đã xử lý."""
        processed = []
        limit = min(k, self.size)
        for _ in range(limit):
            node = self.remove_first()
            if node is not None:
                processed.append(node)
        return processed

    def total_amount(self):
        """Tính tổng số tiền của các lệnh đang chờ."""
        total = 0
        curr = self.head
        while curr is not None:
            total += curr.amount
            curr = curr.next
        return total

    def to_lines(self):
        """Trả về danh sách chuỗi hiển thị các lệnh đang chờ."""
        if self.head is None:
            return ["Không có lệnh chờ."]

        lines = []
        curr = self.head
        while curr is not None:
            lines.append(f"{curr.code} | {curr.account} | {money(curr.amount)}")
            curr = curr.next
        return lines


# Giữ alias để tương thích với cả main.py/kiem_tra.py cũ lẫn bộ test chuẩn
TransferQueue = LinkedList
PendingList = LinkedList


def is_valid_account(account):
    """Kiểm tra số tài khoản gồm đúng 13 chữ số."""
    clean_acc = account.strip()
    return len(clean_acc) == 13 and clean_acc.isdigit()


def parse_valid_amount(raw_amount):
    """Chuyển đổi và kiểm tra số tiền nguyên từ 10.000 đến 500.000.000."""
    text = raw_amount.strip()
    if text.startswith("+"):
        text = text[1:]
    if not text.isdigit():
        return None
    amount = int(text)
    if amount < 10_000 or amount > 500_000_000:
        return None
    return amount


def make_line():
    """Tạo danh sách mẫu gồm 4 lệnh ban đầu."""
    queue = LinkedList()
    samples = [
        ("1500201234567", 2_500_000),
        ("3100205551234", 15_000_000),
        ("1500209876543", 750_000),
        ("5400201112223", 120_000_000),
    ]
    for account, amount in samples:
        queue.add_last(account, amount)
    return queue


def measure_memory_bytes():
    """Đo số byte mỗi ô trong list và mỗi đối tượng Node trên máy hiện tại."""
    empty_list = []
    one_item_list = [None]
    list_slot_bytes = sys.getsizeof(one_item_list) - sys.getsizeof(empty_list)

    sample_node = Node("LC0001", "1500201234567", 1_000_000)
    node_bytes = sys.getsizeof(sample_node) + sys.getsizeof(sample_node.__dict__)
    return list_slot_bytes, node_bytes


def benchmark_dequeue(sizes=(10_000, 20_000, 40_000)):
    """So sánh thời gian rút hết n phần tử từ đầu bằng list.pop(0) và remove_first()."""
    results = []
    for n in sizes:
        # Dựng list trước, chỉ tính giờ phần lấy hết từ đầu bằng pop(0)
        py_list = [i for i in range(n)]
        t0 = time.perf_counter()
        while py_list:
            py_list.pop(0)
        list_ms = (time.perf_counter() - t0) * 1000.0

        # Dựng danh sách liên kết trước, chỉ tính giờ phần lấy hết bằng remove_first()
        linked_queue = LinkedList()
        for _ in range(n):
            linked_queue.add_last("1500201234567", 100_000)
        t1 = time.perf_counter()
        while linked_queue.size > 0:
            linked_queue.remove_first()
        linked_ms = (time.perf_counter() - t1) * 1000.0

        results.append((n, round(list_ms, 1), round(linked_ms, 1)))
    return results