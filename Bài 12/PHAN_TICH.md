# Phân tích và thiết kế tính năng "Không phát ca sĩ này" (`ArtistPlaylist`)

## 1. Phân tích Input / Output

| Phương thức | Input (Kiểu dữ liệu) | Output trường hợp thường | Output xử lý các bẫy (Edge Cases) |
| :--- | :--- | :--- | :--- |
| `add_song(code, title, artist)` | `code`: `str`<br>`title`: `str`<br>`artist`: `str` | `str`: `"Đã thêm: <MÃ> - <TÊN> - <CA_SĨ>"` | **Bẫy 1 (Khoảng trắng/hoa thường):** Tự động `.strip()`, `code.upper()`, `artist.title()` trước khi ghép chuỗi và trả về.<br>**Bẫy 3 & 4 (Thêm sau khi xóa cuối/hết):** Nối tiếp vào `tail` hoặc khởi tạo lại `head = tail = node` nếu danh sách đang rỗng. |
| `count_by_artist(artist)` | `artist`: `str` | `int`: Số lượng bài hát khớp tên ca sĩ. | **Bẫy 1:** Chuẩn hóa `artist` bằng `.strip().title()`.<br>**Danh sách rỗng / Không có bài:** Trả về `0`. |
| `remove_by_artist(artist)` | `artist`: `str` | `str`: `"Đã bỏ <k> bài của <CA_SĨ>."` ($k \ge 1$) | **Bẫy 1:** Dùng tên đã chuẩn hóa.<br>**Bẫy 2, 3, 4 (Xóa đầu, liền kề, cuối, toàn bộ):** Cập nhật đúng `head`, `tail`, `size` và vẫn trả về `"Đã bỏ <k> bài của <CA_SĨ>."`.<br>**Bẫy 5 (Không tìm thấy / Rỗng):** Trả về `"Không có bài nào của <CA_SĨ>."`. |
| `to_lines()` | Không có | `list[str]`: Danh sách chuỗi định dạng `"<i>. <MÃ> - <TÊN> - <CA_SĨ>"` ($i$ từ 1). | **Danh sách rỗng (sau Bẫy 4 hoặc khởi tạo):** Trả về `["Danh sách phát đang trống."]`. |

---

## 2. Đề xuất giải pháp cho `remove_by_artist(artist)`

* **Xử lý các bài ở đầu danh sách (`head`):** Trước khi duyệt phần thân, dùng vòng lặp `while self.head is not None` để kiểm tra nếu node đầu thuộc về ca sĩ cần xóa thì tịnh tiến `self.head = self.head.next` và giảm `self.size`. Vòng lặp này dọn sạch toàn bộ các bài liền nhau nằm ngay đầu danh sách (Bẫy 2) hoặc dọn sạch toàn bộ danh sách nếu tất cả đều của ca sĩ đó (Bẫy 4).
* **Con trỏ cần giữ khi duyệt thân:** Nếu `self.head` là `None` sau bước trên, ta gán `self.tail = None` và kết thúc. Ngược lại, node `self.head` hiện tại chắc chắn là bài **được giữ lại**. Ta chỉ cần dùng một con trỏ `curr = self.head` để kiểm tra node kế tiếp (`curr.next`).
* **Quy tắc di chuyển con trỏ `curr`:**
  * Nếu `curr.next` là bài của ca sĩ cần xóa: thực hiện bắc cầu `curr.next = curr.next.next` để gỡ node đó ra và giảm `self.size`. **Tuyệt đối không** bước `curr = curr.next`, vì node mới được nối vào vị trí `curr.next` chưa được kiểm tra (tránh bỏ sót các bài đứng liền kề nhau — Bẫy 2).
  * Nếu `curr.next` không phải của ca sĩ cần xóa: node này an toàn, bước tiếp `curr = curr.next`.
* **Xác định lại `tail`:** Khi vòng lặp `while curr.next is not None` kết thúc, con trỏ `curr` đang đứng ở node cuối cùng còn được giữ lại trong danh sách. Ta chỉ cần gán `self.tail = curr` (tự động xử lý chuẩn Bẫy 3 khi các bài cuối bị gỡ).

---

## 3. Chạy tay (Dry Run) trên ví dụ mục 1

Danh sách ban đầu (`size = 6`):
`ZM001 (HL) -> ZM002 (HL) -> ZM003 (MK) -> ZM004 (HL) -> ZM005 (TA) -> ZM006 (TA)`
Mục tiêu: `remove_by_artist("Hoàng Lan")` (`removed = 0`).

| Bước | Giai đoạn / Vị trí `curr` | Hành động thực hiện | `removed` | Trạng thái danh sách & con trỏ (`head`, `tail`, `size`) |
| :--- | :--- | :--- | :---: | :--- |
| 1 | Xử lý `head` (`ZM001`) | `ZM001` của Hoàng Lan $\rightarrow$ dời `head` sang `ZM002` | 1 | `head=ZM002`, `size=5` |
| 2 | Xử lý `head` (`ZM002`) | `ZM002` của Hoàng Lan $\rightarrow$ dời `head` sang `ZM003` | 2 | `head=ZM003`, `size=4` |
| 3 | Xử lý `head` (`ZM003`) | `ZM003` của Minh Khôi $\rightarrow$ dừng vòng lặp `head`, gán `curr = ZM003` | 2 | `ZM003 -> ZM004 -> ZM005 -> ZM006` |
| 4 | `curr = ZM003` (`curr.next = ZM004`) | `ZM004` của Hoàng Lan $\rightarrow$ nối `ZM003.next = ZM005`, giữ nguyên `curr` | 3 | `ZM003 -> ZM005 -> ZM006`, `size=3` |
| 5 | `curr = ZM003` (`curr.next = ZM005`) | `ZM005` của Thu An $\rightarrow$ giữ lại, bước `curr = ZM005` | 3 | `ZM003 -> ZM005 -> ZM006`, `size=3` |
| 6 | `curr = ZM005` (`curr.next = ZM006`) | `ZM006` của Thu An $\rightarrow$ giữ lại, bước `curr = ZM006` | 3 | `ZM003 -> ZM005 -> ZM006`, `size=3` |
| 7 | `curr = ZM006` (`curr.next = None`) | Thoát vòng lặp, cập nhật `self.tail = ZM006` | 3 | `head=ZM003`, `tail=ZM006`, `size=3` |

---

## 4. Thiết kế thuật toán (`remove_by_artist`)

```text
HÀM remove_by_artist(artist):
    target_artist <- artist.strip().title()
    removed_count <- 0

    // Bước 1: Gỡ toàn bộ các node khớp ở đầu danh sách
    TRONG KHI self.head != None VÀ lấy_tên_ca_sĩ(self.head.value) == target_artist:
        self.head <- self.head.next
        self.size <- self.size - 1
        removed_count <- removed_count + 1

    // Nếu danh sách rỗng sau khi gỡ ở đầu
    NẾU self.head == None:
        self.tail <- None
        NẾU removed_count == 0:
            TRẢ VỀ "Không có bài nào của " + target_artist + "."
        TRẢ VỀ "Đã bỏ " + removed_count + " bài của " + target_artist + "."

    // Bước 2: Duyệt phần thân từ node head hợp lệ đầu tiên
    curr <- self.head
    TRONG KHI curr.next != None:
        NẾU lấy_tên_ca_sĩ(curr.next.value) == target_artist:
            curr.next <- curr.next.next   // Gỡ node kế tiếp, giữ nguyên curr
            self.size <- self.size - 1
            removed_count <- removed_count + 1
        NGƯỢC LẠI:
            curr <- curr.next             // Bước tiếp sang node kế

    // Bước 3: Cập nhật lại tail là node cuối cùng còn lại
    self.tail <- curr

    NẾU removed_count == 0:
        TRẢ VỀ "Không có bài nào của " + target_artist + "."
    TRẢ VỀ "Đã bỏ " + removed_count + " bài của " + target_artist + "."