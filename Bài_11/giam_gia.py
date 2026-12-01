def discounted_price(price, percent):
    # Kiểm tra phần trăm giảm hợp lệ (từ 1 đến 90)
    if not (1 <= percent <= 90):
        raise ValueError("Phần trăm giảm phải từ 1 đến 90.")
    
    # Tính giá sau giảm và làm tròn xuống đến nghìn đồng bằng phép chia nguyên
    raw_discounted = price * (100 - percent) // 100
    rounded = (raw_discounted // 1000) * 1000
    
    # Áp dụng mức giá sàn tối thiểu 1.000đ
    return max(1000, rounded)


def apply_discount_in_place(prices, percent):
    # Ghi giá sau giảm trực tiếp lên list gốc (bộ nhớ phụ O(1), không tạo list mới)
    for i in range(len(prices)):
        prices[i] = discounted_price(prices[i], percent)
    return None


def discounted_copy(prices, percent):
    # Tạo và trả về list mới chứa giá sau giảm, giữ nguyên list gốc (bộ nhớ phụ O(n))
    return [discounted_price(p, percent) for p in prices]


def total_after_discount(prices, percent):
    # Cộng dồn trực tiếp bằng generator expression để không tạo list phụ (bộ nhớ phụ O(1))
    return sum(discounted_price(p, percent) for p in prices)


if __name__ == "__main__":
    print("Giá 259.000đ giảm 15%:", discounted_price(259000, 15))
    prices = [259000, 99000, 1490000, 1500]
    preview = discounted_copy(prices, 15)
    print("Xem trước:", preview, "| giá gốc:", prices)
    print("Tổng nếu mua mỗi món một cái:", total_after_discount(prices, 15))
    ret = apply_discount_in_place(prices, 15)
    print("Áp dụng tại chỗ trả về:", ret)
    print("Giá sau khi áp dụng:", prices)
    print("Gian hàng trống:", discounted_copy([], 15), total_after_discount([], 15))
    try:
        discounted_price(100000, 95)
    except ValueError as e:
        print("Giảm 95%:", e)