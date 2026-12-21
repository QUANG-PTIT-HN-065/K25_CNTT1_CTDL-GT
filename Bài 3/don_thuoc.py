import re

_PHONE_RE = re.compile(r"^0\d{9}$")
_CODE_RE = re.compile(r"^[A-Za-z0-9]{2,8}$")
_LINE_RE = re.compile(r"^([A-Za-z0-9]+)\s+x([+-]?\d+)$")


def make_book():
    """Tạo sổ đơn mẫu gồm 3 đơn DT0001 đến DT0003 của hai khách."""
    return {
        "DT0001": {
            "order_id": "DT0001",
            "phone": "0912345678",
            "items": [("PARA", 1), ("VITC", 2)],
        },
        "DT0002": {
            "order_id": "DT0002",
            "phone": "0987654321",
            "items": [("PARA", 2)],
        },
        "DT0003": {
            "order_id": "DT0003",
            "phone": "0912345678",
            "items": [("VITC", 2)],
        },
    }


def build_phone_index(book):
    """Xây dựng dict ánh xạ số điện thoại -> danh sách mã đơn theo thứ tự tạo."""
    by_phone = {}
    for order_id, order in book.items():
        phone = order["phone"]
        by_phone.setdefault(phone, []).append(order_id)
    return by_phone


def get_next_order_number(book):
    """Lấy số thứ tự kế tiếp cho mã đơn DTxxxx dựa trên các đơn hiện có."""
    max_num = 0
    for order_id in book:
        if order_id.startswith("DT") and order_id[2:].isdigit():
            num = int(order_id[2:])
            if num > max_num:
                max_num = num
    return max_num + 1


def normalize_phone(phone):
    """Chuẩn hóa số điện thoại bằng cách bỏ khoảng trắng."""
    return "".join(phone.split())


def validate_phone(phone):
    """Kiểm tra số điện thoại hợp lệ (10 chữ số, bắt đầu bằng 0)."""
    cleaned = normalize_phone(phone)
    if not _PHONE_RE.match(cleaned):
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")
    return cleaned


def parse_items(items_str):
    """Phân tích chuỗi dòng thuốc; trả về list (code, qty) hoặc raise ValueError."""
    if not isinstance(items_str, str) or not items_str.strip():
        raise ValueError("Dòng thuốc sai dạng: ")

    raw_parts = items_str.split(",")
    parsed_items = []
    seen_codes = set()

    for raw_part in raw_parts:
        part = raw_part.strip()
        if not part:
            raise ValueError(f"Dòng thuốc sai dạng: {part}")

        match = _LINE_RE.match(part)
        if not match:
            raise ValueError(f"Dòng thuốc sai dạng: {part}")

        raw_code, raw_qty = match.group(1), match.group(2)
        if not _CODE_RE.match(raw_code):
            raise ValueError(f"Dòng thuốc sai dạng: {part}")

        try:
            qty = int(raw_qty)
        except ValueError:
            raise ValueError(f"Dòng thuốc sai dạng: {part}")

        if qty < 1 or qty > 10:
            raise ValueError(f"Dòng thuốc sai dạng: {part}")

        code = raw_code.upper()
        if code in seen_codes:
            raise ValueError(f"Thuốc lặp trong đơn: {code}")

        seen_codes.add(code)
        parsed_items.append((code, qty))

    return parsed_items


def add_order(book, by_phone, next_num, phone, items_str):
    """Kiểm tra dữ liệu và tạo đơn mới; trả về (order_id, new_next_num)."""
    cleaned_phone = validate_phone(phone)
    parsed_items = parse_items(items_str)

    order_id = f"DT{next_num:04d}"
    book[order_id] = {
        "order_id": order_id,
        "phone": cleaned_phone,
        "items": parsed_items,
    }
    by_phone.setdefault(cleaned_phone, []).append(order_id)
    return order_id, next_num + 1


def orders_of(by_phone, phone):
    """Trả về danh sách mã đơn theo thứ tự tạo của khách, hoặc raise ValueError."""
    cleaned_phone = normalize_phone(phone)
    order_ids = by_phone.get(cleaned_phone)
    if not order_ids:
        raise ValueError(f"Khách {cleaned_phone} chưa có đơn")
    return list(order_ids)


def top_medicine(book, by_phone, phone):
    """Tìm thuốc khách mua nhiều nhất; trả về (code, total_qty) hoặc raise ValueError."""
    cleaned_phone = normalize_phone(phone)
    order_ids = by_phone.get(cleaned_phone)
    if not order_ids:
        raise ValueError(f"Khách {cleaned_phone} chưa có đơn")

    totals = {}
    for order_id in order_ids:
        order = book.get(order_id)
        if not order:
            continue
        for code, qty in order["items"]:
            totals[code] = totals.get(code, 0) + qty

    if not totals:
        raise ValueError(f"Khách {cleaned_phone} chưa có đơn")

    best_code = None
    best_qty = -1
    for code, total_qty in totals.items():
        if total_qty > best_qty:
            best_qty = total_qty
            best_code = code

    return best_code, best_qty


def cancel_order(book, by_phone, order_id):
    """Hủy đơn theo mã đơn; trả về thông tin đơn đã hủy hoặc raise ValueError."""
    normalized_id = order_id.strip().upper()
    order = book.get(normalized_id)
    if order is None:
        raise ValueError(f"Không có đơn {normalized_id}")

    phone = order["phone"]
    del book[normalized_id]

    phone_orders = by_phone.get(phone)
    if phone_orders is not None:
        if normalized_id in phone_orders:
            phone_orders.remove(normalized_id)
        if not phone_orders:
            del by_phone[phone]

    return order