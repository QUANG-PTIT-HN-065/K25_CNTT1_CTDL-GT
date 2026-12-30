
# Phân tích và thiết kế: kỳ nghỉ k đêm rẻ nhất

## 1. Input / Output

| Hàm              | Đầu vào (kiểu dữ liệu)                                            | Trả về khi hợp lệ                                                                                                                        | Trả về trong các bẫy                                                                                                                                                                                                         |
| ----------------- | ----------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `window_totals` | `nightly: list[int]` (bảng giá từng đêm), `k: int` (số đêm) | `list[int]` gồm `n - k + 1` tổng giá, phần tử `d` là kỳ nghỉ nhận phòng ngày `d`                                          | `k <= 0`: `ValueError("số đêm phải lớn hơn 0")`; `k > len(nightly)` hoặc rỗng: `[]`; `k == 1`: bản sao `nightly`; `k == n`: `[sum(nightly)]`                                                            |
| `cheapest_stay` | `nightly: list[int]`, `k: int`                                      | `tuple[int, int]` là `(ngày nhận phòng, tổng giá)` thấp nhất                                                                     | Bằng giá: trả ngày sớm nhất; `k <= 0`: `ValueError("số đêm phải lớn hơn 0")`; `k > len(nightly)` hoặc rỗng: `None`; `k == n`: `(0, sum(nightly))`                                                      |
| `stays_within`  | `nightly: list[int]`, `k: int`, `budget: int`                     | `list[int]` các ngày nhận phòng tăng dần có tổng `<= budget`                                                                     | `k <= 0`: `ValueError("số đêm phải lớn hơn 0")`; `k > len(nightly)` hoặc rỗng: `[]`; không ngày nào vừa ngân sách: `[]`; tổng đúng bằng `budget` vẫn được tính                                |
| `stay_report`   | `nightly: list[int]`, `k: int`, `budget: int`                     | `list[str]` gồm 2 dòng: `<k> đêm rẻ nhất: nhận ngày <d>, tổng <t>` và `Vừa ngân sách <budget>: nhận ngày <d1, d2, ...>` | `k <= 0`: `ValueError("số đêm phải lớn hơn 0")`; `k > len(nightly)` hoặc rỗng: 1 dòng `["<k> đêm: bảng giá chỉ có <n> đêm"]`; không ngày nào vừa: dòng 2 ghi `nhận ngày không có ngày nào` |

## 2. Quy trình bốn bước

1. **Lời giải tính lại từ đầu (vét cạn):** Với mỗi ngày nhận phòng `d` từ `0` đến `n - k`, gọi `sum(nightly[d : d + k])` để tính tổng `k` đêm rồi lưu vào danh sách.
2. **Phần việc lặp thừa giữa hai kỳ nghỉ liền nhau:** Kỳ nghỉ ngày `d` gồm `[d, d+1, ..., d+k-1]` và kỳ nghỉ ngày `d+1` gồm `[d+1, ..., d+k-1, d+k]`. Có tới `k - 1` đêm ở giữa được cộng lặp lại y hệt nhau mỗi lần dời cửa sổ sang phải 1 ngày.
3. **Kỹ thuật bỏ phần lặp (cửa sổ trượt kích thước cố định):** Chỉ tính tổng cửa sổ đầu tiên một lần bằng `sum(nightly[:k])`. Khi trượt sang phải đến đêm kết thúc `i` (`i = k .. n - 1`), cập nhật trực tiếp:
   `current_total = current_total + nightly[i] - nightly[i - k]` (cộng đêm mới vào, trừ đêm cũ rời khỏi cửa sổ).
4. **Cách đối chiếu:** Sinh ngẫu nhiên hàng trăm bộ dữ liệu nhỏ (`a`, `k`, `budget`) rồi so sánh kết quả của `window_totals`, `cheapest_stay`, `stays_within` với kết quả vét cạn `[sum(a[i:i+k]) for i in range(len(a) - k + 1)]`. (Đã đối chiếu 300 bộ trong `test_doi_chieu_cach_tinh_lai`.)

## 3. Giải thuật `window_totals` và lưu đồ

- **B1:** Kiểm tra `k <= 0`. Nếu đúng, phát sinh `ValueError("số đêm phải lớn hơn 0")`.
- **B2:** Kiểm tra `k > len(nightly)`. Nếu đúng, trả về danh sách rỗng `[]`.
- **B3:** Tính tổng cửa sổ đầu tiên: `current_total = sum(nightly[:k])`; khởi tạo `totals = [current_total]`.
- **B4:** Lặp `i` từ `k` đến `len(nightly) - 1`:
  - Cập nhật `current_total = current_total + nightly[i] - nightly[i - k]`.
  - Thêm `current_total` vào `totals`.
- **B5:** Trả về `totals`.

```mermaid
flowchart TD
    A["Bắt đầu (nightly, k)"] --> B{"k <= 0?"}
    B -- Có --> C["Báo ValueError"]
    B -- Không --> D{"k > len(nightly)?"}
    D -- Có --> E["Trả về []"]
    D -- Không --> F["current_total = sum(nightly[:k])<br/>totals = [current_total]<br/>i = k"]
    F --> G{"i < len(nightly)?"}
    G -- Có --> H["current_total += nightly[i] - nightly[i - k]<br/>totals.append(current_total)<br/>i += 1"]
    H --> G
    G -- Không --> I["Trả về totals"]
```

## 4. Chạy tay k = 3

Với `nightly = [800, 800, 950, 1200, 1200, 800, 750, 750, 800, 950, 1300, 1300, 850, 700]`, cửa sổ đầu tiên gồm ngày `0, 1, 2` có tổng `800 + 800 + 950 = 2550` (nhận phòng ngày `0`).

| i  | Thêm nightly[i] | Bớt nightly[i - 3] | Tổng mới | Ngày nhận phòng |
| -- | ---------------- | ------------------- | ---------- | ------------------ |
| 3  | 1200             | 800                 | 2950       | 1                  |
| 4  | 1200             | 800                 | 3350       | 2                  |
| 5  | 800              | 950                 | 3200       | 3                  |
| 6  | 750              | 1200                | 2750       | 4                  |
| 7  | 750              | 1200                | 2300       | 5                  |
| 8  | 800              | 800                 | 2300       | 6                  |
| 9  | 950              | 750                 | 2500       | 7                  |
| 10 | 1300             | 750                 | 3050       | 8                  |
| 11 | 1300             | 800                 | 3550       | 9                  |
| 12 | 850              | 950                 | 3450       | 10                 |
| 13 | 700              | 1300                | 2850       | 11                 |

Nhỏ nhất là `2300`, xuất hiện ở ngày `5` và ngày `6`; do dùng dấu `<` chặt nên giữ ngày sớm nhất là **`5`**. Với ngân sách `2500`, các ngày vừa ngân sách là **`5, 6, 7`**.

## 5. Bộ dữ liệu thử

| Bẫy / Trường hợp       | Đầu vào                                                                        | Kết quả mong đợi                           | Kết quả chạy thật                          |
| -------------------------- | --------------------------------------------------------------------------------- | ---------------------------------------------- | ---------------------------------------------- |
| Bẫy 1 — Bằng giá       | `cheapest_stay([500, 300, 300, 500, 300, 300], 2)`                              | `(1, 600)`                                   | `(1, 600)`                                   |
| Bẫy 2 — `k > n`        | `stay_report(NIGHTLY, 15, 9999)`                                                | `["15 đêm: bảng giá chỉ có 14 đêm"]` | `["15 đêm: bảng giá chỉ có 14 đêm"]` |
| Bẫy 2 — Bảng giá rỗng | `window_totals([], 2)`, `cheapest_stay([], 2)`, `stays_within([], 2, 1000)` | `[]`, `None`, `[]`                       | `[]`, `None`, `[]`                       |
| Bẫy 3 — `k <= 0`       | `window_totals(NIGHTLY, 0)`                                                     | `ValueError("số đêm phải lớn hơn 0")`  | `ValueError("số đêm phải lớn hơn 0")`  |
| Bẫy 4 — `k = 1`        | `cheapest_stay(NIGHTLY, 1)` và `len(window_totals(NIGHTLY, 1))`              | `(13, 700)` và `14`                       | `(13, 700)` và `14`                       |
| Bẫy 4 — `k = n`        | `window_totals(NIGHTLY, 14)` và `cheapest_stay(NIGHTLY, 14)`                 | `[13150]` và `(0, 13150)`                 | `[13150]` và `(0, 13150)`                 |
| Bẫy 5 — Dữ liệu lớn   | `cheapest_stay(a, 90000)` với `len(a) = 365000`                              | Chạy xong `< 2 giây`, trả cặp hợp lệ   | **PASS** trong **0,0464 giây**    |

## 6. Độ phức tạp, số phép cộng

Đặt $n = 365\,000$, $k = 90\,000$. Số cửa sổ là $W = n - k + 1 = 275\,001$.

- **Cách tính lại từ đầu:**
  - Thời gian: $O((n - k + 1) \cdot k) = O(n \cdot k)$. Bộ nhớ phụ: $O(n - k + 1)$ để lưu kết quả.
  - Số phép cộng: mỗi cửa sổ cộng $k$ đêm tốn $k - 1 = 89\,999$ phép cộng → tổng cộng $275\,001 \times 89\,999 = \mathbf{24\,749\,814\,999}$ phép cộng ($\approx 24{,}75$ tỷ phép).
- **Cửa sổ trượt kích thước cố định:**
  - Thời gian: $O(n)$. Bộ nhớ phụ: $O(n - k + 1)$ để lưu danh sách tổng (riêng biến trượt chỉ tốn $O(1)$).
  - Số phép tính: cửa sổ đầu tiên tốn $k - 1 = 89\,999$ phép cộng; mỗi lần trong $n - k = 275\,000$ lần trượt tiếp theo tốn 1 phép cộng và 1 phép trừ (tổng $364\,999$ phép cộng và $275\,000$ phép trừ, tức **$\mathbf{639\,999}$** phép cộng/trừ — ít hơn cách tính lại khoảng **38.672 lần**).
- Thực tế kiểm thử `test_365000_dem_trong_2_giay` hoàn thành chỉ trong **0,0464 giây**.
