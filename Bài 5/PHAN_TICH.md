# Phân tích lỗi và Sửa lỗi: Chồng phiếu xuất kho Tiki (`SlipStack`)

## 1. Sơ đồ chuỗi nút và nguyên nhân lỗi `pop()` hiện tại

### Trạng thái chuỗi nút sau 3 lần `push("PX01")`, `push("PX02")`, `push("PX03")`
Do mỗi lần `push` đều chèn nút mới lên đầu danh sách (`self.head = Node(slip, self.head)`), nút đẩy vào sau cùng (`PX03`) nằm ở đỉnh `head`:

```text
head ---> [ "PX03" | next ] ---> [ "PX02" | next ] ---> [ "PX01" | None ]
(_size = 3)
```

### Trạng thái sau lần `pop()` đầu tiên của mã hiện tại
* Trong mã lỗi hiện tại, hàm `pop()` chỉ đọc `value = self.head.value` và trả về `value` mà **không cập nhật `self.head`** cũng như **không giảm `self._size`**.
* Vì vậy, sau lần `pop()` đầu tiên:
  * `self.head` **vẫn trỏ tới nút `"PX03"`** (không hề dịch chuyển sang `"PX02"`).
  * `self._size` vẫn giữ nguyên là `3`.
* **Vì sao các lần `pop()` tiếp theo vẫn ra `"PX03"`?** Vì chuỗi nút hoàn toàn không thay đổi cấu trúc; mọi lần gọi `self.head.value` sau đó đều đọc lại chính nút đầu tiên đang giữ `"PX03"`.

---

## 2. Cách sửa `pop()` và thứ tự thực hiện lệnh

### Các dòng cần thêm vào `pop()` (sau khi lưu giá trị `value` và trước lệnh `return value`)
1. `self.head = self.head.next` (chuyển đỉnh ngăn xếp sang nút thứ hai).
2. `self._size -= 1` (giảm số lượng phiếu hiện có đi 1).

### Hậu quả nếu đảo ngược thứ tự "đọc giá trị" và "chuyển `head`"
Nếu viết `self.head = self.head.next` **trước** khi đọc `value = self.head.value`:
1. **Sai kết quả:** Khi chồng còn từ 2 phiếu trở lên (`PX03 -> PX02`), `self.head` bị dời sang `PX02` trước nên hàm sẽ đọc và trả về nhầm giá trị của nút thứ hai (`PX02`) thay vì nút đỉnh (`PX03`), làm mất phiếu trên cùng.
2. **Sập chương trình (`AttributeError`):** Khi chồng chỉ còn đúng 1 phiếu (`PX01 -> None`), lệnh `self.head = self.head.next` gán `self.head = None`. Ngay sau đó, câu lệnh `value = self.head.value` truy cập thuộc tính `.value` trên `None` sẽ gây lỗi `AttributeError: 'NoneType' object has no attribute 'value'`.

---

## 3. Vòng đời của nút `"PX03"` cũ sau khi `pop()`

* Sau khi sửa `pop()`, `self.head` trỏ sang nút `"PX02"`, và không còn biến hay thuộc tính `next` nào trong chương trình trỏ tới nút `"PX03"` cũ nữa (số tham chiếu — *reference count* của nút này giảm về `0`).
* **Cơ chế xử lý của Python:** Bộ thu gom rác của Python (cụ thể là cơ chế **Reference Counting** của CPython) lập tức giải phóng vùng nhớ của nút `"PX03"` và chuỗi `"PX03"` (nếu không được biến ngoài lưu giữ), trả lại RAM cho hệ thống mà không gây rò rỉ bộ nhớ (*memory leak*).

---

## 4. Phân tích lỗi `peek()` trả về `None`

* **Vì sao sai đặc tả:** Đặc tả yêu cầu khi ngăn xếp rỗng, cả `pop()` và `peek()` đều phải ném ngoại lệ `IndexError("ngăn xếp rỗng")`. Việc trả về `None` vi phạm hợp đồng giao diện (*API contract*) và xóa nhòa ranh giới giữa "chồng đã hết phiếu" với "dữ liệu phiếu có giá trị `None`".
* **Tình huống gây lỗi thực tế trên màn hình quầy:**
  * Giao diện quầy hiển thị thông báo dạng chuỗi như `f"Phiếu tiếp theo cần xử lý: {slips.peek()}"` hoặc gọi phương thức chuỗi `slips.peek().startswith("PX")`.
  * Nếu `peek()` trả về `None` khi hết phiếu, màn hình quầy sẽ hiển thị dòng chữ gây hiểu nhầm cho nhân viên là `"Phiếu tiếp theo cần xử lý: None"`, hoặc gây sập ứng dụng thu ngân với lỗi `AttributeError: 'NoneType' object has no attribute 'startswith'`.

---

## 5. Độ phức tạp thuật toán (Big-O) và vai trò của `_size`

| Phương thức | Độ phức tạp thời gian | Giải thích |
| :--- | :---: | :--- |
| `push(slip)` | $O(1)$ | Tạo 1 nút mới và gán con trỏ `head` trực tiếp, không phụ thuộc số lượng phiếu đang có. |
| `pop()` | $O(1)$ | Đọc `head.value`, dời `head = head.next` và giảm `_size` trong số bước cố định. |
| `peek()` | $O(1)$ | Truy cập trực tiếp `head.value` tại đỉnh ngăn xếp. |
| `size()` | $O(1)$ | Trả về trực tiếp giá trị thuộc tính `self._size`. |

* **Vì sao cần biến `_size` thay vì duyệt đếm nút?**
  Nếu không lưu `_size`, mỗi lần màn hình quầy làm mới số phiếu còn lại, hàm `size()` phải chạy vòng lặp `while` từ `head` đến `None` mất thời gian **$O(n)$**. Trên máy tính cấu hình cũ ở kho Tiki với hàng nghìn phiếu xuất kho mỗi ca, việc duyệt đếm liên tục gây chậm phản hồi giao diện; duy trì `_size` giúp giữ thao tác đếm ở mức **$O(1)$**.

---

## 6. Bốn bộ dữ liệu kiểm thử (Test Cases)

| STT | Kịch bản kiểm thử | Thao tác đầu vào | Kết quả mong đợi |
| :---: | :--- | :--- | :--- |
| **1** | **Chồng 1 phiếu** | `s = SlipStack()`; `s.push("PX01")`<br>Gọi `s.peek()`, `s.size()`, `s.pop()`, `s.is_empty()`, `s.size()` | `peek()` $\rightarrow$ `"PX01"`, `size()` $\rightarrow$ `1`<br>`pop()` $\rightarrow$ `"PX01"`, `is_empty()` $\rightarrow$ `True`, `size()` $\rightarrow$ `0` |
| **2** | **`pop()` trên chồng rỗng** | `s = SlipStack()`<br>Gọi `s.pop()` | Ném ngoại lệ `IndexError` với thông báo chính xác: `"ngăn xếp rỗng"` |
| **3** | **`push()` sau khi `pop()` hết** | `s.push("PX01")`; `s.pop()` (chồng về rỗng)<br>Sau đó `s.push("PX02")`; gọi `s.size()`, `s.peek()`, `s.pop()` | `size()` $\rightarrow$ `1`, `peek()` $\rightarrow$ `"PX02"`, `pop()` $\rightarrow$ `"PX02"`, sau đó `is_empty()` $\rightarrow$ `True` |
| **4** | **`peek()` hai lần liên tiếp** | `s.push("PX01")`; `s.push("PX02")`<br>Gọi `s.peek()` lần 1, gọi `s.peek()` lần 2, kiểm tra `s.size()` | Cả hai lần `peek()` đều trả về `"PX02"`, `size()` vẫn giữ nguyên là `2` (không làm mất phần tử) |

---

## 7. So sánh `SlipStack` (Danh sách liên kết) và `ArrayStack` (`list`, đỉnh ở cuối)

| Tiêu chí | `SlipStack` (Chuỗi nút, đỉnh ở `head`) | `ArrayStack` (Python `list`, đỉnh ở cuối) |
| :--- | :--- | :--- |
| **`push()`** | **$O(1)$** (luôn ổn định trong trường hợp xấu nhất). | **$O(1)$ khấu hao (amortized)**; thỉnh thoảng đạt **$O(n)$** khi `list` đầy và phải cấp phát vùng nhớ mới để sao chép toàn bộ phần tử. |
| **`pop()`** | **$O(1)$** (chỉ dời con trỏ `head`). | **$O(1)$** (xóa ở cuối mảng không cần dịch chuyển phần tử). |
| **`peek()` & `size()`** | **$O(1)$** | **$O(1)$** |
| **Bộ nhớ thêm (Overhead)** | **Cao hơn:** Mỗi phần tử phải bọc trong một đối tượng `Node` chứa header của `PyObject`, bảng `__dict__` và một con trỏ `next` (tốn khoảng vài chục đến hơn trăm byte mỗi nút). | **Thấp hơn:** Mảng liên tiếp chỉ lưu một con trỏ tham chiếu **8 byte** (trên hệ thống 64-bit) cho mỗi ô phần tử, cộng thêm một phần dung lượng dự phòng nhỏ ở cuối mảng. |