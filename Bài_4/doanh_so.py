"""Module xử lý nghiệp vụ Bảng doanh số tháng - TGDĐ Quận 7.""" 

def make_staff():
    """Trả về bản sao danh sách 5 nhân viên mẫu ban đầu."""
    return [
        ["NV01", "Nguyễn Hải", 120],
        ["NV02", "Trần Mai", 95],
        ["NV03", "Lê Phong", 150],
        ["NV04", "Phạm Quỳnh", 95],
        ["NV05", "Đỗ Khoa", 60],
    ]


def format_staff_line(emp, rank=None):
    """Định dạng thông tin một nhân viên thành chuỗi hiển thị."""
    base = f"{emp[0]} | {emp[1]} | {emp[2]} triệu"
    if rank is not None:
        return f"{rank}. {base}"
    return base


def rank_staff(staff):
    """Trả về danh sách mới xếp hạng doanh số giảm dần, bằng nhau giữ thứ tự gốc."""
    return sorted(staff, key=lambda emp: emp[2], reverse=True)


def find_staff_index(staff, code):
    """Tìm chỉ số nhân viên theo mã (không phân biệt hoa/thường). Trả về -1 nếu không có."""
    target = code.strip().upper()
    for idx, emp in enumerate(staff):
        if emp[0].upper() == target:
            return idx
    return -1


def add_sales(staff, code, amount):
    """Cộng doanh số đơn mới cho nhân viên theo mã."""
    clean_code = code.strip()
    idx = find_staff_index(staff, clean_code)
    if idx == -1:
        return False, f"Không có nhân viên {clean_code}."

    if isinstance(amount, bool) or not isinstance(amount, int) or amount <= 0:
        return False, "Doanh số phải là số nguyên dương."

    staff[idx][2] += amount
    return True, f"Đã cộng {amount} triệu cho {staff[idx][0]}."


def remove_staff(staff, code):
    """Xóa nhân viên nghỉ việc theo mã."""
    clean_code = code.strip()
    idx = find_staff_index(staff, clean_code)
    if idx == -1:
        return False, f"Không có nhân viên {clean_code}."

    removed = staff.pop(idx)
    return True, f"Đã xóa nhân viên {removed[0]}."


def best_and_worst(staff):
    """Tìm đồng thời nhân viên cao nhất và thấp nhất trong 1 lượt duyệt."""
    if not staff:
        return None, None

    best = staff[0]
    worst = staff[0]

    for emp in staff[1:]:
        if emp[2] > best[2]:
            best = emp
        if emp[2] < worst[2]:
            worst = emp

    return best, worst


def count_kpi(staff, threshold):
    """Đếm số nhân viên có doanh số lớn hơn hoặc bằng ngưỡng KPI."""
    count = 0
    for emp in staff:
        if emp[2] >= threshold:
            count += 1
    return count


def average_sales(staff):
    """Tính doanh số trung bình của danh sách nhân viên."""
    if not staff:
        return None

    total = 0
    for emp in staff:
        total += emp[2]
    return total / len(staff)


def format_vn_decimal(value):
    """Định dạng số thực 1 chữ số thập phân dùng dấu phẩy."""
    return f"{value:.1f}".replace(".", ",")