"""Chương trình menu dòng lệnh lọc sản phẩm theo giá Nguyễn Kim. Chạy: python main.py"""
from loc_gia import make_catalog, money, check_price, in_range, below, at_least, suggest, add_product


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== NGUYỄN KIM - LỌC SẢN PHẨM THEO GIÁ =====")
    print("1. Xem danh mục")
    print("2. Lọc theo giá")
    print("3. Gợi ý theo ngân sách")
    print("4. Thêm sản phẩm")
    print("5. Thoát")


def show_rows(rows):
    """Có sẵn. In từng dòng "1. NK1007 | Nồi chiên không dầu | 2.490.000đ" và dòng tổng."""
    for k, (price, code, name) in enumerate(rows, 1):
        print("%d. %s | %s | %s" % (k, code, name, money(price)))
    print("Có %d sản phẩm" % len(rows))


def format_product(item):
    """Định dạng một bộ (giá, mã, tên) để hiển thị gợi ý."""
    if item is None:
        return "không có"
    price, code, name = item
    return f"{code} | {name} | {money(price)}"


def filter_menu(catalog):
    """Menu phụ lọc giá: 1 trong khoảng, 2 dưới mức giá, 3 từ mức giá trở lên, 4 quay lại."""
    print("1. Trong khoảng giá")
    print("2. Dưới mức giá")
    print("3. Từ mức giá trở lên")
    print("4. Quay lại")
    choice = input("Chọn cách lọc (1-4): ").strip()

    try:
        if choice == "1":
            low_price = check_price(input("Giá từ: "))
            high_price = check_price(input("Giá đến: "))
            show_rows(in_range(catalog, low_price, high_price))
        elif choice == "2":
            limit_price = check_price(input("Dưới mức giá: "))
            show_rows(below(catalog, limit_price))
        elif choice == "3":
            min_price = check_price(input("Từ mức giá: "))
            show_rows(at_least(catalog, min_price))
        elif choice == "4":
            return
        else:
            print("Lỗi: Lựa chọn lọc phải từ 1 đến 4")
    except ValueError as error:
        print(f"Lỗi: {error}")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    catalog = make_catalog()
    codes = {item[1] for item in catalog}

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            show_rows(catalog)
        elif choice == "2":
            filter_menu(catalog)
        elif choice == "3":
            try:
                budget = check_price(input("Ngân sách: "))
                best_item, next_item = suggest(catalog, budget)
                print(f"Vừa túi tiền nhất: {format_product(best_item)}")
                print(f"Rẻ nhất vượt ngân sách: {format_product(next_item)}")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "4":
            try:
                price_text = input("Giá sản phẩm: ")
                code = input("Mã sản phẩm: ")
                name = input("Tên sản phẩm: ")
                item, insert_idx = add_product(catalog, codes, price_text, code, name)
                print(f"Đã thêm {item[1]} ở vị trí {insert_idx + 1}")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "5":
            print(f"Danh mục có {len(catalog)} sản phẩm. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()