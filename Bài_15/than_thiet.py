def loyal_customers(buyers, min_orders):
    """Trả về list mã khách có từ min_orders đơn trở lên, xếp tăng dần theo mã.
    Giữ cách đếm bằng count(), không làm thay đổi list buyers đầu vào.
    """
    if not buyers:
        return []

    # Tạo bản sao đã chuẩn hóa (xóa khoảng trắng hai đầu, viết hoa) -> giữ nguyên buyers gốc
    cleaned = [b.strip().upper() for b in buyers]
    result = []

    for b in cleaned:
        # Sửa điều kiện thành >= min_orders và tránh thêm trùng lặp
        if cleaned.count(b) >= min_orders and b not in result:
            result.append(b)

    # Sắp xếp kết quả tăng dần theo mã khách
    return sorted(result)


def loyal_customers_fast(buyers, min_orders):
    """Giải pháp tối ưu O(n log n): sắp xếp danh sách đã chuẩn hóa rồi đếm cụm liền kề.
    Không sử dụng set, dict hay collections; không làm thay đổi list buyers đầu vào.
    """
    if not buyers:
        return []

    # Sắp xếp các mã khách đã chuẩn hóa -> các đơn cùng khách nằm cạnh nhau, bộ nhớ phụ O(n)
    cleaned = sorted(b.strip().upper() for b in buyers)
    result = []
    count = 1

    # Duyệt tuyến tính một lần qua danh sách đã sắp xếp -> O(n)
    for i in range(1, len(cleaned)):
        if cleaned[i] == cleaned[i - 1]:
            count += 1
        else:
            if count >= min_orders:
                result.append(cleaned[i - 1])
            count = 1

    # Kiểm tra cụm khách hàng cuối cùng
    if count >= min_orders:
        result.append(cleaned[-1])

    return result


if __name__ == "__main__":
    sample = ["KH01", "KH02", "KH01", "KH03", "KH01"]
    print("Danh sách đơn:", sample)
    print("Khách có từ 2 đơn:", loyal_customers_fast(sample, 2))