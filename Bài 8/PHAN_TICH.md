# Phân tích lỗi trình phát nhạc (Danh sách liên kết đôi)

## 1. Sai hướng di chuyển trong `prev_song()`
* **Vị trí hiện tại:** Sau `play_first()`, `current` trỏ tới `ZM001`. Sau `next_song()`, `current` trỏ tới `ZM002`.
* **Lỗi hiện tại:** Lệnh `prev_song()` trong mã cũ thực hiện `self.current = self.current.next`, tức là dời `current` theo liên kết tiến (`next`) tới node `ZM003` thay vì lùi lại.
* **Cách sửa:** Đổi thành `self.current = self.current.prev` để dời con trỏ theo liên kết ngược về node đứng trước.

## 2. Lỗi vượt biên và `AttributeError`
* **Giá trị của `current`:** Ở lần bấm "Bài trước" thứ hai (khi `current` đang ở `ZM003`), lệnh gán `self.current = self.current.next` gán `self.current = None` (vì `ZM003.next` là `None`).
* **Nguyên nhân báo lỗi:** Tại dòng `return "Đang phát: " + self.current.value`, Python cố gắng truy cập thuộc tính `.value` trên đối tượng `None`, dẫn đến ngoại lệ `AttributeError: 'NoneType' object has no attribute 'value'`.
* **Tầm quan trọng của việc kiểm tra biên trước:** Một khi đã gán `self.current = None`, trình phát hoàn toàn mất dấu bài hát đang phát trước đó (không có cách nào quay lại node cũ từ `None`). Do đó, bắt buộc phải kiểm tra điều kiện biên **trước** khi cập nhật `self.current` để giữ nguyên vị trí nếu không thể di chuyển.

## 3. Điều kiện nhận biết vị trí biên chỉ bằng `current`
Giả sử `self.current` khác `None`:
* **Đang ở bài cuối:** `self.current.next is None`
* **Đang ở bài đầu:** `self.current.prev is None`

## 4. Xử lý trạng thái khởi tạo và danh sách trống
* **Trình phát mới mở (`new_player`):** `self.current` mang giá trị `None`. Khi gọi `next_song()` ở mã cũ, dòng `self.current = self.current.next` báo lỗi `AttributeError: 'NoneType' object has no attribute 'next'`.
* **Lỗi của `play_first()` khi danh sách trống:** Mã cũ gán `self.current = self.head` (tức `None`), sau đó gọi `self.current.value` gây lỗi `AttributeError`.
* **Cách sửa `play_first()`:** Kiểm tra `if self.head is None:` trước; nếu đúng thì trả về ngay `"Danh sách phát đang trống."`.

## 5. Đánh giá độ phức tạp thuật toán
* **Danh sách liên kết đôi:** Mỗi lần bấm nút (`next_song` hoặc `prev_song`) chỉ tốn **1 bước** ($O(1)$) bất kể danh sách có 3 bài hay 3.000 bài, vì mỗi node đều lưu sẵn tham chiếu trực tiếp tới cả node liền sau (`next`) và node liền trước (`prev`).
* **Nếu dùng danh sách liên kết đơn:** Nút "Bài trước" sẽ tốn **$O(n)$ bước** (tối đa $n - 1$ bước với danh sách $n$ bài). Lý do là các node không có liên kết ngược `prev`, buộc trình phát phải duyệt tuần tự từ `head` cho đến khi tìm được node có `node.next == current`.