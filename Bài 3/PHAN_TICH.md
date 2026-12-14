# Phân tích và Thiết kế Hệ thống: Sapo Print Template CLI

## 1. Phân tích Input / Output & Xử lý 5 nhóm bẫy (Edge Cases)

| Chức năng / Hàm | Input đầu vào | Output hợp lệ (Trường hợp thường) | Xử lý bẫy dữ liệu (Edge Cases 1 – 5) |
| :--- | :--- | :--- | :--- |
| **1. Xem các mẫu in**<br>`make_templates()` | `choice = "1"` | Danh sách đánh số từ `1.`:<br>`1. Khách: {ten_khach} - Đơn [ma_don]`<br>`2. Tổng tiền: (tong_tien) đồng`<br>`3. Ghi chú: "(không xuất hóa đơn đỏ" {ghi_chu}` | Nếu danh sách trống (trường hợp mở rộng) in `"Chưa có mẫu in nào."`, không gây lỗi truy cập chỉ số. |
| **2. Thêm mẫu in**<br>`add_template()`<br>`check_template()` | `choice = "2"`<br>`raw_template`: `str` | Làm sạch `.strip()`, kiểm tra hợp lệ rồi thêm vào danh sách:<br>`"Đã thêm mẫu in số <n>."` | **Bẫy 5 (Nhập sai độ dài):** Mẫu sau `.strip()` rỗng (`len == 0`) hoặc dài hơn `200` ký tự $\rightarrow$ không thêm vào danh sách và in thông báo lỗi.<br>**Bẫy 1 – 4 (Lỗi cú pháp ngoặc/nháy):** Không thêm mẫu và in chính xác thông báo lỗi đầu tiên kèm vị trí. |
| **3. Kiểm tra một mẫu**<br>`check_template(template)` | `choice = "3"`<br>`sub_choice`: `"1"` hoặc `"2"`<br>`raw_template`: `str` | **Cách 1 (Chỉ báo đúng/sai):**<br>- Hợp lệ: `"Hợp lệ"`<br>- Lỗi: `"Không hợp lệ"`<br>**Cách 2 (Chi tiết lỗi):**<br>- Hợp lệ: `"Hợp lệ"`<br>- Lỗi: Thông báo lỗi cụ thể kèm vị trí | **Bẫy 1 (Đúng số lượng, sai thứ tự):** `"([)]"` $\rightarrow$ `"Vị trí 3: dấu ')' không khớp với '[' ở vị trí 2"`.<br>**Bẫy 2 (Ngoặc trong nháy kép):** `'"{ " "}"'` bỏ qua ngoặc bên trong nháy kép $\rightarrow$ `"Hợp lệ"`. Nếu nháy kép mở tại vị trí `p` mà hết chuỗi chưa đóng $\rightarrow$ `"Vị trí <p>: dấu '\"' chưa được đóng"`.<br>**Bẫy 3 (Báo lỗi đầu tiên):** `"a)("` gặp `')'` dư tại vị trí 2 là dừng và báo `"Vị trí 2: dấu ')' không có ngoặc mở tương ứng"`, không duyệt tiếp tới `'('` ở vị trí 3.<br>**Bẫy 4 (Còn nhiều ngoặc mở):** `"{[("` báo ngoặc mở ở đỉnh ngăn xếp (gần cuối nhất) $\rightarrow$ `"Vị trí 3: dấu '(' chưa được đóng"`.<br>**Bẫy 5 (Dữ liệu/Menu sai):** Mẫu trống/quá 200 ký tự báo lỗi ngay; nhập `sub_choice` khác `"1"`, `"2"` báo `"Lựa chọn không hợp lệ."` và quay về menu chính. |
| **4. Thoát / Menu chính**<br>`main()` | `choice`: `"1".."4"` | Thoát vòng lặp khi chọn `"4"` | **Bẫy 5 (Menu chính sai):** Nhập rỗng, chữ cái hoặc số ngoài `"1".."4"` $\rightarrow$ in `"Lựa chọn không hợp lệ."` và lặp lại menu. |

---

## 2. Luồng chương trình (Mã giả chi tiết)

```text
HÀM check_template(raw_template):
    text = clean(raw_template)   # Bỏ khoảng trắng hai đầu
    NẾU len(text) == 0:
        TRẢ VỀ (False, "Lỗi: Mẫu in không được để trống")
    NẾU len(text) > 200:
        TRẢ VỀ (False, "Lỗi: Mẫu in không được vượt quá 200 ký tự")

    KHỞI TẠO stack = LinkedStack()   # Lưu tuple (ký_tự_ngoặc_mở, vị_trí_1_based)
    KHỞI TẠO in_quotes = False
    KHỞI TẠO quote_pos = 0

    VỚI MỖI (idx, ch) TRONG enumerate(text, start=1):
        NẾU ch == '"':
            NẾU KHÔNG in_quotes:
                in_quotes = True
                quote_pos = idx
            NGƯỢC LẠI:
                in_quotes = False
            TIẾP TỤC vòng lặp

        NẾU in_quotes:
            TIẾP TỤC vòng lặp   # Bỏ qua mọi dấu ngoặc nằm trong cặp "..."

        NẾU ch THUỘC {'(', '[', '{'}:
            stack.push((ch, idx))
        NGƯỢC LẠI NẾU ch THUỘC {')', ']', '}'}:
            NẾU stack.is_empty():
                TRẢ VỀ (False, f"Vị trí {idx}: dấu '{ch}' không có ngoặc mở tương ứng")
            open_ch, open_pos = stack.pop()
            NẾU (open_ch, ch) KHÔNG KHỚP CẶP:
                TRẢ VỀ (False, f"Vị trí {idx}: dấu '{ch}' không khớp với '{open_ch}' ở vị trí {open_pos}")

    NẾU in_quotes:
        TRẢ VỀ (False, f"Vị trí {quote_pos}: dấu '\"' chưa được đóng")

    NẾU KHÔNG stack.is_empty():
        open_ch, open_pos = stack.pop()   # Đỉnh stack là ngoặc mở gần cuối nhất
        TRẢ VỀ (False, f"Vị trí {open_pos}: dấu '{open_ch}' chưa được đóng")

    TRẢ VỀ (True, "Hợp lệ")

CHƯƠNG TRÌNH CHÍNH main():
    templates = make_templates()
    LẶP VÔ HẠN:
        IN menu chính (1..4)
        NHẬP choice
        - choice == "1": In toàn bộ templates đánh số từ 1
        - choice == "2": Nhập mẫu -> gọi check_template -> nếu True thì append vào templates, ngược lại in thông báo lỗi
        - choice == "3": In menu phụ (1. Chỉ báo đúng/sai  2. Chi tiết lỗi) -> kiểm tra sub_choice -> nhập mẫu -> in kết quả tương ứng
        - choice == "4": Thoát vòng lặp
        - Khác: In "Lựa chọn không hợp lệ."
```

---

## 3. Chạy tay `check_template` trên hai chuỗi mẫu

### 3.1. Chuỗi `"Giảm (10%]"` (độ dài $10$, đánh chỉ số từ $1$ đến $10$)

| Vị trí (`idx`) | Ký tự | `in_quotes` | Hành động trên `LinkedStack` | Trạng thái ngăn xếp (Đỉnh $\rightarrow$ Đáy) |
| :---: | :---: | :---: | :--- | :--- |
| 1 – 5 | `G i ả m  ` | `False` | Chữ thường, bỏ qua | `[Rỗng]` |
| **6** | `(` | `False` | Gặp ngoặc mở $\rightarrow$ `push(('(', 6))` | `[ ('(', 6) ]` |
| 7 – 9 | `1 0 %` | `False` | Chữ số/ký hiệu, bỏ qua | `[ ('(', 6) ]` |
| **10** | `]` | `False` | Gặp ngoặc đóng $\rightarrow$ `pop()` được `('(', 6)`. Kiểm tra `'('` không khớp `']'` $\rightarrow$ **Dừng và báo lỗi!** | `[Rỗng]` |

* **Kết quả trả về:** `Vị trí 10: dấu ']' không khớp với '(' ở vị trí 6`

### 3.2. Chuỗi `"([)]"` (độ dài $4$, đánh chỉ số từ $1$ đến $4$)

| Vị trí (`idx`) | Ký tự | `in_quotes` | Hành động trên `LinkedStack` | Trạng thái ngăn xếp (Đỉnh $\rightarrow$ Đáy) |
| :---: | :---: | :---: | :--- | :--- |
| **1** | `(` | `False` | Gặp ngoặc mở $\rightarrow$ `push(('(', 1))` | `[ ('(', 1) ]` |
| **2** | `[` | `False` | Gặp ngoặc mở $\rightarrow$ `push(('[', 2))` | `[ ('[', 2) -> ('(', 1) ]` |
| **3** | `)` | `False` | Gặp ngoặc đóng $\rightarrow$ `pop()` được `('[', 2)`. Kiểm tra `'['` không khớp `')'` $\rightarrow$ **Dừng và báo lỗi!** | `[ ('(', 1) ]` |

* **Kết quả trả về:** `Vị trí 3: dấu ')' không khớp với '[' ở vị trí 2`

---

## 4. Phân tích lý thuyết, Độ phức tạp Big-O và Bộ nhớ

### 4.1. Vì sao chỉ đếm số ngoặc mở và đóng là không đủ?
1. **Không kiểm tra được thứ tự lồng nhau (LIFO):** Chuỗi `"([)]"` có đúng 1 `(`, 1 `)`, 1 `[`, 1 `]` nhưng đan chéo sai cấu trúc. Chỉ đếm số lượng sẽ kết luận nhầm là hợp lệ.
2. **Không phát hiện sai thứ tự xuất hiện trước/sau:** Chuỗi `")("` có 1 ngoặc mở và 1 ngoặc đóng bằng nhau nhưng ngoặc đóng xuất hiện khi chưa có ngoặc mở nào.
3. **Không xử lý ngữ cảnh chuỗi nguyên văn `"..."`:** Các dấu ngoặc nằm bên trong cặp nháy kép (như mẫu số 3: `"(không xuất hóa đơn đỏ"`) là văn bản tĩnh cần in ra giấy, nếu đem đếm chung với ngoặc biến sẽ báo lỗi sai.
4. **Không xác định được vị trí lỗi:** Bộ đếm tổng chỉ biết thừa hay thiếu sau khi đọc hết chuỗi, không thể chỉ ra vị trí cụ thể để chủ cửa hàng sửa.

### 4.2. Độ phức tạp thời gian (Big-O)
Gọi $n$ là độ dài chuỗi mẫu sau khi `clean()` ($1 \le n \le 200$):
* Mỗi ký tự trong chuỗi được duyệt qua **đúng 1 lần** trong vòng lặp `for`.
* Tại mỗi ký tự, các thao tác `push()`, `pop()`, `is_empty()`, `peek()` trên `LinkedStack` đều thực hiện ở đầu `head` trong **$O(1)$**.
* Do đó, độ phức tạp thời gian tổng quát của `check_template` là **$O(n)$** (tuyến tính theo độ dài mẫu).

### 4.3. Bộ nhớ của ngăn xếp lớn nhất khi nào?
* Độ phức tạp không gian của ngăn xếp là **$O(n)$**.
* Ngăn xếp tốn nhiều bộ nhớ nhất (**trường hợp xấu nhất**) khi chuỗi mẫu dài tối đa ($n = 200$ ký tự) và **toàn bộ $200$ ký tự đều là dấu ngoặc mở liên tiếp** nằm ngoài cặp nháy kép (ví dụ: `"((([[[{{{..."` dài 200 ký tự). Khi đó mọi ký tự đều được `push` vào `LinkedStack` mà chưa có bất kỳ lệnh `pop` nào được gọi, tạo ra chuỗi $200$ nút `Node` trong bộ nhớ.