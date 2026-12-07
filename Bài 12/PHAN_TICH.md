# Phân Tích & Thiết Kế Giải Pháp: Tối Ưu Dọn Danh Sách Đơn GrabMerchant

## 1. Phân tích Input / Output

### 1.1. Hàm `remove_cancelled(orders)`
* **Input:** `orders` (`list[tuple[str, str]]`) — Danh sách các đơn hàng trong ngày, mỗi phần tử là bộ `(mã_đơn, trạng_thái)`.
* **Output:** `int` — Số lượng đơn đã hủy bị xóa khỏi danh sách. Danh sách `orders` được biến đổi **tại chỗ (in-place)**.
* **Hành vi trong các trường hợp:**
  * *Trường hợp thường:* Xóa mọi đơn có `is_cancelled(status) == True`, giữ nguyên thứ tự tương đối của các đơn hợp lệ, trả về số đơn đã xóa.
  * *Bẫy 1 (Đơn hủy liền nhau):* Xóa sạch toàn bộ các đơn hủy đứng cạnh nhau mà không bỏ sót đơn nào; trả về đúng tổng số đơn hủy.
  * *Bẫy 2 (Không có đơn hủy / Toàn bộ đều hủy):* 
    * Không có đơn hủy: `orders` giữ nguyên, trả về `0`.
    * Toàn bộ đều hủy: `orders` trở thành `[]` (rỗng), trả về `len(orders)` ban đầu.
  * *Bẫy 4 (Sửa tại chỗ):* Địa chỉ vùng nhớ (`id(orders)`) không thay đổi trước và sau khi gọi hàm.

### 1.2. Hàm `keep_last(orders, k)`
* **Input:** 
  * `orders` (`list[tuple[str, str]]`) — Danh sách đơn hàng hiện có.
  * `k` (`int`) — Số lượng đơn mới nhất (nằm ở cuối danh sách) cần giữ lại.
* **Output:** `int` — Số lượng đơn cũ ở đầu danh sách đã bị loại bỏ. Danh sách `orders` được biến đổi **tại chỗ**.
* **Hành vi trong các trường hợp:**
  * *Trường hợp thường ($0 < k < n$):* Giữ lại $k$ phần tử cuối cùng theo đúng thứ tự, xóa $n - k$ phần tử đầu; trả về $n - k$.
  * *Bẫy 3 ($k$ ở biên):*
    * $k \ge n$: Giữ nguyên danh sách `orders`, trả về `0`.
    * $k \le 0$: Xóa toàn bộ phần tử để `orders` thành `[]`, trả về $n$ (số đơn ban đầu).
  * *Bẫy 4 (Sửa tại chỗ):* Tham chiếu `orders` ban đầu vẫn trỏ tới chính đối tượng `list` đó.

### 1.3. Hàm `cleanup_message(orders, k)`
* **Input:** `orders` (`list[tuple[str, str]]`), `k` (`int`).
* **Output:** `str` — Chuỗi thông báo tổng hợp theo định dạng:
  `"Đã xóa {removed_cancelled} đơn hủy, bỏ {removed_old} đơn cũ, còn {len(orders)} đơn."`
* **Hành vi:** Thực thi tuần tự `remove_cancelled(orders)` trước, sau đó gọi `keep_last(orders, k)` trên cùng một `list`, rồi ghép chuỗi kết quả.

---

## 2. Thiết kế giải pháp & Chạy tay

### 2.1. Chạy tay bản cũ (`for` + `orders.remove()`) trên ví dụ 7 đơn
Giả sử danh sách ban đầu có $n = 7$ đơn:
`[('GF1', 'DONE'), ('GF2', 'CANCELLED'), ('GF3', ' cancelled '), ('GF4', 'DONE'), ('GF5', 'PENDING'), ('GF6', 'Cancelled'), ('GF7', 'DONE')]`

Bản cũ dùng vòng lặp `for order in orders:` và gọi `orders.remove(order)`:
1. **Bước 1 (chỉ số lặp `0`):** Đọc `'GF1'` (`DONE`) $\rightarrow$ Bỏ qua.
2. **Bước 2 (chỉ số lặp `1`):** Đọc `'GF2'` (`CANCELLED`) $\rightarrow$ Gọi `orders.remove(('GF2', 'CANCELLED'))`:
   * Tìm kiếm từ đầu mất **2** phép so sánh (`GF1`, `GF2`).
   * Xóa `GF2` tại index `1`, dịch 5 phần tử sau (`GF3`, `GF4`, `GF5`, `GF6`, `GF7`) sang trái 1 ô $\rightarrow$ **5 tham chiếu bị dịch**.
   * Lúc này tại index `1` là `'GF3'`, index `2` là `'GF4'`.
3. **Bước 3 (chỉ số lặp `2`):** Bộ lặp nội bộ của Python tự tăng con trỏ lên index `2` $\rightarrow$ Đọc ngay `'GF4'`! **Đơn `'GF3'` tại index `1` bị nhảy cóc và bỏ sót hoàn toàn.**
4. **Bước 4 (chỉ số lặp `3`):** Đọc `'GF5'` (`PENDING`) $\rightarrow$ Bỏ qua.
5. **Bước 5 (chỉ số lặp `4`):** Đọc `'GF6'` (`Cancelled`) $\rightarrow$ Gọi `orders.remove(('GF6', 'Cancelled'))`:
   * Tìm kiếm từ đầu qua `GF1, GF3, GF4, GF5, GF6` (**5** phép so sánh).
   * Dịch 1 phần tử sau (`GF7`) sang trái $\rightarrow$ **1 tham chiếu bị dịch**.
6. **Kết quả sai:** Còn lại 5 đơn (sót `GF3`), tổng số tham chiếu phải dịch là $5 + 1 = 6$ lần (với $n = 200.000$ đơn hủy xen kẽ, số lần dịch lên tới $\approx \frac{n^2}{4} \approx 10^{10}$ phép tính, gây treo ứng dụng).

### 2.2. Giải pháp tối ưu duyệt 1 lần (Kỹ thuật Hai Con Trỏ - Two Pointers)
Sử dụng hai biến chỉ số:
* `read_idx` (con trỏ đọc): duyệt từ `0` đến `n - 1` để kiểm tra từng đơn.
* `write_idx` (con trỏ ghi): khởi tạo bằng `0`, trỏ tới vị trí tiếp theo sẽ lưu đơn hợp lệ.

**Quy trình:**
1. Với mỗi `read_idx` từ `0` đến `n - 1`:
   * Nếu `not is_cancelled(orders[read_idx][1])`: gán `orders[write_idx] = orders[read_idx]` và tăng `write_idx += 1`.
   * Ngược lại (đơn hủy): không ghi, chỉ tăng `read_idx`.
2. Sau khi duyệt xong, toàn bộ các đơn hợp lệ đã nằm gọn từ chỉ số `0` đến `write_idx - 1`.
3. **Xử lý phần thừa ở đuôi:** Dùng lệnh cắt lát tại chỗ `del orders[write_idx:]` để xóa toàn bộ phần tử dư từ `write_idx` đến hết mảng. Số đơn đã xóa chính là `n - write_idx`.

**Chạy tay trên ví dụ 7 đơn:**
* `read_idx = 0` (`GF1`, `DONE`): `orders[0] = GF1`, `write_idx = 1`.
* `read_idx = 1` (`GF2`, `CANCELLED`): bỏ qua, `write_idx = 1`.
* `read_idx = 2` (`GF3`, ` cancelled `): bỏ qua, `write_idx = 1`.
* `read_idx = 3` (`GF4`, `DONE`): `orders[1] = GF4`, `write_idx = 2`.
* `read_idx = 4` (`GF5`, `PENDING`): `orders[2] = GF5`, `write_idx = 3`.
* `read_idx = 5` (`GF6`, `Cancelled`): bỏ qua, `write_idx = 3`.
* `read_idx = 6` (`GF7`, `DONE`): `orders[3] = GF7`, `write_idx = 4`.
* **Cắt đuôi:** `del orders[4:]` $\rightarrow$ `orders` còn `[GF1, GF4, GF5, GF7]`, trả về `7 - 4 = 3`.

### 2.3. Kiểm tra ghi đè trong `keep_last(orders, k)`
Khi giữ lại $k$ đơn cuối cùng ($0 < k < n$), số đơn cũ cần bỏ ở đầu là $\text{offset} = n - k > 0$.
Ta dời từng phần tử từ cuối lên đầu theo chiều tăng của chỉ số đích `i` (từ `0` đến `k - 1`):
```python
for i in range(k):
    orders[i] = orders[offset + i]
del orders[k:]
```
* **Có bị ghi đè đơn chưa kịp dời không?** **Không bao giờ.**
* **Giải thích:** Vì $\text{offset} = n - k > 0$, nên tại mọi bước lặp `i`, chỉ số nguồn `offset + i` luôn lớn hơn hẳn chỉ số đích `i` (`offset + i > i`). Các ô từ `0` đến `i - 1` đã được đọc xong ở các bước trước đó (hoặc nằm trong vùng $n - k$ đơn cũ cần bỏ), nên việc ghi đè vào `orders[i]` hoàn toàn an toàn.

### 2.4. Phân tích đề xuất dùng List Comprehension
Nếu viết bên trong hàm:
```python
orders = [o for o in orders if not is_cancelled(o[1])]
```
* **Có đáp ứng yêu cầu sửa tại chỗ không?** **Không.**
* **Giải thích:** Phép gán `orders = [...]` tạo ra một đối tượng `list` hoàn toàn mới trên vùng nhớ khác và chỉ gán lại biến cục bộ `orders` bên trong phạm vi hàm. Biến danh sách gốc bên ngoài (đang được màn hình và bộ đếm doanh thu tham chiếu) vẫn giữ nguyên dữ liệu cũ chưa dọn.
* **Kiểm chứng bằng toán tử `is`:**
  ```python
  a = [('GF1', 'DONE'), ('GF2', 'CANCELLED')]
  b = a
  # Nếu dùng orders = [...]: b is a là True nhưng a vẫn có 2 phần tử!
  # Nếu dùng hai con trỏ + del orders[write_idx:]:
  remove_cancelled(a)
  print(a is b)  # Kết quả: True, và cả a lẫn b đều chỉ còn [('GF1', 'DONE')]
  ```

### 2.5. Chi phí của lệnh cắt đuôi `del orders[write_idx:]`
* **Số thao tác:** Trong CPython, `list` là một mảng động chứa các con trỏ tham chiếu (`PyObject**`). Lệnh `del orders[write_idx:]` xóa một đoạn liên tiếp ở **cuối mảng** (từ `write_idx` đến `n - 1`), nên không cần dịch chuyển bất kỳ phần tử nào phía sau. CPython chỉ cần giảm kích thước mảng (`ob_size = write_idx`) và giảm bộ đếm tham chiếu (`Py_DECREF`) cho $m = n - \text{write\_idx}$ phần tử bị cắt bỏ $\rightarrow$ tốn $O(m)$ thao tác đơn giản.
* **Vì sao không làm thay đổi Big-O của cả hàm?** Vì số phần tử bị cắt bỏ $m \le n$, tổng thời gian của cả hàm là $O(n) + O(m) = O(n)$. Do đó, độ phức tạp tiệm cận vẫn giữ nguyên ở mức tuyến tính $O(n)$.

---

## 3. Bộ dữ liệu kiểm thử (Test Cases)

| STT | Kịch bản & Bẫy phủ | Đầu vào (`orders`, `k`) | Kết quả mong đợi (Tính tay) | Kết quả chạy thực tế | Trạng thái |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **1** | **Bẫy 1:** Đơn hủy đứng liền nhau | `[('G1','DONE'), ('G2','CANCELLED'), ('G3',' cancelled '), ('G4','DONE')]`, `k=5` | `remove_cancelled` $\rightarrow$ `2`<br>`orders` $\rightarrow$ `[('G1','DONE'), ('G4','DONE')]` | Đúng như mong đợi | Đạt |
| **2** | **Bẫy 2a:** Không có đơn hủy nào | `[('G1','DONE'), ('G2','PENDING')]`, `k=2` | `remove_cancelled` $\rightarrow$ `0`<br>`orders` giữ nguyên 2 đơn | Đúng như mong đợi | Đạt |
| **3** | **Bẫy 2b:** Toàn bộ đều là đơn hủy | `[('G1','CANCELLED'), ('G2','Cancelled')]`, `k=3` | `remove_cancelled` $\rightarrow$ `2`<br>`orders` $\rightarrow$ `[]` | Đúng như mong đợi | Đạt |
| **4** | **Bẫy 3a:** $k \ge \text{len}(orders)$ | `[('G1','DONE'), ('G2','DONE')]`, `k=2` và `k=10` | `keep_last` $\rightarrow$ `0`<br>`orders` giữ nguyên 2 đơn | Đúng như mong đợi | Đạt |
| **5** | **Bẫy 3b:** $k = 0$ hoặc $k < 0$ | `[('G1','DONE'), ('G2','DONE')]`, `k=0` và `k=-3` | `keep_last` $\rightarrow$ `2`<br>`orders` $\rightarrow$ `[]` | Đúng như mong đợi | Đạt |
| **6** | **Bẫy 4 & 5:** Sửa tại chỗ (`is`) & Hiệu năng $200.000$ đơn | $200.000$ đơn (1/3 hủy), `k=1000` | `ref_before is orders` là `True`<br>Xóa `66667`, bỏ `132333`, còn `1000`, chạy $< 0.05\text{s}$ | Đúng như mong đợi (`~0.03s`) | Đạt |

---

## 4. Đánh giá độ phức tạp (Big-O)

Gọi $n$ là tổng số đơn hàng ban đầu trong `orders`, $k$ là số đơn cần giữ lại ở cuối.

| Giải pháp / Hàm | Độ phức tạp Thời gian | Độ phức tạp Bộ nhớ phụ | Giải thích |
| :--- | :---: | :---: | :--- |
| **Bản cũ (`for` + `remove`)** | $O(n^2)$ | $O(1)$ | Mỗi lần gọi `remove()` mất $O(n)$ để tìm kiếm và dịch chuyển phần tử; lặp tối đa $n$ lần dẫn tới $O(n^2)$. |
| **`remove_cancelled(orders)`** | **$O(n)$** | **$O(1)$** | Duyệt mảng đúng 1 lần bằng hai con trỏ ($O(n)$) và cắt đuôi tại chỗ ($O(n)$). Chỉ dùng thêm 2 biến số nguyên. |
| **`keep_last(orders, k)`** | **$O(n)$** | **$O(1)$** | Dời tối đa $k$ phần tử lên đầu ($O(k)$) và cắt bỏ $n - k$ phần tử ở đuôi ($O(n - k)$). Tổng cộng $O(k + n - k) = O(n)$, không cấp phát mảng phụ. |
| **`cleanup_message(orders, k)`** | **$O(n)$** | **$O(1)$** | Thực thi tuần tự hai hàm $O(n)$ trên cùng một vùng nhớ danh sách ban đầu. |