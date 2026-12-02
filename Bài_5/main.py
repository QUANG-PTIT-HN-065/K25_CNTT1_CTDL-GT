"""Chương trình CLI quản lý nhật ký quẹt thẻ Viettel Tower."""

from quet_the import (
    add_log,
    benchmark,
    busiest_hour,
    count_card_logs,
    format_minutes,
    get_recent_logs,
    make_logs,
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


def handle_recent_logs(logs):
    """Xử lý Chức năng 1: Xem các lượt quẹt gần nhất."""
    raw_k = input("Số lượt cần xem: ")
    k = parse_positive_int(raw_k)
    if k is None:
        print("Lỗi: Số lượt phải là số nguyên dương")
        return

    recent = get_recent_logs(logs, k)
    if not recent:
        print("Chưa có lượt quẹt nào.")
        return

    for idx, entry in enumerate(recent, start=1):
        print(f"{idx}. {format_minutes(entry[1])} | {entry[0]}")


def handle_add_log(logs):
    """Xử lý Chức năng 2: Ghi lượt quẹt mới."""
    card_id = input("Mã thẻ: ")
    time_str = input("Giờ quẹt (HH:MM): ")
    _, message = add_log(logs, card_id, time_str)
    print(message)


def handle_lookup(logs):
    """Xử lý Chức năng 3: Tra cứu."""
    print("1. Số lượt của một thẻ  2. Giờ đông nhất")
    sub_choice = input("Chọn tra cứu: ").strip()

    if sub_choice == "1":
        raw_card = input("Mã thẻ: ")
        ok, result = count_card_logs(logs, raw_card)
        if not ok:
            print(result)
            return
        clean_card = raw_card.strip().upper()
        print(f"Thẻ {clean_card} quẹt {result} lượt.")
    elif sub_choice == "2":
        hour, count = busiest_hour(logs)
        if hour is None:
            print("Chưa có lượt quẹt nào.")
            return
        print(f"Giờ đông nhất: {hour:02d}:00-{hour:02d}:59 với {count} lượt.")
    else:
        print("Lựa chọn không hợp lệ.")


def handle_benchmark():
    """Xử lý Chức năng 4: Đo hiệu năng."""
    rows = benchmark()
    print("n | đếm lượt một thẻ (ms) | giờ đông nhất (ms)")
    for row in rows:
        card_str = f"{row['card_ms']:.2f}"
        if row["card_ratio"] is not None:
            card_str += f" (x{row['card_ratio']:.1f})"

        hour_str = f"{row['hour_ms']:.2f}"
        if row["hour_ratio"] is not None:
            hour_str += f" (x{row['hour_ratio']:.1f})"

        print(f"{row['n']} | {card_str} | {hour_str}")


def main():
    """Vòng lặp menu chính của chương trình."""
    logs = make_logs()

    while True:
        print("===== VIETTEL TOWER - NHẬT KÝ QUẸT THẺ =====")
        print("1. Xem các lượt quẹt gần nhất")
        print("2. Ghi lượt quẹt mới")
        print("3. Tra cứu")
        print("4. Đo hiệu năng")
        print("5. Thoát")

        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            handle_recent_logs(logs)
        elif choice == "2":
            handle_add_log(logs)
        elif choice == "3":
            handle_lookup(logs)
        elif choice == "4":
            handle_benchmark()
        elif choice == "5":
            print("Đã lưu nhật ký. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()