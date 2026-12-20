# Phân tích lỗi `ma_khuyen_mai.py`

## 1. Chạy `python ma_khuyen_mai.py` ba lần với mã hiện tại

- **Thứ tự mã:** Không giống nhau giữa các lần chạy.
- **Giải thích:** Trong Python, `set` lưu phần tử dựa trên bảng băm (`hash()`). Python bật ngẫu nhiên hóa giá trị băm (`PYTHONHASHSEED`) ở mỗi tiến trình mới để chống tấn công va chạm băm, nên `hash()` của cùng một chuỗi thay đổi giữa các lần chạy. Do `set` không giữ thứ tự chèn, thứ tự duyệt của `list(set(...))` đổi theo từng lần chạy.

## 2. Chạy tay `clean_codes` cũ trên đợt ví dụ

Đầu vào: `["XANH50", " xanhtet ", "GIAM20", "", "XANH50", "Giam20 ", "SANBAY", "   "]`

Tập hợp kết quả của mã cũ:
`{'XANH50', 'xanhtet', 'GIAM20', '', 'Giam20', 'SANBAY'}`

Các mã sai đặc tả:

- `''`: Chưa lọc chuỗi rỗng sau `strip()`, nên cả `""` và `"   "` đều thành `""` và lọt vào kết quả.
- `'xanhtet'`: Chưa gọi `.upper()`.
- `'Giam20'`: Chưa gọi `.upper()`, nên `set` coi `'GIAM20'` và `'Giam20'` là hai khóa khác nhau.
- Thứ tự: Dùng `set` làm mất thứ tự xuất hiện lần đầu.

## 3. Thiết kế lại `clean_codes` và chạy tay

Dùng `seen` (`set`) để kiểm tra trùng và `result` (`list`) để giữ thứ tự xuất hiện lần đầu.

| Bước | `code`        | `code.strip().upper()` | Hành động | `seen`                                      | `result`                                    |
| :----- | :-------------- | :----------------------- | :----------- | :-------------------------------------------- | :-------------------------------------------- |
| 1      | `"XANH50"`    | `"XANH50"`             | Thêm        | `{'XANH50'}`                                | `['XANH50']`                                |
| 2      | `" xanhtet "` | `"XANHTET"`            | Thêm        | `{'XANH50', 'XANHTET'}`                     | `['XANH50', 'XANHTET']`                     |
| 3      | `"GIAM20"`    | `"GIAM20"`             | Thêm        | `{'XANH50', 'XANHTET', 'GIAM20'}`           | `['XANH50', 'XANHTET', 'GIAM20']`           |
| 4      | `""`          | `""`                   | Bỏ (rỗng)  | `{'XANH50', 'XANHTET', 'GIAM20'}`           | `['XANH50', 'XANHTET', 'GIAM20']`           |
| 5      | `"XANH50"`    | `"XANH50"`             | Bỏ (trùng) | `{'XANH50', 'XANHTET', 'GIAM20'}`           | `['XANH50', 'XANHTET', 'GIAM20']`           |
| 6      | `"Giam20 "`   | `"GIAM20"`             | Bỏ (trùng) | `{'XANH50', 'XANHTET', 'GIAM20'}`           | `['XANH50', 'XANHTET', 'GIAM20']`           |
| 7      | `"SANBAY"`    | `"SANBAY"`             | Thêm        | `{'XANH50', 'XANHTET', 'GIAM20', 'SANBAY'}` | `['XANH50', 'XANHTET', 'GIAM20', 'SANBAY']` |
| 8      | `"   "`       | `""`                   | Bỏ (rỗng)  | `{'XANH50', 'XANHTET', 'GIAM20', 'SANBAY'}` | `['XANH50', 'XANHTET', 'GIAM20', 'SANBAY']` |

## 4. Độ phức tạp `new_codes`

- **Mã cũ:** `old` là `list` có `m` phần tử nên `code not in old` tốn tối đa `m` bước — $O(m)$. Lặp qua `n` mã mới tốn **$O(n \cdot m)$**.
- **Mã mới:** Đổi `clean_codes(existing)` sang `set` một lần trước vòng lặp tốn $O(m)$. Mỗi phép `code not in old` trên `set` tốn $O(1)$ trung bình. Tổng chi phí cả hàm là **$O(n + m)$** trung bình.

## 5. Đo thời gian với `m = n = 5.000, 10.000, 20.000`

Khi kích thước đầu vào tăng gấp đôi:

- **Mã cũ ($O(n^2)$):** Thời gian tăng khoảng **4 lần**.
- **Mã mới ($O(n)$):** Thời gian tăng khoảng **2 lần**.

## 6. Vì sao không thể sắp xếp kết quả của `set` theo bảng chữ cái?

Sắp xếp theo bảng chữ cái trả về `['GIAM20', 'SANBAY', 'XANH50', 'XANHTET']`, làm mất thứ tự xuất hiện lần đầu trong danh sách gốc và đẩy mã chính (`XANH50`) xuống sau.

## 7. Năm bộ dữ liệu thử

1. Đợt rỗng: `clean_codes([])` -> `[]`
2. Đợt chỉ có mã rỗng và khoảng trắng: `clean_codes(["", "   ", "\t\n"])` -> `[]`
3. Cùng một mã viết ba kiểu: `clean_codes(["giam20", " GIAM20 ", "Giam20"])` -> `['GIAM20']`
4. Mã mới trùng mã cũ khác hoa thường: `new_codes(["GIAM20", "sanbay"], ["giam20", "SanBay ", "TET2026"])` -> `['TET2026']`
5. Đợt không có mã mới: `new_codes(["A1", "B2"], ["a1", " b2 "])` -> `[]`

## 8. Bộ nhớ phụ sau khi sửa

- `clean_codes`: **$O(n)$** (`seen` và `result` tối đa `n` phần tử).
- `new_codes`: **$O(n + m)$** (`old` chứa tối đa `m` phần tử và kết quả chứa tối đa `n` phần tử).
