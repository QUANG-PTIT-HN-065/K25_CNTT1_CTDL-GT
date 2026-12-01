def parse_hour(text):
    # Kiểm tra đầu vào và loại bỏ khoảng trắng thừa ở hai đầu (Bẫy 1)
    if not isinstance(text, str):
        return None
    clean = text.strip()

    # Chuỗi hợp lệ bắt buộc có đúng 5 ký tự và dấu ':' ở vị trí index 2 (Bẫy 2)
    if len(clean) != 5 or clean[2] != ":":
        return None

    hh_str = clean[:2]
    mm_str = clean[3:]

    # Kiểm tra 4 ký tự giờ/phút đều là chữ số ASCII '0'-'9' trước khi ép kiểu int()
    if not (hh_str.isascii() and hh_str.isdigit() and mm_str.isascii() and mm_str.isdigit()):
        return None

    hour = int(hh_str)
    minute = int(mm_str)

    # Kiểm tra miền giá trị hợp lệ của giờ (00-23) và phút (00-59)
    if 0 <= hour <= 23 and 0 <= minute <= 59:
        return hour
    return None


def count_by_hour(times):
    # Cấp phát mảng cố định 24 ô đếm -> bộ nhớ phụ luôn là O(1)
    counts = [0] * 24
    invalid_count = 0

    # Duyệt danh sách times đúng 1 lần -> độ phức tạp thời gian O(n)
    for item in times:
        hour = parse_hour(item)
        if hour is None:
            invalid_count += 1
        else:
            counts[hour] += 1

    return counts, invalid_count


def peak_hour_message(times):
    counts, invalid_count = count_by_hour(times)

    best_hour = 0
    max_orders = counts[0]

    # Duyệt cố định 24 khung giờ -> O(1)
    # Dùng so sánh '>' (lớn hơn hẳn) để giữ lại khung giờ sớm hơn khi bằng nhau (Bẫy 3)
    for hour in range(1, 24):
        if counts[hour] > max_orders:
            max_orders = counts[hour]
            best_hour = hour

    # Không có đơn hàng nào hợp lệ (Bẫy 5)
    if max_orders == 0:
        return f"Chưa có đơn hàng hợp lệ. Bỏ qua {invalid_count} dòng lỗi."

    # Định dạng giờ 2 chữ số có số 0 ở đầu khi hiển thị (Bẫy 4)
    return (
        f"Giờ cao điểm: {best_hour:02d}:00 - {best_hour:02d}:59 "
        f"({max_orders} đơn). Bỏ qua {invalid_count} dòng lỗi."
    )


if __name__ == "__main__":
    sample_times = [
        "20:15", " 09:05 ", "20:47", "13:30",
        "24:10", "21:02", "07:60", "9:05", "20:00"
    ]
    print('parse_hour(" 09:05 "):', parse_hour(" 09:05 "), '| parse_hour("24:10"):', parse_hour("24:10"))
    counts, invalid = count_by_hour(sample_times)
    print("Số đơn lúc 20 giờ:", counts[20], "| số dòng lỗi:", invalid)
    print(peak_hour_message(sample_times))
    print(peak_hour_message(["13:10", "08:00", "13:55", "08:30"]))
    print(peak_hour_message(["00:15", "00:45"]))
    print(peak_hour_message(["25:00", "abc"]))
    print(peak_hour_message([]))