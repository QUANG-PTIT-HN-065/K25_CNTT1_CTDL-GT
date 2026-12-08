# PHÂN TÍCH VÀ THIẾT KẾ — PHARMACITY ORDER CLEANUP CLI

## 1. Phân tích Input / Output & Edge Cases (Bẫy dữ liệu)

Cấu trúc mỗi đơn hàng: `[ma_don, trang_thai, so_tien]` (ví dụ: `["PC1001", "MOI", 120000]`).

### Chức năng 1: Xem danh sách đơn
* **Input:** Danh sách `orders`.
* **Output:** In từng đơn theo thứ tự hiện tại kèm số thứ tự, mã đơn, trạng thái, số tiền.
* **Xử lý bẫy:** Nếu danh sách rỗng (`[]`), thông báo danh sách trống, không báo lỗi.

### Chức năng 2: Nhận đơn
* **Input:** Chuỗi `ma_don` và chuỗi `so_tien` từ bàn phím.
* **Kiểm tra hợp lệ (Bẫy 5):**
  * `ma_don`: Chuẩn hóa `.strip().upper()`. Phải dài đúng 6 ký tự, bắt đầu bằng `"PC"` và 4 ký tự sau là chữ số (`0-9`).
  * `so_tien`: Phải chuyển được sang số nguyên `int` và lớn hơn `0`.
* **Output:** Thêm `[ma_don, "MOI", so_tien]` vào cuối `orders` và in thông báo thành công. Nếu sai định dạng, in thông báo lỗi chuẩn và quay lại menu chính.

### Chức năng 3: Hủy đơn
* **Input:** Chuỗi `ma_don` từ bàn phím.
* **Xử lý:** Chuẩn hóa `.strip().upper()`. Duyệt qua `orders`, mọi đơn có `order[0] == ma_don` và `order[1] == "MOI"` thì đổi `order[1] = "HUY"`, đếm số lượng `count`.
* **Output & Bẫy 5:**
  * Nếu `count > 0`: In `Đã hủy <count> đơn.`
  * Nếu `count == 0` (mã không tồn tại hoặc tất cả đơn mã đó đều đã `"HUY"`): In thông báo không tìm thấy đơn `"MOI"` cần hủy.

### Chức năng 4: Dọn danh sách
* **Thao tác 1 — Bỏ đơn hủy (`drop_cancelled`):**
  * **Input:** `orders`.
  * **Xử lý:** Dùng `compact(orders)` dồn toàn bộ đơn `"MOI"` lên đầu mảng (giữ nguyên thứ tự - **Bẫy 1**), cắt bỏ phần thừa từ chỉ số `write` bằng `del orders[write:]`.
  * **Output:** Trả về số đơn đã bỏ `k`. In `Đã bỏ <k> đơn hủy. Còn <n> đơn.` (với `n = len(orders)`).
* **Thao tác 2 — Gộp đơn trùng liền nhau (`merge_duplicates`):**
  * **Input:** `orders`.
  * **Xử lý:** Dùng hai con trỏ `read` và `write`. Giữ phần tử đầu tiên của mỗi nhóm có cùng `ma_don` (hoặc cùng nội dung liền kề) đứng cạnh nhau. Các đơn giống mã nhưng không đứng liền nhau giữ nguyên (**Bẫy 2**). Cắt phần thừa bằng `del orders[write:]`.
  * **Output:** Trả về số đơn bị gộp `k`. In `Đã gộp <k> đơn trùng. Còn <n> đơn.`
* **Thao tác 3 — Đảo thứ tự (`reverse_in_place`):**
  * **Input:** `orders`.
  * **Xử lý:** Hai con trỏ `left = 0`, `right = len(orders) - 1`. Hoán đổi `orders[left], orders[right] = orders[right], orders[left]` cho đến khi `left >= right`. Danh sách rỗng hoặc 1 phần tử vòng lặp không chạy (**Bẫy 3**).
  * **Output:** In `Đã đảo thứ tự danh sách.`
* **Menu chính / Menu phụ nhập sai (Bẫy 5):** Không làm sập chương trình, in thông báo lựa chọn không hợp lệ và lặp lại menu.

---

## 2. Chạy tay hàm `compact(orders)` trên 9 đơn mẫu

Giả sử dữ liệu mẫu `make_orders()` gồm 9 đơn (trong đó chỉ số `2` và `6` có trạng thái `"HUY"`):
* Index 0: `["PC1001", "MOI", 50000]`
* Index 1: `["PC1002", "MOI", 120000]`
* Index 2: `["PC1003", "HUY", 80000]`
* Index 3: `["PC1003", "MOI", 80000]`
* Index 4: `["PC1004", "MOI", 45000]`
* Index 5: `["PC1005", "MOI", 200000]`
* Index 6: `["PC1006", "HUY", 30000]`
* Index 7: `["PC1005", "MOI", 200000]`
* Index 8: `["PC1007", "MOI", 95000]`

**Khởi tạo:** `write = 0`, `writes = 0` (số lần gán).

| Bước (`read`) | Phần tử đang xét | Trạng thái | Hành động | `write` sau bước | `writes` (số lần gán) | Trạng thái mảng (các mã đơn) |
| :---: | :---: | :---: | :--- | :---: | :---: | :--- |
| **0** | PC1001 | MOI | `orders[0] = orders[0]`, `write += 1` | 1 | 1 | `[1001, 1002, 1003(H), 1003, 1004, 1005, 1006(H), 1005, 1007]` |
| **1** | PC1002 | MOI | `orders[1] = orders[1]`, `write += 1` | 2 | 2 | `[1001, 1002, 1003(H), 1003, 1004, 1005, 1006(H), 1005, 1007]` |
| **2** | PC1003 | HUY | Bỏ qua | 2 | 2 | `[1001, 1002, 1003(H), 1003, 1004, 1005, 1006(H), 1005, 1007]` |
| **3** | PC1003 | MOI | `orders[2] = orders[3]`, `write += 1` | 3 | 3 | `[1001, 1002, 1003, 1003, 1004, 1005, 1006(H), 1005, 1007]` |
| **4** | PC1004 | MOI | `orders[3] = orders[4]`, `write += 1` | 4 | 4 | `[1001, 1002, 1003, 1004, 1004, 1005, 1006(H), 1005, 1007]` |
| **5** | PC1005 | MOI | `orders[4] = orders[5]`, `write += 1` | 5 | 5 | `[1001, 1002, 1003, 1004, 1005, 1005, 1006(H), 1005, 1007]` |
| **6** | PC1006 | HUY | Bỏ qua | 5 | 5 | `[1001, 1002, 1003, 1004, 1005, 1005, 1006(H), 1005, 1007]` |
| **7** | PC1005 | MOI | `orders[5] = orders[7]`, `write += 1` | 6 | 6 | `[1001, 1002, 1003, 1004, 1005, 1005, 1006(H), 1005, 1007]` |
| **8** | PC1007 | MOI | `orders[6] = orders[8]`, `write += 1` | 7 | 7 | `[1001, 1002, 1003, 1004, 1005, 1005, 1007, 1005, 1007]` |

* **Kết thúc `compact`:** Trả về `(7, 7)` (`write = 7` đơn `"MOI"`, `writes = 7` lần gán).
* **Sau khi `drop_cancelled` chạy `del orders[7:]`:** Danh sách còn 7 đơn `[PC1001, PC1002, PC1003, PC1004, PC1005, PC1005, PC1007]`.

---

## 3. So sánh hiệu năng: `remove` trong vòng lặp vs Dồn tại chỗ (Two Pointers)

| Tiêu chí | Dùng `remove()` / `pop(i)` trong vòng lặp | Dồn tại chỗ (Two Pointers) + `del orders[k:]` |
| :--- | :--- | :--- |
| **Cơ chế hoạt động** | Mỗi lần xóa 1 đơn `"HUY"`, Python phải dịch toàn bộ các phần tử phía sau lên trước 1 ô nhớ. | Duyệt 1 lượt từ trái sang phải; ghi đè trực tiếp các đơn `"MOI"` vào vị trí `write`. |
| **Số phần tử bị dịch** | Với $N = 200.000$ đơn (100.000 đơn hủy), tổng số lần dịch chuyển phần tử xấp xỉ $\frac{N^2}{4} \approx 10^{10}$ phép dịch. | Tối đa $N = 200.000$ phép gán tham chiếu. |
| **Độ phức tạp thời gian** | **$O(N^2)$** — Gây treo chương trình nhiều giây/phút khi $N$ lớn (**Bẫy 4**). | **$O(N)$** — Chạy dưới $0.05$ giây với $200.000$ đơn. |
| **Bộ nhớ phụ trợ** | $O(1)$ | $O(1)$ |

### Vì sao `del orders[k:]` ở cuối chỉ chạy một lần là chấp nhận được?
Trong Python, `list` được cài đặt dưới dạng mảng động (dynamic array) chứa các con trỏ tới đối tượng. Khi thực hiện `del orders[k:]` để cắt bỏ phần đuôi từ vị trí `k` đến hết danh sách:
1. Không có bất kỳ phần tử nào đứng sau đoạn bị xóa cần phải dịch chuyển lên trước (khác với xóa ở đầu hoặc giữa mảng).
2. Python chỉ cần giải phóng tham chiếu của $N - k$ phần tử ở cuối và cập nhật lại thuộc tính kích thước (`ob_size = k`) của list.
3. Thao tác này chỉ thực hiện **duy nhất 1 lần** sau vòng lặp với chi phí tuyến tính rất nhỏ $O(N - k)$, giữ tổng độ phức tạp toàn hàm ở mức $O(N)$.