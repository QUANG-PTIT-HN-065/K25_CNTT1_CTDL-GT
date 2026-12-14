from man_hinh_bep import (
    add_order,
    benchmark_keep_last,
    board_lines,
    finish_order,
    make_board,
)


def print_menu():
    print("===== JOLLIBEE - MÀN HÌNH BẾP =====")
    print("1. Xem màn hình")
    print("2. Thêm đơn")
    print("3. Bếp làm xong đơn")
    print("4. Đo ba cách giữ N đơn gần nhất")
    print("5. Thoát")


def handle_view(board):
    for line in board_lines(board):
        print(line)
    print(f"Đang hiện {len(board.orders)}/6 đơn")


def handle_add(board):
    raw_dish = input("Món: ")
    success, message, evicted_code = add_order(board, raw_dish)
    print(message)
    if success and evicted_code is not None:
        print(f"{evicted_code} rời màn hình.")


def handle_finish(board):
    if len(board.orders) == 0:
        print("Lỗi: Màn hình đang trống.")
        return

    raw_code = input("Mã đơn đã xong: ")
    _, message = finish_order(board, raw_code)
    print(message)


def handle_benchmark():
    results = benchmark_keep_last(total_items=20_000, window_sizes=(1_000, 2_000, 4_000))
    print("n | del items[0] (ms) | cắt lát (ms) | deque (ms)")
    for n, del_ms, slice_ms, deque_ms in results:
        print(f"{n} | {del_ms:.1f} | {slice_ms:.1f} | {deque_ms:.1f}")


def main():
    board = make_board()
    while True:
        print_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            handle_view(board)
        elif choice == "2":
            handle_add(board)
        elif choice == "3":
            handle_finish(board)
        elif choice == "4":
            handle_benchmark()
        elif choice == "5":
            break
        else:
            print("Lựa chọn không hợp lệ.")


if __name__ == "__main__":
    main()