## 1. Phân tích Input / Output & Xử lý Edge Cases

* **`parse_hour(text)`**:
  * **Input / Output**: Nhận chuỗi `str` $\rightarrow$ trả về giờ `int` (`0..23`) nếu hợp lệ, ngược lại trả về `None`.
  * **Xử lý bẫy**: `.strip()` loại bỏ khoảng trắng thừa (`" 09:05 "` $\rightarrow$ `9`); sai độ dài (`"9:05"`), sai ký tự (`"ab:cd"`), rỗng (`""`) hoặc ngoài miền (`"24:10"`, `"07:60"`) đều trả về `None` mà không làm sập chương trình.
* **`count_by_hour(times)`**:
  * **Input / Output**: Nhận `list[str]` $\rightarrow$ trả về `(counts, invalid_count)` với `counts` là mảng 24 số nguyên và `invalid_count` là số dòng lỗi.
  * **Xử lý bẫy**: Danh sách rỗng hoặc toàn lỗi trả về `([0]*24, len(times))`.
* **`peak_hour_message(times)`**:
  * **Input / Output**: Nhận `list[str]` $\rightarrow$ trả về chuỗi thông báo `str`.
  * **Xử lý bẫy**: Giờ bằng nhau thì chọn giờ sớm hơn; giờ 1 chữ số định dạng 2 chữ số (`00`, `08`); khi không có đơn hợp lệ (`max_orders == 0`) báo *"Chưa có đơn hàng hợp lệ. Bỏ qua X dòng lỗi."*

## 2. Thiết kế giải pháp (Counting Array)

* **Lý do chọn 24 ô đếm**: Bài toán chỉ cần tần suất đơn theo khung giờ tròn (`0..23`), không cần lưu chi tiết từng đơn. Mảng cố định 24 phần tử giúp ánh xạ trực tiếp `counts[hour] += 1` với bộ nhớ $O(1)$.
* **Trạng thái 24 ô đếm với dữ liệu mẫu** (các ô khác `0`):
  * `counts[9] = 1` (`" 09:05 "`)
  * `counts[13] = 1` (`"13:30"`)
  * `counts[20] = 3` (`"20:15"`, `"20:47"`, `"20:00"`)
  * `counts[21] = 1` (`"21:02"`)

## 3. Thứ tự kiểm tra trong `parse_hour(text)`

1. Kiểm tra kiểu `str` và cắt khoảng trắng hai đầu (`clean = text.strip()`).
2. Kiểm tra độ dài `len(clean) == 5` và dấu ngăn cách `clean[2] == ":"`.
3. Kiểm tra 4 ký tự giờ/phút đều là chữ số ASCII (`0-9`).
4. Ép kiểu `int` và kiểm tra miền hợp lệ: `0 <= hour <= 23` và `0 <= minute <= 59`.

* **Vì sao kiểm tra độ dài & dấu `:` trước `int()`?** Tránh phát sinh ngoại lệ `ValueError` khi gặp chuỗi rác (`"ab:cd"`, `""`, `"9:05"`), giúp chương trình chạy mượt và đếm vào số dòng lỗi thay vì dừng đột ngột.

## 4. Mã giả `peak_hour_message(times)`

```text
counts, invalid_count <- count_by_hour(times)
best_hour <- 0; max_orders <- counts[0]
FOR h FROM 1 TO 23:
    IF counts[h] > max_orders:   // Dùng dấu ">" (lớn hơn hẳn) để giữ lại giờ sớm hơn khi bằng nhau
        max_orders <- counts[h]
        best_hour <- h
IF max_orders == 0:
    RETURN "Chưa có đơn hàng hợp lệ. Bỏ qua " + invalid_count + " dòng lỗi."
RETURN "Giờ cao điểm: " + pad2(best_hour) + ":00 - " + pad2(best_hour) + ":59 (" + max_orders + " đơn). Bỏ qua " + invalid_count + " dòng lỗi."
```

## 5. Mở rộng tìm khung giờ vắng nhất (có $\ge 1$ đơn)

* **Thay đổi thiết kế**: Giữ nguyên mảng 24 ô đếm; thêm 2 biến đơn `quiet_hour` và `min_orders` trong vòng lặp `0..23` để cập nhật khung giờ có `counts[h] > 0` nhỏ nhất.
* **Độ phức tạp**: **Không đổi** — thời gian vẫn là $O(n)$ và bộ nhớ phụ vẫn là $O(1)$.

## 6. Độ phức tạp thuật toán (Big-O)

| Hàm | Thời gian | Bộ nhớ phụ | Ghi chú |
| :--- | :--- | :--- | :--- |
| `parse_hour(text)` | $O(1)$ | $O(1)$ | Xử lý chuỗi cố định 5 ký tự. |
| `count_by_hour(times)` | $O(n)$ | $O(1)$ | Duyệt $n$ dòng 1 lần; mảng 24 phần tử cố định. |
| `peak_hour_message(times)` | $O(n)$ | $O(1)$ | Gọi `count_by_hour` ($O(n)$) + duyệt 24 ô ($O(1)$). |

* **So với cách lưu list rồi sắp xếp**: Cách lưu list và sắp xếp tốn **$O(n \log n)$** thời gian và **$O(n)$** bộ nhớ phụ; trong khi 24 ô đếm chỉ tốn **$O(n)$** thời gian và **$O(1)$** bộ nhớ phụ (tối ưu vượt trội khi $n$ lên tới hàng trăm nghìn đơn).