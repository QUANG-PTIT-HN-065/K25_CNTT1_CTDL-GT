# 1. Bảng tổng hợp các bộ dữ liệu kiểm chứng & Kết quả sau khi sửa

| STT | Hướng kiểm chứng | Dữ liệu đầu vào (`buyers`, `min_orders`) | Kết quả đúng | Kết quả thực tế (AI) | Đúng / Sai | Sau khi sửa (Cả 2 hàm) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Hướng 1: Ngưỡng bằng `min_orders` | `(["KH01", "KH02", "KH01"], 2)` | `['KH01']` | `[]` | **Sai** | `['KH01']` (Đúng) |
| 2 | Hướng 2: Viết thường & thừa khoảng trắng | `(["KH03", "kh03 ", " kh03"], 3)` | `['KH03']` | `[]` | **Sai** | `['KH03']` (Đúng) |
| 3 | Hướng 3: Thứ tự đặt đơn ngược mã | `(["KH09", "KH02", "KH09", "KH02"], 2)` | `['KH02', 'KH09']` | `[]` | **Sai** | `['KH02', 'KH09']` (Đúng) |
| 4 | Hướng 3: Thứ tự khi vượt ngưỡng | `(["KH09", "KH02", "KH09", "KH02", "KH09", "KH02"], 2)` | `['KH02', 'KH09']` | `['KH09', 'KH02']` | **Sai** | `['KH02', 'KH09']` (Đúng) |
| 5 | Tổ hợp: Chuẩn hóa + Ngưỡng + Sắp xếp | `(["KH03", "KH01", "kh03 ", "KH02", " kh01", "KH03"], 2)` | `['KH01', 'KH03']` | `[]` | **Sai** | `['KH01', 'KH03']` (Đúng) |
| 6 | Biên: `min_orders = 1` | `(["KH01", "KH02", "KH03"], 1)` | `['KH01', 'KH02', 'KH03']` | `[]` | **Sai** | `['KH01', 'KH02', 'KH03']` (Đúng) |
| 7 | Hướng 4: Dữ liệu lớn | 50.000 đơn của 25.000 khách, `min_orders = 2` | 25.000 khách | `[]` (mất ~65.65s) | **Sai** | 25.000 khách (~0.04s) (Đúng) |

---

## 2. Phân tích chi tiết các lỗi trong mã của AI

### Lỗi 1: Sai điều kiện ngưỡng (`>` thay vì `>=`)
* **Dòng lệnh gây lỗi:** `if buyers.count(b) > min_orders and b not in result:`
* **Nguyên nhân:** Nghiệp vụ yêu cầu khách có **từ `min_orders` đơn trở lên** ($\ge$), nhưng AI dùng phép so sánh lớn hơn hẳn (`>`), khiến mọi khách đạt đúng ngưỡng đều bị loại bỏ.
* **Chạy tay trên bộ dữ liệu nhỏ nhất:** `buyers = ["KH01", "KH01"]`, `min_orders = 2`
  * *Bước 1 (`b = "KH01"`):* `buyers.count("KH01")` trả về `2`. Điều kiện `2 > 2` nhận giá trị `False`. `result` vẫn là `[]`.
  * *Bước 2 (`b = "KH01"`):* Tương tự, `2 > 2` là `False`. Hàm trả về `[]` (Sai, kết quả đúng phải là `['KH01']`).

### Lỗi 2: Không chuẩn hóa dữ liệu (chữ thường và khoảng trắng thừa)
* **Dòng lệnh gây lỗi:** `for b in buyers:` và `buyers.count(b)` (sử dụng trực tiếp chuỗi thô chưa qua `.strip().upper()`).
* **Nguyên nhân:** `"KH03"`, `"kh03 "` và `" kh03"` bị xem là 3 chuỗi khác nhau nên số đơn của cùng một khách bị chia lẻ, đồng thời mã trả về không được viết hoa và xóa khoảng trắng.
* **Chạy tay trên bộ dữ liệu nhỏ nhất:** `buyers = ["KH03", "kh03 "]`, `min_orders = 2`
  * *Bước 1 (`b = "KH03"`):* `buyers.count("KH03")` trả về `1` (không khớp `"kh03 "`). `1 >= 2` là `False`.
  * *Bước 2 (`b = "kh03 "`):* `buyers.count("kh03 ")` trả về `1`. `1 >= 2` là `False`. Hàm trả về `[]` (Sai, kết quả đúng phải là `['KH03']`).

### Lỗi 3: Không sắp xếp kết quả tăng dần theo mã khách
* **Dòng lệnh gây lỗi:** `return result`
* **Nguyên nhân:** Hàm chỉ thêm khách vào `result` theo thứ tự xuất hiện đầu tiên trong `buyers` mà không sắp xếp trước khi trả về.
* **Chạy tay trên bộ dữ liệu nhỏ nhất:** `buyers = ["KH09", "KH02", "KH09", "KH02", "KH09", "KH02"]`, `min_orders = 2` (giả sử đã sửa lỗi `>=`)
  * *Bước 1 (`b = "KH09"`):* Đếm được `3 >= 2`, thêm vào `result` $\rightarrow$ `result = ['KH09']`.
  * *Bước 2 (`b = "KH02"`):* Đếm được `3 >= 2`, thêm vào `result` $\rightarrow$ `result = ['KH09', 'KH02']`.
  * *Kết thúc:* Trả về `['KH09', 'KH02']` thay vì `['KH02', 'KH09']`.

---

## 3. Phân tích độ phức tạp thật sự của mã AI (với $n$ đơn của $n$ khách khác nhau)

Lời giải thích *"Độ phức tạp O(n), bộ nhớ phụ O(1)"* của AI là **sai**:
* **Số phép so sánh của `buyers.count(b)`:** Ở mỗi bước trong $n$ vòng lặp, `count()` phải quét toàn bộ danh sách $n$ phần tử $\rightarrow$ thực hiện **$n \times n = n^2$** phép so sánh.
* **Số phép so sánh của `b not in result`:** Khi $n$ khách đều đạt điều kiện, độ dài của `result` tăng dần từ $0, 1, 2, \dots, n-1$. Ở bước thứ $i$, phép kiểm tra `in result` duyệt qua $i$ phần tử $\rightarrow$ tổng số phép so sánh là $0 + 1 + 2 + \dots + (n - 1) = \frac{n(n - 1)}{2}$.
* **Tổng số phép so sánh:** $n^2 + \frac{n(n-1)}{2} = \frac{3n^2 - n}{2} \implies$ **Thời gian thực tế là $O(n^2)$**.
* **Bộ nhớ phụ thật:** Danh sách `result` có thể chứa tối đa $n$ mã khách $\implies$ **Bộ nhớ phụ là $O(n)$** (không phải $O(1)$).
* **Thời gian đo thực tế với 50.000 đơn (25.000 khách):** Mất tới **~65.65 giây**.

---

## 4. Nhật ký giữ – sửa – loại bỏ

| Thành phần trong mã AI | Hành động | Lý do |
| :--- | :--- | :--- |
| Khung hàm `loyal_customers(buyers, min_orders)` và danh sách `result = []` | **Giữ** | Giữ nguyên chữ ký hàm và cấu trúc trả về list để tương thích với các bài kiểm tra. |
| Phép so sánh `> min_orders` | **Sửa** thành `>= min_orders` | Đáp ứng đúng điều kiện nghiệp vụ "từ `min_orders` đơn trở lên". |
| Duyệt trực tiếp trên `buyers` thô | **Sửa** (tạo bản sao `cleaned = [b.strip().upper() for b in buyers]`) | Chuẩn hóa chữ hoa, xóa khoảng trắng thừa để gộp đúng đơn của cùng một khách và không làm biến đổi list `buyers` gốc. |
| Câu lệnh `return result` | **Sửa** thành `return sorted(result)` | Bảo đảm danh sách mã khách thân thiết luôn xếp tăng dần theo thứ tự từ điển. |
| Lời giải thích độ phức tạp $O(n)$, bộ nhớ $O(1)$ và cách lồng `count()` trong vòng lặp (ở hàm tối ưu) | **Loại bỏ** | Nhận định sai độ phức tạp; cách gọi `count()` trong vòng lặp gây nghẽn $O(n^2)$ với dữ liệu lớn. |

---

## 5. Đề xuất & So sánh hai giải pháp

* **Giải pháp 2 (`loyal_customers_fast` — Sắp xếp và đếm nhóm liền kề):**
  1. Tạo danh sách mới đã chuẩn hóa và sắp xếp tăng dần: `cleaned = sorted(b.strip().upper() for b in buyers)`. Khi đó, tất cả các đơn của cùng một khách hàng sẽ nằm liền kề nhau.
  2. Duyệt `cleaned` một lần duy nhất từ trái sang phải, dùng biến `count` đếm độ dài từng cụm mã khách giống nhau. Khi chuyển sang mã khách mới, nếu `count >= min_orders` thì thêm mã đó vào `result`. Kết quả thu được tự động đã xếp tăng dần.

| Tiêu chí so sánh | Giải pháp 1: `loyal_customers` (Dùng `count()`) | Giải pháp 2: `loyal_customers_fast` (Sắp xếp + Đếm cụm) |
| :--- | :--- | :--- |
| **Thời gian (Big-O)** | $O(n^2)$ | $O(n \log n)$ |
| **Bộ nhớ phụ (Big-O)** | $O(n)$ | $O(n)$ |
| **Thời gian đo với 50.000 đơn** | ~65.65 giây | ~0.04 giây (nhanh hơn > 1.500 lần) |
| **Độ dễ đọc** | Rất ngắn gọn, dễ đọc với người mới | Dễ đọc, logic đếm cụm tuần tự rõ ràng |
| **Mức phù hợp** | Chỉ phù hợp gian hàng nhỏ (~100 đơn) | Phù hợp cho cả gian hàng 100 đơn lẫn 50.000+ đơn |

* **Lựa chọn cho báo cáo quý:** Chọn **Giải pháp 2 (`loyal_customers_fast`)** vì tốc độ xử lý vượt trội trên tập dữ liệu 50.000 đơn (0.04 giây so với hơn 1 phút), đảm bảo hệ thống chạy ổn định cho mọi quy mô gian hàng mà không vi phạm ràng buộc cấm dùng `set`/`dict`.