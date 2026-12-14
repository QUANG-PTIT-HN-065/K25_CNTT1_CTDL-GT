from mau_in import add_template, check_template, make_templates


def print_main_menu():
    print("===== SAPO - MẪU IN HÓA ĐƠN =====")
    print("1. Xem các mẫu in")
    print("2. Thêm mẫu in")
    print("3. Kiểm tra một mẫu")
    print("4. Thoát")


def handle_view_templates(templates):
    if not templates:
        print("Chưa có mẫu in nào.")
        return
    for idx, tpl in enumerate(templates, start=1):
        print(f"{idx}. {tpl}")


def handle_add_template(templates):
    raw_template = input("Mẫu in: ")
    ok, message = add_template(templates, raw_template)
    print(message)


def handle_check_template():
    print("1. Chỉ báo đúng/sai  2. Chi tiết lỗi")
    mode = input("Chọn cách kiểm tra: ").strip()
    if mode not in ("1", "2"):
        print("Lựa chọn không hợp lệ.")
        return

    raw_template = input("Mẫu in: ")
    is_valid, message = check_template(raw_template)
    if mode == "1":
        print("Hợp lệ" if is_valid else "Không hợp lệ")
    else:
        print(message)


def main():
    templates = make_templates()
    while True:
        print_main_menu()
        choice = input("Chọn chức năng (1-4): ").strip()

        if choice == "1":
            handle_view_templates(templates)
        elif choice == "2":
            handle_add_template(templates)
        elif choice == "3":
            handle_check_template()
        elif choice == "4":
            break
        else:
            print("Lựa chọn không hợp lệ.")


if __name__ == "__main__":
    main()