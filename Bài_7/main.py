"""Chương trình CLI đối soát giao dịch cuối ngày VNPAY."""

from doi_soat import (
    add_tx,
    benchmark,
    format_vnd,
    make_books,
    reconcile_v1,
    reconcile_v2,
    summarize_book,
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


def handle_summary(sys_book, bank_book):
    """Xử lý Chức năng 1: Xem tóm tắt hai sổ."""
    sys_count, sys_total = summarize_book(sys_book)
    bank_count, bank_total = summarize_book(bank_book)
    print(f"Hệ thống: {sys_count} giao dịch, tổng {format_vnd(sys_total)}")
    print(f"Ngân hàng: {bank_count} giao dịch, tổng {format_vnd(bank_total)}")


def handle_add_tx(sys_book, bank_book):
    """Xử lý Chức năng 2: Thêm giao dịch vào sổ được chọn."""
    print("1. Sổ hệ thống  2. Sổ ngân hàng")
    sub_choice = input("Chọn sổ: ").strip()

    if sub_choice == "1":
        target_book = sys_book
    elif sub_choice == "2":
        target_book = bank_book
    else:
        print("Lựa chọn không hợp lệ.")
        return

    tx_id = input("Mã giao dịch: ")
    raw_amount = input("Số tiền (đ): ")
    amount = parse_positive_int(raw_amount)
    if amount is None:
        print("Lỗi: Số tiền phải là số nguyên dương.")
        return

    _, message = add_tx(target_book, tx_id, amount)
    print(message)


def handle_reconcile(sys_book, bank_book):
    """Xử lý Chức năng 3: Đối soát theo giải pháp 1 hoặc 2."""
    print("1. Giải pháp 1  2. Giải pháp 2")
    sub_choice = input("Chọn giải pháp: ").strip()

    if sub_choice == "1":
        only_sys, only_bank, diff = reconcile_v1(sys_book, bank_book)
    elif sub_choice == "2":
        only_sys, only_bank, diff = reconcile_v2(sys_book, bank_book)
    else:
        print("Lựa chọn không hợp lệ.")
        return

    sys_str = ", ".join(only_sys) if only_sys else "(không có)"
    bank_str = ", ".join(only_bank) if only_bank else "(không có)"
    if diff:
        diff_parts = [
            f"{item[0]} hệ thống {format_vnd(item[1])}, ngân hàng {format_vnd(item[2])}"
            for item in diff
        ]
        diff_str = "; ".join(diff_parts)
    else:
        diff_str = "(không có)"

    print(f"Chỉ có ở hệ thống: {sys_str}")
    print(f"Chỉ có ở ngân hàng: {bank_str}")
    print(f"Lệch số tiền: {diff_str}")


def handle_benchmark():
    """Xử lý Chức năng 4: Đo so sánh hiệu năng hai giải pháp."""
    rows = benchmark()
    print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
    for row in rows:
        v1_str = f"{row['v1_ms']:.1f}"
        if row["v1_ratio"] is not None:
            v1_str += f" (x{row['v1_ratio']:.1f})"

        v2_str = f"{row['v2_ms']:.1f}"
        if row["v2_ratio"] is not None:
            v2_str += f" (x{row['v2_ratio']:.1f})"

        print(f"{row['n']} | {v1_str} | {v2_str}")


def main():
    """Vòng lặp menu chính của chương trình."""
    sys_book, bank_book = make_books()

    while True:
        print("===== VNPAY - ĐỐI SOÁT CUỐI NGÀY =====")
        print("1. Xem tóm tắt hai sổ")
        print("2. Thêm giao dịch")
        print("3. Đối soát")
        print("4. Đo so sánh hai giải pháp")
        print("5. Thoát")

        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            handle_summary(sys_book, bank_book)
        elif choice == "2":
            handle_add_tx(sys_book, bank_book)
        elif choice == "3":
            handle_reconcile(sys_book, bank_book)
        elif choice == "4":
            handle_benchmark()
        elif choice == "5":
            print("Đã lưu biên bản đối soát. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()