# PHAN_TICH.md — Thiết kế module An Khang Prescription CLI

## 1. Input / Output theo chức năng và các Edge Cases (Bẫy dữ liệu)

### Cấu trúc dữ liệu cốt lõi
* **`orders_by_id` (`dict[str, dict]`)**: Ánh xạ mã đơn (`"DT0001"`, ...) tới thông tin đơn:
  ```python
  {
      "DT0001": {
          "id": "DT0001",
          "phone": "0912345678",
          "items": [("PARA", 2), ("VITC", 2)],
      }
  }

  ## 2. Luồng chương trình

### Các bước / Mã giả tổng quát
1. **Khởi tạo (`make_book()`)**: Nạp sẵn 3 đơn `DT0001`, `DT0002`, `DT0003` của 2 khách vào `orders_by_id` và `order_ids_by_phone`; đặt `next_seq = 4`.
2. **Vòng lặp menu chính**: In menu chính (`1`–`4`). Nếu nhập sai lựa chọn, báo lỗi và in lại menu.
3. **Nhánh `1` (Tạo đơn)**:
   * Nhập SĐT (`.strip()`), kiểm tra 10 chữ số và bắt đầu bằng `'0'`.
   * Tách chuỗi thuốc theo `','`, kiểm tra từng phần tử (`.strip()`), tách theo `'x'` (hoặc `'X'`), kiểm tra mã `2`–`8` ký tự chữ/số (chuẩn hóa chữ hoa) và số lượng `1`–`10`, dùng `set` kiểm tra trùng mã trong đơn.
   * Khi mọi bước đều hợp lệ: cấp `f"DT{next_seq:04d}"`, tăng `next_seq += 1`, lưu vào `orders_by_id` và `order_ids_by_phone.setdefault(phone, []).append(order_id)`.
4. **Nhánh `2` (Tra cứu theo khách)**:
   * Nhập SĐT (`.strip()`), lấy danh sách mã đơn từ `order_ids_by_phone.get(phone)`. Nếu rỗng hoặc không có, báo `Khách <số> chưa có đơn`.
   * Menu phụ `1`: in danh sách mã đơn theo thứ tự tạo.
   * Menu phụ `2`: cộng số lượng theo mã thuốc qua các đơn của khách; chọn mã có tổng cao nhất (bằng nhau thì lấy mã xuất hiện trước).
5. **Nhánh `3` (Hủy đơn)**: Nhập mã đơn; nếu có trong `orders_by_id` thì xóa khỏi `orders_by_id` và `order_ids_by_phone[phone]`, nếu không có thì báo `Không có đơn <MÃ>`.
6. **Nhánh `4` (Thoát)**: Thoát khỏi vòng lặp chương trình.

---

## 3. Trạng thái hai `dict` sau từng thao tác của màn hình mẫu

Sổ mẫu `make_book()` khởi tạo: `DT0001` (khách `0912345678`: `PARA x2, VITC x2`), `DT0002` (khách `0901112233`: `PARA x1`), `DT0003` (khách `0912345678`: `VITC x2`), với `next_seq = 4`.

* **Khởi tạo (`make_book()`)**:
  * `orders_by_id` có 3 khóa: `DT0001`, `DT0002`, `DT0003`.
  * `order_ids_by_phone`: `"0912345678": ["DT0001", "DT0003"]`, `"0901112233": ["DT0002"]`.
* **Thao tác 1 (Chọn `2` -> `0912345678` -> `1`)**: Chỉ đọc dữ liệu; cả hai `dict` giữ nguyên.
* **Thao tác 2 (Chọn `2` -> `0912345678` -> `2`)**: Chỉ đọc và cộng dồn số lượng từ `DT0001`, `DT0003`; cả hai `dict` giữ nguyên.
* **Thao tác 3 (Chọn `1` -> `0987654321` -> `PARA x1, VITC x2, para x3`)**: Lỗi trùng `PARA` -> bị từ chối; cả hai `dict` giữ nguyên (`0987654321` chưa được thêm), `next_seq` vẫn là `4`.
* **Thao tác 4 (Chọn `1` -> `0987654321` -> `AMOX 2`)**: Lỗi sai dạng -> bị từ chối; cả hai `dict` giữ nguyên, `next_seq` vẫn là `4`.

---

## 4. Lý do tạo mã đơn sau khi kiểm tra xong & Phân tích Big-O

### Vì sao tạo mã đơn sau khi đã kiểm tra xong dữ liệu?
* **Không làm nhảy mã đơn**: Đơn lỗi bị loại bỏ trước khi cấp số nên dãy `DTxxxx` luôn liên tục.
* **Đảm bảo tính toàn vẹn dữ liệu**: Chỉ ghi vào `orders_by_id` và `order_ids_by_phone` khi toàn bộ dữ liệu đầu vào hợp lệ, không cần dọn dẹp dữ liệu lỗi.

### So sánh Big-O: Tra đơn theo khách (`dict` của `list`) vs. Duyệt `list` toàn bộ đơn

| Tiêu chí | `dict` của `list` + `orders_by_id` | Duyệt `list` toàn bộ đơn |
| :--- | :--- | :--- |
| **Tìm danh sách đơn của 1 khách** | `O(1)` tra khóa SĐT, lấy `k` mã đơn | `O(N)` quét toàn bộ `N` đơn của chuỗi |
| **Tính thuốc mua nhiều nhất của khách** | `O(k * m)` với `k` là số đơn của khách, `m` là số dòng thuốc/đơn | `O(N * m)` phải lọc SĐT trên mọi đơn |
| **3.000 lần tra trên 30.000 đơn, 3.000 khách** | Khoảng `30.000` lượt truy cập đơn (`k` trung bình ~10), hoàn thành nhanh trong `< 3` giây | `3.000 * 30.000` = `90.000.000` lượt duyệt, tốn thời gian hơn nhiều |