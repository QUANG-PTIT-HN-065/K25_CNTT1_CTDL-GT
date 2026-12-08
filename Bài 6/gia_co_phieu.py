"""Module xử lý nghiệp vụ phân tích chuỗi giá đóng cửa SSI iBoard."""

import sys
import timeit


def make_prices():
    """Trả về danh sách giá đóng cửa 10 phiên mẫu của mã FPT."""
    return [
        98000,
        99500,
        97000,
        95400,
        98200,
        100100,
        99000,
        102800,
        101900,
        103500,
    ]


def format_vnd(amount):
    """Định dạng số nguyên thành chuỗi tiền tệ ngăn cách dấu chấm kèm 'đ'."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_price(prices, new_price):
    """Thêm giá đóng cửa của phiên mới vào cuối danh sách."""
    prices.append(new_price)
    return len(prices)


def get_recent_prices(prices, k):
    """Lấy tối đa k phiên gần nhất và tính giá trung bình làm tròn xuống.

    Trả về tuple (danh_sach_k_phien, gia_trung_binh).
    """
    if not prices:
        return [], 0
    recent = prices[-k:] if k < len(prices) else prices[:]
    avg_price = sum(recent) // len(recent)
    return recent, avg_price


def best_trade(prices):
    """Tìm cặp (phiên mua, phiên bán) cho lợi nhuận cao nhất trong một lượt duyệt.

    Ưu tiên phiên bán sớm nhất, sau đó đến phiên mua sớm nhất nếu cùng mức lãi.
    Trả về tuple (phien_mua_1_based, phien_ban_1_based, lai) hoặc None nếu không có lãi.
    """
    total_sessions = len(prices)
    if total_sessions < 2:
        return None

    min_idx = 0
    best_profit = 0
    best_buy_idx = -1
    best_sell_idx = -1

    for current_idx in range(1, total_sessions):
        current_price = prices[current_idx]
        profit = current_price - prices[min_idx]

        # Dùng '>' nghiêm ngặt để giữ phiên bán sớm nhất khi bằng lãi
        if profit > best_profit:
            best_profit = profit
            best_buy_idx = min_idx
            best_sell_idx = current_idx

        # Dùng '<' nghiêm ngặt để giữ phiên mua sớm nhất khi bằng giá đáy
        if current_price < prices[min_idx]:
            min_idx = current_idx

    if best_profit <= 0:
        return None

    return best_buy_idx + 1, best_sell_idx + 1, best_profit


def benchmark(sizes=(50000, 100000, 200000), repeats=5):
    """Đo thời gian thực thi best_trade (ms) và sys.getsizeof của list giá."""
    results = []
    for size in sizes:
        # Tạo dữ liệu giả lập deterministic có dao động giá
        sample_prices = [50000 + (i * 17) % 50000 for i in range(size)]
        elapsed_sec = timeit.timeit(lambda: best_trade(sample_prices), number=repeats)
        avg_ms = (elapsed_sec / repeats) * 1000
        mem_bytes = sys.getsizeof(sample_prices)
        results.append((size, avg_ms, mem_bytes))
    return results  