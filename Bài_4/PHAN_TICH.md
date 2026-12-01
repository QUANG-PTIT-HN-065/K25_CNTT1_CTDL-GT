## 1. Hàm `top_prices(prices, k)`
* **Dòng gây lỗi:** `prices.sort(reverse=True)` (sắp xếp trực tiếp tại chỗ, làm thay đổi thứ tự list gốc).
* **Cách sửa:** Tạo bản sao đã sắp xếp bằng `sorted()`:
  ```python
  return sorted(prices, reverse=True)[:k]
  ```
* **Bộ nhớ phụ sau khi sửa:** $O(n)$ (do `sorted()` tạo ra một list mới chứa $n$ phần tử).

## 2. Trường hợp `ranked = prices.sort(reverse=True)`
* **Hiện tượng:** Báo lỗi `TypeError: 'NoneType' object is not subscriptable` tại dòng `return ranked[:k]`, đồng thời list `prices` gốc vẫn bị đảo thứ tự.
* **Nguyên nhân:** `list.sort()` sắp xếp tại chỗ và luôn trả về `None`, nên không thể thực hiện thao tác cắt lát `[:k]` trên biến `ranked`.

## 3. Hàm `average_price(prices)` — Bản sao dư thừa
* **Số phần tử tạo thêm:** Lệnh `copy = prices[:]` tạo thêm **100.000 phần tử** với gian hàng 100.000 sản phẩm.
* **Sự cần thiết:** Không cần thiết vì hàm chỉ đọc dữ liệu để tính tổng, không làm thay đổi list.
* **Bộ nhớ phụ:** Trước khi sửa là $O(n)$; sau khi sửa (duyệt trực tiếp trên `prices`) là $O(1)$.

## 4. Hàm `average_price([])` — Lỗi chia cho 0
* **Nguyên nhân:** Với list rỗng `[]`, `len(prices)` bằng `0`, gây ra lỗi `ZeroDivisionError` tại phép chia `total / len(prices)`.
* **Cách sửa:** Kiểm tra điều kiện rỗng ở đầu hàm:
  ```python
  if not prices:
      return None
  ```

## 5. Hàm `cheapest_after_discount(prices, percent)` — Lỗi tham chiếu
* **Quan hệ biến:** Sau lệnh `discounted = prices`, hai biến này **không phải** hai list khác nhau mà cùng trỏ tới một list duy nhất trong bộ nhớ.
* **Lệnh gây lỗi:** `discounted[i] = discounted[i] * (100 - percent) // 100` ghi đè trực tiếp lên các phần tử của list gốc.

## 6. Tối ưu `cheapest_after_discount` về bộ nhớ phụ $O(1)$
* **Cách viết lại:**
  ```python
  def cheapest_after_discount(prices, percent):
      if not prices:
          return None
      return min(p * (100 - percent) // 100 for p in prices)
  ```
* **Lý do không cần tạo list mới:** Hàm chỉ cần tìm ra **một giá trị nhỏ nhất** chứ không cần lưu toàn bộ bảng giá sau giảm. Dùng generator expression bên trong `min()` giúp tính toán và so sánh từng phần tử ngay lập tức với bộ nhớ phụ $O(1)$.

## 7. Bảng đánh giá độ phức tạp sau khi sửa

| Tên hàm | Thời gian (Big-O) | Bộ nhớ phụ (Big-O) |
| :--- | :---: | :---: |
| `top_prices(prices, k)` | $O(n \log n)$ | $O(n)$ |
| `average_price(prices)` | $O(n)$ | $O(1)$ |
| `cheapest_after_discount(prices, percent)` | $O(n)$ | $O(1)$ |