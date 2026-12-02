# PHÂN TÍCH VÀ THIẾT KẾ MODULE: TGDĐ SALES BOARD CLI

## 1. Phân tích Input / Output & Edge Cases (Bẫy dữ liệu)

### Chức năng 1 — Xem bảng doanh số
* **Input:** Danh sách `staff`, lựa chọn menu phụ (`1` hoặc `2`).
* **Trường hợp thường:**
  * Chọn `1`: Hiển thị danh sách nhân viên theo đúng thứ tự nhập trong bảng gốc.
  * Chọn `2`: Hiển thị danh sách xếp hạng theo doanh số giảm dần.
* **Xử lý bẫy:**
  * *Bẫy 3 (Bảng rỗng):* Kiểm tra `staff` trước khi thao tác; nếu rỗng in `Chưa có nhân viên nào.`.
  * *Bẫy 4 (Menu sai):* Nhập khác `1`, `2` -> in `Lựa chọn không hợp lệ.`.
  * *Bẫy 1 (Doanh số bằng nhau):* Nhân viên đứng trước trong bảng gốc giữ nguyên vị trí đứng trước khi xếp hạng (ví dụ: `NV02` trước `NV04` ở mức `95 triệu`).

### Chức năng 2 — Cập nhật nhân viên
* **Input:** Danh sách `staff`, lựa chọn menu phụ (`1` hoặc `2`), mã nhân viên `code`, số tiền đơn mới `amount` (nếu chọn `1`).
* **Trường hợp thường:**
  * Chọn `1`: Tìm đúng mã nhân viên, cộng thêm `amount` vào doanh số hiện tại của nhân viên đó.
  * Chọn `2`: Tìm đúng mã nhân viên và xóa khỏi danh sách `staff`.
* **Xử lý bẫy:**
  * *Bẫy 4 (Menu sai):* Nhập khác `1`, `2` -> in `Lựa chọn không hợp lệ.`.
  * *Bẫy 2 (Mã không có, số sai):*
    * Mã nhân viên không tồn tại -> in `Không có nhân viên <MÃ>.`, giữ nguyên bảng.
    * Doanh số nhập vào không phải số nguyên dương -> in thông báo lỗi theo quy định, giữ nguyên bảng.

### Chức năng 3 — Cao nhất và thấp nhất
* **Input:** Danh sách `staff`.
* **Trường hợp thường:** In 2 dòng:
  * `Cao nhất: <MÃ> | <Họ tên> | <Doanh số> triệu`
  * `Thấp nhất: <MÃ> | <Họ tên> | <Doanh số> triệu`
* **Xử lý bẫy:**
  * *Bẫy 3 (Bảng rỗng):* In `Chưa có nhân viên nào.`.
  * *Bẫy 1 (Doanh số bằng nhau):* Dùng so sánh nghiêm ngặt (`>` và `<`) để luôn lấy người xuất hiện trước trong bảng.

### Chức năng 4 — Thống kê
* **Input:** Danh sách `staff`, lựa chọn menu phụ (`1` hoặc `2`), ngưỡng `kpi` (nếu chọn `1`).
* **Trường hợp thường:**
  * Chọn `1`: Đếm nhân viên có `doanh_so >= kpi`, in `Đạt KPI <kpi> triệu: <đạt>/<tổng> nhân viên.`.
  * Chọn `2`: Tính trung bình cộng doanh số, làm tròn 1 chữ số thập phân, định dạng dấu phẩy (ví dụ: `104,0 triệu`).
* **Xử lý bẫy:**
  * *Bẫy 3 (Bảng rỗng):* In `Chưa có nhân viên nào.`, không thực hiện phép chia cho `0`.
  * *Bẫy 4 (Menu sai):* Nhập khác `1`, `2` -> in `Lựa chọn không hợp lệ.`.
  * *Bẫy 2 (Số sai):* Ngưỡng KPI không phải số nguyên dương -> in thông báo lỗi theo quy định, giữ nguyên trạng thái.

### Chức năng 5 — Thoát
* **Input:** Lựa chọn `5` ở menu chính.
* **Output:** In `Đã chốt bảng doanh số. Tạm biệt!` và kết thúc chương trình.
* **Xử lý bẫy:**
  * *Bẫy 4 (Menu chính sai):* Nhập ngoài `1..5` -> in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

---

## 2. Luồng chương trình (Mã giả)

```text
KHỞI TẠO staff = make_staff()

LẶP VÔ TẬN:
    IN menu chính (1..5)
    NHẬP choice

    NẾU choice == "1":
        NẾU staff rỗng:
            IN "Chưa có nhân viên nào."
            TIẾP TỤC VÒNG LẶP
        IN menu phụ xem bảng (1, 2)
        NHẬP sub
        NẾU sub == "1": IN danh sách theo thứ tự gốc
        NGƯỢC LẠI NẾU sub == "2": IN danh sách từ rank_staff(staff)
        NGƯỢC LẠI: IN "Lựa chọn không hợp lệ."

    NGƯỢC LẠI NẾU choice == "2":
        IN menu phụ cập nhật (1, 2)
        NHẬP sub
        NẾU sub == "1":
            NHẬP code, amount
            GỌI add_sales(staff, code, amount) -> IN kết quả/lỗi
        NGƯỢC LẠI NẾU sub == "2":
            NHẬP code
            GỌI remove_staff(staff, code) -> IN kết quả/lỗi
        NGƯỢC LẠI:
            IN "Lựa chọn không hợp lệ."

    NGƯỢC LẠI NẾU choice == "3":
        GỌI best, worst = best_and_worst(staff)
        NẾU best là None:
            IN "Chưa có nhân viên nào."
        NGƯỢC LẠI:
            IN "Cao nhất: ..." và "Thấp nhất: ..."

    NGƯỢC LẠI NẾU choice == "4":
        NẾU staff rỗng:
            IN "Chưa có nhân viên nào."
            TIẾP TỤC VÒNG LẶP
        IN menu phụ thống kê (1, 2)
        NHẬP sub
        NẾU sub == "1":
            NHẬP kpi
            KIỂM TRA kpi là số nguyên dương -> ĐẾM bằng count_kpi(staff, kpi) -> IN kết quả
        NGƯỢC LẠI NẾU sub == "2":
            TÍNH avg = average_sales(staff) -> IN định dạng dấu phẩy
        NGƯỢC LẠI:
            IN "Lựa chọn không hợp lệ."

    NGƯỢC LẠI NẾU choice == "5":
        IN "Đã chốt bảng doanh số. Tạm biệt!"
        THOÁT VÒNG LẶP

    NGƯỢC LẠI:
        IN "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."