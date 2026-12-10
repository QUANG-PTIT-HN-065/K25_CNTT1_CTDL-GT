# Phân tích và thiết kế: Agribank Pending Transfers CLI

## 1. Phân tích Input / Output & Xử lý bẫy (Edge Cases)

| Chức năng | Input | Output hợp lệ | Xử lý bẫy (Edge Cases) |
| :--- | :--- | :--- | :--- |
| **1. Xem lệnh chờ** | `choice = "1"` | Từng dòng `<MÃ> \| <STK> \| <TIỀN>`<br>`Tổng: <n> lệnh, <tổng tiền>` | Danh sách trống ($n = 0$):<br>`Không có lệnh chờ.`<br>`Tổng: 0 lệnh, 0đ` |
| **2. Nhập lệnh** | `account`: `str`<br>`amount`: `int` | `"Đã nhập <MÃ>: <TIỀN>. Còn <n> lệnh chờ."` | **Bẫy 1 (Lấy hết rồi nhập tiếp):** Duy trì bộ đếm `next_id` tăng đơn điệu (không giảm khi `remove_first`), nên mã lệnh mới luôn tiếp nối mã cao nhất trước đó; cập nhật lại `head = tail = new_node` khi rỗng.<br>**Bẫy 4 (Nhập sai):**<br>- STK không phải 13 chữ số $\rightarrow$ `"Lỗi: Số tài khoản phải gồm 13 chữ số"`<br>- Tiền không nguyên, $\le 0$, ngoài `[10.000, 500.000.000]` $\rightarrow$ `"Lỗi: Số tiền phải là số nguyên từ 10.000 đến 500.000.000"` |
| **3. Xử lý lệnh** | `k`: `int` ($k \ge 1$) | In từng lệnh xử lý:<br>`"Đã xử lý <MÃ> \| <STK> \| <TIỀN>"`<br>Cuối cùng:<br>`"Đã xử lý <m> lệnh. Còn <n> lệnh chờ."` | **Bẫy 1 (Xử lý hết):** Nếu `k > size`, xử lý toàn bộ `size` lệnh hiện có; khi `size == 0`, đưa `head = tail = None`.<br>**Bẫy 4 (Nhập sai / Rỗng):**<br>- Danh sách đang trống $\rightarrow$ `"Lỗi: Không còn lệnh chờ để xử lý."`<br>- `k` không nguyên hoặc $k \le 0$ $\rightarrow$ `"Lỗi: Số lệnh cần xử lý phải là số nguyên dương"` |
| **4. Đo so sánh với `list`** | `choice = "4"` | Bảng thời gian $n \in \{10000, 20000, 40000\}$ và dòng:<br>`"Bộ nhớ mỗi phần tử: list <X> byte, node <Y> byte"` | **Bẫy 2 (Đo chuẩn):** Khởi tạo `list` và `PendingQueue` trước khi gọi `time.perf_counter()`, chỉ bấm giờ vòng lặp lấy hết $n$ phần tử.<br>**Bẫy 3 (Bộ nhớ thực tế):** Tính động bằng `sys.getsizeof` trên chính máy đang chạy. |
| **5. Thoát / Menu sai** | `choice`: `str` | Thoát vòng lặp khi `"5"` | **Bẫy 4:** Nhập ngoài `"1".."5"` $\rightarrow$ `"Lựa chọn không hợp lệ."` |

---

## 2. Luồng chương trình (`main.py`)

```text
KHỞI TẠO queue = make_line()   // 4 lệnh LC0001..LC0004, next_id = 5

LẶP VÔ HẠN:
    In menu chính (1..5)
    Đọc choice = input("Chọn chức năng (1-5): ").strip()

    NẾU choice == "1":
        In các dòng của queue (nếu rỗng in "Không có lệnh chờ.")
        In "Tổng: {queue.size} lệnh, {money(queue.total_amount())}"

    NGƯỢC LẠI NẾU choice == "2":
        Đọc account = input("Tài khoản nhận: ").strip()
        Đọc raw_amount = input("Số tiền: ").strip()
        Kiểm tra account (13 chữ số) -> nếu sai in lỗi và quay lại menu
        Kiểm tra raw_amount (số nguyên 10.000..500.000.000) -> nếu sai in lỗi và quay lại menu
        code = queue.add_last(account, amount)
        In "Đã nhập {code}: {money(amount)}. Còn {queue.size} lệnh chờ."

    NGƯỢC LẠI NẾU choice == "3":
        NẾU queue.size == 0:
            In "Lỗi: Không còn lệnh chờ để xử lý."
        NGƯỢC LẠI:
            Đọc raw_k = input("Số lệnh cần xử lý: ").strip()
            Kiểm tra raw_k là số nguyên dương -> nếu sai in lỗi và quay lại menu
            processed = queue.process_k(k)
            Với mỗi item trong processed:
                In "Đã xử lý {item.code} | {item.account} | {money(item.amount)}"
            In "Đã xử lý {len(processed)} lệnh. Còn {queue.size} lệnh chờ."

    NGƯỢC LẠI NẾU choice == "4":
        Chạy benchmark(10000, 20000, 40000) và đo memory_per_item()
        In bảng thời gian và thông số byte mỗi phần tử

    NGƯỢC LẠI NẾU choice == "5":
        Thoát vòng lặp

    NGƯỢC LẠI:
        In "Lựa chọn không hợp lệ."