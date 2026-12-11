# Phân tích và Thiết kế Hệ thống: CellphoneS Pre-order CLI

## 1. Bối cảnh bài toán & Kiến trúc dữ liệu

### 1.1. Bối cảnh nghiệp vụ
Hệ thống quản lý hàng đợi khách đặt cọc điện thoại mới tại CellphoneS theo thứ tự ưu tiên nhận máy ($1 \dots n$):
- Khách đặt cọc thường được nối vào cuối hàng đợi (`add_last`).
- Khách hạng thành viên cao được quản lý đặc cách chèn vào vị trí bất kỳ từ $1$ đến $n + 1$ (`insert_at`).
- Khách hủy cọc được rút khỏi danh sách theo vị trí $1 \dots n$ (`remove_at`), các khách phía sau tự động dồn thứ tự lên mà không cần sao chép dịch chuyển mảng.
- Nhân viên tra cứu danh sách theo từng trang 3 khách hàng (`page`) để gọi điện xác nhận.

### 1.2. Cấu trúc Danh sách liên kết đơn (`PreorderList`)
- **`Node`:** Lưu trữ `value` (mã khách hàng dạng chuẩn hóa `KHxxx`) và con trỏ `next` trỏ tới node kế tiếp (`None` nếu là node cuối).
- **`PreorderList`:** Quản lý 3 thuộc tính trạng thái:
  - `head`: Con trỏ tới khách hàng đầu tiên (vị trí 1). Bằng `None` khi danh sách rỗng.
  - `tail`: Con trỏ tới khách hàng cuối cùng (vị trí $n$). Bằng `None` khi danh sách rỗng; trùng với `head` khi $n = 1$. Giúp thao tác đặt cọc cuối danh sách đạt $O(1)$.
  - `size`: Số lượng khách hiện tại ($n \ge 0$), cho phép kiểm tra biên và hàm `count()` trong $O(1)$ thay vì phải duyệt đếm lại từ đầu.
- **Phân tách tầng giao diện và nghiệp vụ:** Toàn bộ logic dữ liệu nằm trong `dat_coc.py` (không chứa `input()`/`print()`), còn `main.py` chỉ xử lý luồng menu tương tác dòng lệnh.

---

## 2. Phân tích Input / Output & Xử lý 5 nhóm bẫy (Edge Cases)

| Chức năng / Hàm | Input đầu vào | Output hợp lệ (Trường hợp thường) | Xử lý bẫy dữ liệu (Edge Cases 1 – 5) |
| :--- | :--- | :--- | :--- |
| **1.1. Xem toàn bộ**<br>`to_text()`, `count()` | `sub_choice = "1"` | `<KH101> -> ... -> None`<br>`Tổng: <n> khách` | **Danh sách rỗng ($n = 0$):** In `None` và `Tổng: 0 khách`, không phát sinh lỗi truy cập `None.value`. |
| **1.2. Xem trang 3 khách**<br>`page(start, 3)` | `sub_choice = "2"`<br>`start`: chuỗi số nguyên $1 \dots n$ | Tối đa 3 dòng:<br>`<idx>. <MÃ_KHÁCH>` | **Bẫy 3 (Trang cuối):** Bắt đầu tại $start = n - 1$ chỉ có 2 khách ($n-1$ và $n$), bắt đầu tại $start = n$ chỉ có 1 khách; vòng lặp dừng an toàn khi `curr is None`.<br>**Bẫy 4 (Vị trí sai):** Nếu $n = 0 \rightarrow$ `"Danh sách đang trống."`; nếu nhập chữ, số âm, `0`, hoặc $> n \rightarrow$ `"Vị trí không hợp lệ (1 đến <n>)."` |
| **2. Khách đặt cọc**<br>`deposit()`, `add_last()` | `raw_code`: chuỗi mã khách | `"Đã nhận cọc của <MÃ>, vị trí <n+1>."` | **Bẫy 1 (Thêm cuối):** Nối `tail.next = new_node` rồi cập nhật `tail = new_node` để khách sau không bị chèn sai chỗ.<br>**Bẫy 2 (Danh sách rỗng):** Khi `tail is None`, gán đồng thời `head = new_node` và `tail = new_node`.<br>**Bẫy 5 (Mã sai/trùng):** Chuẩn hóa `.strip().upper()`. Nếu không khớp mẫu `KH` + chữ số $\rightarrow$ `"Mã khách không hợp lệ."`; nếu `contains()` trả về `True` $\rightarrow$ `"Mã khách đã tồn tại."` |
| **3. Chèn khách ưu tiên**<br>`prioritize()`, `insert_at()` | `raw_code`: chuỗi mã khách<br>`raw_pos`: chuỗi vị trí $1 \dots n+1$ | `"Đã chèn <MÃ> vào vị trí <pos>."` | **Bẫy 5 (Thứ tự kiểm tra):** Bắt buộc kiểm tra định dạng mã và trùng lặp **trước** khi yêu cầu nhập vị trí; mã lỗi báo ngay và quay về menu chính.<br>**Bẫy 4 (Vị trí sai):** Nhập chữ, $\le 0$, hoặc $> n + 1 \rightarrow$ `"Vị trí không hợp lệ (1 đến <n+1>)."`<br>**Bẫy 1 & 2 (Đầu/Cuối):** Chèn tại `1` đổi `head` (nếu rỗng đổi cả `tail`); chèn tại `n + 1` gọi `add_last()` để cập nhật `tail`. |
| **4. Hủy suất theo vị trí**<br>`cancel_at()`, `remove_at()` | `raw_pos`: chuỗi vị trí $1 \dots n$ | `"Đã hủy suất của <MÃ> tại vị trí <pos>."` | **Bẫy 5 (Danh sách trống):** Kiểm tra `count() == 0` ngay khi chọn chức năng 4; nếu trống báo `"Danh sách đang trống."` mà không hỏi vị trí.<br>**Bẫy 4 (Vị trí sai):** Nhập chữ, $\le 0$, hoặc $> n \rightarrow$ `"Vị trí không hợp lệ (1 đến <n>)."`<br>**Bẫy 1 & 2 (Đầu/Cuối):** Hủy vị trí `1` cập nhật `head = head.next` (nếu $n=1$ thì đặt cả `tail = None`); hủy vị trí `n` lùi `tail` về node $n - 1$ để không làm hỏng danh sách. |
| **5. Điều hướng Menu**<br>`main()` | `choice`: `"1".."5"`<br>`sub_choice`: `"1".."2"` | Chạy chức năng tương ứng hoặc thoát ở `"5"` | **Bẫy 5 (Menu sai):** Mọi ký tự trống, chữ cái, hoặc số ngoài miền hợp lệ đều in `"Lựa chọn không hợp lệ."` và lặp lại menu mà không dừng chương trình. |

---

## 3. Luồng chương trình (Mã giả chi tiết)

```text
HÀM parse_position(raw_text, max_pos):
    CHUẨN HÓA chuỗi raw_text (bỏ khoảng trắng, bỏ dấu '+' đầu nếu có)
    NẾU chuỗi không phải toàn chữ số: TRẢ VỀ None
    val = int(chuỗi)
    NẾU 1 <= val <= max_pos: TRẢ VỀ val
    TRẢ VỀ None

CHƯƠNG TRÌNH CHÍNH main():
    preorder = make_list()   # Khởi tạo KH101 -> KH102 -> KH103 -> KH104 -> KH105 (size = 5)

    LẶP VÔ HẠN:
        IN menu chính (1. Xem danh sách | 2. Khách đặt cọc | 3. Chèn khách ưu tiên | 4. Hủy suất | 5. Thoát)
        NHẬP choice

        NẾU choice == "1":
            IN menu phụ (1. Toàn bộ  2. Một trang 3 khách)
            NHẬP sub_choice
            NẾU sub_choice == "1":
                IN to_text(preorder)
                IN "Tổng: " + preorder.count() + " khách"
            NGƯỢC LẠI NẾU sub_choice == "2":
                total = preorder.count()
                NẾU total == 0:
                    IN "Danh sách đang trống."
                    TIẾP TỤC vòng lặp
                NHẬP raw_pos
                pos = parse_position(raw_pos, total)
                NẾU pos là None:
                    IN "Vị trí không hợp lệ (1 đến " + total + ")."
                    TIẾP TỤC vòng lặp
                VỚI MỖI (idx, code) TRONG preorder.page(pos, 3):
                    IN idx + ". " + code
            NGƯỢC LẠI:
                IN "Lựa chọn không hợp lệ."

        NGƯỢC LẠI NẾU choice == "2":
            NHẬP raw_code
            thanh_cong, thong_bao = deposit(preorder, raw_code)
            IN thong_bao

        NGƯỢC LẠI NẾU choice == "3":
            NHẬP raw_code
            NẾU KHÔNG is_valid_code(raw_code):
                IN "Mã khách không hợp lệ."
                TIẾP TỤC vòng lặp
            NẾU preorder.contains(raw_code):
                IN "Mã khách đã tồn tại."
                TIẾP TỤC vòng lặp
            NHẬP raw_pos
            thanh_cong, thong_bao = prioritize(preorder, raw_code, raw_pos)
            IN thong_bao

        NGƯỢC LẠI NẾU choice == "4":
            NẾU preorder.count() == 0:
                IN "Danh sách đang trống."
                TIẾP TỤC vòng lặp
            NHẬP raw_pos
            thanh_cong, thong_bao = cancel_at(preorder, raw_pos)
            IN thong_bao

        NGƯỢC LẠI NẾU choice == "5":
            THOÁT vòng lặp

        NGƯỢC LẠI:
            IN "Lựa chọn không hợp lệ."
```

---

## 4. Sơ đồ biến đổi con trỏ chi tiết

### Trường hợp A: Chèn vào vị trí 1 (Đầu danh sách)

```text
Trạng thái trước (n >= 1):
head ---> [KH101] ---> [KH102] ---> None
                         ^tail

Bước 1 (nối new_node.next vào head cũ):
          [NEW] --.
                  v
head ---> [KH101] ---> [KH102] ---> None
                         ^tail

Bước 2 (cập nhật head mới):
head ---> [NEW] ---> [KH101] ---> [KH102] ---> None
                                    ^tail
```

### Trường hợp B: Chèn vào vị trí giữa ($1 < k \le n$)

```text
Ví dụ chèn [NEW] vào vị trí k = 2 (prev là KH101 ở vị trí 1):

Trạng thái trước:
head ---> [KH101] --------------> [KH102] ---> [KH103] ---> None
           (prev)                                ^tail

Bước 1 & 2 (new_node.next = prev.next; prev.next = new_node):
head ---> [KH101] ---> [NEW] ---> [KH102] ---> [KH103] ---> None
           (prev)                                ^tail
```

### Trường hợp C: Chèn vào vị trí $n + 1$ (Cuối danh sách — `add_last`)

```text
Trạng thái trước (n >= 1):
head ---> [KH101] ---> ... ---> [KH105] ---> None
                                  ^tail

Bước 1 & 2 (tail.next = new_node; tail = new_node):
head ---> [KH101] ---> ... ---> [KH105] ---> [NEW] ---> None
                                              ^tail
```

### Trường hợp D: Hủy suất tại vị trí cuối $n$ (`remove_at(n)`)

```text
Trạng thái trước (prev ở vị trí n - 1):
head ---> [KH101] ---> ... ---> [KH104] ---> [KH105] ---> None
                                 (prev)        ^tail

Bước 1 & 2 (prev.next = None; tail = prev):
head ---> [KH101] ---> ... ---> [KH104] ---> None
                                 ^tail
```

---

## 5. Đánh giá độ phức tạp thuật toán (Big-O)

| Thao tác | Độ phức tạp thời gian | Độ phức tạp không gian | Giải thích |
| :--- | :---: | :---: | :--- |
| `count()` | $O(1)$ | $O(1)$ | Trả về trực tiếp thuộc tính `self.size` được duy trì sẵn. |
| `add_last()` | $O(1)$ | $O(1)$ | Nối trực tiếp thông qua con trỏ `self.tail`, không cần duyệt từ `head`. |
| `insert_at(pos)` | $O(n)$ | $O(1)$ | Trường hợp tốt nhất tại `pos = 1` hoặc `pos = n + 1` là $O(1)$; trường hợp trung bình/xấu nhất cần duyệt tới vị trí `pos - 1`. |
| `remove_at(pos)` | $O(n)$ | $O(1)$ | Tại `pos = 1` là $O(1)$; tại vị trí bất kỳ (kể cả `pos = n` để lùi `tail`) cần duyệt qua $pos - 1$ node. |
| `contains(code)` | $O(n)$ | $O(1)$ | Duyệt tuần tự từ `head` để kiểm tra trùng mã khách hàng. |
| `page(start, limit)` | $O(n)$ | $O(1)$ | Bỏ qua `start - 1` node đầu và đọc tối đa `limit` node kế tiếp. |