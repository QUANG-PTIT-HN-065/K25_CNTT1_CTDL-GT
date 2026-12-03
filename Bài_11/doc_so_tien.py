"""Module xử lý đọc và cộng tổng số tiền chia nhóm MoMo."""

DIGITS = "0123456789"


def digits_value(digits):
    """Chuyển chuỗi thuần chữ số thành số nguyên bằng đệ quy (không dùng int, vòng lặp)."""
    # Trường hợp cơ sở 1: chuỗi rỗng là không hợp lệ
    if digits == "":
        return None

    last_char = digits[-1]
    # Trường hợp cơ sở 2: ký tự cuối không phải chữ số
    if last_char not in DIGITS:
        return None

    last_digit = DIGITS.index(last_char)

    # Trường hợp cơ sở 3: chuỗi chỉ còn 1 chữ số hợp lệ
    if len(digits) == 1:
        return last_digit

    # Phần ghép: lấy giá trị phần tiền tố rồi nhân 10 cộng chữ số cuối
    prefix_value = digits_value(digits[:-1])
    if prefix_value is None:
        return None

    return prefix_value * 10 + last_digit


def parse_amount(text):
    """Phân tích chuỗi số tiền (có thể kèm dấu chấm hàng nghìn, chữ đ, khoảng trắng)."""
    if not isinstance(text, str):
        return None

    # Bước 1: Bỏ khoảng trắng hai đầu
    cleaned = text.strip()

    # Bước 2: Bỏ chữ 'đ' ở cuối và khoảng trắng đứng trước nó (nếu có)
    if cleaned.endswith("đ"):
        cleaned = cleaned[:-1].strip()

    if cleaned == "":
        return None

    # Bước 3: Kiểm tra quy tắc dấu chấm ngăn cách hàng nghìn
    if "." in cleaned:
        groups = cleaned.split(".")
        # Nhóm đầu tiên phải có từ 1 đến 3 chữ số
        if not (1 <= len(groups[0]) <= 3):
            return None
        # Mỗi nhóm phía sau phải có đúng 3 chữ số
        for group in groups[1:]:
            if len(group) != 3:
                return None
        raw_digits = "".join(groups)
    else:
        raw_digits = cleaned

    # Bước 4: Đọc giá trị nguyên của chuỗi chữ số bằng đệ quy
    return digits_value(raw_digits)


def total_amounts(texts):
    """Tính (tổng tiền hợp lệ, số dòng lỗi) từ danh sách chuỗi bằng đệ quy."""
    # Trường hợp cơ sở: danh sách rỗng
    if len(texts) == 0:
        return (0, 0)

    # Phần ghép: xử lý phần danh sách còn lại trước, sau đó cộng phần tử đầu
    sub_total, sub_invalid = total_amounts(texts[1:])
    current_value = parse_amount(texts[0])

    if current_value is None:
        return (sub_total, sub_invalid + 1)

    return (sub_total + current_value, sub_invalid)


if __name__ == "__main__":
    samples = [
        "50000",
        "1.234.567đ",
        " 20.000 đ ",
        "0",
        "1.23.456",
        "12a",
        "",
        ".500",
        "1.000.",
    ]
    for item in samples:
        print(f"{item!r} -> {parse_amount(item)}")

    group_bills = ["120.000đ", "85.500", "abc", "1.000.000đ"]
    print("Tổng hóa đơn chia nhóm:", total_amounts(group_bills))