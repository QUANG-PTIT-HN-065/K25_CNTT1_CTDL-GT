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

    def count(self):
        """Trả về số lượng khách hiện có trong danh sách."""
        return self.size

    def _node_at(self, pos):
        """Trả về node tại vị trí pos (1-indexed). Giả định 1 <= pos <= self.size."""
        curr = self.head
        for _ in range(pos - 1):
            curr = curr.next # type: ignore
        return curr

    def get(self, pos):
        """Lấy mã khách tại vị trí pos (1..size)."""
        if pos < 1 or pos > self.size:
            raise IndexError("Vị trí ngoài phạm vi.")
        return self._node_at(pos).value # type: ignore

    def contains(self, code):
        """Kiểm tra mã khách đã tồn tại trong danh sách hay chưa."""
        target = code.strip().upper()
        curr = self.head
        while curr is not None:
            if curr.value == target:
                return True
            curr = curr.next
        return False

    def add_last(self, code):
        """Thêm khách vào cuối danh sách và cập nhật tail."""
        clean_code = code.strip().upper()
        new_node = Node(clean_code)
        if self.tail is None:
            # Danh sách rỗng: node mới vừa là head vừa là tail
            self.head = new_node
            self.tail = new_node
        else:
            # Nối vào sau tail và cập nhật tail mới
            self.tail.next = new_node # type: ignore
            self.tail = new_node
        self.size += 1
        return self.size

    def append(self, code):
        """Alias tương thích cho add_last."""
        return self.add_last(code)

    def insert_at(self, pos, code):
        """Chèn khách vào vị trí pos (1..size + 1)."""
        if pos < 1 or pos > self.size + 1:
            raise IndexError("Vị trí chèn không hợp lệ.")

        clean_code = code.strip().upper()
        if pos == self.size + 1:
            # Chèn cuối (bao gồm cả trường hợp danh sách rỗng khi pos == 1)
            self.add_last(clean_code)
            return

        new_node = Node(clean_code)
        if pos == 1:
            # Chèn vào đầu danh sách đang có phần tử -> đổi head
            new_node.next = self.head # type: ignore
            self.head = new_node
        else:
            # Chèn vào giữa -> nối qua node đứng trước (pos - 1)
            prev_node = self._node_at(pos - 1)
            new_node.next = prev_node.next # type: ignore
            prev_node.next = new_node # type: ignore

        self.size += 1

    def remove_at(self, pos):
        """Hủy suất tại vị trí pos (1..size) và trả về mã khách bị hủy."""
        if pos < 1 or pos > self.size:
            raise IndexError("Vị trí hủy không hợp lệ.")

        if pos == 1:
            assert self.head is not None
            removed_val = self.head.value
            self.head = self.head.next
            if self.head is None:
                # Danh sách chỉ có 1 phần tử vừa bị xóa -> tail cũng về None
                self.tail = None
            self.size -= 1
            return removed_val

        # Hủy ở giữa hoặc cuối (pos >= 2)
        prev_node = self._node_at(pos - 1)
        assert prev_node is not None
        removed_node = prev_node.next
        assert removed_node is not None
        prev_node.next = removed_node.next

        if removed_node is self.tail:
            # Nếu xóa node cuối cùng -> lùi tail về prev_node
            self.tail = prev_node

        self.size -= 1
        return removed_node.value

    def page(self, start, page_size=3):
        """Trả về danh sách tuple (vị_trí, mã_khách) tối đa page_size phần tử từ start."""
        if start < 1 or start > self.size:
            raise IndexError("Vị trí bắt đầu trang không hợp lệ.")

        curr = self._node_at(start)
        result = []
        idx = start
        taken = 0
        while curr is not None and taken < page_size:
            result.append((idx, curr.value))
            curr = curr.next
            idx += 1
            taken += 1
        return result


def is_valid_code(code):
    """Kiểm tra mã khách có dạng KH + chữ số (ví dụ: KH101)."""
    if not isinstance(code, str):
        return False
    clean = code.strip().upper()
    return len(clean) >= 3 and clean.startswith("KH") and clean[2:].isdigit()


def parse_position(raw_text, max_pos):
    """
    Chuyển chuỗi nhập thành số nguyên dương trong đoạn [1, max_pos].
    Trả về int nếu hợp lệ, ngược lại trả về None.
    """
    if isinstance(raw_text, int):
        val = raw_text
    elif isinstance(raw_text, str):
        text = raw_text.strip()
        if text.startswith("+"):
            text = text[1:]
        if not text.isdigit():
            return None
        val = int(text)
    else:
        return None

    if 1 <= val <= max_pos:
        return val
    return None


def deposit(preorder_list, raw_code):
    """
    Nghiệp vụ Chức năng 2: Khách đặt cọc (thêm cuối).
    Trả về tuple (thành_công: bool, thông_báo: str).
    """
    if not is_valid_code(raw_code):
        return False, "Mã khách không hợp lệ."
    clean_code = raw_code.strip().upper()
    if preorder_list.contains(clean_code):
        return False, "Mã khách đã tồn tại."
    pos = preorder_list.add_last(clean_code)
    return True, f"Đã nhận cọc của {clean_code}, vị trí {pos}."


def prioritize(preorder_list, raw_code, raw_pos):
    """
    Nghiệp vụ Chức năng 3: Chèn khách ưu tiên vào vị trí 1..n+1.
    Kiểm tra mã khách trước khi kiểm tra vị trí.
    Trả về tuple (thành_công: bool, thông_báo: str).
    """
    if not is_valid_code(raw_code):
        return False, "Mã khách không hợp lệ."
    clean_code = raw_code.strip().upper()
    if preorder_list.contains(clean_code):
        return False, "Mã khách đã tồn tại."

    max_pos = preorder_list.count() + 1
    pos = parse_position(raw_pos, max_pos)
    if pos is None:
        return False, f"Vị trí không hợp lệ (1 đến {max_pos})."

    preorder_list.insert_at(pos, clean_code)
    return True, f"Đã chèn {clean_code} vào vị trí {pos}."


def cancel_at(preorder_list, raw_pos):
    """
    Nghiệp vụ Chức năng 4: Hủy suất theo vị trí 1..n.
    Trả về tuple (thành_công: bool, thông_báo: str).
    """
    total = preorder_list.count()
    if total == 0:
        return False, "Danh sách đang trống."

    pos = parse_position(raw_pos, total)
    if pos is None:
        return False, f"Vị trí không hợp lệ (1 đến {total})."

    removed_code = preorder_list.remove_at(pos)
    return True, f"Đã hủy suất của {removed_code} tại vị trí {pos}."


def make_list():
    """Khởi tạo danh sách mẫu từ KH101 đến KH105."""
    preorder = PreorderList()
    for i in range(101, 106):
        preorder.add_last(f"KH{i}")
    return preorder