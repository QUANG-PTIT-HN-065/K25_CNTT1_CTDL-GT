from tien_dien import (
    bill,
    breakdown,
    find_customer,
    format_vnd,
    make_customers,
    top_user,
    total_bill,
    update_reading,
    usage,
)


def print_main_menu():
    print("===== EVN HÀ NỘI - TIỀN ĐIỆN TỔ DÂN PHỐ 12 =====")
    print("1. Xem tiền điện")
    print("2. Ghi chỉ số mới")
    print("3. Tổng tiền cả tổ")
    print("4. Hộ dùng nhiều điện nhất")
    print("5. Thoát")


def handle_view_bills(customers):
    print("1. Tất cả các hộ  2. Chi tiết bậc của một hộ")
    sub_choice = input("Chọn cách xem: ").strip()

    if sub_choice == "1":
        for cust in customers:
            kwh = usage(cust)
            amount = bill(kwh)
            print(f"{cust[0]} | {cust[1]} | {kwh} kWh | {format_vnd(amount)}")
    elif sub_choice == "2":
        code = input("Mã khách hàng: ")
        cust = find_customer(customers, code)
        if cust is None:
            print("Không tìm thấy khách hàng.")
            return
        kwh = usage(cust)
        if kwh <= 0:
            print("Tháng này không dùng điện.")
            return
        for tier_idx, tier_kwh, tier_cost in breakdown(kwh):
            print(f"Bậc {tier_idx}: {tier_kwh} kWh = {format_vnd(tier_cost)}")
    else:
        print("Lựa chọn không hợp lệ.")


def handle_update_reading(customers):
    code = input("Mã khách hàng: ")
    new_reading = input("Chỉ số mới: ")
    _, message = update_reading(customers, code, new_reading)
    print(message)


def handle_total_bill(customers):
    total = total_bill(customers)
    print(f"Tổng tiền điện cả tổ: {format_vnd(total)}")


def handle_top_user(customers):
    best = top_user(customers)
    if best is None:
        print("Danh sách hộ dân trống.")
        return
    kwh = usage(best)
    print(f"Hộ dùng nhiều điện nhất: {best[0]} | {best[1]} | {kwh} kWh | {format_vnd(bill(kwh))}")


def main():
    customers = make_customers()
    while True:
        print_main_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            handle_view_bills(customers)
        elif choice == "2":
            handle_update_reading(customers)
        elif choice == "3":
            handle_total_bill(customers)
        elif choice == "4":
            handle_top_user(customers)
        elif choice == "5":
            print("Đã thoát chương trình.")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()