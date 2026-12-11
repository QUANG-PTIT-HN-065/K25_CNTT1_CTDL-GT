from dat_coc import (
    cancel_at,
    deposit,
    is_valid_code,
    make_list,
    parse_position,
    prioritize,
    to_text,
)


def print_menu():
    print("===== CELLPHONES - ĐẶT CỌC TRƯỚC =====")
    print("1. Xem danh sách")
    print("2. Khách đặt cọc")
    print("3. Chèn khách ưu tiên")
    print("4. Hủy suất theo vị trí")
    print("5. Thoát")


def main():
    preorder = make_list()
    while True:
        print_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            print("1. Toàn bộ  2. Một trang 3 khách")
            sub_choice = input("Chọn cách xem: ").strip()
            if sub_choice == "1":
                print(to_text(preorder))
                print(f"Tổng: {preorder.count()} khách")
            elif sub_choice == "2":
                total = preorder.count()
                if total == 0:
                    print("Danh sách đang trống.")
                    continue
                raw_pos = input("Từ vị trí: ")
                pos = parse_position(raw_pos, total)
                if pos is None:
                    print(f"Vị trí không hợp lệ (1 đến {total}).")
                    continue
                for idx, code in preorder.page(pos, 3):
                    print(f"{idx}. {code}")
            else:
                print("Lựa chọn không hợp lệ.")

        elif choice == "2":
            raw_code = input("Mã khách: ")
            _, msg = deposit(preorder, raw_code)
            print(msg)

        elif choice == "3":
            raw_code = input("Mã khách: ")
            # Kiểm tra mã trước khi hỏi vị trí theo đúng Bẫy 5
            if not is_valid_code(raw_code):
                print("Mã khách không hợp lệ.")
                continue
            if preorder.contains(raw_code):
                print("Mã khách đã tồn tại.")
                continue
            raw_pos = input("Vị trí chèn: ")
            _, msg = prioritize(preorder, raw_code, raw_pos)
            print(msg)

        elif choice == "4":
            if preorder.count() == 0:
                print("Danh sách đang trống.")
                continue
            raw_pos = input("Vị trí hủy: ")
            _, msg = cancel_at(preorder, raw_pos)
            print(msg)

        elif choice == "5":
            break

        else:
            print("Lựa chọn không hợp lệ.")


if __name__ == "__main__":
    main()