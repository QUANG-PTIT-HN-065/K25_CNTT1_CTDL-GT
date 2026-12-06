TIERS = [
    (50, 1893),
    (50, 1956),
    (100, 2271),
    (100, 2860),
    (100, 3197),
    (None, 3302),
]


def make_customers():
    """Dữ liệu mẫu 4 hộ dân trong tổ dân phố 12."""
    return [
        ["PE001", "Nguyễn Văn Hòa", 1200, 1430],   # 230 kWh
        ["PE002", "Trần Thị Lan", 850, 890],       # 40 kWh
        ["PE003", "Lê Minh Tâm", 2100, 2500],      # 400 kWh
        ["PE004", "Đỗ Khánh Vy", 500, 500],        # 0 kWh
    ]


def format_vnd(amount):
    """Định dạng số nguyên thành chuỗi tiền tệ có dấu chấm phân cách hàng nghìn."""
    return f"{amount:,}".replace(",", ".") + "đ"


def usage(customer):
    """Tính số kWh tiêu thụ của một hộ."""
    return customer[3] - customer[2]


def find_customer(customers, code):
    """Tìm hộ theo mã khách hàng (không phân biệt hoa thường, bỏ khoảng trắng thừa)."""
    target = code.strip().upper()
    for customer in customers:
        if customer[0].upper() == target:
            return customer
    return None


def bill(kwh, tiers=TIERS):
    """Tính tiền điện bậc thang bằng đệ quy, không dùng vòng lặp."""
    if kwh <= 0 or not tiers:
        return 0
    limit, price = tiers[0]
    used = kwh if limit is None else min(kwh, limit)
    return used * price + bill(kwh - used, tiers[1:])


def breakdown(kwh, tiers=TIERS, tier_idx=1):
    """Trả về list các tuple (bậc, kWh_bậc, tiền_bậc) bằng đệ quy."""
    if kwh <= 0 or not tiers:
        return []
    limit, price = tiers[0]
    used = kwh if limit is None else min(kwh, limit)
    cost = used * price
    return [(tier_idx, used, cost)] + breakdown(kwh - used, tiers[1:], tier_idx + 1)


def total_bill(customers):
    """Tính tổng tiền điện cả tổ bằng đệ quy, không làm thay đổi list customers."""
    if not customers:
        return 0
    return bill(usage(customers[0])) + total_bill(customers[1:])


def top_user(customers):
    """Tìm hộ dùng nhiều điện nhất bằng đệ quy (bằng nhau lấy hộ đứng trước, không dùng max())."""
    if not customers:
        return None
    if len(customers) == 1:
        return customers[0]
    best_rest = top_user(customers[1:])
    if usage(customers[0]) >= usage(best_rest):
        return customers[0]
    return best_rest


def update_reading(customers, code, new_reading_str):
    """Cập nhật chỉ số mới cho hộ khách hàng.
    Trả về (thành_công: bool, thông_báo: str).
    """
    customer = find_customer(customers, code)
    if customer is None:
        return False, "Không tìm thấy khách hàng."

    cleaned = new_reading_str.strip()
    if not cleaned.isdigit():
        return False, "Chỉ số phải là số nguyên không âm."

    new_reading = int(cleaned)
    if new_reading < customer[2]:
        return False, "Chỉ số mới không được nhỏ hơn chỉ số cũ."

    customer[3] = new_reading
    kwh = usage(customer)
    amount = bill(kwh)
    return True, f"Đã ghi {customer[0]}: {kwh} kWh, {format_vnd(amount)}."