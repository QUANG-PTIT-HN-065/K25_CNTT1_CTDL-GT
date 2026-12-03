"""Module tính số cách chọn hộp quà và thông báo xác suất - Ví MoMo."""


def choose_count_v1(n, k):
    """Đếm số cách chọn k hộp trong n hộp bằng Quy hoạch động mảng 1 chiều.

    Ý tưởng:
    - Sử dụng hệ thức Pascal C(i, j) = C(i - 1, j - 1) + C(i - 1, j) trên mảng
      1 chiều dp[0..k], cập nhật ngược từ phải sang trái để giữ nguyên dữ liệu
      hàng trước đó và tránh mọi lời gọi đệ quy hay phép chia số thực.
    - Tận dụng tính đối xứng C(n, k) = C(n, n - k) để giảm kích thước mảng.

    Độ phức tạp:
    - Thời gian: O(n * min(k, n - k))
    - Bộ nhớ phụ: O(min(k, n - k))
    """
    if k < 0 or k > n:
        return 0
    if k == 0 or k == n:
        return 1

    # Tối ưu số cột cần tính dựa trên tính đối xứng tổ hợp
    target_k = k if k <= n - k else n - k
    dp = [0] * (target_k + 1)
    dp[0] = 1

    for i in range(1, n + 1):
        upper_j = i if i < target_k else target_k
        for j in range(upper_j, 0, -1):
            dp[j] = dp[j] + dp[j - 1]

    return dp[target_k]


def choose_count_v2(n, k):
    """Đếm số cách chọn k hộp trong n hộp bằng công thức nhân tích lũy & chia nguyên.

    Ý tưởng:
    - Rút gọn k = min(k, n - k), sau đó tính tuần tự C(n, k) bằng vòng lặp i từ 1 đến k:
      result = (result * (n - k + i)) // i.
    - Tích của i số nguyên liên tiếp luôn chia hết cho i! nên phép chia lấy nguyên '//'
      luôn cho kết quả chính xác tuyệt đối trên số nguyên lớn mà không qua số thực.

    Độ phức tạp:
    - Thời gian: O(min(k, n - k))
    - Bộ nhớ phụ: O(1)
    """
    if k < 0 or k > n:
        return 0
    if k == 0 or k == n:
        return 1

    target_k = k if k <= n - k else n - k
    result = 1

    for i in range(1, target_k + 1):
        result = (result * (n - target_k + i)) // i

    return result


def prize_message(n, k):
    """Trả về thông báo số cách chọn k ô trong n ô bằng giải pháp tối ưu choose_count_v2.

    Ý tưởng:
    - Kiểm tra điều kiện hợp lệ của trò chơi (n <= 0 hoặc k <= 0) trước.
    - Kiểm tra trường hợp thiếu ô (k > n).
    - Trường hợp hợp lệ gọi choose_count_v2(n, k) để lấy số cách chọn chính xác.

    Độ phức tạp:
    - Thời gian: O(min(k, n - k))
    - Bộ nhớ phụ: O(1)
    """
    if isinstance(n, bool) or isinstance(k, bool) or not isinstance(n, int) or not isinstance(k, int):
        return "Dữ liệu trò chơi không hợp lệ."

    if n <= 0 or k <= 0:
        return "Dữ liệu trò chơi không hợp lệ."

    if k > n:
        return f"Không đủ ô: cần chọn {k} ô nhưng chỉ có {n} ô."

    ways = choose_count_v2(n, k)
    return f"Có {ways} cách chọn {k} ô trong {n} ô."


if __name__ == "__main__":
    print(prize_message(5, 2))
    print(prize_message(10, 10))
    print(prize_message(4, 6))
    print(prize_message(0, 2))
    print(prize_message(40, 20))
    print(prize_message(60, 30))