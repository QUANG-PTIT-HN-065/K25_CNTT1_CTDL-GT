# PHÂN TÍCH VÀ THIẾT KẾ — AN KHANG PRESCRIPTION CLI

## 1. Input / Output của từng chức năng (thường và các bẫy)

### Chức năng 1 — Tạo đơn (`add_order`)
- **Input:** `phone` (chuỗi số điện thoại), `items_str` (chuỗi các dòng thuốc cách nhau bởi dấu phẩy `,`).
- **Output (hợp lệ):** Tạo mã đơn `DTxxxx`, lưu vào `book` và thêm vào danh sách mã đơn của khách trong `by_phone`, trả về `(order_id, next_num + 1)`. CLI in: `Đã tạo đơn: DTxxxx`.
- **Các bẫy / lỗi (`ValueError`):**
  - **SĐT sai:** không đủ 10 chữ số sau khi bỏ khoảng trắng hoặc không bắt đầu bằng `0` → `Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`.
  - **Bẫy 1 (Thuốc lặp viết khác kiểu):** ví dụ `PARA x1, VITC x2, para x3` (so sánh không phân biệt hoa/thường bằng `set` sau khi `.upper()`) → `Thuốc lặp trong đơn: PARA`.
  - **Bẫy 2 (Dòng thuốc sai dạng):** thiếu `x`, số lượng `0` hoặc `11`, mã `< 2` hoặc `> 8` ký tự, có ký tự đặc biệt (VD: `PA_RA x1`), dòng rỗng giữa hai dấu phẩy (`PARA x1, , VITC x2`) → `Dòng thuốc sai dạng: <phần sai>`.
  - **Bẫy 3 (Mã đơn liên tục):** mọi đơn lỗi đều bị ném ngoại lệ trước khi sinh mã `DTxxxx`, nên `next_num` không tăng.

### Chức năng 2 — Tra cứu theo khách (`orders_of`, `top_medicine`)
- **Input:** `phone`, lựa chọn menu phụ (`1` hoặc `2`).
- **Output (hợp lệ):**
  - Menu phụ `1`: danh sách mã đơn theo thứ tự tạo → `Các đơn: DT0001, DT0003`.
  - Menu phụ `2`: thuốc có tổng số lượng cao nhất (bằng nhau lấy thuốc xuất hiện trước) → `Mua nhiều nhất: VITC (4)`.
- **Các bẫy / lỗi:**
  - Khách chưa có đơn (hoặc **Bẫy 4**: đã hủy hết đơn) → `Khách <số> chưa có đơn`.
  - Nhập menu phụ khác `1`, `2` → `Lựa chọn không hợp lệ` (không dừng chương trình).

### Chức năng 3 — Hủy đơn (`cancel_order`)
- **Input:** `order_id` (mã đơn).
- **Output (hợp lệ):** Xóa đơn khỏi `book`, xóa mã đơn khỏi `by_phone[phone]` (nếu danh sách của khách rỗng thì xóa luôn key `phone` khỏi `by_phone`). CLI in: `Đã hủy đơn <MÃ>`.
- **Các bẫy / lỗi:**
  - **Bẫy 4:** Hủy mã không tồn tại hoặc hủy lại đơn đã hủy → `Không có đơn <MÃ>`.

### Chức năng 4 — Thoát
- Thoát vòng lặp menu chính.

---

## 2. Luồng chương trình (Mã giả)

```text
KHỞI TẠO:
    book <- make_book()
    by_phone <- build_phone_index(book)
    next_num <- get_next_order_number(book)
    in menu chính lần đầu

LẶP:
    nhập lựa chọn (1-4)
    NẾU 1 (Tạo đơn):
        nhập phone, items_str
        thử validate_phone(phone) và parse_items(items_str) (dùng set chống lặp)
        nếu hợp lệ: sinh DTxxxx, ghi book & by_phone, next_num += 1
        nếu lỗi: in "Lỗi: <thông báo>", giữ nguyên next_num
    NẾU 2 (Tra cứu):
        nhập phone -> kiểm tra tồn tại trong by_phone
        nếu không có: in "Lỗi: Khách <số> chưa có đơn", quay lại menu chính
        nhập menu phụ (1: orders_of, 2: top_medicine, khác: "Lựa chọn không hợp lệ")
    NẾU 3 (Hủy đơn):
        nhập order_id -> chuẩn hóa strip().upper()
        nếu tồn tại: xóa khỏi book và by_phone (xóa key phone nếu rỗng)
        nếu không: in "Lỗi: Không có đơn <MÃ>"
    NẾU 4:
        THOÁT
    KHÁC:
        in "Lựa chọn không hợp lệ"
```

---

## 3. Trạng thái hai dict sau từng thao tác của màn hình mẫu

**Ban đầu (sau `make_book()` và `build_phone_index()`):**
```python
book = {
    "DT0001": {"order_id": "DT0001", "phone": "0912345678", "items": [("PARA", 1), ("VITC", 2)]},
    "DT0002": {"order_id": "DT0002", "phone": "0987654321", "items": [("PARA", 2)]},
    "DT0003": {"order_id": "DT0003", "phone": "0912345678", "items": [("VITC", 2)]},
}
by_phone = {
    "0912345678": ["DT0001", "DT0003"],
    "0987654321": ["DT0002"],
}
```

1. **Tra cứu `0912345678` — chọn `1` (Danh sách đơn):** Chỉ đọc, hai dict giữ nguyên. In `Các đơn: DT0001, DT0003`.
2. **Tra cứu `0912345678` — chọn `2` (Thuốc mua nhiều nhất):** Chỉ đọc, hai dict giữ nguyên. Cộng dồn: `PARA: 1`, `VITC: 2 + 2 = 4`. In `Mua nhiều nhất: VITC (4)`.
3. **Tạo đơn `0987654321` — `PARA x1, VITC x2, para x3`:** Lỗi `Thuốc lặp trong đơn: PARA`. Hai dict giữ nguyên, `next_num` vẫn là `4`.
4. **Tạo đơn `0987654321` — `AMOX 2`:** Lỗi `Dòng thuốc sai dạng: AMOX 2`. Hai dict giữ nguyên, `next_num` vẫn là `4`.

---

## 4. Vì sao tạo mã đơn sau khi kiểm tra dữ liệu?

- Tránh "nhảy số" / mất liên tục của dãy mã đơn `DTxxxx` khi người dùng nhập sai SĐT, sai định dạng dòng thuốc hoặc nhập trùng thuốc (**Bẫy 3**).
- Đảm bảo tính toàn vẹn dữ liệu: chỉ khi toàn bộ dữ liệu đầu vào đã hợp lệ mới cấp mã, ghi vào `book` và cập nhật `by_phone`.

---

## 5. Phân tích độ phức tạp (Big-O)

Gọi $N$ là tổng số đơn hàng (30.000), $K$ là số đơn của một khách (trung bình ~10), $Q$ là số lần tra cứu (3.000).

| Cách làm | Tra 1 khách | $Q$ lần tra cứu |
|---|---|---|
| Duyệt `list` toàn bộ đơn | $O(N)$ | $O(Q \cdot N)$ ($\approx 90.000.000$ phép duyệt) |
| Dùng `dict` `by_phone` | $O(1)$ lấy list mã đơn; $O(K)$ để in hoặc thống kê thuốc | $O(Q \cdot K)$ |

- Nhờ `by_phone` (`dict` ánh xạ `phone -> list[order_id]`), mỗi lần tra chỉ truy cập đúng $K$ đơn của khách đó thay vì duyệt cả $N$ đơn của chuỗi nhà thuốc, đáp ứng dễ dàng ngưỡng `< 3 giây` ở **Bẫy 5**.
- Kiểm tra thuốc lặp trong một đơn dùng `set` với chi phí $O(1)$ trung bình mỗi dòng thuốc.