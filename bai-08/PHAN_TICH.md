# Phân tích lỗi: kiểm tra bảng xếp hạng chuyến

## 1. Chạy tay mã hiện tại

| Bảng | k | Cặp được so | Kết quả |
|---|---|---|---|
| Máy chủ A (`dung`, 4 phần tử) | 0 | `a = ("05:30", 250, "FT101")`, `b = ("09:15", 250, "FT103")` | `a[1] >= b[1]` là `250 >= 250` (`True`) → trả sớm `"Sai ở vị trí 1: FT101 đứng trước FT103"` (báo sai bảng đúng, chưa kịp chạm tới `k = 3`). |
| Tuyến một chuyến (1 phần tử) | 0 | `a = ranking[0] = ("07:00", 310, "FT102")`, `b = ranking[1]` | `IndexError: list index out of range` vì chỉ số hợp lệ lớn nhất là `0`. |

## 2. Lỗi báo sai bảng đúng

- **Dòng gây lỗi:** `if a[1] >= b[1]:`
- **Quy tắc đặc tả bị hiểu sai:**
  - Đặc tả cho phép hai chuyến **cùng giá** đứng cạnh nhau nếu chuyến trước có **giờ sớm hơn hoặc bằng** chuyến sau (và hai chuyến cùng giá cùng giờ thì thứ tự bất kỳ đều hợp lệ).
  - Toán tử `>=` coi hai chuyến có giá bằng nhau (`250 >= 250`) là vi phạm ngay lập tức mà không kiểm tra tiêu chí phụ là giờ khởi hành.

## 3. Lỗi IndexError

- **Dòng gây lỗi:** vòng lặp `for k in range(len(ranking)):` kết hợp với truy cập `ranking[k + 1]`.
- Một danh sách `n` phần tử chỉ có `n - 1` cặp kề nhau (`k` từ `0` đến `n - 2`). Khi `k = n - 1`, `k + 1 = n` vượt ngoài phạm vi chỉ số `0..n-1` nên phát sinh `IndexError`.
- **Vì sao máy chủ B và C không gặp `IndexError` dù dùng cùng vòng lặp?**
  - Máy chủ B dừng sớm ngay ở `k = 0` (`250 >= 250` là `True`) và thực thi `return`.
  - Máy chủ C dừng sớm ngay ở `k = 1` (`290 >= 275` là `True`) và thực thi `return`.
  - Cả hai đều thoát hàm trước khi vòng lặp chạm tới giá trị cuối `k = len(ranking) - 1`.

## 4. Điều kiện còn thiếu

- Nếu chỉ đổi `>=` thành `>` (`if a[1] > b[1]:`), **máy chủ B sẽ KHÔNG còn bị phát hiện** (bị lọt qua và trả về `"Đúng thứ tự"`).
- **Lý do:** hai chuyến đầu của máy chủ B cùng giá (`250 > 250` là `False`), hai chuyến sau tăng giá (`250 > 275` là `False`), nên hàm kết thúc vòng lặp mà không phát hiện vi phạm.
- **Điều kiện còn thiếu:** kiểm tra **tiêu chí phụ (giờ khởi hành `a[0]` và `b[0]`)** khi hai chuyến có cùng giá (`a[1] == b[1]`).

## 5. Điều kiện đúng hai cách

- **Cách 1 — So sánh tuple `(giá, giờ)`:**
  ```python
  if (a[1], a[0]) > (b[1], b[0]):
  ```
- **Cách 2 — `if` lồng nhau / biểu thức logic:**
  ```python
  if a[1] > b[1] or (a[1] == b[1] and a[0] > b[0]):
  ```

**Chạy tay cả hai cách trên máy chủ B** (`[("09:15", 250, "FT103"), ("05:30", 250, "FT101"), ("10:00", 275, "FT110")]`):
- Ở `k = 0`: `a = ("09:15", 250, "FT103")`, `b = ("05:30", 250, "FT101")`.
  - **Cách 1:** so `(250, "09:15") > (250, "05:30")`. Phần tử đầu bằng nhau (`250 == 250`) nên so tiếp phần tử thứ hai: `"09:15" > "05:30"` là `True` → trả `"Sai ở vị trí 1: FT103 đứng trước FT101"`.
  - **Cách 2:** `250 > 250` là `False`, xét nhánh sau `(250 == 250 and "09:15" > "05:30")` → `True and True` → `True` → trả `"Sai ở vị trí 1: FT103 đứng trước FT101"`.

## 6. Lỗi và loại bảng bị ảnh hưởng

- **Lỗi `a[1] >= b[1]` (thay vì so cả `(giá, giờ)`):**
  - **Bảng đúng có các chuyến trùng giá:** bị báo sai oan (như máy chủ A).
  - **Bảng sai giờ (cùng giá):** tình cờ bị báo sai đúng vị trí nhưng do sai lý do (`>=` bắt nhầm giá bằng nhau). Nếu sửa nhanh thành `>` thì hoàn toàn bỏ lọt bảng sai giờ.
  - **Bảng sai giá:** không bị ảnh hưởng nếu chưa có cặp trùng giá đứng trước; nếu có cặp trùng giá đứng trước thì bị báo sai sai vị trí.
- **Lỗi thiếu tiêu chí phụ (`a[1] > b[1]`):**
  - **Bảng sai giờ (cùng giá):** bị bỏ lọt, trả nhầm `"Đúng thứ tự"`.
- **Lỗi vòng lặp `range(len(ranking))`:**
  - **Bảng một chuyến:** luôn ném `IndexError` ngay tại `k = 0`.
  - **Bảng đúng (≥ 1 chuyến):** đi hết vòng lặp tới `k = n - 1` nên sẽ luôn ném `IndexError` (máy chủ A chỉ không văng lỗi trước đó vì đã `return` sớm do lỗi `>=`).
  - **Bảng rỗng (`[]`):** `range(0)` không chạy lần nào nên không lỗi.
  - **Bảng sai (có cặp vi phạm trước phần tử cuối):** thoát sớm nên không chạm tới `k = n - 1`.

## 7. Độ phức tạp, so với xếp lại

- **Số phép so sánh cặp nhiều nhất với bảng `n` chuyến:**
  - Với `n >= 1`: tối đa **`n - 1`** phép so sánh (xảy ra khi bảng đúng thứ tự hoặc cặp vi phạm nằm ở cuối bảng). Với `n = 0`: `0` phép so sánh.
- **Độ phức tạp của `check_ranking` đã sửa:**
  - Thời gian: **$O(n)$** (dừng sớm $O(1)$ nếu vi phạm ở đầu).
  - Bộ nhớ phụ: **$O(1)$** (chỉ giữ biến chỉ số và hai tham chiếu `a, b`, không tạo danh sách mới).
- **So với cách "xếp lại bằng `sorted` rồi so hai list":**
  - Thời gian: `sorted` tốn **$O(n \log n)$** (chậm hơn rõ rệt khi `n` lớn).
  - Bộ nhớ phụ: tạo một danh sách bản sao mới tốn **$O(n)$** bộ nhớ phụ.
  - Ngoài ra, đặc tả yêu cầu **chỉ ra đúng vị trí cặp đầu tiên vi phạm** và không xếp lại bảng; duyệt tuyến tính từng cặp đáp ứng trực tiếp cả hai yêu cầu.

## 8. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả sau khi sửa |
|---|---|---|
| Bảng rỗng: `[]` | `Đúng thứ tự` | `Đúng thứ tự` |
| Trùng cả giá lẫn giờ: `[("07:00", 310, "FT102"), ("07:00", 310, "FT112")]` | `Đúng thứ tự` | `Đúng thứ tự` |
| Cặp sai ở cuối bảng: `[("05:30", 250, "FT101"), ("09:15", 250, "FT103"), ("10:00", 290, "FT110"), ("08:00", 290, "FT108")]` | `Sai ở vị trí 3: FT110 đứng trước FT108` | `Sai ở vị trí 3: FT110 đứng trước FT108` |
| Cặp sai ở đầu bảng: `[("10:00", 300, "FT120"), ("05:30", 250, "FT101"), ("09:15", 250, "FT103")]` | `Sai ở vị trí 1: FT120 đứng trước FT101` | `Sai ở vị trí 1: FT120 đứng trước FT101` |