# Phân Tích Lỗi & Giải Pháp: Tính Năng Nhiều Điểm Dừng (`Route.insert`)

## 1. Chạy tay lần chèn `"Chợ Lớn"` vào chỉ số `1` (Mã hiện tại)

* **Trạng thái ban đầu:** `_size = 3`, `_capacity = 4`, `_data = ['Đón khách', 'Bến Thành', 'Sân bay', None]`.
* Gọi `route.insert(1, "Chợ Lớn")`, vòng lặp `for j in range(1, 3)` chạy qua các giá trị `j = 1` và `j = 2`:
  * **Vòng 1 (`j = 1`):** Gán `_data[2] = _data[1]` (`'Bến Thành'`). 
    $\rightarrow$ `_data = ['Đón khách', 'Bến Thành', 'Bến Thành', None]`. 
    **Kết luận:** Chính vòng lặp này (`j = 1`) đã ghi đè và làm mất điểm dừng `"Sân bay"` tại ô chỉ số `2`.
  * **Vòng 2 (`j = 2`):** Gán `_data[3] = _data[2]` (`'Bến Thành'`). 
    $\rightarrow$ `_data = ['Đón khách', 'Bến Thành', 'Bến Thành', 'Bến Thành']`.
* Kết thúc vòng lặp, gán `_data[1] = 'Chợ Lớn'` và tăng `_size = 4`:
  $\rightarrow$ `_data = ['Đón khách', 'Chợ Lớn', 'Bến Thành', 'Bến Thành']`.

---

## 2. Viết lại vòng dịch đúng chiều & Chạy tay lại

### Vòng lặp đúng chiều
Để không ghi đè dữ liệu chưa kịp dịch, vòng lặp phải chạy ngược từ cuối mảng (`_size`) lùi về `index + 1`:

```python
for j in range(self._size, index, -1):
    self._data[j] = self._data[j - 1]
    self.moves += 1
```

### Chạy tay lại với `insert(1, "Chợ Lớn")`
* **Trạng thái đầu:** `_size = 3`, `index = 1`, `_data = ['Đón khách', 'Bến Thành', 'Sân bay', None]`.
* **Vòng 1 (`j = 3`):** `_data[3] = _data[2]` (`'Sân bay'`) 
  $\rightarrow$ `_data = ['Đón khách', 'Bến Thành', 'Sân bay', 'Sân bay']` (`moves = 1`).
* **Vòng 2 (`j = 2`):** `_data[2] = _data[1]` (`'Bến Thành'`) 
  $\rightarrow$ `_data = ['Đón khách', 'Bến Thành', 'Bến Thành', 'Sân bay']` (`moves = 2`).
* **Gán giá trị mới:** `_data[1] = 'Chợ Lớn'`, cập nhật `_size = 4` 
  $\rightarrow$ `_data = ['Đón khách', 'Chợ Lớn', 'Bến Thành', 'Sân bay']`.
* **Tổng số lần dịch (`moves`):** `2` lần.

---

## 3. Nguyên nhân gây ra `IndexError` ở lần chèn thứ hai

* Sau lần chèn thứ nhất, mảng động đã đầy với **`_size = 4`** và **`_capacity = 4`** (các chỉ số hợp lệ của `_data` chỉ nằm trong khoảng từ `0` đến `3`).
* Ở lần chèn thứ hai (`route.insert(-1, "Quận 3")`), mã hiện tại **không kiểm tra và mở rộng vùng lưu trữ (`_resize`)** trước khi thực hiện dịch chuyển phần tử.
* Đồng thời, do `index = -1` chưa được chuẩn hóa về chỉ số dương tương ứng, vòng lặp `range(-1, 4)` chạy tới `j = 3` và thực hiện lệnh `self._data[3 + 1] = self._data[3]` (tức cố gắng ghi vào `_data[4]`), vượt quá kích thước thực tế của mảng `_data` và ném ra ngoại lệ `IndexError: list assignment index out of range`.

---

## 4. Xử lý chỉ số âm (`index < 0`)

* **Mã hiện tại:** Không có nhánh xử lý cho trường hợp `index < 0`. Khi truyền `index = -1`, Python hiểu `-1` là phần tử cuối cùng của danh sách `_data` trong phép gán `self._data[-1] = value`, gây sai lệch hoàn toàn logic chèn.
* **Theo đặc tả (tương tự `list.insert`):**
  1. Nếu `index < 0`, cộng thêm độ dài hiện tại của lộ trình: `index += self._size`.
  2. Nếu sau khi cộng mà `index` vẫn nhỏ hơn `0` (trường hợp `index < -len`), gán `index = 0` để chèn vào đầu lộ trình.
* **Áp dụng cụ thể (khi `_size = 4`):**
  * Với `index = -1`: `index = -1 + 4 = 3` $\rightarrow$ Chèn vào chỉ số `3` (ngay trước điểm cuối cùng hiện tại).
  * Với `index = -99`: `index = -99 + 4 = -95 < 0` $\rightarrow$ Chuẩn hóa thành `index = 0` (chèn vào đầu lộ trình).

---

## 5. Bảng số tham chiếu phải dịch & Độ phức tạp Big-O

Xét lộ trình có $n = 6$ điểm dừng, số tham chiếu cần dịch sang phải khi chèn tại vị trí `index` ($0 \le \text{index} \le n$) tuân theo công thức: $\text{moves} = n - \text{index}$.

| Vị trí chèn (`index`) | Số tham chiếu phải dịch ($6 - \text{index}$) | Giải thích |
| :--- | :---: | :--- |
| `0` (Đầu lộ trình) | **6** | Toàn bộ 6 điểm hiện có đều phải lùi sang phải 1 vị trí. |
| `2` (Giữa lộ trình) | **4** | Các điểm ở chỉ số `2, 3, 4, 5` (4 điểm) phải lùi sang phải 1 vị trí. |
| `len` (`6` - Cuối lộ trình) | **0** | Ghi trực tiếp vào ô trống tại chỉ số `6`, không dịch phần tử nào. |

### Độ phức tạp thuật toán (Big-O) của `insert`
* **Trường hợp xấu nhất:** $O(n)$ — Xảy ra khi chèn vào đầu danh sách (`index = 0`) phải dịch chuyển toàn bộ $n$ phần tử sang phải, hoặc khi vùng lưu trữ đầy (`_size == _capacity`) phải gọi `_resize` để sao chép toàn bộ $n$ phần tử sang vùng nhớ mới.
* **Trường hợp tốt nhất:** $O(1)$ — Xảy ra khi chèn vào cuối danh sách (`index >= len`) và mảng vẫn còn sức chứa (`_size < _capacity`), không cần dịch phần tử cũng như không cần cấp phát lại bộ nhớ.

---

## 6. Bốn bộ dữ liệu kiểm thử (Test Cases)

| STT | Kịch bản thử | Trạng thái ban đầu | Thao tác gọi hàm | Kết quả mong đợi (`stops()`) | Kiểm tra trạng thái nội bộ |
| :-: | :--- | :--- | :--- | :--- | :--- |
| **1** | **Lộ trình rỗng** | `[]` (`_size=0, _cap=1`) | `insert(0, "Điểm A")` | `['Điểm A']` | `_size = 1`, `moves = 0` |
| **2** | **Chèn khi đầy** | `['A', 'B']` (`_size=2, _cap=2`) | `insert(1, "X")` | `['A', 'X', 'B']` | `_capacity = 4`, `copies = 2`, `moves = 1` |
| **3** | **Chỉ số âm** | `['A', 'B', 'C']` (`_size=3`) | `insert(-1, "X")` rồi `insert(-99, "Y")` | `['Y', 'A', 'B', 'X', 'C']` | `-1` thành `2`, `-99` thành `0` |
| **4** | **Chỉ số vượt** | `['A', 'B']` (`_size=2`) | `insert(50, "Z")` | `['A', 'B', 'Z']` | `50` thành `2` (cuối), `moves = 0` |