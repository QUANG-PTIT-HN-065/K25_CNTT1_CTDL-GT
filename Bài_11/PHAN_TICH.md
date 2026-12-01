## 1. Phân tích Input / Output & Xử lý Edge Cases

* **`discounted_price(price, percent)`**
  * **Input:** `price` (`int`), `percent` (`int`).
  * **Output:** `int` — giá sau giảm đã làm tròn xuống nghìn đồng (tối thiểu `1000`).
  * **Xử lý bẫy:**
    * *Bẫy 1 (`percent < 1` hoặc `percent > 90`):* Ném `ValueError("Phần trăm giảm phải từ 1 đến 90.")`.
    * *Bẫy 2 (Làm tròn xuống):* `99000` giảm `15%` $\rightarrow$ `84150` $\rightarrow$ `84000`.
    * *Bẫy 3 (Giá sàn):* `1500` giảm `15%` $\rightarrow$ `1275` $\rightarrow$ `1000`; nếu tính ra `< 1000` (ví dụ `0`) thì nâng lên `1000`.

* **`apply_discount_in_place(prices, percent)`**
  * **Input:** `prices` (`list[int]`), `percent` (`int`).
  * **Output:** `None` (ghi đè trực tiếp giá mới lên `prices`).
  * **Xử lý bẫy:** *Bẫy 1* ném `ValueError`; *Bẫy 5* trả về `None` và chạy bình thường với `prices = []`.

* **`discounted_copy(prices, percent)`**
  * **Input:** `prices` (`list[int]`), `percent` (`int`).
  * **Output:** `list[int]` — danh sách mới chứa giá sau giảm theo đúng thứ tự.
  * **Xử lý bẫy:** *Bẫy 4* tạo list mới hoàn toàn, giữ nguyên `prices` gốc; *Bẫy 5* trả về `[]` nếu `prices = []`.

* **`total_after_discount(prices, percent)`**
  * **Input:** `prices` (`list[int]`), `percent` (`int`).
  * **Output:** `int` — tổng tiền sau giảm của toàn bộ sản phẩm.
  * **Xử lý bẫy:** *Bẫy 5* trả về `0` nếu `prices = []`; không tạo list phụ.

---

## 2. Công thức làm tròn xuống đến nghìn đồng (Số nguyên)

* **Công thức:**
  ```python
  raw = price * (100 - percent) // 100
  rounded = (raw // 1000) * 1000
  final_price = max(1000, rounded)
  ```
  *(Hoặc viết gộp số nguyên: `max(1000, (price * (100 - percent) // 100000) * 1000)`)*

* **Kiểm tra với mức giảm `15%` (`100 - 15 = 85`):**
  * **`259.000đ`:** `259000 * 85 // 100 = 220150` $\rightarrow$ `(220150 // 1000) * 1000 = 220000` $\rightarrow$ `max(1000, 220000) = 220000` (Đúng).
  * **`99.000đ`:** `99000 * 85 // 100 = 84150` $\rightarrow$ `(84150 // 1000) * 1000 = 84000` $\rightarrow$ `max(1000, 84000) = 84000` (Đúng).
  * **`1.500đ`:** `1500 * 85 // 100 = 1275` $\rightarrow$ `(1275 // 1000) * 1000 = 1000` $\rightarrow$ `max(1000, 1000) = 1000` (Đúng).

---

## 3. Sơ đồ vùng nhớ sau khi gọi các hàm

* **`apply_discount_in_place(prices, 15)`** $\rightarrow$ Có **1 list** trong bộ nhớ (bị sửa trực tiếp):
  ```text
  prices ──────► [220000, 84000, 1266000, 1000]  (list gốc đã cập nhật)
  ```

* **`preview = discounted_copy(prices, 15)`** $\rightarrow$ Có **2 list** độc lập trong bộ nhớ:
  ```text
  prices ──────► [259000, 99000, 1490000, 1500]  (list gốc giữ nguyên)
  preview ─────► [220000, 84000, 1266000, 1000]  (list mới tạo)
  ```

* **`total = total_after_discount(prices, 15)`** $\rightarrow$ Có **1 list** gốc và **1 biến số nguyên**:
  ```text
  prices ──────► [259000, 99000, 1490000, 1500]  (list gốc giữ nguyên)
  total  ──────► 1571000                         (số nguyên int)
  ```

---

## 4. Phân tích kiểm tra `percent` và tính toàn vẹn dữ liệu

* **Số lần kiểm tra trong `discounted_copy` với `200.000` sản phẩm:**
  Phép kiểm tra `percent` chạy **`200.000` lần** (mỗi lần gọi `discounted_price` ở từng vòng lặp).
* **Có làm đổi Big-O không?**
  **Không.** Mỗi lần kiểm tra chỉ mất $O(1)$, lặp $n$ lần tốn $n \times O(1) = O(n)$, không làm thay đổi độ phức tạp thời gian tổng thể $O(n)$.
* **Nếu `percent` sai, `apply_discount_in_place` có để lại list bị giảm giá một nửa không?**
  **Không.** Vì `discounted_price` kiểm tra `percent` ở ngay đầu hàm trước khi tính toán. Ngay tại phần tử đầu tiên (`i = 0`), hàm đã ném ngoại lệ `ValueError` và thoát khỏi vòng lặp trước khi kịp ghi đè lên `prices[0]`, do đó toàn bộ list `prices` được giữ nguyên vẹn. *(Lưu ý: nếu `prices = []` thì cần kiểm tra `percent` thêm ở đầu hàm để đảm bảo gian hàng trống cũng báo lỗi khi `percent` sai).*

---

## 5. Độ phức tạp thuật toán & Tối ưu bộ nhớ

| Hàm | Thời gian (Big-O) | Bộ nhớ phụ (Big-O) | Giải thích |
| :--- | :--- | :--- | :--- |
| `discounted_price(price, percent)` | $O(1)$ | $O(1)$ | Chỉ thực hiện phép toán số học đơn giản. |
| `apply_discount_in_place(prices, percent)` | $O(n)$ | $O(1)$ | Duyệt và ghi đè trực tiếp trên `prices`, không tạo list mới. |
| `discounted_copy(prices, percent)` | $O(n)$ | $O(n)$ | Duyệt $n$ phần tử và cấp phát một list mới gồm $n$ phần tử. |
| `total_after_discount(prices, percent)` | $O(n)$ | $O(1)$ | Cộng dồn vào biến đơn `total`, không tạo list mới. |

* **Với gian hàng `200.000` sản phẩm, hàm nào tạo thêm `200.000` phần tử?**
  Chỉ có hàm **`discounted_copy(prices, percent)`**.
* **Vì sao màn hình "Áp dụng" không dùng lại `discounted_copy` rồi gán đè (`prices[:] = discounted_copy(...)`)?**
  1. **Tốn gấp đôi bộ nhớ ($O(n)$):** `discounted_copy` phải cấp phát thêm một list mới chứa hàng trăm nghìn phần tử trong RAM rồi mới chép ngược lại, gây lãng phí bộ nhớ lớn so với sửa tại chỗ $O(1)$.
  2. **Tốn thêm thời gian sao chép:** Phải duyệt mảng 2 lần (1 lần tạo bản sao, 1 lần gán đè) thay vì 1 lần duy nhất.