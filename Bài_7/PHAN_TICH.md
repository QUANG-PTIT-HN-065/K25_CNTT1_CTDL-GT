# PHÂN TÍCH VÀ THIẾT KẾ MODULE: VNPAY RECONCILIATION CLI

## 1. Phân tích Input / Output & Edge Cases (Bẫy dữ liệu)

### Chức năng 1 — Xem tóm tắt hai sổ
* **Input:** Hai danh sách `sys_book` (sổ hệ thống) và `bank_book` (sổ ngân hàng).
* **Trường hợp thường:** In 2 dòng tóm tắt số lượng giao dịch và tổng tiền định dạng dấu chấm phân cách hàng nghìn kèm hậu tố `đ`:
  * `Hệ thống: <số_gd> giao dịch, tổng <tổng_tiền>đ`
  * `Ngân hàng: <số_gd> giao dịch, tổng <tổng_tiền>đ`
* **Xử lý bẫy:**
  * *Bẫy 2 (Sổ rỗng):* Nếu một hoặc cả hai sổ rỗng -> hiển thị `0 giao dịch, tổng 0đ` bình thường, không gây lỗi.

### Chức năng 2 — Thêm giao dịch
* **Input:** Lựa chọn menu phụ chọn sổ (`1` = Hệ thống, `2` = Ngân hàng), mã giao dịch `tx_id`, số tiền `amount`.
* **Trường hợp thường:** Chuẩn hóa `tx_id` (`.strip().upper()`), thêm `[tx_id, amount]` vào cuối sổ được chọn.
* **Xử lý bẫy:**
  * *Bẫy 5 (Menu phụ sai):* Nhập khác `1`, `2` -> in `Lựa chọn không hợp lệ.`.
  * *Bẫy 3 (Thêm giao dịch sai):*
    * Mã giao dịch không đúng định dạng `VP` + ít nhất 4 chữ số (`^VP\d{4,}$`) -> in thông báo lỗi theo docstring của `add_tx`, giữ nguyên sổ.
    * Mã giao dịch đã tồn tại trong chính sổ đang thêm -> in thông báo lỗi trùng mã theo docstring của `add_tx`, giữ nguyên sổ.
    * Số tiền không phải số nguyên dương ($\le 0$ hoặc không ép kiểu `int` được) -> in thông báo lỗi theo docstring của `add_tx`, giữ nguyên sổ.

### Chức năng 3 — Đối soát
* **Input:** Hai danh sách `sys_book`, `bank_book`, lựa chọn menu phụ (`1` = Giải pháp 1, `2` = Giải pháp 2).
* **Trường hợp thường:** Trả về và in 3 nhóm sai lệch (mã giao dịch trong mỗi nhóm xếp tăng dần):
  * `Chỉ có ở hệ thống: <danh sách mã cách nhau ", " hoặc "(không có)">`
  * `Chỉ có ở ngân hàng: <danh sách mã cách nhau ", " hoặc "(không có)">`
  * `Lệch số tiền: <MÃ> hệ thống <tiền_ht>đ, ngân hàng <tiền_nh>đ; ...` (hoặc `(không có)` nếu rỗng).
* **Xử lý bẫy:**
  * *Bẫy 1 (Hai sổ khác thứ tự):* Kết quả đối soát không phụ thuộc vào thứ tự xuất hiện ban đầu trong hai sổ; đầu

Mã giả:
HÀM reconcile_v2(sys_book, bank_book):
    s_sorted = sorted(sys_book, key=mã)
    b_sorted = sorted(bank_book, key=mã)
    i = 0, j = 0
    only_sys = [], only_bank = [], diff = []
    KHI i < len(s_sorted) VÀ j < len(b_sorted):
        NẾU s_sorted[i][0] == b_sorted[j][0]:
            NẾU s_sorted[i][1] != b_sorted[j][1]:
                THÊM [s_sorted[i][0], s_sorted[i][1], b_sorted[j][1]] VÀO diff
            i += 1; j += 1
        NGƯỢC LẠI NẾU s_sorted[i][0] < b_sorted[j][0]:
            THÊM s_sorted[i][0] VÀO only_sys
            i += 1
        NGƯỢC LẠI:
            THÊM b_sorted[j][0] VÀO only_bank
            j += 1
    ĐẨY phần dư từ i của s_sorted VÀO only_sys
    ĐẨY phần dư từ j của b_sorted VÀO only_bank
    TRẢ VỀ (only_sys, only_bank, diff)