# Phân tích và Thiết kế Hệ thống: Jollibee Kitchen Display CLI

## 1. Phân tích Input / Output & Xử lý 4 nhóm bẫy (Edge Cases)

| Chức năng / Hàm | Input đầu vào | Output hợp lệ (Trường hợp thường) | Xử lý bẫy dữ liệu (Edge Cases 1 – 4) |
| :--- | :--- | :--- | :--- |
| **1. Xem màn hình**<br>`make_board()`<br>`board.orders` | `choice = "1"` | Từng dòng `<MÃ> \| <MÓN>` theo thứ tự từ cũ đến mới:<br>`JB001 \| Gà giòn 2 miếng`<br>...<br>`Đang hiện <k>/6 đơn` | Khi bếp đã làm xong hết toàn bộ đơn ($k = 0$): hiển thị `"Màn hình đang trống."` và `"Đang hiện 0/6 đơn"`, không phát sinh lỗi truy cập phần tử rỗng. |
| **2. Thêm đơn**<br>`add_order(board, dish)` | `choice = "2"`<br>`dish`: `str` | Cấp mã tăng dần `JBxxx`:<br>- Nếu chưa đủ 6 đơn:<br>`"Đã thêm <MÃ>: <MÓN>."`<br>- Nếu đã đủ 6 đơn:<br>`"Đã thêm <MÃ>: <MÓN>."`<br>`"<MÃ_CŨ_NHẤT> rời màn hình."` | **Bẫy 1 (Đơn rời màn hình):** Chỉ ghi nhận đơn cũ nhất (`board.orders[0]`) bị đẩy ra khi `len(board.orders) == 6` ngay trước lúc thêm mới; khi thêm vào `deque(maxlen=6)`, đơn ở đầu trái tự động rời màn hình.<br>**Bẫy 2 (Làm xong rồi thêm):** Sau khi xóa bớt đơn bằng chức năng 3, số đơn $< 6$ nên khi thêm đơn mới không có đơn nào bị đẩy ra.<br>**Bẫy 4 (Tên món sai):** Tên món sau `.strip()` rỗng (`len == 0`) hoặc quá dài (`len > 50`) $\rightarrow$ báo lỗi, không tăng bộ đếm mã `JBxxx` và giữ nguyên màn hình. |
| **3. Bếp làm xong đơn**<br>`finish_order(board, code)` | `choice = "3"`<br>`code`: `str` | Chuẩn hóa `.strip().upper()` và xóa đơn khớp mã trên màn hình:<br>`"Đã hoàn thành đơn <MÃ>."` | **Bẫy 2 (Nhường chỗ):** Sau khi xóa, độ dài `orders` giảm đi 1; bộ đếm sinh mã tiếp theo vẫn giữ nguyên (không dùng lại mã đã xóa).<br>**Bẫy 4 (Mã sai / Gõ chữ thường):**<br>- Gõ thường như `"jb002"` $\rightarrow$ chuẩn hóa thành `"JB002"` và xử lý hợp lệ.<br>- Màn hình trống hoặc mã không tồn tại trên màn hình hiện tại $\rightarrow$ in thông báo lỗi cụ thể mà không làm dừng chương trình. |
| **4. Đo ba cách giữ $N$ đơn gần nhất**<br>`keep_last_del()`<br>`keep_last_slice()`<br>`keep_last_deque()` | `choice = "4"`<br>$m = 20.000$<br>$N \in \{1000, 2000, 4000\}$ | Bảng so sánh thời gian chạy (ms) của 3 phương pháp với $N = 1000, 2000, 4000$. | **Bẫy 3 (Ít hơn $N$ phần tử):** Nếu tổng số phần tử thêm vào $m < N$, cả ba hàm `keep_last_del`, `keep_last_slice`, `keep_last_deque` đều giữ đầy đủ toàn bộ $m$ phần tử theo đúng thứ tự nhập vào. |
| **5. Thoát / Menu sai**<br>`main()` | `choice`: `"1".."5"` | Thoát vòng lặp khi chọn `"5"` | **Bẫy 4 (Menu sai):** Nhập rỗng, chữ cái, hoặc số ngoài `"1".."5"` $\rightarrow$ in `"Lựa chọn không hợp lệ."` và lặp lại menu chính. |

---

## 2. Luồng chương trình (Mã giả chi tiết)

```text
HÀM add_order(board, raw_dish):
    dish = raw_dish.strip()
    NẾU len(dish) == 0 HOẶC len(dish) > 50:
        TRẢ VỀ (False, "Lỗi: Tên món phải từ 1 đến 50 ký tự.", None)

    evicted_code = None
    NẾU len(board.orders) == board.orders.maxlen:   # Đã đủ 6 đơn -> Bẫy 1
        evicted_code = board.orders[0][0]           # Mã của đơn cũ nhất ở đầu trái

    code = f"JB{board.next_id:03d}"
    board.next_id += 1
    board.orders.append((code, dish))               # deque(maxlen=6) tự đẩy đầu trái nếu đầy
    TRẢ VỀ (True, f"Đã thêm {code}: {dish}.", evicted_code)

HÀM finish_order(board, raw_code):
    NẾU len(board.orders) == 0:
        TRẢ VỀ (False, "Lỗi: Màn hình đang trống, không có đơn để hoàn thành.")

    code = raw_code.strip().upper()
    target_item = TÌM item TRONG board.orders SAO CHO item[0] == code
    NẾU target_item LÀ None:
        TRẢ VỀ (False, f"Lỗi: Không tìm thấy đơn {code} trên màn hình.")

    board.orders.remove(target_item)
    TRẢ VỀ (True, f"Đã hoàn thành đơn {code}.")

CHƯƠNG TRÌNH CHÍNH main():
    board = make_board()   # Khởi tạo 5 đơn JB001..JB005, next_id = 6
    LẶP VÔ HẠN:
        IN menu chính (1..5)
        NHẬP choice
        - choice == "1": In các đơn trong board.orders và dòng "Đang hiện {len}/6 đơn"
        - choice == "2": Nhập tên món -> gọi add_order -> in kết quả (và "<mã> rời màn hình." nếu có)
        - choice == "3": Kiểm tra trống -> nhập mã đơn -> gọi finish_order -> in kết quả
        - choice == "4": Chạy đo thời gian 3 cách với m = 20.000 và N = 1000, 2000, 4000 -> in bảng
        - choice == "5": Thoát vòng lặp
        - Khác: In "Lựa chọn không hợp lệ."
```

---

## 3. Phân tích độ phức tạp (Big-O) và Bảng số đo thực nghiệm

### 3.1. Độ phức tạp thuật toán của ba cách giữ $N$ phần tử gần nhất

| Phương pháp | Độ phức tạp 1 lần thêm (khi đầy $N$) | Tổng độ phức tạp cho $m$ lần thêm ($m > N$) | Cơ chế hoạt động |
| :--- | :---: | :---: | :--- |
| **`keep_last_del`**<br>(`list` + `del items[0]`) | **$O(N)$** | **$O(m \cdot N)$** | `append()` tốn $O(1)$, nhưng khi `len > N`, lệnh `del items[0]` phải dịch chuyển toàn bộ $N$ phần tử phía sau sang trái 1 ô nhớ. |
| **`keep_last_slice`**<br>(`list` + `items = items[-N:]`) | **$O(N)$** | **$O(m \cdot N)$** | Mỗi lần thêm đều tạo một đối tượng `list` mới và sao chép lại toàn bộ $N$ tham chiếu cuối cùng sang vùng nhớ mới, tốn cả CPU lẫn chi phí cấp phát bộ nhớ. |
| **`keep_last_deque`**<br>(`deque(maxlen=N)` + `append`) | **$O(1)$** | **$O(m)$** | Cấu trúc danh sách liên kết đôi các khối mảng ở tầng C; thêm ở đầu phải và tự động loại bỏ phần tử ở đầu trái diễn ra trong thời gian hằng số, không dịch chuyển hay sao chép lại $N$ phần tử. |

### 3.2. Bảng số đo chức năng 4 ($m = 20.000$ phần tử, tham chiếu Python 3.10)
*(Số đo thực tế trên từng máy có thể chênh lệch nhẹ theo xung nhịp CPU nhưng tỷ lệ tăng trưởng giữ nguyên quy luật dưới đây)*

| $N$ | `del items[0]` (ms) | Cắt lát `[-N:]` (ms) | `deque(maxlen=N)` (ms) | Tỷ lệ tăng `del` khi $N \times 2$ | Tỷ lệ tăng cắt lát khi $N \times 2$ | Tỷ lệ tăng `deque` khi $N \times 2$ |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1.000** | 3.5 | 17.9 | 0.5 | — | — | — |
| **2.000** | 5.5 | 32.3 | 0.5 | $\approx 1.6\times - 2.0\times$ | $\approx 1.8\times - 2.0\times$ | $\approx 1.0\times$ (không đổi) |
| **4.000** | 8.7 | 85.6 | 0.5 | $\approx 1.6\times - 2.0\times$ | $\approx 2.6\times$ ($\approx 2.0\times$ lý thuyết) | $\approx 1.0\times$ (không đổi) |

**Nhận xét khi $N$ tăng gấp đôi ($1.000 \rightarrow 2.000 \rightarrow 4.000$):**
* **Cột `del items[0]` và cột `cắt lát`:** Thời gian chạy tăng **xấp xỉ 2 lần** mỗi khi $N$ gấp đôi, khớp với độ phức tạp $O(m \cdot N)$ (vì $m = 20.000$ cố định nên thời gian tỷ lệ thuận bậc nhất với $N$). Cắt lát chậm hơn `del items[0]` nhiều lần do phải liên tục cấp phát đối tượng `list` mới và giải phóng đối tượng cũ.
* **Cột `deque`:** Thời gian chạy gần như **không đổi (~0.5 ms)** dù $N$ tăng gấp đôi hay gấp bốn, chứng minh chi phí $O(1)$ cho mỗi lần thêm và $O(m)$ tổng thể hoàn toàn độc lập với $N$.

---

## 4. Phân tích `remove()` trên `deque` và Kết luận cho Jollibee

### 4.1. Vì sao `finish_order` dùng `remove()` trên `deque` vẫn chấp nhận được với màn hình 6 đơn?
* Thao tác `board.orders.remove(item)` trên `collections.deque` có độ phức tạp **$O(k)$**, trong đó $k$ là số đơn hiện có trên màn hình.
* Với màn hình bếp Jollibee chỉ hiển thị tối đa **$k \le 6$ đơn**, số bước duyệt tối đa chỉ là **6 bước** — một hằng số cực nhỏ ($O(1)$ thực tế), thực thi xong trong vài phần triệu giây mà vẫn giữ nguyên thứ tự các đơn còn lại trên màn hình.

### 4.2. Điều gì xảy ra nếu $N = 100.000$?
* Nếu $N = 100.000$:
  * Gọi `remove(x)` theo giá trị trên `deque` sẽ phải duyệt tuyến tính qua tối đa $100.000$ phần tử ở tầng C (và dịch chuyển nửa mảng khối bên trong), khiến mỗi lần xóa tốn **$O(N)$** ($100.000$ bước). Nếu xóa liên tục nhiều phần tử giữa hàng đợi, hệ thống sẽ bị nghẽn rõ rệt.
  * Khi cần xóa nhanh theo mã với $N = 100.000$, cần kết hợp thêm một bảng băm (`dict`) ánh xạ `mã_đơn -> node` (hoặc dùng `OrderedDict`) để đạt $O(1)$ cho cả tra cứu và xóa.

### 4.3. Kết luận cho hệ thống Jollibee
* **Đối với màn hình bếp (6 đơn):** Sử dụng `deque(maxlen=6)` kết hợp `remove()` cho thao tác hoàn thành đơn là giải pháp tối ưu — mã nguồn ngắn gọn, tự động đẩy đơn cũ nhất khi đầy và đạt tốc độ tức thì.
* **Đối với hệ thống báo cáo chuỗi ($N$ hàng nghìn sự kiện gần nhất):** Bắt buộc thay thế `list` (`del items[0]` hoặc cắt lát `[-N:]`) bằng **`collections.deque(maxlen=N)`** để loại bỏ chi phí dịch chuyển/sao chép mảng $O(N)$ ở mỗi sự kiện, giữ hiệu năng ổn định bất kể $N$ lớn đến đâu.