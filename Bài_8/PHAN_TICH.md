# Phân Tích Lỗi & Đánh Giá Hiệu Năng (`phan_trang.py`)

## 1. Hàm `total_pages(n_orders, size)` — Phép chia làm tròn lên
* **Kết quả hiện tại:** Với `n_orders = 7` và `size = 3`, phép tính `7 // 3` bằng **`2`**. Phép chia lấy nguyên `//` luôn làm tròn xuống nên làm mất phần dư (1 đơn lẻ ở trang cuối).
* **Công thức làm tròn lên bằng số nguyên:**
  ```python
  (n_orders + size - 1) // size
  ```
* **Kiểm tra công thức:**
  * **6 đơn (`6, 3`):** `(6 + 3 - 1) // 3 = 8 // 3 = 2` (Đúng)
  * **7 đơn (`7, 3`):** `(7 + 3 - 1) // 3 = 9 // 3 = 3` (Đúng)
  * **0 đơn (`0, 3`):** `(0 + 3 - 1) // 3 = 2 // 3 = 0` (Đúng)

## 2. Hàm `get_page` — Chỉ số bắt đầu `start`
* **Giá trị `start` hiện tại:** Với trang 1 (`page = 1`), công thức cũ tính `start = 1 * 3 = 3`.
* **Vị trí đơn mới nhất:** Trong `newest_first`, đơn mới nhất (`DH8007`) nằm ở chỉ số **`0`**. Việc bắt đầu từ `3` khiến hàm bỏ qua 3 đơn mới nhất và lấy từ `DH8004`.
* **Sửa công thức:** Số trang tính từ 1, nên trang 1 cần bỏ qua `0` trang trước đó:
  ```python
  start = (page - 1) * size
  ```

## 3. Lỗi hiển thị dữ liệu ở trang 0
* **Nguyên nhân:** Khi `page = 0`, công thức cũ `start = 0 * 3 = 0` trỏ thẳng vào đầu danh sách `newest_first`, trả về 3 đơn mới nhất (`DH8007`, `DH8006`, `DH8005`). Ngoài ra, số trang âm sẽ cắt ngược từ cuối danh sách.
* **Điều kiện cần kiểm tra:** Phải kiểm tra `page < 1` hoặc `size <= 0` ở đầu hàm để trả về ngay danh sách rỗng `[]`.

## 4. Bộ nhớ phụ của lát cắt `orders[::-1]`
* **Số phần tử tạo thêm:** Với khách hàng có `50.000` đơn, lát cắt `orders[::-1]` tạo ra một danh sách bản sao mới gồm toàn bộ **`50.000` phần tử**.
* **Bộ nhớ phụ hiện tại:** $O(n)$ (với $n$ là tổng số đơn hàng).

## 5. Tối ưu `get_page` về bộ nhớ phụ $O(\text{size})$
* **Vị trí đơn mới nhất của trang `page` trong `orders`:**
  Danh sách `orders` độ dài $n$ xếp từ cũ (`0`) đến mới (`n - 1`). Đơn mới nhất của trang `page` nằm ở chỉ số:
  $$\text{start\_idx} = n - 1 - (\text{page} - 1) \times \text{size}$$
* **Mã nguồn viết lại:**
  ```python
  def get_page(orders, page, size):
      n = len(orders)
      if page < 1 or size <= 0:
          return []
      start_idx = n - 1 - (page - 1) * size
      if start_idx < 0:
          return []
      end_idx = max(-1, start_idx - size)
      return [orders[i] for i in range(start_idx, end_idx, -1)]
  ```
* **Chạy tay với trang 2 (`n = 7`, `page = 2`, `size = 3`):**
  1. `start_idx = 7 - 1 - (2 - 1) * 3 = 3` (`orders[3]` là `'DH8004'`).
  2. `end_idx = max(-1, 3 - 3) = 0`.
  3. Vòng lặp `range(3, 0, -1)` duyệt qua các chỉ số `3, 2, 1`.
  4. Kết quả trả về: `['DH8004', 'DH8003', 'DH8002']`.

## 6. Bảng so sánh độ phức tạp của `get_page`

| Phiên bản `get_page` | Thời gian (Big-O) | Bộ nhớ phụ (Big-O) | Giải thích ngắn gọn |
| :--- | :--- | :--- | :--- |
| **Trước khi sửa** | $O(n)$ | $O(n)$ | Sao chép và đảo ngược toàn bộ $n$ phần tử trước khi cắt trang. |
| **Sau khi sửa** | $O(\text{size})$ | $O(\text{size})$ | Tính chỉ số trực tiếp và chỉ tạo list chứa tối đa $\text{size}$ phần tử. |