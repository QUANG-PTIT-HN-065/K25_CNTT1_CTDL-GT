from don_thuoc import (
    build_phone_index,
    cancel_order,
    create_order,
    get_next_order_number,
    list_customer_orders,
    make_book,
    top_medicine_for_customer,
)


def print_main_menu():
    """In menu chính của chương trình."""
    print("===== AN KHANG - ĐƠN THUỐC =====")
    print("1. Tạo đơn")
    print("2. Tra cứu theo khách")
    print("3. Hủy đơn")
    print("4. Thoát")


def handle_create_order(book, by_phone, next_num):
    """Xử lý luồng giao diện chức năng Tạo đơn."""
    phone = input("Số điện thoại: ")
    items_str = input("Thuốc: ")
    try:
        order_id, updated_num = create_order(book, by_phone, next_num, phone, items_str)
        print(f"Đã tạo đơn: {order_id}")
        return updated_num
    except ValueError as exc:
        print(f"Lỗi: {exc}")
        return next_num


def handle_lookup_customer(book, by_phone):
    """Xử lý luồng giao diện chức năng Tra cứu theo khách."""
    phone = input("Số điện thoại: ")
    try:
        order_ids = list_customer_orders(by_phone, phone)
    except ValueError as exc:
        print(f"Lỗi: {exc}")
        return

    print("1. Danh sách đơn  2. Thuốc mua nhiều nhất")
    sub_choice = input("Chọn: ").strip()
    if sub_choice == "1":
        print(f"Các đơn: {', '.join(order_ids)}")
    elif sub_choice == "2":
        try:
            code, total_qty = top_medicine_for_customer(book, by_phone, phone)
            print(f"Mua nhiều nhất: {code} ({total_qty})")
        except ValueError as exc:
            print(f"Lỗi: {exc}")
    else:
        print("Lựa chọn không hợp lệ")


def handle_cancel_order(book, by_phone):
    """Xử lý luồng giao diện chức năng Hủy đơn."""
    order_id = input("Mã đơn: ")
    try:
        cancel_order(book, by_phone, order_id)
        print(f"Đã hủy đơn {order_id.strip().upper()}")
    except ValueError as exc:
        print(f"Lỗi: {exc}")


def run():
    """Chạy vòng lặp chính của CLI."""
    book = make_book()
    by_phone = build_phone_index(book)
    next_num = get_next_order_number(book)

    first_screen = True
    while True:
        if first_screen:
            print_main_menu()
            first_screen = False
        else:
            print()
            print("[menu chính]")

        choice = input("Chọn chức năng (1-4): ").strip()
        if choice == "1":
            next_num = handle_create_order(book, by_phone, next_num)
        elif choice == "2":
            handle_lookup_customer(book, by_phone)
        elif choice == "3":
            handle_cancel_order(book, by_phone)
        elif choice == "4":
            break
        else:
            print("Lựa chọn không hợp lệ")


if __name__ == "__main__":
    run()