# PHÂN TÍCH VÀ THIẾT KẾ MODULE: VIETTEL TOWER ACCESS LOG CLI

## 1. Phân tích Input / Output & Edge Cases (Bẫy dữ liệu)

### Chức năng 1 — Xem các lượt quẹt gần nhất
* **Input:** Danh sách `logs`, số lượt cần xem `k` (chuỗi nhập từ người dùng).
* **Trường hợp thường:**
  * `k` là số nguyên dương ($1 \le k \le n$).
  * In `k` lượt mới nhất từ cuối danh sách ngược lên theo định dạng: `<i>. <HH:MM> | <mã thẻ>` (với `i` chạy từ `1` đến `k`).
* **Xử lý bẫy:**
  * *Bẫy 3 (Số lượt sai):* `k` không phải số nguyên dương ($k \le 0$, rỗng, chữ, số thực) -> in `Lỗi: Số lượt phải là số nguyên dương`.
  * *Bẫy 3 (k vượt quá độ dài):* `k > len(logs)` -> không báo lỗi, in toàn bộ `len(logs)` lượt theo thứ tự mới nhất trước.
  * Nhật ký rỗng (`len(logs) == 0`) với `k` hợp lệ -> in `Chưa có lượt quẹt nào.`.

### Chức năng 2 — Ghi lượt quẹt mới
* **Input:** Danh sách `logs`, chuỗi `card_id` (mã thẻ), chuỗi `time_str` (giờ quẹt dạng `HH:MM`).
* **Trường hợp thường:**
  * Chuẩn hóa `card_id` (bỏ khoảng trắng, chuyển chữ hoa `.strip().upper()`), đổi `time_str` sang tổng số phút từ `00:00`.
  * Thêm `[card_id, minutes]` vào cuối danh sách `logs`.
* **Xử lý bẫy:**
  * *Bẫy 3 (Mã thẻ sai):* Không khớp định dạng `VT` + đúng 4 chữ số (`^VT\d{4}$`) -> in `Lỗi: Mã thẻ phải gồm VT và 4 chữ số`, giữ nguyên `logs`.
  * *Bẫy 1 (Giờ sai):* Sai định dạng (như `7:05`, `24:00`, `08:60`, `08-30` — không phải 2 chữ số giờ `00..23`, dấu `:`, 2 chữ số phút `00..59`) -> in `Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59`, giữ nguyên `logs`.
  * *Bẫy 2 (Giờ lùi):* Nếu `logs` không rỗng và `minutes < logs[-1][1]` -> in `Lỗi: Giờ quẹt không được sớm hơn lượt trước (<HH:MM>)` (với `<HH:MM>` là giờ của lượt cuối), giữ nguyên `logs`. Nếu `minutes == logs[-1][1]` vẫn hợp lệ.

### Chức năng 3 — Tra cứu
* **Input:** Danh sách `logs`, lựa chọn menu phụ (`1` hoặc `2`), `card_id` (nếu chọn `1`).
* **Trường hợp thường:**
  * Chọn `1`: Chuẩn hóa mã thẻ, đếm tổng số lần xuất hiện trong `logs`, in `Thẻ <MÃ> quẹt <số_lượt> lượt.`.
  * Chọn `2`: Đếm số lượt theo 24 khung giờ (`00` đến `23`), tìm khung giờ có số lượt lớn nhất, in `Giờ đông nhất: <HH>:00-<HH>:59 với <số_lượt> lượt.`.
* **Xử lý bẫy:**
  * *Bẫy 5 (Menu phụ sai):* Nhập khác `1`, `2` -> in `Lựa chọn không hợp lệ.`.
  * *Bẫy 3 (Mã thẻ sai ở mục 1):* Không đúng `VT` + 4 chữ số -> in `Lỗi: Mã thẻ phải gồm VT và 4 chữ số`.
  * *Đồng hạng giờ đông nhất (mục 2):* Dùng so sánh nghiêm ngặt (`>`) khi duyệt khung giờ từ `0` đến `23` để luôn chọn khung giờ sớm hơn.
  * *Bẫy 4 (Dữ liệu lớn 200.000 lượt):* Duyệt tuyến tính 1 lượt với mảng đếm cố định 24 phần tử, hoàn thành dưới 3 giây.

### Chức năng 4 — Đo hiệu năng
* **Input:** Lựa chọn `4` từ menu chính.
* **Output:** Chạy `timeit` đo thời gian 1 lần gọi cho hai thao tác (`count_by_card` và `busiest_hour`) trên dữ liệu giả lập `make_big_logs(n)` với `n = 20000, 40000, 80000`. In bảng thời gian tính bằng `ms` (2 chữ số thập phân) kèm tỉ lệ tăng `(x...)` so với mốc `n` liền trước.

### Chức năng 5 — Thoát
* **Input:** Lựa chọn `5` từ menu chính.
* **Output:** In `Đã lưu nhật ký. Tạm biệt!` và thoát vòng lặp chương trình.
* **Xử lý bẫy:**
  * *Bẫy 5 (Menu chính sai):* Nhập ngoài `1..5` -> in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

---

## 2. Luồng chương trình (Mã giả)

```text
KHỞI TẠO logs = make_logs()

LẶP VÔ TẬN:
    IN menu chính (1..5)
    NHẬP choice

    NẾU choice == "1":
        NHẬP raw_k
        KIỂM TRA raw_k là số nguyên dương -> NẾU sai: IN "Lỗi: Số lượt phải là số nguyên dương", TIẾP TỤC
        GỌI recent = get_recent_logs(logs, k)
        NẾU recent rỗng: IN "Chưa có lượt quẹt nào."
        NGƯỢC LẠI: IN từng dòng "<i>. <HH:MM> | <card_id>"

    NGƯỢC LẠI NẾU choice == "2":
        NHẬP raw_card, raw_time
        GỌI ok, msg = add_log(logs, raw_card, raw_time)
        IN msg

    NGƯỢC LẠI NẾU choice == "3":
        IN menu phụ tra cứu (1, 2)
        NHẬP sub
        NẾU sub == "1":
            NHẬP raw_card
            GỌI ok, res = count_card_logs(logs, raw_card)
            NẾU không ok: IN res
            NGƯỢC LẠI: IN "Thẻ <card> quẹt <res> lượt."
        NGƯỢC LẠI NẾU sub == "2":
            NẾU logs rỗng: IN "Chưa có lượt quẹt nào."
            NGƯỢC LẠI:
                GỌI hour, count = busiest_hour(logs)
                IN "Giờ đông nhất: <HH>:00-<HH>:59 với <count> lượt."
        NGƯỢC LẠI:
            IN "Lựa chọn không hợp lệ."

    NGƯỢC LẠI NẾU choice == "4":
        GỌI benchmark() -> IN bảng kết quả đo hiệu năng

    NGƯỢC LẠI NẾU choice == "5":
        IN "Đã lưu nhật ký. Tạm biệt!"
        THOÁT VÒNG LẶP

    NGƯỢC LẠI:
        IN "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."