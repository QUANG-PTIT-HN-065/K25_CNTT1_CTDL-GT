"""Phân trang kết quả tìm chuyến của FUTA."""

KEYS = {"giá tăng": lambda t: t[2], "giờ sớm": lambda t: t[1], "nhiều ghế trống": lambda t: -t[3]}


def normalize(text):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ thường."""
    return text.strip().lower()


def page_count(total, size):
    """Số trang cần để hiện total chuyến, mỗi trang size chuyến (total = 0 thì 0 trang)."""
    if total <= 0:
        return 0
    # Phép chia nguyên làm tròn lên không dùng số thực: ceil(total / size) = (total + size - 1) // size
    return (total + size - 1) // size


def get_page(trips, criterion, page, size):
    """List dòng "k. FT101 05:30 250 nghìn, 12 ghế" của trang page (đếm từ 1), hoặc list một dòng thông báo."""
    # Kiểm tra theo đúng thứ tự đặc tả: kích thước trang -> tiêu chí -> list rỗng -> số trang
    if size < 1 or size > 50:
        return ["Kích thước trang phải từ 1 đến 50"]

    normalized_criterion = normalize(criterion)
    if normalized_criterion not in KEYS:
        return [f"Tiêu chí không hợp lệ: {normalized_criterion}"]

    if not trips:
        return ["Không có chuyến"]

    total_pages = page_count(len(trips), size)
    if page < 1 or page > total_pages:
        return [f"Trang {page} không tồn tại (có {total_pages} trang)"]

    # sorted() của Python là thuật toán ổn định (Timsort) và trả về list mới, không sửa trips
    sorted_trips = sorted(trips, key=KEYS[normalized_criterion])

    # Vị trí bắt đầu và kết thúc (nửa mở [start_idx, end_idx)) của trang page (đếm từ 1)
    start_idx = (page - 1) * size
    end_idx = start_idx + size

    return [
        f"{number}. {trip[0]} {trip[1]} {trip[2]} nghìn, {trip[3]} ghế"
        for number, trip in enumerate(sorted_trips[start_idx:end_idx], start=start_idx + 1)
    ]


if __name__ == "__main__":
    trips = [("FT105", "13:00", 290, 5), ("FT101", "05:30", 250, 12), ("FT108", "06:30", 290, 12),
             ("FT103", "09:15", 250, 0), ("FT102", "07:00", 310, 20), ("FT110", "10:00", 275, 12),
             ("FT112", "22:00", 250, 8)]
    for page in (1, 2, 3):
        print("Trang", page, "|", " | ".join(get_page(trips, "Giá tăng", page, 3)))
    print(" | ".join(get_page(trips, "nhiều ghế trống", 1, 4)))
    print(get_page(trips, "giá tăng", 4, 3), get_page(trips, "giá tăng", 1, 0))
    print(get_page([], "giờ sớm", 1, 5), get_page(trips, "rẻ nhất", 1, 5))