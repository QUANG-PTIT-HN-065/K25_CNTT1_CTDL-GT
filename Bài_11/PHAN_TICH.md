# PHÂN TÍCH VÀ THIẾT KẾ GIẢI PHÁP: ĐỌC SỐ TIỀN CHIA NHÓM MOMO

## 1. Phân tích Input / Output & Edge Cases

### 1.1. Hàm `digits_value(digits)`
* **Input:** `digits` (`str`) — chuỗi ký tự cần chuyển đổi thành số nguyên.
* **Output:** `int` (giá trị số nguyên không âm) nếu hợp lệ, hoặc `None` nếu không hợp lệ.
* **Trường hợp thường:**
  * `"2024"` $\rightarrow$ `2024`
  * `"007"` $\rightarrow$ `7`
  * `"0"` $\rightarrow$ `0`
* **Xử lý bẫy:**
  * *Bẫy 4 (Chuỗi rỗng):* `""` $\rightarrow$ `None`.
  * *Bẫy 3 (Ký tự lạ):* `"12a"`, `"-5"`, `"5,000"`, `"1.000"` $\rightarrow$ `None` (vì chứa ký tự không nằm trong `"0123456789"`).

### 1.2. Hàm `parse_amount(text)`
* **Input:** `text` (`str`) — chuỗi số tiền người dùng nhập.
* **Output:** `int` (số tiền nguyên không âm) nếu hợp lệ, hoặc `None` nếu sai định dạng.
* **Trường hợp thường:**
  * `"50000"` $\rightarrow$ `50000`
  * `"1.234.567đ"` $\rightarrow$ `1234567`
* **Xử lý bẫy:**
  * *Bẫy 1 (Chữ `đ` và khoảng trắng):* `" 20.000 đ "` $\rightarrow$ `20000`; `"đ"` hoặc `"  đ  "` $\rightarrow$ `None`.
  * *Bẫy 2 (Nhóm chữ số sai):* `"1.23.456"`, `"1234.567"`, `".500"`, `"1.000."`, `"1..000"` $\rightarrow$ `None`.
  * *Bẫy 3 (Ký tự lạ):* `"12a"`, `"-5.000"`, `"5,000"` $\rightarrow$ `None`.
  * *Bẫy 4 (Chuỗi rỗng và số 0):* `""`, `"   "` $\rightarrow$ `None`; `"0"`, `"0đ"` $\rightarrow$ `0`.

### 1.3. Hàm `total_amounts(texts)`
* **Input:** `texts` (`list[str]`) — danh sách các chuỗi số tiền.
* **Output:** `tuple[int, int]` có dạng `(tong_tien_hop_le, so_dong_loi)`.
* **Trường hợp thường:**
  * `["50000", "20.000đ"]` $\rightarrow$ `(70000, 0)`.
* **Xử lý bẫy:**
  * *Bẫy 5 (Tổng có dòng sai & List rỗng):*
    * `["120.000đ", "85.500", "abc", "1.000.000đ"]` $\rightarrow$ `(1205500, 1)` (bỏ qua `"abc"`, cộng 3 dòng đúng và đếm 1 lỗi).
    * `[]` $\rightarrow$ `(0, 0)`.

---

## 2. Ba câu hỏi kiểm tra đệ quy (Lesson 01)

### 2.1. Đối với `digits_value(digits)`
1. **Trường hợp cơ sở (Base case):**
   * `digits == ""` $\rightarrow$ trả về `None` (chuỗi rỗng không hợp lệ).
   * `digits[-1]` không có trong `DIGITS` $\rightarrow$ trả về `None` (phát hiện ký tự lạ ngay tại tầng hiện tại).
   * `len(digits) == 1` (và ký tự duy nhất nằm trong `DIGITS`) $\rightarrow$ trả về `DIGITS.index(digits)`.
2. **Phần ghép từ kết quả nhỏ hơn (Recursive step):**
   * Gọi `prefix_val = digits_value(digits[:-1])`. Nếu `prefix_val is None`, trả về `None`; ngược lại trả về `prefix_val * 10 + DIGITS.index(digits[-1])`.
3. **Tiến về cơ sở thế nào:**
   * Mỗi lần gọi đệ quy truyền vào `digits[:-1]` có độ dài giảm đi $1$ ký tự (`len(digits) - 1`), luôn hội tụ về chuỗi độ dài $1$ (hoặc dừng sớm ngay khi gặp ký tự không hợp lệ).

### 2.2. Đối với `total_amounts(texts)`
1. **Trường hợp cơ sở (Base case):**
   * `len(texts) == 0` (danh sách rỗng) $\rightarrow$ trả về `(0, 0)`.
2. **Phần ghép từ kết quả nhỏ hơn (Recursive step):**
   * Gọi `sub_total, sub_invalid = total_amounts(texts[1:])` cho phần danh sách còn lại, sau đó phân tích `val = parse_amount(texts[0])`:
     * Nếu `val is None`: trả về `(sub_total, sub_invalid + 1)`.
     * Nếu `val is not None`: trả về `(sub_total + val, sub_invalid)`.
3. **Tiến về cơ sở thế nào:**
   * Mỗi lần gọi đệ quy cắt bỏ phần tử đầu tiên (`texts[1:]`), độ dài danh sách giảm đi $1$ sau mỗi bước cho đến khi đạt danh sách rỗng `[]`.

---

## 3. Thiết kế giải pháp & Chạy tay

### 3.1. Chạy tay `digits_value("305")`
* **Giai đoạn đi xuống (Gọi đệ quy):**
  1. `digits_value("305")`: ký tự cuối `'5'` hợp lệ (giá trị `5`), gọi `digits_value("30")`.
  2. `digits_value("30")`: ký tự cuối `'0'` hợp lệ (giá trị `0`), gọi `digits_value("3")`.
  3. `digits_value("3")`: `len == 1`, `'3'` hợp lệ $\rightarrow$ chạm cơ sở, trả về `3`.
* **Giai đoạn quay lên (Trả kết quả):**
  1. Tầng `"3"` trả về `3`.
  2. Tầng `"30"` nhận `3` $\rightarrow$ tính `3 * 10 + 0 = 30`, trả về `30`.
  3. Tầng `"305"` nhận `30` $\rightarrow$ tính `30 * 10 + 5 = 305`, trả về `305`.

### 3.2. Cơ chế lan truyền `None` khi gặp ký tự lạ (ví dụ `digits_value("12a5")`)
1. `digits_value("12a5")` kiểm tra `'5'` hợp lệ $\rightarrow$ gọi `digits_value("12a")`.
2. `digits_value("12a")` kiểm tra ký tự cuối `'a'` **không nằm trong `DIGITS`** $\rightarrow$ không gọi tiếp nữa mà trả về ngay `None`.
3. Tầng trên `digits_value("12a5")` nhận `prefix_val = None`, kiểm tra `if prefix_val is None: return None` trước khi thực hiện phép nhân, truyền nguyên vẹn `None` lên người gọi ngoài cùng (tránh lỗi `TypeError: unsupported operand type(s) for *: 'NoneType' and 'int'`).

### 3.3. Thứ tự các bước kiểm tra trong `parse_amount(text)`
1. **Bước 1 — Bỏ khoảng trắng hai đầu (`text = text.strip()`):** Phải làm đầu tiên để lộ ký tự `'đ'` ở cuối chuỗi nếu người dùng gõ dư dấu cách sau chữ `đ` (như `" 20.000 đ "`).
2. **Bước 2 — Kiểm tra và bỏ chữ `'đ'` cuối chuỗi (kèm khoảng trắng trước nó):** Nếu `text.endswith("đ")` (hoặc `"Đ"` nếu đề chỉ yêu cầu `"đ"`, xử lý đúng `"đ"`), cắt bỏ `"đ"` rồi `.strip()` lại khoảng trắng nằm giữa số và chữ `đ`. Nếu làm bước này trước Bước 1 thì `.endswith("đ")` sẽ thất bại với `" 20.000 đ "`. Sau bước này nếu chuỗi rỗng (trường hợp đầu vào là `"đ"`) thì trả về `None`.
3. **Bước 3 — Kiểm tra cấu trúc dấu chấm ngăn cách hàng nghìn:**
   * Nếu không có dấu `.`: giữ nguyên chuỗi để chuyển sang Bước 4.
   * Nếu có dấu `.`: tách thành các nhóm bằng `groups = text.split(".")`:
     * Nhóm đầu `groups[0]` phải có độ dài từ `1` đến `3` (`1 <= len(groups[0]) <= 3`).
     * Mọi nhóm sau `groups[1:]` phải có độ dài đúng bằng `3` (`len(g) == 3`).
     * Bước này phải làm **trước** khi nối các nhóm lại vì nếu ghép chuỗi trước sẽ làm mất vị trí dấu chấm (khiến `"1.23.456"` hay `"1..000"` bị hiểu nhầm thành `"123456"` hoặc `"1000"`).
4. **Bước 4 — Ghép các nhóm và gọi `digits_value(raw_digits)`:** Nối các nhóm thành chuỗi thuần chữ số (hoặc kiểm tra từng nhóm) rồi gọi `digits_value` để vừa xác thực toàn bộ ký tự là chữ số `0-9` (loại bỏ `"12a"`, `"-5000"`, `"5,000"`), vừa quy đổi ra giá trị nguyên.

### 3.4. So sánh hai cách chia bài toán của `digits_value`

| Cách chia | Công thức ghép | Thông tin cần biết thêm | Đánh giá |
| :--- | :--- | :--- | :--- |
| **Bỏ chữ số cuối** (`digits[:-1]`) | `val(digits[:-1]) * 10 + d_last` | **Không cần thêm thông tin gì**, chỉ nhân tích lũy với `10` ở mỗi bước quay lui. | Gọn, tự nhiên, đúng thứ tự giá trị hàng đơn vị -> chục -> trăm. |
| **Bỏ chữ số đầu** (`digits[1:]`) | `d_first * (10 ** (len(digits) - 1)) + val(digits[1:])` | Phải biết **độ dài còn lại của chuỗi** (`len(digits) - 1`) để tính lũy thừa $10^k$ tương ứng với hàng của chữ số đầu. | Tốn thêm phép tính độ dài và lũy thừa `10 ** k` ở mỗi tầng đệ quy. |

---

## 4. Bộ dữ liệu thử nghiệm (Phủ đủ 5 bẫy)

| STT | Đầu vào | Bẫy kiểm thử | Kết quả mong đợi | Kết quả chạy thật |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `" 20.000 đ "` | Bẫy 1 (Khoảng trắng & `đ`) | `20000` | `20000` |
| 2 | `"đ"` | Bẫy 1 (Chỉ có chữ `đ`) | `None` | `None` |
| 3 | `"1.23.456"` | Bẫy 2 (Nhóm giữa 2 chữ số) | `None` | `None` |
| 4 | `"1234.567"` / `".500"` / `"1..000"` | Bẫy 2 (Nhóm đầu >3, rỗng, 2 chấm) | `None` | `None` |
| 5 | `"12a"` / `"-5.000"` / `"5,000"` | Bẫy 3 (Ký tự lạ, dấu âm, dấu phẩy) | `None` | `None` |
| 6 | `""` và `"0"` | Bẫy 4 (Chuỗi rỗng và số 0) | `None` và `0` | `None` và `0` |
| 7 | `["120.000đ", "85.500", "abc", "1.000.000đ"]` | Bẫy 5 (Tổng có 1 dòng lỗi) | `(1205500, 1)` | `(1205500, 1)` |
| 8 | `[]` | Bẫy 5 (Danh sách rỗng) | `(0, 0)` | `(0, 0)` |

---

## 5. Phân tích độ phức tạp (Big-O)

* **`digits_value(digits)` theo $d$ (số chữ số):**
  * **Thời gian:** **$O(d^2)$** trong Python do mỗi lần gọi đệ quy tạo lát cắt chuỗi `digits[:-1]` mất $O(d)$ để sao chép ký tự, lặp lại $d$ tầng (tổng $1 + 2 + \dots + d = \frac{d(d+1)}{2}$). Nếu chỉ tính số lời gọi hàm thì có $d$ bước.
  * **Bộ nhớ phụ:** **$O(d^2)$** cho các chuỗi con cắt lát trên $d$ khung ngăn xếp đệ quy (với số tiền thực tế $d \le 15$, chi phí này không đáng kể).
* **`total_amounts(texts)` theo $n$ (số dòng) khi mỗi dòng dài tối đa $d$ ký tự:**
  * **Thời gian:** **$O(n^2 + n \cdot d^2)$** (do thao tác cắt lát danh sách `texts[1:]` ở mỗi tầng đệ quy tốn $O(n)$ qua $n$ tầng tạo thành $O(n^2)$, cộng với $n$ lần gọi `parse_amount` tốn $O(n \cdot d^2)$). Với quy mô bữa ăn nhóm vài chục thành viên ($n \le 50, d \le 15$), thuật toán chạy tức thì.