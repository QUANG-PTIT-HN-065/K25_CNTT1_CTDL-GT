"""Chương trình CLI quản lý bảng doanh số tháng TGDĐ Quận 7."""

from doanh_so import (
    add_sales,
    average_sales,
    best_and_worst,
    count_kpi,
    format_staff_line,
    format_vn_decimal,
    make_staff,
    rank_staff,
    remove_staff,
)


def parse_positive_int(raw_text):
    """Chuyển chuỗi nhập thành số nguyên dương; trả về None nếu không hợp lệ."""
    text = raw_text.strip()
    if not text:
        return None
    try:
        value = int(text)
    except ValueError:
        return None
    return value if value > 0 else None


def handle_view_board(staff):
    """Xử lý chức năng 1: Xem bảng doanh số."""
    if not staff:
        print("Chưa có nhân viên nào.")
        return

    print("1. Theo thứ tự trong bảng  2. Xếp hạng doanh số")
    sub_choice = input("Chọn cách xem: ").strip()

    if sub_choice == "1":
        for idx, emp in enumerate(staff, start=1):
            print(format_staff_line(emp, rank=idx))
    elif sub_choice == "2":
        ranked = rank_staff(staff)
        for idx, emp in enumerate(ranked, start=1):
            print(format_staff_line(emp, rank=idx))
    else:
        print("Lựa chọn không hợp lệ.")


def handle_update_staff(staff):
    """Xử lý chức năng 2: Cập nhật nhân viên."""
    print("1. Cộng doanh số đơn mới  2. Xóa nhân viên nghỉ việc")
    sub_choice = input("Chọn thao tác: ").strip()

    if sub_choice == "1":
        code = input("Mã nhân viên: ").strip()
        raw_amount = input("Doanh số đơn mới (triệu): ")
        amount = parse_positive_int(raw_amount)
        if amount is None:
            print("Doanh số phải là số nguyên dương.")
            return
        _, message = add_sales(staff, code, amount)
        print(message)
    elif sub_choice == "2":
        code = input("Mã nhân viên: ").strip()
        _, message = remove_staff(staff, code)
        print(message)
    else:
        print("Lựa chọn không hợp lệ.")


def handle_best_and_worst(staff):
    """Xử lý chức năng 3: Cao nhất và thấp nhất."""
    best, worst = best_and_worst(staff)
    if best is None or worst is None:
        print("Chưa có nhân viên nào.")
        return

    print(f"Cao nhất: {format_staff_line(best)}")
    print(f"Thấp nhất: {format_staff_line(worst)}")


def handle_statistics(staff):
    """Xử lý chức năng 4: Thống kê."""
    if not staff:
        print("Chưa có nhân viên nào.")
        return

    print("1. Số nhân viên đạt KPI  2. Doanh số trung bình")
    sub_choice = input("Chọn thống kê: ").strip()

    if sub_choice == "1":
        raw_kpi = input("Ngưỡng KPI (triệu): ")
        threshold = parse_positive_int(raw_kpi)
        if threshold is None:
            print("Ngưỡng KPI phải là số nguyên dương.")
            return
        passed = count_kpi(staff, threshold)
        print(f"Đạt KPI {threshold} triệu: {passed}/{len(staff)} nhân viên.")
    elif sub_choice == "2":
        avg = average_sales(staff)
        print(f"Doanh số trung bình: {format_vn_decimal(avg)} triệu.")
    else:
        print("Lựa chọn không hợp lệ.")


def main():
    """Vòng lặp menu chính của chương trình."""
    staff = make_staff()

    while True:
        print("===== TGDĐ QUẬN 7 - DOANH SỐ THÁNG =====")
        print("1. Xem bảng doanh số")
        print("2. Cập nhật nhân viên")
        print("3. Cao nhất và thấp nhất")
        print("4. Thống kê")
        print("5. Thoát")

        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            handle_view_board(staff)
        elif choice == "2":
            handle_update_staff(staff)
        elif choice == "3":
            handle_best_and_worst(staff)
        elif choice == "4":
            handle_statistics(staff)
        elif choice == "5":
            print("Đã chốt bảng doanh số. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()