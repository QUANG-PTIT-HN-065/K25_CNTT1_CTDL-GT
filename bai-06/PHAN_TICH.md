
# Phân tích và thiết kế: danh sách chờ nâng hạng Vietnam Airlines

## 1. Input / Output

| Chức năng                           | Dữ liệu nhập (kiểu)                                                                         | Kết quả in ra khi hợp lệ                                                                                                                                                                             | Thông báo trong các bẫy                                                                                                                                                                                                                                                                                                                                                                                                      |
| ------------------------------------- | ----------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **1. Xem danh sách ưu tiên** | Lựa chọn `"1"` (`str`)                                                                    | Từng dòng `<stt>. <mã> <tên> \| <hạng> \| <điểm> điểm \| <giờ>` theo thứ tự ưu tiên giảm dần (không sửa `waitlist`)                                                                   | Bẫy 1: tra `TIER_RANK` để hạng không bị xếp theo bảng chữ cái.Bẫy 2: bằng hạng -> điểm cao trước; bằng điểm -> check-in sớm trước; bằng cả giờ -> mã nhỏ trước.Bẫy 3: không dùng `reverse=True`, chỉ đổi dấu điểm.Bẫy 5: 30.000 hành khách xếp xong < 2 giây.                                                                                                                    |
| **2. Thêm hành khách chờ**  | Lựa chọn `"2"`; `code`, `name`, `tier_text`, `points_text`, `time_text` (`str`) | `Đã thêm <MÃ>` (mã viết hoa, hạng chuẩn hóa theo `TIERS`, thêm vào cuối `waitlist`)                                                                                                    | Kiểm tra theo đúng thứ tự:1. `Lỗi: Mã hành khách phải có dạng VN và 4 chữ số`2. `Lỗi: Hành khách đã trong danh sách chờ: <MÃ>`3. `Lỗi: Tên hành khách không được để trống`4. `Lỗi: Hạng thẻ phải là một trong: Bạch kim, Vàng, Titan, Bạc, Thường`5. `Lỗi: Điểm tích lũy phải là số nguyên từ 0 đến 10000000`6. `Lỗi: Giờ check-in phải có dạng HH:MM` |
| **3. Cấp ghế Thương gia**   | Lựa chọn `"3"`; `seats_text` (`str`)                                                    | Dòng `Được nâng hạng:`, danh sách `k` người được cấp (theo thứ tự ưu tiên), và `Còn <n> hành khách chờ`. Những người còn lại giữ nguyên thứ tự đăng ký (Bẫy 4). | Danh sách trống: `Lỗi: Danh sách chờ đang trống`.Số ghế không phải số nguyên trong `1..n`: `Lỗi: Số ghế phải từ 1 đến <n>`.                                                                                                                                                                                                                                                                            |
| **4. Thoát**                   | Lựa chọn `"4"` (`str`)                                                                    | `Tạm biệt!` và kết thúc chương trình                                                                                                                                                           | Nhập lựa chọn ngoài `1`–`4`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` và lặp lại menu.                                                                                                                                                                                                                                                                                                     |

## 2. Luồng chương trình

````text
Bắt đầu
  Khởi tạo waitlist = make_waitlist()
  Lặp vô hạn:
    Hiển thị menu chính (show_menu)
    Đọc choice = input("Chọn chức năng (1-4): ").strip()
    Nếu choice == "1":
      Gọi show_rows(priority_list(waitlist))
    Ngược lại nếu choice == "2":
      Đọc code, name, tier_text, points_text, time_text
      Thử:
        added_code = add_passenger(waitlist, code, name, tier_text, points_text, time_text)
        In "Đã thêm <added_code>"
      Bắt ValueError as err:
        In "Lỗi: <err>"
    Ngược lại nếu choice == "3":
      Đọc seats_text
      Thử:
        upgraded = upgrade(waitlist, seats_text)
        In "Được nâng hạng:"
        Gọi show_rows(upgraded)
        In "Còn <len(waitlist)> hành khách chờ"
      Bắt ValueError as err:
        In "Lỗi: <err>"
    Ngược lại nếu choice == "4":
      In "Tạm biệt!"
      Thoát vòng lặp
    Ngược lại:
      In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."
Kết thúc
````

**Thứ tự kiểm tra trong `add_passenger`:** mã (`VN` + 4 chữ số) -> trùng mã -> tên không rỗng -> hạng thẻ (`check_tier`) -> điểm nguyên `0..10000000` -> giờ `HH:MM` (`00:00..23:59`). Lỗi nào gặp trước sẽ báo `ValueError` ngay.

## 3. Khóa tuple, chạy tay

### Khóa tuple của `priority_list`

```python
key=lambda row: (TIER_RANK[row[2]], -row[3], row[4], row[0])
```

Trong đó mỗi phần tử `row` là `(mã, tên, hạng_thẻ, điểm, giờ_check_in)`. Python so sánh hai tuple theo thứ tự **từ trái sang phải** (so sánh từ điển):

1. `TIER_RANK[row[2]]`: số thứ tự hạng thẻ (`Bạch kim: 0`, `Vàng: 1`, `Titan: 2`, `Bạc: 3`, `Thường: 4`), tăng dần -> hạng cao đứng trước.
2. `-row[3]`: điểm tích lũy đổi dấu, tăng dần -> điểm cao có số âm nhỏ hơn nên đứng trước.
3. `row[4]`: giờ check-in định dạng cố định `HH:MM` (2 chữ số mỗi phần), tăng dần -> check-in sớm đứng trước.
4. `row[0]`: mã hành khách `VNxxxx`, tăng dần -> mã nhỏ đứng trước khi cả 3 tiêu chí trước đều bằng nhau.

### Chạy tay trên 7 hành khách mẫu

| Thứ tự sau xếp | Mã        | Tên   | Hạng thẻ | Điểm | Giờ      | Khóa tuple `(rank, -points, time, code)` |
| ----------------: | ---------- | ------ | ---------- | -----: | --------- | ------------------------------------------- |
|                 1 | `VN1003` | Chi    | Bạch kim  | 150000 | `07:20` | `(0, -150000, '07:20', 'VN1003')`         |
|                 2 | `VN1007` | Khánh | Vàng      | 120000 | `07:05` | `(1, -120000, '07:05', 'VN1007')`         |
|                 3 | `VN1004` | Dũng  | Vàng      |  88000 | `06:30` | `(1, -88000, '06:30', 'VN1004')`          |
|                 4 | `VN1002` | Bình  | Vàng      |  88000 | `06:55` | `(1, -88000, '06:55', 'VN1002')`          |
|                 5 | `VN1005` | Giang  | Titan      |  61000 | `06:10` | `(2, -61000, '06:10', 'VN1005')`          |
|                 6 | `VN1001` | An     | Bạc       |  52000 | `06:40` | `(3, -52000, '06:40', 'VN1001')`          |
|                 7 | `VN1006` | Hà    | Thường   |      0 | `06:05` | `(4, 0, '06:05', 'VN1006')`               |

Điểm cần chú ý: `VN1004` và `VN1002` cùng `rank = 1` (Vàng) và `-points = -88000`, nên Python tiếp tục so phần tử thứ 3 (`'06:30' < '06:55'`) và xếp `VN1004` trước `VN1002`.

## 4. Hai cách làm sai và kết quả sai

1. **So tên hạng thẻ như chuỗi:** `key=lambda r: (r[2], -r[3], r[4], r[0])`

   - Kết quả thực tế: `VN1001(Bạc)`, `VN1003(Bạch kim)`, `VN1006(Thường)`, `VN1005(Titan)`, `VN1007(Vàng)`, `VN1004(Vàng)`, `VN1002(Vàng)`.
   - Lý do sai: Python so theo mã Unicode của ký tự tiếng Việt (`"Bạc" < "Bạch kim" < "Thường" < "Titan" < "Vàng"`), nên **Bạc** đứng trước **Bạch kim** và **Thường** đứng trước cả **Titan** lẫn **Vàng**.
2. **Dùng khóa `(TIER_RANK[r[2]], r[3], r[4])` kèm `reverse=True`:**

   - Kết quả thực tế: `VN1006(Thường, 0, 06:05)`, `VN1001(Bạc, 52000, 06:40)`, `VN1005(Titan, 61000, 06:10)`, `VN1007(Vàng, 120000, 07:05)`, `VN1002(Vàng, 88000, 06:55)`, `VN1004(Vàng, 88000, 06:30)`, `VN1003(Bạch kim, 150000, 07:20)`.
   - Lý do sai: `reverse=True` đảo chiều **mọi** thành phần của tuple. Do đó hạng thẻ bị đảo ngược hoàn toàn (**Thường** lên đầu, **Bạch kim** xuống cuối), và giữa hai khách Vàng 88.000 điểm thì người check-in muộn hơn (`VN1002`, `06:55`) lại đứng trước người check-in sớm hơn (`VN1004`, `06:30`).

## 5. Big-O

Với $n$ là số hành khách trong danh sách chờ và $k$ là số ghế cần cấp ($1 \le k \le n$):

- **`priority_list(waitlist)`**: **$O(n \log n)$** thời gian và **$O(n)$** bộ nhớ phụ. Python dùng Timsort cho một lần gọi `sorted(...)`, mỗi phần tử chỉ tính khóa tuple đúng 1 lần ($O(1)$ mỗi lần tính khóa), không sửa danh sách gốc. *(Thực nghiệm với $n = 30{.}000$ hành khách trong `kiem_tra.py`: chạy xong trong khoảng **0,032 giây**, đạt yêu cầu dưới 2 giây.)*
- **`upgrade(waitlist, seats_text)`**: **$O(n \log n)$** thời gian và **$O(n)$** bộ nhớ phụ.
  - Gọi `priority_list(waitlist)`: $O(n \log n)$.
  - Cắt `[:k]` và tạo tập `set` các mã được nâng hạng: $O(k)$.
  - Lọc giữ lại những hành khách có mã không nằm trong tập `upgraded_codes` (tra cứu `set` là $O(1)$ trung bình): $O(n)$, đồng thời giữ nguyên thứ tự đăng ký ban đầu.
  - Tổng chi phí: $O(n \log n + k + n) = O(n \log n)$.
- **Vì sao tra `TIER_RANK[tier]` là $O(1)$**: `TIER_RANK` là một `dict` của Python được cài đặt bằng **bảng băm (hash table)**. Khi tra `TIER_RANK[row[2]]`, Python băm trực tiếp chuỗi tên hạng để nhảy tới đúng ô nhớ tương ứng thay vì duyệt tuần tự qua từng hạng thẻ trong `TIERS`, nên thời gian tra cứu trung bình không phụ thuộc vào số lượng hạng thẻ.
