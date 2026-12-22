# Phân tích lỗi: chọn cách xếp

## 1. Chạy tay count_out_of_order

Chạy tay mã cũ trên list `[75, 99, 99, 129, 149]` (`len(prices) = 5`):

| k | Cặp | Kết quả so sánh |
|---|---|---|
| 0 | `(75, 99)` | `75 >= 99` → False (`count = 0`) |
| 1 | `(99, 99)` | `99 >= 99` → True (`count = 1`) |
| 2 | `(99, 129)` | `99 >= 129` → False (`count = 1`) |
| 3 | `(129, 149)` | `129 >= 149` → False (`count = 1`) |
| 4 | `(149, prices[5])` | **Lỗi `IndexError: list index out of range`** |

- Lỗi xảy ra ở **`k = 4`** (phần tử cuối cùng của list), vì `range(len(prices))` chạy tới `n - 1` khiến `prices[k + 1]` truy cập vào chỉ số `5` không tồn tại.

## 2. Lỗi với giá bằng nhau

Nếu chỉ sửa phạm vi vòng lặp thành `range(len(prices) - 1)` nhưng giữ nguyên `>=`:
- Trên list `[75, 99, 99, 129, 149]`, cặp `(99, 99)` tại `k = 1` vẫn bị đếm là lệch → đếm được **`1` cặp lệch**.
- `choose_algorithm` sẽ trả về gợi ý: **`Gần xếp xong: Insertion sort`** (sai, đáng lẽ phải là `Đã xếp: không cần xếp`).
- Dòng gây lỗi: `if prices[k] >= prices[k + 1]:` (phải sửa thành `>`).

## 3. Lỗi với list một phần tử

Với list `[120]`:
- `bad = 0` (vì `range(1 - 1) = range(0)` không lặp lần nào).
- `len(prices) - 1 = 1 - 1 = 0`.
- `choose_algorithm` trả về `"Xếp ngược: đảo list"` vì nhánh `if bad == len(prices) - 1:` được kiểm tra **trước** `if bad == 0:`, mà `0 == 0` là True nên hàm thoát sớm ở nhánh "đảo list".
- **Cách sửa không thêm trường hợp riêng:** Đảo thứ tự xét, đưa `if bad == 0:` lên **trước** `if bad == len(prices) - 1:`. Khi đó cả `[]` (`bad = 0`, `len - 1 = -1`) và `[120]` (`bad = 0`, `len - 1 = 0`) đều rơi vào nhánh `Đã xếp: không cần xếp`.

## 4. Danh sách lỗi và dữ liệu làm lộ

Tổng cộng có **3 lỗi**:

| Lỗi | Dòng | Dữ liệu làm lộ |
|---|---|---|
| Duyệt quá phạm vi (`range(len(prices))` thay vì `range(len(prices) - 1)`) gây `IndexError` | `for k in range(len(prices)):` | `[120]` (list 1 phần tử; list có ≥ 1 phần tử đều lộ) |
| Dùng sai toán tử so sánh `>=` thay vì `>` làm đếm cả cặp bằng nhau | `if prices[k] >= prices[k + 1]:` | `[5, 5]` (hoặc `[10, 10]`) |
| Sai thứ tự nhánh `if` (`bad == len(prices) - 1` đứng trước `bad == 0`) | `if bad == len(prices) - 1:` | `[120]` (list 1 phần tử) |

## 5. List xếp ngược

- List xếp ngược (giảm dần nghiêm ngặt) có $n$ phần tử thì có **$n - 1$ cặp lệch** (mọi cặp kề nhau đều thỏa `prices[k] > prices[k + 1]`).
- **Vì sao chỉ cần đảo list thay vì Bubble sort:**
  - Đảo list (`prices.reverse()` hoặc `prices[::-1]`) chỉ mất $O(n)$ bước hoán đổi ($\lfloor n/2 \rfloor$ lần đổi chỗ, **0 phép so sánh**).
  - Bubble sort phải duyệt và so sánh từng cặp: số phép so sánh là $\frac{n(n - 1)}{2}$.
  - Với $n = 1.000$: Bubble sort tốn $\frac{1000 \times 999}{2} = \mathbf{499.500}$ phép so sánh (và cũng ngần ấy lần đổi chỗ), chậm hơn rất nhiều so với việc đảo trực tiếp 500 cặp.

## 6. Chi phí đo trước

- Chi phí của `count_out_of_order(prices)` là đúng **$n - 1$ phép so sánh** (tức $O(n)$), với list rỗng hoặc 1 phần tử là 0 phép so sánh.
- Insertion sort trên list gần xếp xong tốn khoảng $O(n)$ phép so sánh.
- **Đánh giá:** Việc "đo trước" là **rất đáng** vì chi phí tuyến tính $n - 1$ rất nhỏ, nhưng giúp tránh được chi phí $O(n^2)$ trên list xếp ngược (chỉ cần đảo list $O(n)$), bỏ qua hoàn toàn việc xếp nếu list đã có thứ tự, và chuyển sang `sorted()` ($O(n \log n)$) nếu list xáo trộn.

## 7. Một cặp lệch mà vẫn tốn nhiều

- Ví dụ list có **1 cặp lệch** với $n = 6$ (phần tử nhỏ nhất đứng cuối): `[20, 30, 40, 50, 60, 10]`.
  - Chỉ có 1 cặp kề nhau lệch là `(60, 10)`.
- Số phép so sánh của Insertion sort trên list này:
  - Các phần tử `30, 40, 50, 60`: mỗi phần tử so sánh **1** lần → $4$ phép so sánh.
  - Phần tử cuối `10`: phải so sánh lần lượt với cả 5 phần tử trước (`60, 50, 40, 30, 20`) → $5$ phép so sánh.
  - Tổng cộng: $1 + 1 + 1 + 1 + 5 = \mathbf{9}$ phép so sánh (trong trường hợp tổng quát với $n$ phần tử là $2(n - 1) - 1 = 2n - 3$).

## 8. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả sau khi sửa |
|---|---|---|
| `[]` | `0 \| Đã xếp: không cần xếp` | `0 \| Đã xếp: không cần xếp` |
| `[120]` | `0 \| Đã xếp: không cần xếp` | `0 \| Đã xếp: không cần xếp` |
| `[20, 20]` | `0 \| Đã xếp: không cần xếp` | `0 \| Đã xếp: không cần xếp` |
| `[20, 10]` | `1 \| Xếp ngược: đảo list` | `1 \| Xếp ngược: đảo list` |
| `[75, 99, 99, 129, 149]` | `0 \| Đã xếp: không cần xếp` | `0 \| Đã xếp: không cần xếp` |
| `[259, 99, 389, 149, 459, 129]` | `3 \| Xáo trộn: sorted()` | `3 \| Xáo trộn: sorted()` |