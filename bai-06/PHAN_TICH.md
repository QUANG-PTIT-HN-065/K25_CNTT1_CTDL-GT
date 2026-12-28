
# Phân tích lỗi: báo cáo số đơn theo khung giờ

## 1. List gộp của mã hiện tại

Trong mã cũ, `load_times(kho_a, kho_b)` dùng `return kho_a + kho_b` nên chỉ nối đuôi hai list mà không sắp xếp lại:

```python
['07:05', '07:40', '08:00', '09:15', '10:00', '07:30', '08:00', '08:45', '10:00', '11:20']
```

Cặp phần tử liền kề đầu tiên vi phạm thứ tự tăng dần là **`('10:00', '07:30')`** tại chỉ số **`4`** và **`5`** (vì `'10:00' > '07:30'`).

## 2. Vị trí chèn trên list chưa xếp

### Tính tay `bisect_left(legacy, "08:00")` trên list chưa xếp

`legacy = ['07:05', '07:40', '08:00', '09:15', '10:00', '07:30', '08:00', '08:45', '10:00', '11:20']` (`len = 10`)

1. `lo = 0, hi = 10` -> `mid = 5`, `legacy[5] = '07:30' < '08:00'` -> `lo = 6`.
2. `lo = 6, hi = 10` -> `mid = 8`, `legacy[8] = '10:00' >= '08:00'` -> `hi = 8`.
3. `lo = 6, hi = 8` -> `mid = 7`, `legacy[7] = '08:45' >= '08:00'` -> `hi = 7`.
4. `lo = 6, hi = 7` -> `mid = 6`, `legacy[6] = '08:00' >= '08:00'` -> `hi = 6`.

Kết quả: **`bisect_left(legacy, "08:00") = 6`** (trong khi số đơn thực sự trước `08:00` chỉ là `3`).

### Tính tay `bisect_left(fixed, "08:00")` trên list đã xếp đúng

`fixed = ['07:05', '07:30', '07:40', '08:00', '08:00', '08:45', '09:15', '10:00', '10:00', '11:20']` (`len = 10`)

1. `lo = 0, hi = 10` -> `mid = 5`, `fixed[5] = '08:45' >= '08:00'` -> `hi = 5`.
2. `lo = 0, hi = 5` -> `mid = 2`, `fixed[2] = '07:40' < '08:00'` -> `lo = 3`.
3. `lo = 3, hi = 5` -> `mid = 4`, `fixed[4] = '08:00' >= '08:00'` -> `hi = 4`.
4. `lo = 3, hi = 4` -> `mid = 3`, `fixed[3] = '08:00' >= '08:00'` -> `hi = 3`.

Kết quả: **`bisect_left(fixed, "08:00") = 3`** (đúng bằng 3 đơn `'07:05'`, `'07:30'`, `'07:40'`).

**Giải thích:** `bisect_left` dùng tìm kiếm nhị phân và giả định mọi phần tử bên trái `mid` đều nhỏ hơn hoặc bằng `a[mid]`. Trên `legacy`, tại `mid = 5` có `'07:30' < '08:00'`, thuật toán loại bỏ luôn cả nửa trái `0..5` — vô tình bỏ qua cả `'08:00'`, `'09:15'`, `'10:00'` nằm trước đó. Do vậy vị trí chèn trả về không còn ý nghĩa là "số đơn trước 08:00".

## 3. Ngày chỉ có một kho

Mỗi kho tự gửi danh sách **đã xếp tăng dần**. Khi ngày chỉ có một kho (kho kia rỗng), phép nối `kho_a + []` hoặc `[] + kho_b` vẫn bảo toàn nguyên vẹn thứ tự tăng dần của list gốc, nên `bisect` hoạt động đúng về mặt thứ tự. (Tuy nhiên lỗi đếm trùng ở biên do `bisect_right` trong `count_in_window` vẫn có thể xảy ra nếu có đơn đúng vào giờ biên.)

## 4. Lỗi đếm trùng ở biên

Sau khi sửa `load_times` thành `sorted(kho_a + kho_b)` nhưng **chưa** sửa `count_in_window`, dòng gây sai là:

```python
return bisect_right(times, end) - bisect_left(times, start)
```

| Giờ        | bisect_left | bisect_right |
| ----------- | ----------: | -----------: |
| `"08:00"` |           3 |            5 |
| `"10:00"` |           7 |            9 |
| `"12:00"` |          10 |           10 |

Với `bisect_right(times, end)`:

- `07:00 - 08:00`: `bisect_right("08:00") - bisect_left("07:00") = 5 - 0 = 5` đơn (đếm thừa 2 đơn `08:00`).
- `08:00 - 10:00`: `bisect_right("10:00") - bisect_left("08:00") = 9 - 3 = 6` đơn (đếm thừa 2 đơn `10:00`).
- `10:00 - 12:00`: `bisect_right("12:00") - bisect_left("10:00") = 10 - 7 = 3` đơn.
- Tổng ba khung = `5 + 6 + 3 = 14 / 10` (chênh đúng 4 đơn so với thực tế do 2 đơn `08:00` và 2 đơn `10:00` đều bị đếm hai lần).

## 5. Quy ước [start, end) và hàm bisect

- **`bisect_left(times, x)`** trả về số phần tử có giá trị **nhỏ hơn hẳn** `x` (`t < x`).
- Với khung nửa mở **`[start, end)`** (gồm `start`, không gồm `end`), số đơn cần đếm là số phần tử thỏa `start <= t < end`:

  $$
  \text{count} = |\{t : t < \text{end}\}| - |\{t : t < \text{start}\}| = \text{bisect\_left}(times, end) - \text{bisect\_left}(times, start)
  $$

  Nhờ cùng dùng `bisect_left`, phần tử bằng `08:00` không nằm trong khung `07:00 - 08:00` mà nằm đúng ở khung `08:00 - 10:00`. Hai khung liền nhau `[a, b)` và `[b, c)` luôn triệt tiêu `bisect_left(b)` ở giữa nên không bao giờ đếm trùng.
- Nếu quy ước đổi thành đoạn đóng **`[start, end]`** (gồm cả `start` lẫn `end`), ta cần đếm các phần tử thỏa `start <= t <= end`, khi đó dùng:

  ```python
  bisect_right(times, end) - bisect_left(times, start)
  ```

## 6. Gộp bằng sorted hay merge

Giả sử hai kho có $m$ và $n$ đơn (tổng $N = m + n$):

- **`sorted(kho_a + kho_b)`**: trong trường hợp tổng quát có độ phức tạp **$O((m + n) \log(m + n))$**. Trong thực tế Python, Timsort phát hiện sẵn 2 đoạn tăng dần (runs) nên chạy rất nhanh gần $O(m + n)$ và chỉ mất một dòng mã ngắn gọn.
- **Hàm `merge` (trộn hai list đã xếp, Session 17)**: duyệt tuyến tính bằng hai con trỏ, độ phức tạp đảm bảo **$O(m + n)$** cả trong trường hợp xấu nhất, và cũng không sửa hai list đầu vào.

Cả hai đều có độ phức tạp bộ nhớ phụ **$O(m + n)$** vì trả về list mới.

## 7. Độ phức tạp

Hàm `count_in_window(times, start, end)` chỉ thực hiện phép so sánh biên `start > end` và đúng **2 lần gọi `bisect_left`** (tìm kiếm nhị phân trên mảng $n$ phần tử), không có vòng lặp duyệt từng đơn.

Do đó độ phức tạp thời gian là **$O(\log n)$**, bộ nhớ phụ **$O(1)$**.

## 8. Bộ dữ liệu thử

| Dữ liệu                                                                   | Kết quả mong đợi                                                        | Kết quả sau khi sửa                        |
| --------------------------------------------------------------------------- | --------------------------------------------------------------------------- | --------------------------------------------- |
| Khung rỗng `[08:00, 08:00)` trên `times` mẫu                         | `0`                                                                       | `0`                                         |
| Khung sai `[10:00, 08:00)` trên `times` mẫu                           | `Khung giờ không hợp lệ: 10:00 - 08:00`                               | `Khung giờ không hợp lệ: 10:00 - 08:00` |
| List rỗng `[]`, khung `[07:00, 12:00)`                                 | `0`                                                                       | `0`                                         |
| Hai khung liền nhau phủ cả buổi `[07:00, 09:00)` + `[09:00, 12:00)` | `10` (bằng `len(times)`)                                               | `10`                                        |
| Giờ trùng đúng biên `[08:00, 10:00)` trên `times` mẫu            | `4` (gồm hai `08:00`, `08:45`, `09:15`; không gồm hai `10:00`) | `4`                                         |
