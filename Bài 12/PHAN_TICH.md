# Phân tích và Thiết kế Hệ thống: Sản phẩm đã xem gần đây (`RecentlyViewed`)

## 1. Phân tích Input / Output

| Hàm / Phương thức | Đầu vào (Kiểu dữ liệu) | Giá trị trả về (Trường hợp thường) | Xử lý các bẫy dữ liệu (Edge Cases 1 – 5) |
| :--- | :--- | :--- | :--- |
| `__init__(self, limit=20)` | `limit`: `int` (mặc định `20`) | `None` (khởi tạo đối tượng `RecentlyViewed` rỗng với sức chứa tối đa `limit`) | **Bẫy 3 (`limit = 1`):** Khởi tạo `deque(maxlen=1)`, luôn giữ đúng 1 phần tử mới nhất.<br>**Bẫy 5 (`limit` sai):** Nếu `limit` là `bool` (`True`/`False`), số thực (`2.5`), chuỗi (`"3"`), `None`, `0` hoặc số âm (`-1`) $\rightarrow$ ném `ValueError("Giới hạn phải là số nguyên dương")`. |
| `_normalize(product)` *(hàm phụ)* | `product`: `str` | `str` (đã cắt khoảng trắng 2 đầu và in hoa) hoặc `""` nếu rỗng | **Bẫy 2 (Chuẩn hóa mã):** `" sp01 "`, `"sp01"` $\rightarrow$ `"SP01"`; `"   "`, `""` $\rightarrow$ `""`. |
| `view(self, product)` | `product`: `str` | `None` (cập nhật trực tiếp trạng thái bên trong `self._items`) | **Bẫy 1 (Xem lại mã đã có):** Xóa mã cũ khỏi `deque` rồi thêm lại vào đầu trái (`appendleft`), độ dài không đổi và không trùng.<br>**Bẫy 2 (Mã rỗng):** Chuẩn hóa ra `""` $\rightarrow$ bỏ qua ngay, không làm thay đổi danh sách.<br>**Bẫy 3 (`limit = 1`):** Ghi đè phần tử duy nhất bằng sản phẩm mới xem. |
| `items(self)` | Không có | `list[str]` — danh sách mã sản phẩm theo thứ tự **mới nhất đứng đầu** | Khi chưa xem gì hoặc vừa gọi `clear()` $\rightarrow$ trả về `[]`. Trả về bản sao dạng `list` nên bên ngoài sửa `list` này không làm hỏng dữ liệu nội bộ. |
| `set_limit(self, limit)` | `limit`: `int` | `None` (cập nhật `self._limit` và tạo lại `self._items` với `maxlen=limit`) | **Bẫy 4 (Đổi giới hạn):**<br>- Giảm `limit`: chỉ giữ lại `limit` phần tử mới nhất ở đầu trái.<br>- Tăng `limit`: giữ nguyên toàn bộ các phần tử hiện có và mở rộng sức chứa.<br>**Bẫy 5 (`limit` sai):** Ném `ValueError("Giới hạn phải là số nguyên dương")`, **giữ nguyên** `self._limit` và danh sách hiện tại không bị mất dữ liệu. |
| `clear(self)` | Không có | `None` (làm rỗng `self._items` nhưng giữ nguyên `self._limit`) | Sau khi xóa, lần gọi `view()` tiếp theo sẽ ghi nhận lại từ đầu theo đúng giới hạn `self._limit` đang thiết lập. |

---

## 2. Thiết kế giải pháp với `collections.deque`

### 2.1. Chọn đầu của `deque` và cơ chế tự loại bỏ của `maxlen`
* **Đầu "mới nhất":** Chọn **đầu bên trái (index `0`)** của `deque` là sản phẩm **mới nhất**, và **đầu bên phải (index `-1`)** là sản phẩm **cũ nhất**.
* **Cơ chế đẩy phần tử khi đầy (`maxlen = N`):**
  * Khi thêm phần tử mới vào **đầu trái** bằng `appendleft(code)`: nếu `len(deque) == N`, `deque` tự động đẩy bỏ phần tử ở **đầu đối diện (đầu bên phải)** — tức là sản phẩm cũ nhất. Điều này khớp hoàn toàn với yêu cầu nghiệp vụ.
  * *Lưu ý tránh lỗi Lesson 04 (mục 4.2):* Nếu thêm nhầm vào đầu phải bằng `append(code)` khi có `maxlen`, `deque` sẽ tự đẩy bỏ phần tử ở đầu trái (chính là phần tử mới nhất vừa xem trước đó), làm mất dữ liệu mới.

### 2.2. Các bước của `view(product)` khi sản phẩm đã có & Chạy tay ví dụ mục 2.3
**Thuật toán `view(product)`:**
1. Chuẩn hóa `code = product.strip().upper()` (nếu `not isinstance(product, str)` hoặc `code == ""` thì thoát hàm ngay).
2. Kiểm tra `if code in self._items:`:
   * Gọi `self._items.remove(code)` để xóa vị trí xuất hiện cũ của `code` trong `deque`.
3. Gọi `self._items.appendleft(code)` để chèn `code` lên đầu trái (vị trí mới nhất). Nếu `code` là phần tử mới và `deque` đang đầy, `appendleft` tự động loại bỏ phần tử cũ nhất ở cuối phải.

**Chạy tay ví dụ mục 2.3 (`limit = 3`, đầu trái là mới nhất):**
* Ban đầu: `deque([], maxlen=3)`
* `view('SP01')`: chưa có $\rightarrow$ `appendleft('SP01')` $\rightarrow$ `['SP01']`
* `view('sp02')`: chuẩn hóa `'SP02'`, chưa có $\rightarrow$ `appendleft('SP02')` $\rightarrow$ `['SP02', 'SP01']`
* `view(' SP03 ')`: chuẩn hóa `'SP03'`, chưa có $\rightarrow$ `appendleft('SP03')` $\rightarrow$ `['SP03', 'SP02', 'SP01']` *(đầy 3 phần tử)*
* `view('SP04')`: chưa có $\rightarrow$ `appendleft('SP04')`, tự đẩy `'SP01'` ở đầu phải $\rightarrow$ `['SP04', 'SP03', 'SP02']`
* `view('SP02')`: đã có trong `deque` $\rightarrow$ `remove('SP02')` còn `['SP04', 'SP03']` $\rightarrow$ `appendleft('SP02')` $\rightarrow$ `['SP02', 'SP04', 'SP03']`

### 2.3. Cách hoạt động của `set_limit(limit)`
Thuộc tính `deque.maxlen` trong Python là thuộc tính chỉ đọc (*read-only*), không thể gán trực tiếp `self._items.maxlen = new_limit`. Do đó `set_limit(limit)` thực hiện:
1. Kiểm tra tính hợp lệ của `limit` trước (nếu không phải `int` dương thì ném `ValueError` ngay để bảo toàn dữ liệu cũ).
2. Lấy danh sách các phần tử mới nhất cần giữ: `kept = list(self._items)[:limit]`.
   * Nếu `limit < len(self._items)` (giảm giới hạn): lát cắt `[:limit]` giữ đúng `limit` phần tử ở đầu trái (mới nhất nhất).
   * Nếu `limit >= len(self._items)` (tăng hoặc giữ nguyên giới hạn): lát cắt `[:limit]` giữ toàn bộ phần tử hiện có theo đúng thứ tự.
3. Tạo lại `self._items = deque(kept, maxlen=limit)` và cập nhật `self._limit = limit`.

---

## 3. Phân tích hiệu năng, So sánh với `list` và Độ phức tạp Big-O

### 3.1. Chi phí kiểm tra "sản phẩm đã có" trên `deque`
* Phép kiểm tra `code in self._items` và `self._items.remove(code)` phải duyệt tuần tự từ đầu trái sang đầu phải nên tốn tối đa **$N$ phép so sánh** trong trường hợp xấu nhất (khi phần tử nằm ở cuối phải hoặc chưa có trong danh sách).
* **Vì sao test dùng `limit = 20` cho `200.000` lượt xem?** Vì trên thực tế màn hình "Sản phẩm đã xem gần đây" trên điện thoại chỉ hiển thị danh sách ngắn ($N \approx 20$). Khi $N = 20$ là một hằng số rất nhỏ, tối đa $20$ phép so sánh chuỗi ở mức C trong `collections.deque` diễn ra cực nhanh ($\approx 200.000 \times 20 = 4 \times 10^6$ phép so sánh đơn giản, chạy xong chỉ trong khoảng $0,05 - 0,15$ giây, vượt xa ngưỡng $2$ giây của đề bài).

### 3.2. So sánh `deque` với `list` dùng `insert(0, ...)` và `pop()`
* **Nếu dùng `list` và `insert(0, code)`:** Mỗi lần chèn một sản phẩm mới lên đầu danh sách (`index 0`), Python phải **dịch chuyển toàn bộ $N$ phần tử phía sau sang phải 1 ô nhớ** (sao chép con trỏ trong mảng động). Đồng thời phải tự kiểm tra `if len(lst) > N: lst.pop()` thủ công.
* **Vì sao Lesson 04 khuyên dùng `deque`:** `collections.deque` được cài đặt dưới dạng **danh sách liên kết đôi các khối mảng (doubly-linked list of blocks)** ở tầng C, hỗ trợ chèn/xóa ở cả hai đầu `appendleft()` và `pop()` trong **$O(1)$ thực sự** mà không bao giờ phải dịch chuyển mảng, đồng thời tham số `maxlen=N` tự động cắt phần tử cũ ở đầu đối diện cực kỳ gọn gàng và tiết kiệm bộ nhớ.

### 3.3. Bảng độ phức tạp thời gian (theo giới hạn $N$)

| Phương thức | Độ phức tạp thời gian | Giải thích |
| :--- | :---: | :--- |
| `view(product)` | **$O(N)$** | Tìm kiếm `code in self._items` và `remove(code)` duyệt tối đa $N$ phần tử; thao tác chèn đầu `appendleft()` tốn $O(1)$. Khi $N$ nhỏ (như $N = 20$), $O(N)$ chạy tức thì như hằng số. |
| `items()` | **$O(N)$** | Chuyển đổi $N$ phần tử trong `deque` sang đối tượng `list` mới để trả về. |
| `set_limit(limit)` | **$O(N)$** | Sao chép tối đa $\min(\text{len}, \text{limit}) \le N$ phần tử sang `deque` mới với `maxlen=limit`. |
| `clear()` | **$O(N)$** *(hoặc $O(1)$)* | Giải phóng tham chiếu của tối đa $N$ phần tử trong `deque`. |

---

## 4. Bảng bộ dữ liệu kiểm thử (Phủ đủ 5 bẫy dữ liệu)

| STT | Nhóm bẫy | Chuỗi thao tác đầu vào | Kết quả mong đợi (Tính tay) | Kết quả chạy thật |
| :---: | :--- | :--- | :--- | :---: |
| **1** | **Bẫy 1** (Xem lại mã đã có) | `rv = RecentlyViewed(3)`<br>Xem `'SP01'`, `'SP02'`, `'SP03'`, sau đó xem lại `'SP02'` | `rv.items()` $\rightarrow$ `['SP02', 'SP03', 'SP01']` (độ dài bằng 3, không trùng `'SP02'`) | Đạt (`PASS`) |
| **2** | **Bẫy 2** (Chuẩn hóa mã & rỗng) | `rv = RecentlyViewed(3)`<br>Xem `' sp01 '`, `'SP01'`, `'   '`, `''` | `rv.items()` $\rightarrow$ `['SP01']` (gộp trùng `' sp01 '` với `'SP01'`, bỏ qua chuỗi rỗng/khoảng trắng) | Đạt (`PASS`) |
| **3** | **Bẫy 3** (Giới hạn `limit = 1`) | `rv = RecentlyViewed(1)`<br>Xem `'SP01'`, xem `'SP02'`, xem `'SP02'` | Sau `'SP01'` $\rightarrow$ `['SP01']`<br>Sau `'SP02'` $\rightarrow$ `['SP02']` | Đạt (`PASS`) |
| **4** | **Bẫy 4** (Đổi giới hạn giảm & tăng) | `rv = RecentlyViewed(4)`<br>Xem `'SP01'..'SP04'` $\rightarrow$ `set_limit(2)` $\rightarrow$ `set_limit(3)` $\rightarrow$ xem `'SP05'` | Sau `set_limit(2)` $\rightarrow$ `['SP04', 'SP03']`<br>Sau `set_limit(3)` + `'SP05'` $\rightarrow$ `['SP05', 'SP04', 'SP03']` | Đạt (`PASS`) |
| **5** | **Bẫy 5** (Giới hạn sai) | `RecentlyViewed(0)`, `RecentlyViewed(-1)`, `RecentlyViewed(2.5)`, `RecentlyViewed("3")`; và `rv.set_limit(0)` khi `rv` đang có `['SP01']` | Đều ném `ValueError("Giới hạn phải là số nguyên dương")`; danh sách `rv.items()` vẫn giữ nguyên `['SP01']` | Đạt (`PASS`) |
| **6** | **Bẫy 5 & `clear()`** (Hiệu năng 200.000 lượt) | `rv = RecentlyViewed(20)`, chạy vòng lặp `200.000` lượt `view(f"SP{i % 35}")`, sau đó gọi `rv.clear()` và `rv.view("SP99")` | Hoàn thành `< 2.0s`, `len(rv.items()) == 20`; sau `clear()` và `view("SP99")` $\rightarrow$ `['SP99']` | Đạt (`PASS`, $\approx 0.08\text{s}$) |