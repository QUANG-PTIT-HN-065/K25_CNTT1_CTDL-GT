from lenh_cho import (
    benchmark_dequeue,
    is_valid_account,
    make_line,
    measure_memory_bytes,
    money,
    parse_valid_amount,
)


def parse_positive_int(raw_text):
    text = raw_text.strip()
    if text.startswith("+"):
        text = text[1:]
    if not text.isdigit():
        return None
    val = int(text)
    return val if val >= 1 else None


def print_menu():
    print("===== AGRIBANK - LỆNH CHUYỂN TIỀN CHỜ XỬ LÝ =====")
    print("1. Xem lệnh chờ")
    print("2. Nhập lệnh")
    print("3. Xử lý lệnh")
    print("4. Đo so sánh với list")
    print("5. Thoát")


def handle_view(queue):
    for line in queue.to_lines():
        print(line)
    print(f"Tổng: {queue.size} lệnh, {money(queue.total_amount())}")


def handle_add(queue):
    account = input("Tài khoản nhận: ").strip()
    raw_amount = input("Số tiền: ").strip()

    if not is_valid_account(account):
        print("Lỗi: Số tài khoản phải gồm 13 chữ số")
        return

    amount = parse_valid_amount(raw_amount)
    if amount is None:
        print("Lỗi: Số tiền phải là số nguyên từ 10.000 đến 500.000.000")
        return

    code = queue.add_last(account, amount)
    print(f"Đã nhập {code}: {money(amount)}. Còn {queue.size} lệnh chờ.")


def handle_process(queue):
    if queue.size == 0:
        print("Lỗi: Không còn lệnh chờ để xử lý.")
        return

    raw_k = input("Số lệnh cần xử lý: ").strip()
    k = parse_positive_int(raw_k)
    if k is None:
        print("Lỗi: Số lệnh cần xử lý phải là số nguyên dương")
        return

    processed = queue.process_k(k)
    for node in processed:
        print(f"Đã xử lý {node.code} | {node.account} | {money(node.amount)}")
    print(f"Đã xử lý {len(processed)} lệnh. Còn {queue.size} lệnh chờ.")


def handle_benchmark():
    results = benchmark_dequeue((10_000, 20_000, 40_000))
    print("n | pop(0) (ms) | remove_first (ms)")
    for n, list_ms, linked_ms in results:
        print(f"{n} | {list_ms:.1f} | {linked_ms:.1f}")

    list_bytes, node_bytes = measure_memory_bytes()
    print(f"Bộ nhớ mỗi phần tử: list {list_bytes} byte, node {node_bytes} byte")


def main():
    queue = make_line()
    while True:
        print_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            handle_view(queue)
        elif choice == "2":
            handle_add(queue)
        elif choice == "3":
            handle_process(queue)
        elif choice == "4":
            handle_benchmark()
        elif choice == "5":
            break
        else:
            print("Lựa chọn không hợp lệ.")


if __name__ == "__main__":
    main()