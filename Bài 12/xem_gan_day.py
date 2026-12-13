from collections import deque


def _validate_limit(limit):
    """Kiểm tra giới hạn lưu trữ phải là số nguyên dương (loại trừ kiểu bool)."""
    if isinstance(limit, bool) or not isinstance(limit, int) or limit <= 0:
        raise ValueError("Giới hạn phải là số nguyên dương")


def _normalize_code(product):
    """Chuẩn hóa mã sản phẩm: cắt khoảng trắng hai đầu và chuyển thành chữ hoa."""
    if not isinstance(product, str):
        return ""
    return product.strip().upper()


class RecentlyViewed:
    """Lưu tối đa N sản phẩm xem gần nhất theo thứ tự mới nhất ở đầu trái deque."""

    def __init__(self, limit=20):
        _validate_limit(limit)
        self._limit = limit
        # Dùng deque với maxlen=limit: phần tử mới nhất ở đầu trái (index 0),
        # khi đầy và appendleft() thì phần tử cũ nhất ở đầu phải tự động bị đẩy bỏ.
        self._items = deque(maxlen=limit)

    def view(self, product):
        """Ghi nhận một lượt xem sản phẩm mới."""
        code = _normalize_code(product)
        if not code:
            return

        # Nếu sản phẩm đã có trong lịch sử, xóa vị trí cũ trước khi đưa lên đầu trái.
        # Với giới hạn N nhỏ (mặc định 20), tìm và xóa trên deque chỉ tốn tối đa N bước.
        if code in self._items:
            self._items.remove(code)

        # Thêm lên đầu trái trong O(1); nếu đang đầy thì phần tử cũ nhất bên phải tự rơi ra.
        self._items.appendleft(code)

    def items(self):
        """Trả về danh sách mã sản phẩm dạng list, mới nhất đứng đầu."""
        return list(self._items)

    def set_limit(self, limit):
        """Thay đổi số lượng sản phẩm tối đa được lưu trữ."""
        _validate_limit(limit)
        # Cắt giữ tối đa `limit` phần tử mới nhất ở đầu trái rồi tạo deque mới với maxlen=limit.
        kept_items = list(self._items)[:limit]
        self._limit = limit
        self._items = deque(kept_items, maxlen=limit)

    def clear(self):
        """Xóa toàn bộ lịch sử xem nhưng giữ nguyên giới hạn hiện tại."""
        self._items.clear()


if __name__ == "__main__":
    recent = RecentlyViewed(3)
    for raw_code in ("SP01", "sp02", " SP03 ", "SP04", "SP02", "   "):
        recent.view(raw_code)
        print(f"Xem {raw_code!r:<9} -> {recent.items()}")

    recent.set_limit(2)
    print(f"Giới hạn 2: {recent.items()}")

    recent.set_limit(5)
    recent.view("SP09")
    print(f"Giới hạn 5, xem SP09: {recent.items()}")