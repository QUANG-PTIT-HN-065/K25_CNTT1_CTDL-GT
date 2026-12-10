class Node:
    def __init__(self, value):
        self.value = value
        self.next = None


def to_text(preorder_list):
    parts = []
    curr = preorder_list.head
    while curr is not None:
        parts.append(curr.value)
        curr = curr.next
    parts.append("None")
    return " -> ".join(parts)


class PreorderList:
    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def _node_at(self, pos):
        """Trả về node tại vị trí pos (1-indexed). Giả định 1 <= pos <= self.size."""
        curr = self.head
        for _ in range(pos - 1):
            curr = curr.next # type: ignore
        return curr

    def get(self, pos):
        if pos < 1 or pos > self.size:
            raise IndexError("Vị trí ngoài phạm vi.")
        return self._node_at(pos).value # type: ignore

    def contains(self, code):
        target = code.strip().upper()
        curr = self.head
        while curr is not None:
            if curr.value == target:
                return True
            curr = curr.next
        return False

    def append(self, code):
        clean_code = code.strip().upper()
        new_node = Node(clean_code)
        if self.tail is None:
            # Danh sách rỗng: node mới là cả head và tail
            self.head = new_node
            self.tail = new_node
        else:
            # Nối vào cuối và cập nhật tail
            self.tail.next = new_node # type: ignore
            self.tail = new_node
        self.size += 1
        return self.size

    def insert_at(self, pos, code):
        if pos < 1 or pos > self.size + 1:
            raise IndexError("Vị trí chèn không hợp lệ.")

        clean_code = code.strip().upper()
        if pos == self.size + 1:
            # Chèn cuối (bao gồm cả trường hợp danh sách rỗng khi pos == 1)
            self.append(clean_code)
            return

        new_node = Node(clean_code)
        if pos == 1:
            # Chèn đầu danh sách đã có phần tử
            new_node.next = self.head # type: ignore
            self.head = new_node
        else:
            # Chèn giữa: tìm node ở vị trí pos - 1 và nối lại liên kết
            prev_node = self._node_at(pos - 1)
            new_node.next = prev_node.next # type: ignore
            prev_node.next = new_node # type: ignore

        self.size += 1

    def remove_at(self, pos):
        if pos < 1 or pos > self.size:
            raise IndexError("Vị trí hủy không hợp lệ.")
        assert self.head is not None
        assert self.tail is not None
        if pos == 1:
            removed_val = self.head.value # type: ignore
            self.head = self.head.next
            if self.head is None:
                # Danh sách chỉ có 1 phần tử vừa bị xóa -> cập nhật tail về None
                self.tail = None
            self.size -= 1
            return removed_val

        # Hủy vị trí giữa hoặc cuối (pos >= 2): tìm node đứng trước
        prev_node = self._node_at(pos - 1)
        assert prev_node is not None
        removed_node = prev_node.next
        prev_node.next = removed_node.next # type: ignore

        if removed_node is self.tail:
            # Nếu xóa node cuối cùng -> lùi tail về prev_node
            self.tail = prev_node

        self.size -= 1
        return removed_node.value # type: ignore

    def page(self, start, page_size=3):
        if start < 1 or start > self.size:
            raise IndexError("Vị trí bắt đầu trang không hợp lệ.")

        curr = self._node_at(start)
        result = []
        idx = start
        count = 0
        while curr is not None and count < page_size:
            result.append((idx, curr.value))
            curr = curr.next
            idx += 1
            count += 1
        return result


def is_valid_code(code):
    clean = code.strip().upper()
    return len(clean) >= 3 and clean.startswith("KH") and clean[2:].isdigit()


def make_list():
    preorder = PreorderList()
    for i in range(101, 106):
        preorder.append(f"KH{i}")
    return preorder