"""Lịch suất chiếu Galaxy Cinema: xếp theo giờ hoặc theo ghế trống, thêm suất, đặt vé."""


def make_shows():
    """Có sẵn. Dữ liệu mẫu: list các suất [mã suất, tên phim, giờ HH:MM, số ghế trống]."""
    return [["S1", "Mắt Biếc 2", "19:30", 42], ["S2", "Lật Mặt 8", "09:15", 120], ["S3", "Mắt Biếc 2", "14:00", 5],
            ["S4", "Hoạt hình Tí Hon", "10:45", 0], ["S5", "Lật Mặt 8", "21:50", 42]]


def check_time(text):
    """Giờ dạng HH:MM từ 08:00 đến 23:59; trả chuỗi đã bỏ khoảng trắng."""
    cleaned_time = str(text).strip()
    if (
        len(cleaned_time) != 5
        or cleaned_time[2] != ":"
        or not cleaned_time[:2].isdigit()
        or not cleaned_time[3:].isdigit()
    ):
        raise ValueError("Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59")
    hour = int(cleaned_time[:2])
    minute = int(cleaned_time[3:])
    if hour < 8 or hour > 23 or minute < 0 or minute > 59:
        raise ValueError("Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59")
    return cleaned_time


def find_show(shows, code):
    """Suất có mã code (không phân biệt hoa thường); không có thì ValueError."""
    normalized_code = str(code).strip().upper()
    for show in shows:
        if show[0].upper() == normalized_code:
            return show
    raise ValueError(f"Không có suất {normalized_code}")


def add_show(shows, code, film, time_text, seats_text):
    """Thêm suất; trả mã suất."""
    normalized_code = str(code).strip().upper()
    # Mã suất không được để trống hoặc trùng với suất đã có (không phân biệt hoa thường)
    if not normalized_code or any(show[0].upper() == normalized_code for show in shows):
        raise ValueError(f"Mã suất trống hoặc đã có: {normalized_code}")

    cleaned_film = str(film).strip()
    if not cleaned_film:
        raise ValueError("Tên phim không được để trống")

    cleaned_time = check_time(time_text)

    seats_str = str(seats_text).strip()
    try:
        seats = int(seats_str)
    except ValueError:
        raise ValueError("Số ghế phải là số nguyên từ 0 đến 200")
    if seats < 0 or seats > 200:
        raise ValueError("Số ghế phải là số nguyên từ 0 đến 200")

    shows.append([normalized_code, cleaned_film, cleaned_time, seats])
    return normalized_code


def comes_before(show_a, show_b, mode):
    """Trả True nếu suất show_a phải đứng trước suất show_b theo chế độ mode."""
    code_a = show_a[0].upper()
    code_b = show_b[0].upper()
    if mode == "gio":
        if show_a[2] != show_b[2]:
            return show_a[2] < show_b[2]
        return code_a < code_b
    if mode == "ghe":
        if show_a[3] != show_b[3]:
            return show_a[3] > show_b[3]
        return code_a < code_b
    raise ValueError("Chế độ xếp không hợp lệ")


def sort_shows(shows, mode):
    """(list MỚI đã xếp, số lượt) bằng Bubble sort có cờ; mode "gio": giờ tăng dần, "ghe": ghế trống giảm dần; cùng khóa theo mã."""
    if mode not in ("gio", "ghe"):
        raise ValueError("Chế độ xếp không hợp lệ")

    # Sao chép sâu từng dòng để không làm thay đổi danh sách gốc
    copied_shows = [show[:] for show in shows]
    total_shows = len(copied_shows)
    if total_shows == 0:
        return [], 0

    pass_count = 0
    for pass_index in range(total_shows - 1):
        swapped = False
        pass_count += 1
        for idx in range(total_shows - 1 - pass_index):
            if comes_before(copied_shows[idx + 1], copied_shows[idx], mode):
                copied_shows[idx], copied_shows[idx + 1] = copied_shows[idx + 1], copied_shows[idx]
                swapped = True
        # Nếu cả lượt không có lần đổi chỗ nào thì danh sách đã xếp xong
        if not swapped:
            break

    return copied_shows, pass_count


def book(shows, code, qty_text):
    """Đặt qty vé (1 đến 10) cho suất code; trả số ghế còn lại."""
    show = find_show(shows, code)

    qty_str = str(qty_text).strip()
    try:
        quantity = int(qty_str)
    except ValueError:
        raise ValueError("Số vé phải từ 1 đến 10")
    if quantity < 1 or quantity > 10:
        raise ValueError("Số vé phải từ 1 đến 10")

    if quantity > show[3]:
        raise ValueError(f"Suất {show[0]} chỉ còn {show[3]} ghế")

    show[3] -= quantity
    return show[3]