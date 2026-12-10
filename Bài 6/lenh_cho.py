import sys
import time


class Node:
    def __init__(self, code, account, amount):
        self.code = code
        self.account = account
        self.amount = amount
        self.next = None


def money(amount):
    return f"{amount:,}".replace(",", ".") + "đ"


class PendingQueue:
    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0
        self.next_id = 1

    def _format_code(self, num):
        return f"LC{num:04d}"

    def add_last(self, account, amount):
        code = self._format_code(self.next_id)
        self.next_id += 1
        new_node = Node(code, account, amount)

        if self.tail is None:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node # type: ignore
            self.tail = new_node

        self.size += 1
        return code

    def remove_first(self):
        if self.head is None:
            return None

        removed_node = self.head
        self.head = self.head.next
        if self.head is None:
            # Đã lấy hết phần tử cuối cùng -> cập nhật tail về None
            self.tail = None

        removed_node.next = None
        self.size -= 1
        return removed_node

    def process_k(self, k):
        processed = []
        count = min(k, self.size)
        for _ in range(count):
            node = self.remove_first()
            if node is not None:
                processed.append(node)
        return processed

    def total_amount(self):
        total = 0
        curr = self.head
        while curr is not None:
            total += curr.amount
            curr = curr.next
        return total

    def to_lines(self):
        if self.head is None:
            return ["Không có lệnh chờ."]

        lines = []
        curr = self.head
        while curr is not None:
            lines.append(f"{curr.code} | {curr.account} | {money(curr.amount)}")
            curr = curr.next
        return lines


def is_valid_account(account):
    clean = account.strip()
    return len(clean) == 13 and clean.isdigit()


def parse_valid_amount(raw_amount):
    text = raw_amount.strip()
    if text.startswith("+"):
        text = text[1:]
    if not text.isdigit():
        return None
    val = int(text)
    if val < 10_000 or val > 500_000_000:
        return None
    return val


def make_line():
    queue = PendingQueue()
    samples = [
        ("1500201234567", 2_500_000),
        ("3100205551234", 15_000_000),
        ("1500209876543", 750_000),
        ("5400201112223", 120_000_000),
    ]
    for acc, amt in samples:
        queue.add_last(acc, amt)
    return queue


def measure_memory_bytes():
    """Đo số byte mỗi ô tham chiếu trong list và mỗi đối tượng Node trên máy hiện tại."""
    empty_list = []
    one_item_list = [None]
    list_slot_bytes = sys.getsizeof(one_item_list) - sys.getsizeof(empty_list)

    sample_node = Node("LC0001", "1500201234567", 1_000_000)
    node_bytes = sys.getsizeof(sample_node) + sys.getsizeof(sample_node.__dict__)
    return list_slot_bytes, node_bytes


def benchmark_dequeue(sizes=(10_000, 20_000, 40_000)):
    """So sánh thời gian lấy hết n phần tử từ đầu bằng list.pop(0) và PendingQueue.remove_first()."""
    results = []
    for n in sizes:
        # 1. Dựng dữ liệu trước, chỉ bấm giờ lúc lấy hết bằng list.pop(0)
        py_list = [i for i in range(n)]
        t0 = time.perf_counter()
        while py_list:
            py_list.pop(0)
        list_ms = (time.perf_counter() - t0) * 1000.0

        # 2. Dựng dữ liệu trước, chỉ bấm giờ lúc lấy hết bằng remove_first()
        linked_q = PendingQueue()
        for _ in range(n):
            linked_q.add_last("1500201234567", 100_000)
        t1 = time.perf_counter()
        while linked_q.size > 0:
            linked_q.remove_first()
        linked_ms = (time.perf_counter() - t1) * 1000.0

        results.append((n, round(list_ms, 1), round(linked_ms, 1)))
    return results