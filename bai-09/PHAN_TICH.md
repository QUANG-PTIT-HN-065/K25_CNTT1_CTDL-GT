
# Phân tích và thiết kế: tra cứu hàng loạt mã vận đơn

## 1. Input / Output

| Hàm                              | Đầu vào (kiểu dữ liệu)                              | Trả về khi hợp lệ                                                                                                                                                                                                                                                     | Trả về trong các bẫy                                                                                                                                                                                                                                                                                                                                                                                                                  |
| --------------------------------- | --------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `is_strictly_sorted(codes)`     | `codes`: `list[str]`                                  | `True` nếu `codes[i] < codes[i + 1]` với mọi `i`                                                                                                                                                                                                                 | Bẫy 2 (sai thứ tự / trùng mã): `False`.Bẫy 3 (`[]` hoặc 1 phần tử): `True`.                                                                                                                                                                                                                                                                                                                                                |
| `find_code(codes, code)`        | `codes`: `list[str]` (tăng ngặt), `code`: `str` | `(position, steps)` (`tuple[int, int]`) khi tìm thấy, hoặc `(None, steps)` (`tuple[None, int]`) khi không thấy                                                                                                                                               | Bẫy 3 (`codes = []`): `(None, 0)`.Bẫy 4 (mã đầu `'GH10021'`, cuối `'GH10230'`, nhỏ hơn mọi mã `'GH10000'`, lớn hơn mọi mã `'GH10999'`): trả đúng `(0, 3)`, `(7, 4)`, `(None, 3)`, `(None, 4)`.Bẫy 5 (`n = 100.000`): `steps <= 17`.                                                                                                                                                             |
| `lookup_report(codes, queries)` | `codes`: `list[str]`, `queries`: `list[str]`      | `list[str]` gồm từng dòng kết quả tra (`"<MÃ>: vị trí <pos>, <steps> bước"` hoặc `"<MÃ>: không có, <steps> bước"`), `"(trống): bỏ qua"` cho mã rỗng, và dòng cuối `"Tổng: <q> lượt, <bin> bước nhị phân, <lin> bước tuần tự"` | Bẫy 1 (`" gh10021 "`): chuẩn hóa thành `"GH10021"` trước khi tra và in.Bẫy 2 (sai thứ tự / trùng mã): `["Danh sách mã chưa xếp tăng dần hoặc có mã trùng"]`.Bẫy 3 (`codes = []`): mọi lượt `"<MÃ>: không có, 0 bước"`. `queries = []`: `["Tổng: 0 lượt, 0 bước nhị phân, 0 bước tuần tự"]`.Bẫy 5 (`100.000` mã, `10.000` lượt): `10.001` dòng, hoàn thành < 2 giây. |

## 2. Giải thuật find_code và lưu đồ

### Các bước giải thuật

- **B1:** Khởi tạo `low = 0`, `high = len(codes) - 1`, `steps = 0`.
- **B2:** Nếu `low > high`, chuyển sang **B6**.
- **B3:** Tính chỉ số giữa `mid = (low + high) // 2`, tăng `steps = steps + 1` (đếm mỗi lần xét `codes[mid]`, kể cả lần tìm thấy).
- **B4:** Nếu `codes[mid] == code`, trả về `(mid, steps)` và kết thúc.
- **B5:** Nếu `codes[mid] < code`, cập nhật `low = mid + 1`; ngược lại cập nhật `high = mid - 1`. Quay lại **B2**.
- **B6:** Trả về `(None, steps)` và kết thúc.

### Lưu đồ

```mermaid
flowchart TD
    A(["Bắt đầu find_code(codes, code)"]) --> B["low = 0, high = len(codes) - 1, steps = 0"]
    B --> C{"low <= high?"}
    C -- "Không" --> H(["Trả về (None, steps)"])
    C -- "Có" --> D["mid = (low + high) // 2; steps += 1"]
    D --> E{"codes[mid] == code?"}
    E -- "Có" --> F(["Trả về (mid, steps)"])
    E -- "Không" --> G{"codes[mid] < code?"}
    G -- "Có" --> I["low = mid + 1"]
    G -- "Không" --> J["high = mid - 1"]
    I --> C
    J --> C
```

## 3. Chạy tay tra GH10230

Danh sách mẫu (`len = 8`):
`['GH10021', 'GH10047', 'GH10052', 'GH10088', 'GH10113', 'GH10160', 'GH10194', 'GH10230']`

| Lần xét | `low` | `high` | `mid` | `codes[mid]` | So sánh với `'GH10230'` | Cập nhật  |   `steps` |
| --------: | ------: | -------: | ------: | -------------- | --------------------------- | ----------- | ----------: |
|         1 |       0 |        7 |       3 | `'GH10088'`  | `'GH10088' < 'GH10230'`   | `low = 4` |           1 |
|         2 |       4 |        7 |       5 | `'GH10160'`  | `'GH10160' < 'GH10230'`   | `low = 6` |           2 |
|         3 |       6 |        7 |       6 | `'GH10194'`  | `'GH10194' < 'GH10230'`   | `low = 7` |           3 |
|         4 |       7 |        7 |       7 | `'GH10230'`  | `'GH10230' == 'GH10230'`  | Tìm thấy  | **4** |

Kết quả: **`(7, 4)`** -> `"GH10230: vị trí 7, 4 bước"`.

## 4. Kiểm tra thứ tự một lần hay từng lượt

Với $n$ mã vận đơn và $q$ lượt tra cứu:

- **Kiểm tra một lần khi nạp (`lookup_report`):** chỉ gọi `is_strictly_sorted(codes)` đúng 1 lần ($O(n)$), sau đó mỗi lượt tra nhị phân mất $O(\log n)$.
  - Tổng chi phí: **$O(n + q \log n)$**.
  - Với $n = 100{.}000, q = 10{.}000$: xấp xỉ $100{.}000 + 10{.}000 \times 17 \approx 270{.}000$ phép toán.
- **Kiểm tra trong từng lượt tra:** mỗi lượt gọi `is_strictly_sorted(codes)` mất $O(n)$, lặp lại $q$ lần.
  - Tổng chi phí: **$O(q \cdot n)$**.
  - Với $n = 100{.}000, q = 10{.}000$: xấp xỉ $1{.}000{.}000{.}000$ (1 tỷ) phép so sánh — làm mất hoàn toàn lợi thế tốc độ của tìm kiếm nhị phân.

Vì `codes` không thay đổi trong suốt phiên đối soát, chỉ cần kiểm tra tăng ngặt một lần trước vòng lặp tra cứu.

## 5. Bộ dữ liệu thử

| Đầu vào                                                                                                                                                   | Kết quả mong đợi                                                                              | Kết quả chạy thật                                                                                        |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| **Bẫy 1 (viết khác kiểu):** `lookup_report(CODES, [" gh10021 "])`                                                                                | `['GH10021: vị trí 0, 3 bước', 'Tổng: 1 lượt, 3 bước nhị phân, 1 bước tuần tự']` | `['GH10021: vị trí 0, 3 bước', 'Tổng: 1 lượt, 3 bước nhị phân, 1 bước tuần tự']`            |
| **Bẫy 2a (sai thứ tự):** `lookup_report(["GH10047", "GH10021"], ["GH10021"])`                                                                     | `['Danh sách mã chưa xếp tăng dần hoặc có mã trùng']`                                 | `['Danh sách mã chưa xếp tăng dần hoặc có mã trùng']`                                            |
| **Bẫy 2b (trùng mã):** `lookup_report(["GH10021", "GH10021"], ["GH10021"])`                                                                       | `['Danh sách mã chưa xếp tăng dần hoặc có mã trùng']`                                 | `['Danh sách mã chưa xếp tăng dần hoặc có mã trùng']`                                            |
| **Bẫy 3a (list mã rỗng):** `lookup_report([], ["GH10021"])`                                                                                       | `['GH10021: không có, 0 bước', 'Tổng: 1 lượt, 0 bước nhị phân, 0 bước tuần tự']` | `['GH10021: không có, 0 bước', 'Tổng: 1 lượt, 0 bước nhị phân, 0 bước tuần tự']`            |
| **Bẫy 3b (queries rỗng):** `lookup_report(CODES, [])`                                                                                              | `['Tổng: 0 lượt, 0 bước nhị phân, 0 bước tuần tự']`                                  | `['Tổng: 0 lượt, 0 bước nhị phân, 0 bước tuần tự']`                                             |
| **Bẫy 4 (biên):** `find_code(CODES, "GH10000")`, `find_code(CODES, "GH10021")`, `find_code(CODES, "GH10230")`, `find_code(CODES, "GH10999")` | `(None, 3)`, `(0, 3)`, `(7, 4)`, `(None, 4)`                                              | `(None, 3)`, `(0, 3)`, `(7, 4)`, `(None, 4)`                                                         |
| **Bẫy 5 (dữ liệu lớn):** `n = 100.000`, `q = 10.000` (seed `19`)                                                                             | `< 2s`, `10.001` dòng, mỗi lượt `<= 17` bước                                          | `0,0257s`, `10.001` dòng, `Tổng: 10000 lượt, 159565 bước nhị phân, 637790088 bước tuần tự` |

## 6. Độ phức tạp

Với $n$ là số mã trong `codes` và $q$ là số lượt tra trong `queries`:

- **`is_strictly_sorted(codes)`:** $O(n)$ thời gian, $O(1)$ bộ nhớ phụ.
- **`find_code(codes, code)`:** $O(\log n)$ thời gian (tối đa $\lfloor \log_2 n \rfloor + 1$ bước), $O(1)$ bộ nhớ phụ.
- **`lookup_report(codes, queries)`:** **$O(n + q \log n)$** thời gian, $O(q)$ bộ nhớ phụ (để lưu danh sách dòng báo cáo).

**So sánh khi $n = 100{.}000$, $q = 10{.}000$:**

- **Ước lượng lý thuyết:**
  - Tìm kiếm nhị phân: tối đa $q \times (\lfloor \log_2 100{.}000 \rfloor + 1) = 10{.}000 \times 17 = 170{.}000$ bước (trung bình khoảng $160{.}000$ bước).
  - Tìm kiếm tuần tự (70% tìm thấy trung bình $n/2 = 50{.}000$ bước, 30% không thấy $n = 100{.}000$ bước): khoảng $10{.}000 \times (0{,}7 \times 50{.}000 + 0{,}3 \times 100{.}000) = 650{.}000{.}000$ bước.
- **Kết quả chạy thật (seed `19`):**
  - Nhị phân: **159.565** bước (~0,026 giây).
  - Tuần tự: **637.790.088** bước — gấp gần **4.000 lần** so với tìm kiếm nhị phân.
