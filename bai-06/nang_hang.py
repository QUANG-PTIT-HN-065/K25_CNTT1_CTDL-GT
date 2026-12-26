"""Danh sách chờ nâng hạng ghế của Vietnam Airlines: xếp ưu tiên theo nhiều tiêu chí bằng một khóa tuple."""

TIERS = ("Bạch kim", "Vàng", "Titan", "Bạc", "Thường")  # thứ tự ưu tiên giảm dần
TIER_RANK = {name: k for k, name in enumerate(TIERS)}    # Bạch kim -> 0, ..., Thường -> 4


def make_waitlist():
    """Có sẵn. Dữ liệu mẫu: list (mã, tên, hạng thẻ, điểm tích lũy, giờ check-in) theo thứ tự đăng ký chờ."""
    return [("VN1001", "An", "Bạc", 52000, "06:40"), ("VN1002", "Bình", "Vàng", 88000, "06:55"),
            ("VN1003", "Chi", "Bạch kim", 150000, "07:20"), ("VN1004", "Dũng", "Vàng", 88000, "06:30"),
            ("VN1005", "Giang", "Titan", 61000, "06:10"), ("VN1006", "Hà", "Thường", 0, "06:05"),
            ("VN1007", "Khánh", "Vàng", 120000, "07:05")]


def check_tier(text):
    """Chuẩn hóa hạng thẻ (không phân biệt hoa thường, bỏ khoảng trắng thừa); trả tên đúng trong TIERS."""
    normalized = " ".join(str(text).split()).lower()
    for tier_name in TIERS:
        if tier_name.lower() == normalized:
            return tier_name
    raise ValueError("Hạng thẻ phải là một trong: " + ", ".join(TIERS))


def add_passenger(waitlist, code, name, tier_text, points_text, time_text):
    """Thêm hành khách vào cuối danh sách chờ; trả mã. Kiểm tra theo thứ tự: mã, trùng mã, tên, hạng, điểm, giờ."""
    # 1. Kiểm tra định dạng mã hành khách (VN + 4 chữ số)
    normalized_code = str(code).strip().upper()
    if not (len(normalized_code) == 6 and normalized_code[:2] == "VN"
            and normalized_code[2:].isascii() and normalized_code[2:].isdigit()):
        raise ValueError("Mã hành khách phải có dạng VN và 4 chữ số")

    # 2. Kiểm tra trùng mã trong danh sách chờ
    for row in waitlist:
        if row[0].upper() == normalized_code:
            raise ValueError(f"Hành khách đã trong danh sách chờ: {normalized_code}")

    # 3. Kiểm tra tên hành khách không được để trống
    cleaned_name = str(name).strip()
    if not cleaned_name:
        raise ValueError("Tên hành khách không được để trống")

    # 4. Kiểm tra hạng thẻ
    tier = check_tier(tier_text)

    # 5. Kiểm tra điểm tích lũy (số nguyên từ 0 đến 10000000)
    cleaned_points = str(points_text).strip()
    if not (cleaned_points.isascii() and cleaned_points.isdigit()):
        raise ValueError("Điểm tích lũy phải là số nguyên từ 0 đến 10000000")
    points = int(cleaned_points)
    if not (0 <= points <= 10000000):
        raise ValueError("Điểm tích lũy phải là số nguyên từ 0 đến 10000000")

    # 6. Kiểm tra giờ check-in dạng HH:MM hợp lệ (00:00 đến 23:59)
    cleaned_time = str(time_text).strip()
    if not (len(cleaned_time) == 5 and cleaned_time[2] == ":"
            and cleaned_time[:2].isascii() and cleaned_time[:2].isdigit()
            and cleaned_time[3:].isascii() and cleaned_time[3:].isdigit()
            and int(cleaned_time[:2]) <= 23 and int(cleaned_time[3:]) <= 59):
        raise ValueError("Giờ check-in phải có dạng HH:MM")

    waitlist.append((normalized_code, cleaned_name, tier, points, cleaned_time))
    return normalized_code


def priority_list(waitlist):
    """List MỚI theo thứ tự ưu tiên: hạng thẻ cao trước, điểm cao trước, check-in sớm trước, mã nhỏ trước.

    Một lần sorted với khóa tuple; hạng thẻ so bằng TIER_RANK, không so chuỗi tên hạng; không sửa waitlist.
    """
    return sorted(waitlist, key=lambda row: (TIER_RANK[row[2]], -row[3], row[4], row[0]))


def upgrade(waitlist, seats_text):
    """Cấp k ghế hạng Thương gia cho k người đầu danh sách ưu tiên: xóa họ khỏi waitlist, trả list người được cấp."""
    if not waitlist:
        raise ValueError("Danh sách chờ đang trống")

    max_seats = len(waitlist)
    cleaned_seats = str(seats_text).strip()
    if not (cleaned_seats.isascii() and cleaned_seats.isdigit()):
        raise ValueError(f"Số ghế phải từ 1 đến {max_seats}")
    seats = int(cleaned_seats)
    if not (1 <= seats <= max_seats):
        raise ValueError(f"Số ghế phải từ 1 đến {max_seats}")

    upgraded = priority_list(waitlist)[:seats]
    upgraded_codes = {row[0] for row in upgraded}
    # Giữ nguyên thứ tự đăng ký của những hành khách còn lại trong waitlist
    waitlist[:] = [row for row in waitlist if row[0] not in upgraded_codes]
    return upgraded