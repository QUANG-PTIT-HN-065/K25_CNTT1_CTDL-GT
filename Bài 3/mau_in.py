class Node:
    """Nút trong danh sách liên kết đơn cho ngăn xếp LinkedStack."""

    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class LinkedStack:
    """Ngăn xếp cài đặt bằng chuỗi nút, đỉnh nằm tại head."""

    def __init__(self):
        self.head = None
        self._size = 0

    def push(self, value):
        """Đẩy một phần tử lên đỉnh ngăn xếp trong O(1)."""
        self.head = Node(value, self.head)
        self._size += 1

    def pop(self):
        """Lấy và xóa phần tử ở đỉnh ngăn xếp trong O(1)."""
        if self.head is None:
            raise IndexError("ngăn xếp rỗng")
        value = self.head.value
        self.head = self.head.next
        self._size -= 1
        return value

    def peek(self):
        """Xem phần tử ở đỉnh ngăn xếp mà không xóa."""
        if self.head is None:
            raise IndexError("ngăn xếp rỗng")
        return self.head.value

    def is_empty(self):
        """Kiểm tra ngăn xếp có rỗng hay không."""
        return self.head is None

    def size(self):
        """Trả về số phần tử hiện có trong ngăn xếp."""
        return self._size


def clean(text):
    """Chuẩn hóa mẫu in bằng cách bỏ khoảng trắng thừa ở hai đầu."""
    if not isinstance(text, str):
        return ""
    return text.strip()


def make_templates():
    """Khởi tạo danh sách 3 mẫu in hóa đơn mặc định của Sapo."""
    return [
        "Khách: {ten_khach} - Đơn [ma_don]",
        "Tổng tiền: (tong_tien) đồng",
        'Ghi chú: "(không xuất hóa đơn đỏ" {ghi_chu}',
    ]


def check_template(raw_template):
    """
    Kiểm tra tính hợp lệ của mẫu in hóa đơn.
    Trả về tuple (is_valid: bool, message: str):
    - Nếu hợp lệ: (True, "Hợp lệ")
    - Nếu không hợp lệ: (False, <thông báo lỗi chi tiết kèm vị trí đếm từ 1>)
    """
    template = clean(raw_template)
    if len(template) == 0:
        return False, "Lỗi: Mẫu in không được để trống"
    if len(template) > 200:
        return False, "Lỗi: Mẫu in không được vượt quá 200 ký tự"

    matching_open = {")": "(", "]": "[", "}": "{"}
    open_brackets = {"(", "[", "{"}
    close_brackets = {")", "]", "}"}

    stack = LinkedStack()
    in_quotes = False
    open_quote_pos = 0

    for pos, ch in enumerate(template, start=1):
        if ch == '"':
            if not in_quotes:
                in_quotes = True
                open_quote_pos = pos
            else:
                in_quotes = False
            continue

        # Bỏ qua mọi dấu ngoặc nằm bên trong cặp nháy kép "..."
        if in_quotes:
            continue

        if ch in open_brackets:
            stack.push((ch, pos))
        elif ch in close_brackets:
            if stack.is_empty():
                return False, f"Vị trí {pos}: dấu '{ch}' không có ngoặc mở tương ứng"
            top_char, top_pos = stack.pop()
            if top_char != matching_open[ch]:
                return (
                    False,
                    f"Vị trí {pos}: dấu '{ch}' không khớp với '{top_char}' ở vị trí {top_pos}",
                )

    if in_quotes:
        return False, f"Vị trí {open_quote_pos}: dấu '\"' chưa được đóng"

    if not stack.is_empty():
        top_char, top_pos = stack.pop()
        return False, f"Vị trí {top_pos}: dấu '{top_char}' chưa được đóng"

    return True, "Hợp lệ"


def add_template(templates, raw_template):
    """Kiểm tra và thêm mẫu in mới vào danh sách nếu hợp lệ."""
    cleaned = clean(raw_template)
    is_valid, message = check_template(cleaned)
    if not is_valid:
        return False, message

    templates.append(cleaned)
    return True, f"Đã thêm mẫu in số {len(templates)}."