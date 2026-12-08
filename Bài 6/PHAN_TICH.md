# PHÂN TÍCH VÀ THIẾT KẾ — SSI PRICE LAB CLI

## 1. Phân tích Input / Output & Edge Cases (Bẫy dữ liệu)

Dữ liệu là một `list` các số nguyên dương `prices` biểu diễn giá đóng cửa (đồng) qua các phiên, đánh số từ phiên `1` đến phiên `n` khi hiển thị cho người dùng (tương ứng chỉ số mảng `0` đến `n - 1`).

### Chức năng 1: Thêm giá phiên mới
* **Input:** Chuỗi nhập từ bàn phím cho giá đóng cửa.
* **Kiểm tra hợp lệ (Bẫy 5):** Phải chuyển đổi được sang số nguyên `int` và nằm trong đoạn `[1000, 10000000]`.
* **Output:** Thêm giá mới vào cuối `prices` và in `Đã thêm phiên <n>.` (với `n = len(prices)`). Nếu nhập sai, in thông báo lỗi và quay lại menu chính.

### Chức năng 2: Xem `k` phiên gần nhất
* **Input:** Chuỗi nhập từ bàn phím cho số phiên `k`.
* **Kiểm tra hợp lệ (Bẫy 5):** `k` phải là số nguyên dương (`k >= 1`).
* **Xử lý & Bẫy 3:**
  * Nếu `prices` rỗng: In thông báo danh sách giá trống.
  * Nếu `k > len(prices)`: Cắt toàn bộ danh sách (`recent = prices[:]`, cập nhật `actual_k = len(recent)`).
  * Ngược lại: Lấy `k` phần tử cuối (`recent = prices[-k:]`).
  * Tính trung bình cộng làm tròn xuống bằng phép chia nguyên: `avg = sum(recent) // len(recent)`.
* **Output:**
  * Dòng 1: Các mức giá định dạng dấu chấm phân cách hàng nghìn kèm chữ `đ`, cách nhau bởi `, ` (ví dụ: `102.800đ, 101.900đ, 103.500đ`).
  * Dòng 2: `Trung bình <actual_k> phiên: <avg>đ`.

### Chức năng 3: Thời điểm mua bán tốt nhất trong quá khứ (`best_trade`)
* **Input:** Danh sách `prices`.
* **Xử lý (Một lượt duyệt, $O(N)$ thời gian, $O(1)$ bộ nhớ phụ):**
  * Duyệt `i` từ `1` đến `n - 1`, luôn duy trì `min_idx` (chỉ số có giá thấp nhất từ `0` đến `i - 1`).
  * Tính `profit = prices[i] - prices[min_idx]`.
  * **Bẫy 1 (Bán sau mua):** Vì `min_idx < i`, điểm bán luôn nằm sau điểm mua. Nếu giá giảm dần, `profit <= 0`, không cập nhật kết quả.
  * **Bẫy 2 (Cùng lãi — ưu tiên bán sớm nhất, rồi mua sớm nhất):**
    * Chỉ cập nhật `best_profit`, `buy_idx`, `sell_idx` khi `profit > best_profit` (dấu `>` nghiêm ngặt). Khi gặp mức lãi bằng `best_profit` ở phiên `i` về sau, ta bỏ qua nên tự động giữ được phiên bán sớm nhất.
    * Chỉ cập nhật `min_idx = i` khi `prices[i] < prices[min_idx]` (dấu `<` nghiêm ngặt). Khi gặp giá đáy bằng nhau ở phiên sau, ta giữ nguyên `min_idx` đầu tiên nên tự động giữ được phiên mua sớm nhất.
* **Output & Bẫy 3:**
  * Nếu `len(prices) < 2` hoặc `best_profit <= 0`: Trả về `None` $\rightarrow$ in `Không có cách mua bán nào có lãi.`
  * Ngược lại: Trả về `(buy_idx + 1, sell_idx + 1, best_profit)` $\rightarrow$ in `Mua phiên <a>, bán phiên <b>: lãi <tiền>đ mỗi cổ phiếu.`

### Chức năng 4: Đo hiệu năng (`benchmark`)
* **Input:** Các kích thước mảng `n = 50.000`, `100.000`, `200.000`.
* **Output:** Bảng đo thời gian thực thi (ms) bằng `timeit`, hệ số tăng so với bước trước `(x2.0)` và dung lượng bộ nhớ của đối tượng `list` bằng `sys.getsizeof(data)`.

---

## 2. So sánh thuật toán & Chạy tay `best_trade`

### So sánh cách thử mọi cặp vs Cách một lượt duyệt

| Tiêu chí | Thử mọi cặp $(i, j)$ với $0 \le i < j < n$ | Một lượt duyệt (One-pass Greedy) |
| :--- | :--- | :--- |
| **Số phép so sánh theo $n$** | $\frac{n(n - 1)}{2}$ phép tính hiệu và so sánh | $2(n - 1)$ phép so sánh mỗi vòng lặp |
| **Độ phức tạp thời gian** | **$O(n^2)$** | **$O(n)$** |
| **Bộ nhớ phụ trợ** | $O(1)$ | $O(1)$ |
| **Ước tính với $n = 500.000$** | $\approx 1,25 \times 10^{11}$ phép toán $\rightarrow$ mất khoảng **15 – 40 phút** (treo chương trình). | $\approx 10^6$ phép toán $\rightarrow$ chạy trong khoảng **0,03 – 0,05 giây** (đạt Bẫy 4 < 1s). |

### Chạy tay `best_trade` trên 10 phiên mẫu
Dựa trên màn hình mẫu (`Mua phiên 4, bán phiên 10: lãi 8.100đ`, 3 phiên cuối là `102.800, 101.900, 103.500`), bộ 10 phiên mẫu có đáy tại phiên 4 (`95.400đ`) và đỉnh tại phiên 10 (`103.500đ`):
`prices = [98000, 99500, 97000, 95400, 98200, 100100, 99000, 102800, 101900, 103500]`

| Phiên (`i + 1`) | Giá đóng cửa | Phiên thấp nhất đến `i` (`min_idx + 1`) | Giá thấp nhất | Lãi nếu bán tại phiên này | Lãi tốt nhất (`best_profit`) | Cặp `(mua, bán)` tốt nhất |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1** | 98.000 | 1 | 98.000 | — | 0 | `None` |
| **2** | 99.500 | 1 | 98.000 | 1.500 | **1.500** | (1, 2) |
| **3** | 97.000 | **3** | 97.000 | -1.000 | 1.500 | (1, 2) |
| **4** | 95.400 | **4** | 95.400 | -1.600 | 1.500 | (1, 2) |
| **5** | 98.200 | 4 | 95.400 | 2.800 | **2.800** | (4, 5) |
| **6** | 100.100 | 4 | 95.400 | 4.700 | **4.700** | (4, 6) |
| **7** | 99.000 | 4 | 95.400 | 3.600 | 4.700 | (4, 6) |
| **8** | 102.800 | 4 | 95.400 | 7.400 | **7.400** | (4, 8) |
| **9** | 101.900 | 4 | 95.400 | 6.500 | 7.400 | (4, 8) |
| **10** | 103.500 | 4 | 95.400 | 8.100 | **8.100** | **(4, 10)** |

---

## 3. Phân tích số đo hiệu năng Chức năng 4

| `n` | `best_trade (ms)` | Hệ số tăng thời gian | `getsizeof list giá (byte)` | Hệ số tăng bộ nhớ |
| :---: | :---: | :---: | :---: | :---: |
| `50000` | ~3.74 | — | `444376` | — |
| `100000` | ~7.56 | `x2.0` | `800984` | `~x1.80` |
| `200000` | ~14.96 | `x2.0` | `1624056` | `~x2.03` |

1. **Tốc độ tăng khi `n` gấp đôi:** Thời gian chạy tăng xấp xỉ **2.0 lần**, chứng minh thực nghiệm độ phức tạp tuyến tính $O(n)$. Dung lượng `list` cũng tăng xấp xỉ **2.0 lần** (sai lệch nhẹ do cơ chế cấp phát dư *over-allocation* của mảng động CPython).
2. **`sys.getsizeof(list)` có tính bộ nhớ của các số nguyên bên trong không?**
   * **Không.** Trong Python, `list` là một mảng chứa các **con trỏ (references)** 8-byte (trên kiến trúc 64-bit) trỏ tới các đối tượng `int` nằm rải rác trên vùng nhớ Heap.
   * `sys.getsizeof(prices)` chỉ trả về kích thước phần header của cấu trúc `PyListObject` (56 bytes) cộng với mảng con trỏ (`8 bytes * capacity`), **không** bao gồm 28 bytes của mỗi đối tượng `int` thực sự bên trong.