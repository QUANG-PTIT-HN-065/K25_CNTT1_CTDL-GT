# Phân tích và thiết kế: CellphoneS Pre-order CLI

## 1. Phân tích Input / Output & Xử lý bẫy (Edge Cases)

| Chức năng / Thao tác | Input | Output hợp lệ | Xử lý bẫy (Edge Cases) |
| :--- | :--- | :--- | :--- |
| **1.1. Xem toàn bộ** | `sub_choice = "1"` | `<to_text>`<br>`Tổng: <n> khách` | Danh sách trống: `None`<br>`Tổng: 0 khách` |
| **1.2. Xem trang 3 khách** | `sub_choice = "2"`<br>`start` (số nguyên $1 \dots n$) | Tối đa 3 dòng:<br>`<idx>. <MÃ_KHÁCH>` | **Bẫy 3 (Trang cuối):** Bắt đầu tại $n-1$ chỉ in 2 dòng ($n-1$ và $n$).<br>**Bẫy 4 (Vị trí sai):** Danh sách trống $\rightarrow$ `"Danh sách đang trống."`; nhập chữ, $\le 0$ hoặc $> n$ $\rightarrow$ `"Vị trí không hợp lệ (1 đến <n>)."` |
| **2. Khách đặt cọc** | `code`: `str` | `"Đã nhận cọc của <MÃ>, vị trí <n+1>."` | **Bẫy 1 & 2 (Rỗng/Cuối):** Danh sách rỗng $\rightarrow$ cập nhật cả `head` và `tail`; có phần tử $\rightarrow$ nối sau `tail` và cập nhật `tail`.<br>**Bẫy 5 (Mã sai/trùng):** Chuẩn hóa `.strip().upper()`. Nếu rỗng/sai định dạng (không khớp `KH` + chữ số) $\rightarrow$ `"Mã khách không hợp lệ."`; đã tồn tại $\rightarrow$ `"Mã khách đã tồn tại."` |
| **3. Chèn khách ưu tiên** | `code`: `str`<br>`pos`: `int` ($1 \dots n+1$) | `"Đã chèn <MÃ> vào vị trí <pos>."` | **Bẫy 5 (Kiểm tra mã trước vị trí):** Kiểm tra mã hợp lệ và chưa trùng trước; nếu sai/trùng báo lỗi ngay không hỏi vị trí.<br>**Bẫy 4 (Vị trí sai):** Nhập chữ, $\le 0$ hoặc $> n+1$ $\rightarrow$ `"Vị trí không hợp lệ (1 đến <n+1>)."`<br>**Bẫy 1 & 2:** Chèn vị trí 1 đổi `head` (nếu rỗng đổi cả `tail`); chèn vị trí $n+1$ đổi `tail`. |
| **4. Hủy suất theo vị trí** | `pos`: `int` ($1 \dots n$) | `"Đã hủy suất của <MÃ> tại vị trí <pos>."` | **Bẫy 5 (Danh sách trống):** Nếu $n = 0$, báo ngay `"Danh sách đang trống."` (không hỏi vị trí).<br>**Bẫy 4 (Vị trí sai):** Nhập chữ, $\le 0$ hoặc $> n$ $\rightarrow$ `"Vị trí không hợp lệ (1 đến <n>)."`<br>**Bẫy 1 & 2:** Hủy vị trí 1 đổi `head` (nếu chỉ có 1 khách thì `head = tail = None`); hủy vị trí $n$ lùi `tail` về node $n-1$. |
| **Menu chính / Menu phụ** | `choice`: `str` | Điều hướng chức năng | **Bẫy 5:** Nhập ngoài `1..5` (menu chính) hoặc ngoài `1..2` (menu phụ) $\rightarrow$ `"Lựa chọn không hợp lệ."` |

---

## 2. Sơ đồ biến đổi con trỏ

### A. Chèn vào vị trí 1 (Đầu danh sách)
* **Thao tác:** `new_node.next = head`, sau đó `head = new_node`.
* **Thay đổi:** Đổi `head`. Nếu danh sách ban đầu rỗng (`size == 0`), cập nhật thêm `tail = new_node`.

```text
Trước:   head -> [KH101] -> [KH102] -> None
Sau:     head -> [NEW]   -> [KH101] -> [KH102] -> None