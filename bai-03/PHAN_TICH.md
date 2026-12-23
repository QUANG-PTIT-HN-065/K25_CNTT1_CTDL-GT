# Phân tích và thiết kế: lịch suất chiếu Galaxy

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem suất chiếu | Lựa chọn menu phụ: `"1"` (theo giờ) hoặc `"2"` (theo ghế trống) | Danh sách các suất định dạng `<mã> \| <giờ> \| <tên phim> \| <số ghế> ghế trống` (0 ghế in `Hết vé`), cuối danh sách in `(xếp xong sau <k> lượt)`. Danh sách gốc không đổi. | Menu phụ khác `"1"`, `"2"`: `Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.`<br>Cùng khóa (S1 và S5 đều 42 ghế): `S1` đứng trước `S5`.<br>Lịch đã xếp: chạy đúng 1 lượt; lệch 1 cặp kề nhau: chạy 2 lượt; lịch rỗng: `([], 0)`. |
| 2. Thêm suất chiếu | `code` (`str`), `film` (`str`), `time_text` (`str` dạng `HH:MM`), `seats_text` (`str` số nguyên `0..200`) | `Đã thêm suất <MÃ>` (mã đã được chuẩn hóa in hoa, loại khoảng trắng thừa). | Mã trống hoặc đã tồn tại: `Lỗi: Mã suất trống hoặc đã có: <MÃ>`<br>Tên phim trống: `Lỗi: Tên phim không được để trống`<br>Giờ sai (`07:59`, `24:00`, `9:15`, `09:60`, `09-15`, chữ, rỗng): `Lỗi: Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59`<br>Số ghế không nguyên hoặc ngoài `[0, 200]`: `Lỗi: Số ghế phải là số nguyên từ 0 đến 200` |
| 3. Đặt vé | `code` (`str`, không phân biệt hoa thường), `qty_text` (`str` số nguyên `1..10`) | `Đặt vé thành công. Còn <k> ghế` (trừ trực tiếp số ghế của suất). | Mã không tồn tại: `Lỗi: Không có suất <MÃ>`<br>Số vé không nguyên hoặc ngoài `[1, 10]` (`0`, `11`, chữ): `Lỗi: Số vé phải từ 1 đến 10`<br>Số vé lớn hơn ghế còn lại (kể cả suất 0 ghế): `Lỗi: Suất <MÃ> chỉ còn <k> ghế` (không đổi số ghế) |
| 4. Thoát | Lựa chọn `"4"` | `Tạm biệt!` và kết thúc vòng lặp chương trình. | Lựa chọn menu chính khác `1..4`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

## 2. Luồng chương trình (cả menu phụ)

1. Khởi tạo danh sách suất chiếu mẫu `shows = make_shows()`.
2. Lặp vô hạn (`while True`):
   - In menu chính bằng `show_menu()`.
   - Đọc `choice = input("Chọn chức năng (1-4): ").strip()`.
   - Nếu `choice == "1"`:
     - In menu phụ: `1. Theo giờ chiếu`, `2. Theo ghế trống`.
     - Đọc `sort_choice = input("Xếp theo (1-2): ").strip()`.
     - Nếu `sort_choice == "1"` thì `mode = "gio"`, nếu `"2"` thì `mode = "ghe"`, ngược lại in `Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.` rồi quay lại menu chính.
     - Gọi `sorted_list, pass_count = sort_shows(shows, mode)` (không sửa `shows`).
     - In từng suất (suất có 0 ghế hiển thị `Hết vé`), sau đó in `(xếp xong sau <pass_count> lượt)`.
   - Nếu `choice == "2"`:
     - Nhập lần lượt `code`, `film`, `time_text`, `seats_text`.
     - Trong khối `try ... except ValueError as error`: gọi `add_show(...)`. Thành công thì in `Đã thêm suất <MÃ>`, lỗi thì in `Lỗi: <error>`.
   - Nếu `choice == "3"`:
     - Nhập `code`, `qty_text`.
     - Trong khối `try ... except ValueError as error`: gọi `book(...)`. Thành công thì in `Đặt vé thành công. Còn <remaining_seats> ghế`, lỗi thì in `Lỗi: <error>`.
   - Nếu `choice == "4"`:
     - In `Tạm biệt!` và thoát vòng lặp (`break`).
   - Ngược lại:
     - In `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.`.

## 3. Hàm so sánh cho hai cách xếp

Mỗi suất chiếu có cấu trúc `[mã, tên_phim, giờ_HH:MM, số_ghế_trống]`. Hàm `comes_before(show_a, show_b, mode)` trả về `True` khi `show_a` cần đứng trước `show_b`:

- **Chế độ `"gio"` (giờ chiếu tăng dần, cùng giờ thì mã tăng dần):**
  - Nếu `show_a[2] != show_b[2]`: trả về `show_a[2] < show_b[2]` (do định dạng cố định `HH:MM` 2 chữ số nên so sánh chuỗi tương đương so sánh thời gian).
  - Nếu bằng giờ: trả về `show_a[0].upper() < show_b[0].upper()`.
- **Chế độ `"ghe"` (ghế trống giảm dần, cùng số ghế thì mã tăng dần):**
  - Nếu `show_a[3] != show_b[3]`: trả về `show_a[3] > show_b[3]`.
  - Nếu bằng số ghế: trả về `show_a[0].upper() < show_b[0].upper()`. (Ví dụ `S1` và `S5` cùng 42 ghế thì `S1` đứng trước `S5`.)

## 4. Bubble sort có cờ: giải thuật, lưu đồ, chạy tay

### Giải thuật từng bước
1. Tạo bản sao sâu `copied_shows = [show[:] for show in shows]` để giữ nguyên danh sách gốc.
2. Đặt `total_shows = len(copied_shows)`. Nếu `total_shows == 0`, trả về `([], 0)`.
3. Khởi tạo `pass_count = 0`.
4. Lặp `pass_index` từ `0` đến `total_shows - 2`:
   - Đặt cờ `swapped = False` và tăng `pass_count += 1`.
   - Lặp `idx` từ `0` đến `total_shows - 2 - pass_index`:
     - Nếu `comes_before(copied_shows[idx + 1], copied_shows[idx], mode)` là `True`:
       - Đổi chỗ `copied_shows[idx]` và `copied_shows[idx + 1]`.
       - Gán `swapped = True`.
   - Nếu `swapped == False`: thoát vòng lặp sớm (`break`).
5. Trả về `(copied_shows, pass_count)`.

### Lưu đồ thuật toán

```mermaid
flowchart TD
    A["Bắt đầu: shows, mode"] --> B["Sao chép sâu sang copied_shows"]
    B --> C{"total_shows == 0?"}
    C -- Có --> D["Trả về ([], 0)"]
    C -- Không --> E["pass_count = 0, pass_index = 0"]
    E --> F{"pass_index < total_shows - 1?"}
    F -- Không --> L["Trả về (copied_shows, pass_count)"]
    F -- Có --> G["swapped = False; pass_count += 1"]
    G --> H["Duyệt idx từ 0 đến total_shows - 2 - pass_index"]
    H --> I{"comes_before(copied_shows[idx+1], copied_shows[idx], mode)?"}
    I -- Có --> J["Đổi chỗ 2 phần tử; swapped = True"]
    I -- Không --> K["Tiếp tục idx"]
    J --> K
    K --> M{"swapped == False?"}
    M -- Có --> L
    M -- Không --> N["pass_index += 1"]
    N --> F
```

### Chạy tay xếp theo giờ (`mode = "gio"`) trên 5 suất mẫu

Trạng thái ban đầu:
`[S1(19:30), S2(09:15), S3(14:00), S4(10:45), S5(21:50)]`

- **Lượt 1** (`pass_index = 0`, xét `idx = 0..3`):
  - `idx = 0`: so `S2(09:15)` với `S1(19:30)` → đổi chỗ → `[S2, S1, S3, S4, S5]`
  - `idx = 1`: so `S3(14:00)` với `S1(19:30)` → đổi chỗ → `[S2, S3, S1, S4, S5]`
  - `idx = 2`: so `S4(10:45)` với `S1(19:30)` → đổi chỗ → `[S2, S3, S4, S1, S5]`
  - `idx = 3`: so `S5(21:50)` với `S1(19:30)` → không đổi
  - Kết quả sau lượt 1: `[S2(09:15), S3(14:00), S4(10:45), S1(19:30), S5(21:50)]`, cờ `swapped = True`, `pass_count = 1`.

- **Lượt 2** (`pass_index = 1`, xét `idx = 0..2`):
  - `idx = 0`: so `S3(14:00)` với `S2(09:15)` → không đổi
  - `idx = 1`: so `S4(10:45)` với `S3(14:00)` → đổi chỗ → `[S2, S4, S3, S1, S5]`
  - `idx = 2`: so `S1(19:30)` với `S3(14:00)` → không đổi
  - Kết quả sau lượt 2: `[S2(09:15), S4(10:45), S3(14:00), S1(19:30), S5(21:50)]`, cờ `swapped = True`, `pass_count = 2`.

- **Lượt 3** (`pass_index = 2`, xét `idx = 0..1`):
  - `idx = 0`: so `S4(10:45)` với `S2(09:15)` → không đổi
  - `idx = 1`: so `S3(14:00)` với `S4(10:45)` → không đổi
  - Kết quả sau lượt 3: `[S2(09:15), S4(10:45), S3(14:00), S1(19:30), S5(21:50)]`, cờ `swapped = False`, `pass_count = 3` → dừng sớm (`break`).

**Vì sao lượt 3 không đổi chỗ mà vẫn phải chạy?**
Ở cuối lượt 2, thuật toán có thực hiện phép đổi chỗ (`S4` và `S3`, tức `swapped = True`). Bubble sort chỉ biết danh sách **chắc chắn** đã có thứ tự toàn cục khi quét trọn một lượt mà không phát sinh bất kỳ lần đổi chỗ nào (`swapped = False`). Vì vậy, lượt 3 vẫn bắt buộc chạy để kiểm chứng rằng toàn bộ phần chưa cố định đã nằm đúng thứ tự; nhờ đó lịch đã xếp sẵn luôn kết thúc sau đúng 1 lượt và lịch gần xếp xong dừng rất sớm.
