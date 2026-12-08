"""Giao diện CLI SSI Price Lab theo dõi và phân tích giá đóng cửa."""

from gia_co_phieu import (
    add_price,
    benchmark,
    best_trade,
    format_vnd,
    get_recent_prices,
    make_prices,
)

MIN_PRICE = 1000
MAX_PRICE = 10000000


def parse_positive_int(raw_text):
    """Chuyển chuỗi thành số nguyên dương; trả về None nếu không hợp lệ."""
    cleaned = raw_text.strip()
    if not cleaned.isdigit():
        return None
    value = int(cleaned)
    return value if value > 0 else None


def handle_add_price(prices):
    """Xử lý Chức năng 1: Thêm giá phiên mới."""
    raw_price = input("Giá đóng cửa (đồng): ").strip()
    try:
        price = int(raw_price)
    except ValueError:
        print("Giá đóng cửa phải là số nguyên từ 1.000 đến 10.000.000đ.")
        return

    if price < MIN_PRICE or price > MAX_PRICE:
        print("Giá đóng cửa phải nằm trong khoảng 1.000 đến 10.000.000đ.")
        return

    session_num = add_price(prices, price)
    print(f"Đã thêm phiên {session_num}.")


def handle_recent_prices(prices):
    """Xử lý Chức năng 2: Xem k phiên gần nhất và trung bình cộng."""
    if not prices:
        print("Danh sách giá đang trống.")
        return

    raw_k = input("Số phiên: ")
    k = parse_positive_int(raw_k)
    if k is None:
        print("Số phiên phải là số nguyên dương.")
        return

    recent, avg_price = get_recent_prices(prices, k)
    formatted_list = ", ".join(format_vnd(p) for p in recent)
    print(formatted_list)
    print(f"Trung bình {len(recent)} phiên: {format_vnd(avg_price)}")


def handle_best_trade(prices):
    """Xử lý Chức năng 3: Tìm thời điểm mua bán tốt nhất."""
    result = best_trade(prices)
    if result is None:
        print("Không có cách mua bán nào có lãi.")
    else:
        buy_session, sell_session, profit = result
        print(
            f"Mua phiên {buy_session}, bán phiên {sell_session}: "
            f"lãi {format_vnd(profit)} mỗi cổ phiếu."
        )


def handle_benchmark():
    """Xử lý Chức năng 4: Đo hiệu năng theo kích thước dữ liệu."""
    rows = benchmark()
    print("n | best_trade (ms) | getsizeof list giá (byte)")
    prev_ms = None
    for size, avg_ms, mem_bytes in rows:
        if prev_ms is None or prev_ms == 0:
            time_col = f"{avg_ms:.2f}"
        else:
            ratio = avg_ms / prev_ms
            time_col = f"{avg_ms:.2f} (x{ratio:.1f})"
        print(f"{size} | {time_col} | {mem_bytes}")
        prev_ms = avg_ms


def main():
    """Vòng lặp chính của chương trình CLI."""
    prices = make_prices()

    while True:
        print("\n===== SSI IBOARD - THEO DÕI GIÁ FPT =====")
        print("1. Thêm giá phiên mới")
        print("2. Xem k phiên gần nhất")
        print("3. Thời điểm mua bán tốt nhất trong quá khứ")
        print("4. Đo hiệu năng")
        print("5. Thoát")

        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            handle_add_price(prices)
        elif choice == "2":
            handle_recent_prices(prices)
        elif choice == "3":
            handle_best_trade(prices)
        elif choice == "4":
            handle_benchmark()
        elif choice == "5":
            print("Đã thoát chương trình.")
            break
        else:
            print("Lựa chọn không hợp lệ. Vui lòng chọn từ 1 đến 5.")


if __name__ == "__main__":
    main()