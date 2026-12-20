
# Phân tích và thiết kế giải pháp `luot_dung_ma.py`

## 1. Phân tích Input / Output

| Hàm / Phương thức        | Đầu vào (kiểu dữ liệu)     | Trường hợp thường                                                                              | Các trường hợp bẫy (Edge Cases)                                                                                                                                                                                                           |
| :--------------------------- | :------------------------------- | :-------------------------------------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `normalize(text)`          | `text: str`                    | Chuỗi đã bỏ khoảng trắng hai đầu và viết in hoa (`str`).                                | `""` hoặc `"   "` -> `""`.                                                                                                                                                                                                              |
| `add_code(code, max_uses)` | `code: str`, `max_uses: int` | Thêm mã mới -> `"Đã thêm mã <CODE> (<max_uses> lượt)"`                                   | **Bẫy 3 / Bẫy 4:** Mã đã tồn tại (kể cả khác hoa thường/khoảng trắng) -> `"Mã đã tồn tại: <CODE>"` (không ghi đè số lượt).**Bẫy 4:** `max_uses < 1` -> `"Số lượt không hợp lệ: <max_uses>"`. |
| `use(customer, code)`      | `customer: str`, `code: str` | Trừ 1 lượt, lưu `(CUSTOMER, CODE)` -> `"Áp dụng <CODE> cho <CUSTOMER> (còn <r> lượt)"` | Mã chưa tồn tại -> `"Mã không tồn tại: <CODE>"`.**Bẫy 1 / Bẫy 3:** Khách đã dùng mã -> `"<CUSTOMER> đã dùng mã <CODE>"`.**Bẫy 2:** Mã hết lượt (`== 0`) -> `"Mã <CODE> đã hết lượt"`.        |
| `remaining(code)`          | `code: str`                    | Số lượt còn lại (`int >= 0`).                                                                | **Bẫy 3:** Chuẩn hóa trước khi tra cứu.Mã không tồn tại -> `-1`.                                                                                                                                                             |

## 2. Thiết kế giải pháp

- **Lưu số lượt còn lại:** Dùng `dict` (`remaining_uses: dict[str, int]`) ánh xạ `mã_chuẩn_hóa -> số_lượt_còn_lại`. Thao tác kiểm tra tồn tại, đọc và cập nhật đều đạt **$O(1)$ trung bình**.
- **Lưu lịch sử khách đã dùng mã:** Dùng `set` (`used: set[tuple[str, str]]`) lưu các cặp `(customer, code)` đã chuẩn hóa. Kiểm tra `(customer, code) in used` và `used.add((customer, code))` đều đạt **$O(1)$ trung bình**.
- **Vì sao cặp `(khách, mã)` phải là `tuple`?** Trong Python, phần tử của `set` phải là đối tượng **bất biến (immutable) và băm được (hashable)**. `tuple` gồm hai chuỗi `(str, str)` là immutable nên có `hash()` ổn định; ngược lại `list` là mutable nên không thể đưa vào `set`.
- **Đảm bảo tính toàn vẹn dữ liệu:** Mọi trường hợp từ chối đều `return` ngay, không sửa `remaining_uses` hay `used`. Khi hợp lệ, đồng thời trừ `remaining_uses[code] -= 1` và thêm `used.add((customer, code))`.

## 3. Chạy tay kịch bản `use`

Trạng thái ban đầu sau `add_code("XANH50", 2)`:
`remaining_uses = {'XANH50': 2}`, `used = set()`

| Bước | Lệnh gọi (sau chuẩn hóa) | Kết quả trả về                             | `remaining_uses['XANH50']` | `used`                                       |
| :----- | :--------------------------- | :--------------------------------------------- | :--------------------------: | :--------------------------------------------- |
| 1      | `use("KH001", "XANH50")`   | `Áp dụng XANH50 cho KH001 (còn 1 lượt)` |            `1`            | `{('KH001', 'XANH50')}`                      |
| 2      | `use("KH001", "XANH50")`   | `KH001 đã dùng mã XANH50`                |            `1`            | `{('KH001', 'XANH50')}`                      |
| 3      | `use("KH002", "XANH50")`   | `Áp dụng XANH50 cho KH002 (còn 0 lượt)` |            `0`            | `{('KH001', 'XANH50'), ('KH002', 'XANH50')}` |
| 4      | `use("KH003", "XANH50")`   | `Mã XANH50 đã hết lượt`                |            `0`            | `{('KH001', 'XANH50'), ('KH002', 'XANH50')}` |
| 5      | `use("KH001", "TET2026")`  | `Mã không tồn tại: TET2026`              |            `0`            | `{('KH001', 'XANH50'), ('KH002', 'XANH50')}` |

*(Nếu có lệnh thứ 6 lặp lại `use("KH001", "XANH50")` khi mã đã về `0` lượt: vẫn trả về `KH001 đã dùng mã XANH50`, `remaining_uses['XANH50'] = 0`, `used` không đổi.)*

## 4. Ảnh hưởng của thứ tự kiểm tra trong `use`

Thứ tự bắt buộc: **(1) tồn tại** -> **(2) đã dùng** -> **(3) còn lượt**.

- **Ví dụ:** Mã `XANH50` ban đầu có 2 lượt; `KH001` và `KH002` đã dùng nên hiện còn `0` lượt. Lúc này `KH001` gọi lại `use("KH001", "XANH50")`:
  - Kiểm tra đúng thứ tự (**đã dùng** trước **hết lượt**): trả về `"KH001 đã dùng mã XANH50"` (ghi đúng lý do từ chối do khách dùng lại).
  - Nếu đảo ngược (**hết lượt** trước **đã dùng**): trả về `"Mã XANH50 đã hết lượt"` (làm lệch thống kê lý do từ chối).

## 5. Chi phí nếu lưu lịch sử dùng mã bằng `list`

Với 100.000 yêu cầu trên 1 mã (trong đó có tối đa 60.000 khách khác nhau được ghi vào `list`):

- 60.000 yêu cầu thành công đầu tiên: mỗi lần quét `list` kích thước tăng từ 0 đến 59.999 -> khoảng $\frac{60.000 \times 59.999}{2} \approx 1,8 \times 10^9$ phép so sánh.
- 40.000 yêu cầu còn lại khi mã đã đầy: mỗi lần quét toàn bộ 60.000 phần tử -> khoảng $40.000 \times 60.000 = 2,4 \times 10^9$ phép so sánh.
- Tổng cộng xấp xỉ **$4,2 \times 10^9$ phép so sánh** ($O(n^2)$), gây chậm nghiêm trọng so với `set` chỉ tốn **$O(n)$** (~100.000 thao tác băm).

## 6. Kịch bản tự thiết kế

Khởi tạo `add_code("XANH2", 2)`, sau đó chạy xen kẽ 3 khách (`KH1`, `KH2`, `KH3`):

| Lệnh gọi                | Dự đoán trước khi chạy                | Kết quả chạy thật                       |
| :------------------------ | :------------------------------------------ | :------------------------------------------ |
| `use("KH1", "XANH2")`   | `Áp dụng XANH2 cho KH1 (còn 1 lượt)` | `Áp dụng XANH2 cho KH1 (còn 1 lượt)` |
| `use("kh1 ", " xanh2")` | `KH1 đã dùng mã XANH2`                | `KH1 đã dùng mã XANH2`                |
| `use("KH2", "XANH2")`   | `Áp dụng XANH2 cho KH2 (còn 0 lượt)` | `Áp dụng XANH2 cho KH2 (còn 0 lượt)` |
| `use("KH3", "XANH2")`   | `Mã XANH2 đã hết lượt`              | `Mã XANH2 đã hết lượt`              |
| `use("KH1", "XANH2")`   | `KH1 đã dùng mã XANH2`                | `KH1 đã dùng mã XANH2`                |

## 7. Bảng bộ dữ liệu thử (phủ đủ 5 bẫy)

| STT | Bẫy   | Đầu vào                                                   | Kết quả mong đợi                                                                | Kết quả chạy thật                                             |
| :-- | :----- | :----------------------------------------------------------- | :---------------------------------------------------------------------------------- | :---------------------------------------------------------------- |
| 1   | Bẫy 1 | `use("KH001", "XANH50")` (sau khi KH001 đã dùng)        | `KH001 đã dùng mã XANH50`                                                     | `KH001 đã dùng mã XANH50`                                   |
| 2   | Bẫy 1 | `use("KH001", "XANH20")` (mã khác, còn lượt)          | `Áp dụng XANH20 cho KH001 (còn ... lượt)`                                    | `Áp dụng XANH20 cho KH001 (còn ... lượt)`                  |
| 3   | Bẫy 2 | `use("KH003", "XANH50")` (khi `remaining == 0`)          | `Mã XANH50 đã hết lượt` (`remaining` vẫn `0`)                          | `Mã XANH50 đã hết lượt` (`remaining == 0`)              |
| 4   | Bẫy 3 | `use(" kh001 ", " xanh50 ")` (khi KH001 đã dùng XANH50) | `KH001 đã dùng mã XANH50`                                                     | `KH001 đã dùng mã XANH50`                                   |
| 5   | Bẫy 4 | `add_code("xanh50", 10)` và `add_code("TET", 0)`        | `Mã đã tồn tại: XANH50` (không ghi đè); `Số lượt không hợp lệ: 0` | `Mã đã tồn tại: XANH50`; `Số lượt không hợp lệ: 0` |
| 6   | Bẫy 5 | 100.000 yêu cầu của 80.000 khách cho mã 60.000 lượt   | Đúng 60.000 lượt thành công, `< 2s`                                         | Đúng 60.000 lượt thành công, `< 0.5s`                     |

## 8. Độ phức tạp (Big-O)

Gọi $C$ là số lượng mã khuyến mãi, $U$ là số cặp `(khách, mã)` đã áp dụng thành công, $L$ là độ dài chuỗi mã/khách:

| Hàm / Phương thức        |               Thời gian (trung bình)               |                 Bộ nhớ phụ                 | Lý do                                                    |
| :--------------------------- | :---------------------------------------------------: | :-------------------------------------------: | :-------------------------------------------------------- |
| `add_code(code, max_uses)` | $O(1)$ (hoặc $O(L)$ tính theo độ dài chuỗi) | $O(1)$ thêm vào `dict` (tổng $O(C)$) | Tra cứu và chèn 1 khóa vào `dict`.                 |
| `use(customer, code)`      |               $O(1)$ (hoặc $O(L)$)               | $O(1)$ thêm vào `set` (tổng $O(U)$) | Tra cứu `dict`, tra cứu/thêm `tuple` vào `set`. |
| `remaining(code)`          |               $O(1)$ (hoặc $O(L)$)               |                   $O(1)$                   | Tra cứu trực tiếp `dict.get(code, -1)`.              |
