# Có sẵn
def normalize(text):
    return text.strip().upper()


_remaining_uses = {}  # dict[str, int]: tra cứu và trừ lượt trong O(1) trung bình
_used_pairs = set()   # set[tuple[str, str]]: chặn dùng lại trong O(1) trung bình


def add_code(code, max_uses):
    norm_code = normalize(code)
    if norm_code in _remaining_uses:  # O(1) trung bình
        return f"Mã đã tồn tại: {norm_code}"
    if max_uses < 1:
        return f"Số lượt không hợp lệ: {max_uses}"
    _remaining_uses[norm_code] = max_uses
    return f"Đã thêm mã {norm_code} ({max_uses} lượt)"


def use(customer, code):
    norm_customer = normalize(customer)
    norm_code = normalize(code)

    # 1. Kiểm tra mã có tồn tại không - O(1) trung bình
    if norm_code not in _remaining_uses:
        return f"Mã không tồn tại: {norm_code}"

    # 2. Kiểm tra khách đã dùng mã này chưa - O(1) trung bình với tuple trong set
    pair = (norm_customer, norm_code)
    if pair in _used_pairs:
        return f"{norm_customer} đã dùng mã {norm_code}"

    # 3. Kiểm tra mã còn lượt không - O(1) trung bình
    if _remaining_uses[norm_code] <= 0:
        return f"Mã {norm_code} đã hết lượt"

    # Cập nhật đồng thời để tránh lệch số liệu
    _remaining_uses[norm_code] -= 1
    _used_pairs.add(pair)
    return f"Áp dụng {norm_code} cho {norm_customer} (còn {_remaining_uses[norm_code]} lượt)"


def remaining(code):
    norm_code = normalize(code)
    return _remaining_uses.get(norm_code, -1)  # O(1) trung bình


if __name__ == "__main__":
    print(add_code("XANH50", 2))
    print(add_code("xanh50", 5))
    print(add_code("TET2026", 0))
    print(use("KH001", "XANH50"))
    print(use("kh001 ", " xanh50"))
    print(use("KH002", "XANH50"))
    print(use("KH003", "XANH50"))
    print(use("KH001", "TET2026"))
    print("Còn lại:", remaining("xanh50"), remaining("TET2026"))