from dat_coc import PreorderList, is_valid_code, make_list, to_text


def parse_positive_int(raw_text):
    text = raw_text.strip()
    if text.startswith("+"):
        text = text[1:]
    if not text.isdigit():
        return None
    return int(text)


def print_menu():
    print("===== CELLPHONES - ĐẶT CỌC TRƯỚC =====")
    print("1. Xem danh sách")
    print("2. Khách đặt cọc")
    print("3. Chèn khách ưu tiên")
    print("4. Hủy suất theo vị trí")
    print("5. Thoát")


def handle_view(preorder):
    print("1. Toàn bộ  2. Một trang 3 khách")
    sub_choice = input("Chọn cách xem: ").strip()

    if sub_choice == "1":
        print(to_text(preorder))
        print(f"Tổng: {preorder.size} khách")
    elif sub_choice == "2":
        if preorder.size == 0:
            print("Danh sách đang trống.")
            return
        raw_pos = input("Từ vị trí: ")
        pos = parse_positive_int(raw_pos)
        if pos is None or pos < 1 or pos > preorder.size:
            print(f"Vị trí không hợp lệ (1 đến {preorder.size}).")
            return
        for idx, code in preorder.page(pos, 3):
            print(f"{idx}. {code}")
    else:
        print("Lựa chọn không hợp lệ.")


def handle_append(preorder):
    raw_code = input("Mã khách: ")
    if not is_valid_code(raw_code):
        print("Mã khách không hợp lệ.")
        return
    clean_code = raw_code.strip().upper()
    if preorder.contains(clean_code):
        print("Mã khách đã tồn tại.")
        return
    pos = preorder.append(clean_code)
    print(f"Đã nhận cọc của {clean_code}, vị trí {pos}.")


def handle_insert(preorder):
    raw_code = input("Mã khách: ")
    if not is_valid_code(raw_code):
        print("Mã khách không hợp lệ.")
        return
    clean_code = raw_code.strip().upper()
    if preorder.contains(clean_code):
        print("Mã khách đã tồn tại.")
        return

    max_pos = preorder.size + 1
    raw_pos = input("Vị trí chèn: ")
    pos = parse_positive_int(raw_pos)
    if pos is None or pos < 1 or pos > max_pos:
        print(f"Vị trí không hợp lệ (1 đến {max_pos}).")
        return

    preorder.insert_at(pos, clean_code)
    print(f"Đã chèn {clean_code} vào vị trí {pos}.")


def handle_remove(preorder):
    if preorder.size == 0:
        print("Danh sách đang trống.")
        return

    raw_pos = input("Vị trí hủy: ")
    pos = parse_positive_int(raw_pos)
    if pos is None or pos < 1 or pos > preorder.size:
        print(f"Vị trí không hợp lệ (1 đến {preorder.size}).")
        return

    removed_code = preorder.remove_at(pos)
    print(f"Đã hủy suất của {removed_code} tại vị trí {pos}.")


def main():
    preorder = make_list()
    while True:
        print_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            handle_view(preorder)
        elif choice == "2":
            handle_append(preorder)
        elif choice == "3":
            handle_insert(preorder)
        elif choice == "4":
            handle_remove(preorder)
        elif choice == "5":
            break
        else:
            print("Lựa chọn không hợp lệ.")


if __name__ == "__main__":
    main()