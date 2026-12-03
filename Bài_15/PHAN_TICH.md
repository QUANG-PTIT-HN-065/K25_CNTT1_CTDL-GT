# PHÂN TÍCH VÀ THIẾT KẾ GIẢI PHÁP: ĐẾM SỐ CÁCH CHỌN HỘP QUÀ MOMO ($C(n, k)$)

## 1. Phân tích Input / Output & Edge Cases (Bẫy dữ liệu)

### 1.1. Hai hàm đếm: `choose_count_v1(n, k)` và `choose_count_v2(n, k)`
* **Input:** `n` (`int` — tổng số hộp), `k` (`int` — số hộp người chơi chọn).
* **Output:** `int` — số tổ hợp chập $k$ của $n$ phần tử $\binom{n}{k}$.
* **Trường hợp thường:** $0 < k < n$ (ví dụ: $n = 5, k = 2 \rightarrow 10$).
* **Xử lý bẫy:**
  * *Bẫy 1 (Chọn hết hoặc không chọn):* $k == 0$ hoặc $k == n$ (với $n \ge 0$) $\rightarrow$ trả về `1`.
  * *Bẫy 2 ($k$ ngoài khoảng):* $k < 0$ hoặc $k > n$ (hoặc $n < 0$) $\rightarrow$ trả về `0`.
  * *Bẫy 4 (Kết quả rất lớn):* $n = 300, k = 150$ tạo ra số nguyên 89 chữ số (`93759702772808023750016164935948270805116220526273923996215200253602678079564546461797632`). Chỉ dùng phép cộng/nhân/chia lấy nguyên (`//`) trên kiểu `int` vô hạn độ chính xác của Python, tuyệt đối không dùng phép chia thực (`/`) để tránh tràn hoặc sai số làm tròn IEEE 754.
  * *Bẫy 5 (Bản đồ lớn):* $n = 40, k = 20$ và $n = 300, k = 150$ hoàn thành tức thì dưới $2$ giây, không gặp `RecursionError`.

### 1.2. Hàm thông báo: `prize_message(n, k)`
* **Input:** `n` (`int`), `k` (`int`).
* **Output:** `str` — một trong ba mẫu thông báo chính xác từng ký tự:
  1. *Bẫy 3 (Dữ liệu trò chơi sai):* Nếu `n <= 0` hoặc `k <= 0` $\rightarrow$ trả về `"Dữ liệu trò chơi không hợp lệ."`.
  2. *Bẫy 2 (Thiếu ô khi $k > n$):* Nếu $n > 0, k > 0$ nhưng $k > n$ $\rightarrow$ trả về `f"Không đủ ô: cần chọn {k} ô nhưng chỉ có {n} ô."`.
  3. *Trường hợp hợp lệ ($1 \le k \le n$):* Gọi giải pháp đã chọn (`choose_count_v2(n, k)`) $\rightarrow$ trả về `f"Có {ways} cách chọn {k} ô trong {n} ô."`.

---

## 2. Đề xuất hai giải pháp đếm số cách chọn

### Giải pháp 1 (`choose_count_v1`): Quy hoạch động mảng 1 chiều (Tam giác Pascal tối ưu bộ nhớ)
* **Ý tưởng (2–3 câu):** Dựa trên hệ thức Pascal $\binom{i}{j} = \binom{i-1}{j-1} + \binom{i-1}{j}$, ta duy trì một mảng một chiều `dp` độ dài $k + 1$ đại diện cho hàng hiện tại của tam giác Pascal. Ở mỗi bước tăng tổng số hộp $i$ từ $1$ đến $n$, ta cập nhật ngược `dp[j] = dp[j] + dp[j - 1]` từ phải sang trái để không ghi đè giá trị của hàng trước đó. Cách làm này dùng vòng lặp thuần túy, chỉ thực hiện phép cộng số nguyên nên không bao giờ gặp `RecursionError` hay sai số số thực.
* **Minh họa trên ví dụ ($n = 5, k = 2$):**
  * Khởi tạo `dp = [1, 0, 0]` (ứng với hàng $i = 0$).
  * $i = 1$: `dp[1] = 0 + 1 = 1` $\rightarrow$ `[1, 1, 0]`.
  * $i = 2$: `dp[2] = 0 + 1 = 1`; `dp[1] = 1 + 1 = 2` $\rightarrow$ `[1, 2, 1]`.
  * $i = 3$: `dp[2] = 1 + 2 = 3`; `dp[1] = 1 + 2 = 3` $\rightarrow$ `[1, 3, 3]`.
  * $i = 4$: `dp[2] = 3 + 3 = 6`; `dp[1] = 1 + 3 = 4` $\rightarrow$ `[1, 4, 6]`.
  * $i = 5$: `dp[2] = 6 + 4 = 10`; `dp[1] = 1 + 4 = 5` $\rightarrow$ `[1, 5, 10]`. Kết quả là `dp[2] = 10`.
* **Mã giả:**
  ```text
  HÀM choose_count_v1(n, k):
      NẾU k < 0 HOẶC k > n: TRẢ VỀ 0
      NẾU k == 0 HOẶC k == n: TRẢ VỀ 1
      k = min(k, n - k)
      dp = mảng gồm (k + 1) phần tử: [1, 0, ..., 0]
      CHO i TỪ 1 ĐẾN n:
          CHO j TỪ min(i, k) GIẢM VỀ 1:
              dp[j] = dp[j] + dp[j - 1]
      TRẢ VỀ dp[k]