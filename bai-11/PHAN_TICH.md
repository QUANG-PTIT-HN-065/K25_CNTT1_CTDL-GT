# Phân tích và thiết kế: phân trang kết quả tìm chuyến

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `page_count` | `total` (`int`): tổng số chuyến<br>`size` (`int`): số chuyến mỗi trang (`>= 1`) | Số nguyên `total_pages = ceil(total / size)` tính bằng phép chia nguyên (`0` nếu `total <= 0`). | `total = 0` → `0`.<br>Trang cuối thiếu (`total = 7, size = 3`) → `3`. |
| `get_page` | `trips` (`list` các tuple `(mã, giờ, giá, ghế)`)<br>`criterion` (`str`)<br>`page` (`int`, đếm từ 1)<br>`size` (`int`, `1..50`) | `list[str]` gồm các dòng của trang `page`, định dạng `<stt>. <mã> <giờ> <giá> nghìn, <ghế> ghế` với `<stt>` tính trên toàn bảng đã xếp ổn định. Không sửa `trips`. | `size < 1` hoặc `size > 50`: `["Kích thước trang phải từ 1 đến 50"]`<br>Tiêu chí sau chuẩn hóa không nằm trong `KEYS`: `["Tiêu chí không hợp lệ: <tiêu chí>"]`<br>`trips` rỗng: `["Không có chuyến"]`<br>`page < 1` hoặc `page > total_pages`: `["Trang <page> không tồn tại (có <total_pages> trang)"]` |

## 2. Công thức số trang và vị trí

- **Công thức số trang (không dùng số thực):**
  - Nếu `total <= 0`: trả về `0`.
  - Nếu `total > 0`:
    $$\text{page\_count}(total, size) = \left\lfloor \frac{total + size - 1}{size} \right\rfloor = (total + size - 1) // size$$
- **Công thức vị trí trang `page` (đếm từ 1, cắt lát nửa mở `[start_idx, end_idx)`):**
  - `start_idx = (page - 1) * size`
  - `end_idx = start_idx + size` (khi cắt `sorted_trips[start_idx:end_idx]`, Python tự chặn tại `len(sorted_trips)` nếu trang cuối thiếu).
  - Số thứ tự hiển thị của phần tử đầu trang là `start_idx + 1`.
- **Kiểm tra công thức với `size = 3`:**

| `total` | Tính `(total + 3 - 1) // 3` | Số trang | Trang cuối `[start_idx:end_idx]` |
|---|---|---|---|
| `0` | nhánh `total <= 0` | `0` | (không có trang) |
| `1` | `(1 + 2) // 3 = 1` | `1` | Trang 1: `[0:3]` → lấy 1 phần tử (`stt = 1`) |
| `3` | `(3 + 2) // 3 = 1` | `1` | Trang 1: `[0:3]` → lấy 3 phần tử (`stt = 1..3`) |
| `4` | `(4 + 2) // 3 = 2` | `2` | Trang 2: `[3:6]` → lấy 1 phần tử (`stt = 4`) |
| `7` | `(7 + 2) // 3 = 3` | `3` | Trang 3: `[6:9]` → lấy 1 phần tử (`stt = 7`) |

## 3. Giải thuật `get_page` và lưu đồ

- **B1:** Kiểm tra `size < 1 or size > 50` → nếu đúng, trả về `["Kích thước trang phải từ 1 đến 50"]`.
- **B2:** Chuẩn hóa `normalized_criterion = normalize(criterion)` (bỏ khoảng trắng thừa, đổi chữ thường). Nếu `normalized_criterion not in KEYS` → trả về `[f"Tiêu chí không hợp lệ: {normalized_criterion}"]`.
- **B3:** Kiểm tra `if not trips:` → trả về `["Không có chuyến"]`.
- **B4:** Tính `total_pages = page_count(len(trips), size)`. Nếu `page < 1 or page > total_pages` → trả về `[f"Trang {page} không tồn tại (có {total_pages} trang)"]`.
- **B5:** Xếp ổn định trên bản mới: `sorted_trips = sorted(trips, key=KEYS[normalized_criterion])`.
- **B6:** Tính `start_idx = (page - 1) * size`, `end_idx = start_idx + size`.
- **B7:** Định dạng các dòng trong `sorted_trips[start_idx:end_idx]` với số thứ tự bắt đầu từ `start_idx + 1` và trả về list kết quả.

```mermaid
flowchart TD
    A["Bắt đầu: trips, criterion, page, size"] --> B{"size < 1 hoặc size > 50?"}
    B -- Có --> B1["Trả ['Kích thước trang phải từ 1 đến 50']"]
    B -- Không --> C["chuẩn hóa criterion bằng normalize()"]
    C --> D{"criterion in KEYS?"}
    D -- Không --> D1["Trả ['Tiêu chí không hợp lệ: ...']"]
    D -- Có --> E{"trips rỗng?"}
    E -- Có --> E1["Trả ['Không có chuyến']"]
    E -- Không --> F["total_pages = page_count(len(trips), size)"]
    F --> G{"page < 1 hoặc page > total_pages?"}
    G -- Có --> G1["Trả ['Trang <page> không tồn tại (có <total_pages> trang)']"]
    G -- Không --> H["sorted_trips = sorted(trips, key=KEYS[criterion])"]
    H --> I["Cắt [start_idx:end_idx] và đánh số từ start_idx + 1"]
    I --> J["Trả về danh sách dòng của trang"]
```

## 4. Vì sao cần cách xếp ổn định

Khi ứng dụng **gọi lại hàm sắp xếp mỗi lần khách lật trang**, nếu thuật toán không ổn định (hoặc phụ thuộc trạng thái ngẫu nhiên/phân hoạch khác nhau giữa các lần gọi), thứ tự tương đối của các chuyến **bằng khóa** có thể bị đảo giữa hai lần gọi.

**Ví dụ 3 chuyến cùng giá 250 nghìn, kích thước trang `size = 2`:**
- Thứ tự mở bán gốc: `[A(250), B(250), C(250)]`.
- Lần gọi lấy **trang 1**: thuật toán không ổn định xếp ra `[A, C, B]` → trả về `[A, C]` (chuyến `C` hiện ở trang 1).
- Lần gọi lấy **trang 2**: thuật toán trả về thứ tự khác `[B, A, C]` → cắt vị trí thứ 3 (`[2:4]`) → trả về `[C]` (**`C` xuất hiện ở cả trang 1 lẫn trang 2, còn `B` biến mất hoàn toàn!**).

Dùng `sorted()` của Python (**Timsort**, thuật toán ổn định) đảm bảo nhóm chuyến cùng khóa luôn giữ nguyên thứ tự mở bán ở mọi lần gọi; ghép các trang lại luôn được đúng một lần mỗi chuyến.

## 5. Bộ dữ liệu thử

*(Dùng `TRIPS` mẫu gồm 7 chuyến như trong `phan_trang.py`)*

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| Bẫy 1 — `get_page(TRIPS, " Giá tăng ", 1, 3)` | `["1. FT101 05:30 250 nghìn, 12 ghế", "2. FT103 09:15 250 nghìn, 0 ghế", "3. FT112 22:00 250 nghìn, 8 ghế"]` | Khớp 100% (3 chuyến 250 nghìn giữ đúng thứ tự mở bán `FT101 → FT103 → FT112`) |
| Bẫy 2 — `get_page(TRIPS, "giá tăng", 3, 3)` | `["7. FT102 07:00 310 nghìn, 20 ghế"]` | `["7. FT102 07:00 310 nghìn, 20 ghế"]` |
| Bẫy 3 — `get_page(TRIPS, "giá tăng", 4, 3)` | `["Trang 4 không tồn tại (có 3 trang)"]` | `["Trang 4 không tồn tại (có 3 trang)"]` |
| Bẫy 3 — `get_page(TRIPS, "giá tăng", 0, 3)` | `["Trang 0 không tồn tại (có 3 trang)"]` | `["Trang 0 không tồn tại (có 3 trang)"]` |
| Bẫy 4 — `get_page([], "rẻ", 1, 5)` | `["Tiêu chí không hợp lệ: rẻ"]` | `["Tiêu chí không hợp lệ: rẻ"]` |
| Bẫy 4 — `get_page([], "rẻ", 9, 0)` | `["Kích thước trang phải từ 1 đến 50"]` | `["Kích thước trang phải từ 1 đến 50"]` |
| Bẫy 4 — `get_page([], "giờ sớm", 2, 5)` | `["Không có chuyến"]` | `["Không có chuyến"]` |
| Bẫy 5 — 10.000 chuyến, 100 trang × 50 chuyến | Không sửa `data`, hoàn tất `< 3s` | Hoàn tất trong **`0.216s`** (`6/6` test đạt) |

## 6. Độ phức tạp

- **Một lần gọi `get_page` với `n` chuyến và kích thước trang `s`:**
  - Thời gian: **$O(n \log n + s)$** (chi phí chính nằm ở `sorted(trips, ...)` là $O(n \log n)$; cắt lát và định dạng tối đa `s` dòng là $O(s)$).
  - Bộ nhớ phụ: **$O(n)$** để lưu `sorted_trips` (và $O(s)$ cho list kết quả).
- **Khi khách đọc liên tiếp `p` trang:**
  - Tổng chi phí: **$O(p \cdot (n \log n + s))$** vì mỗi lần lật trang lại sắp xếp lại toàn bộ `n` chuyến.
  - **Ý tưởng giảm chi phí:** lưu đệm (cache) kết quả `sorted_trips` theo cặp `(dữ liệu/phiên bản tìm kiếm, tiêu chí sắp xếp)`. Khi khách chỉ bấm "Trang sau" mà tiêu chí và dữ liệu không đổi, chỉ cần cắt lát `[start_idx:end_idx]` trong **$O(s)$** thay vì xếp lại từ đầu.