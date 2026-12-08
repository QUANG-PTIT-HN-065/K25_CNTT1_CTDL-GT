"""Giao diện CLI quản lý và dọn danh sách đơn online Pharmacity."""

from don_thuoc import (
    add_order,
    cancel_order,
    drop_cancelled,
    is_valid_order_id,
    make_orders,
    merge_duplicates,
    reverse_in_place,
)


def print_orders(orders):
    """Hiển thị danh sách đơn hàng hiện tại."""
    if not orders:
        print("Danh sách đơn trống.")
        return
    for idx, order in enumerate(orders, start=1):
        print(f"{idx}. {order[0]} | {order[1]} | {order[2]}đ")


def handle_add_order(orders):
    """Xử lý nhập liệu và thêm đơn hàng mới."""
    raw_id = input("Mã đơn: ").strip()
    if not is_valid_order_id(raw_id):
        print("Mã đơn không hợp lệ (cần dạng PC + 4 chữ số).")
        return

    raw_amount = input("Số tiền: ").strip()
    if not raw_amount.isdigit() or int(raw_amount) <= 0:
        print("Số tiền phải là số nguyên dương.")
        return

    add_order(orders, raw_id, int(raw_amount))
    print(f"Đã nhận đơn {raw_id.upper()}.")


def handle_cancel_order(orders):
    """Xử lý hủy đơn hàng theo mã."""
    raw_id = input("Mã đơn: ").strip()
    if not is_valid_order_id(raw_id):
        print("Mã đơn không hợp lệ (cần dạng PC + 4 chữ số).")
        return

    count = cancel_order(orders, raw_id)
    if count == 0:
        print("Không tìm thấy đơn MOI phù hợp để hủy.")
    else:
        print(f"Đã hủy {count} đơn.")


def handle_cleanup_menu(orders):
    """Hiển thị menu phụ và thực hiện thao tác dọn danh sách."""
    print("1. Bỏ đơn hủy  2. Gộp đơn trùng liền nhau  3. Đảo thứ tự")
    sub_choice = input("Chọn thao tác: ").strip()

    if sub_choice == "1":
        removed = drop_cancelled(orders)
        print(f"Đã bỏ {removed} đơn hủy. Còn {len(orders)} đơn.")
    elif sub_choice == "2":
        merged = merge_duplicates(orders)
        print(f"Đã gộp {merged} đơn trùng. Còn {len(orders)} đơn.")
    elif sub_choice == "3":
        reverse_in_place(orders)
        print("Đã đảo thứ tự danh sách.")
    else:
        print("Lựa chọn không hợp lệ.")


def main():
    """Vòng lặp chính của chương trình CLI."""
    orders = make_orders()

    while True:
        print("\n===== PHARMACITY - ĐƠN ONLINE TRONG NGÀY =====")
        print("1. Xem danh sách đơn")
        print("2. Nhận đơn")
        print("3. Hủy đơn")
        print("4. Dọn danh sách")
        print("5. Thoát")

        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            print_orders(orders)
        elif choice == "2":
            handle_add_order(orders)
        elif choice == "3":
            handle_cancel_order(orders)
        elif choice == "4":
            handle_cleanup_menu(orders)
        elif choice == "5":
            print("Đã thoát chương trình.")
            break
        else:
            print("Lựa chọn không hợp lệ. Vui lòng chọn từ 1 đến 5.")


if __name__ == "__main__":
    main()