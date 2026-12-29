
# Phân tích và thiết kế: lọc sản phẩm theo giá Nguyễn Kim

## 1. Input / Output

| Chức năng                                       | Dữ liệu nhập (kiểu)                                                                    | Kết quả in ra khi hợp lệ                                                                                                       | Thông báo trong các bẫy                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| ------------------------------------------------- | ------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **1. Xem danh mục**                        | Lựa chọn `"1"` (`str`)                                                               | In toàn bộ `catalog` theo dạng `<stt></stt>. <mã>                                                                            | <tên>                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| **2.1 Lọc trong khoảng `[từ, đến]`** | `low_text`, `high_text` (`str` số nguyên `0..200.000.000`, cho phép dấu `.`) | Các sản phẩm có `low <= giá <= high`, kết thúc bằng `Có <n> sản phẩm`                                               | **Bẫy 1 (đúng bằng hai đầu):** `3.990.000`–`8.990.000` trả đủ 5 sản phẩm (gồm `NK1002`, `NK1005`, `NK1001`, `NK1004`, `NK1008`).**Bẫy 2 (khoảng ngược):** `9000000`–`3000000` in `Lỗi: Khoảng giá không hợp lệ: 9.000.000đ - 3.000.000đ`.**Bẫy 2 (khoảng rỗng):** `4000000`–`6000000` in `Có 0 sản phẩm`.Giá sai định dạng/ngoài phạm vi: `Lỗi: Giá phải là số nguyên từ 0 đến 200000000`.                                                   |
| **2.2 Lọc dưới mức giá**               | `price_text` (`str`)                                                                   | Các sản phẩm có `giá < price`, kết thúc bằng `Có <n> sản phẩm`                                                      | `price = 0` hoặc danh mục rỗng: `Có 0 sản phẩm`. Giá sai: `Lỗi: Giá phải là số nguyên từ 0 đến 200000000`.                                                                                                                                                                                                                                                                                                                                                                                                           |
| **2.3 Lọc từ mức giá trở lên**        | `price_text` (`str`)                                                                   | Các sản phẩm có `giá >= price`, kết thúc bằng `Có <n> sản phẩm`                                                     | `price = 30000000` hoặc danh mục rỗng: `Có 0 sản phẩm`. Giá sai: `Lỗi: Giá phải là số nguyên từ 0 đến 200000000`.                                                                                                                                                                                                                                                                                                                                                                                                    |
| **2.4 Quay lại / nhập sai menu phụ**     | Lựa chọn `"4"` hoặc chuỗi khác (`str`)                                            | `"4"`: quay về menu chính                                                                                                      | Nhập khác `1`–`4`: `Lỗi: Lựa chọn lọc phải từ 1 đến 4`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| **3. Gợi ý theo ngân sách**             | `budget_text` (`str`)                                                                  | `Vừa túi tiền nhất: <mã>                                                                                                      | <tên>                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| **4. Thêm sản phẩm**                     | `price_text`, `code`, `name` (`str`)                                               | `Đã thêm <mã> ở vị trí <i>` (chỉ số từ 1); cập nhật `catalog` (đúng thứ tự `(giá, mã)`) và tập `codes` | **Bẫy 4 (cùng giá):** `nk1009` giá `3.990.000` được chuẩn hóa thành `NK1009`, chèn vào chỉ số 3 (vị trí 4, sau `NK1002` và `NK1005`).Giá sai: `Lỗi: Giá phải là số nguyên từ 0 đến 200000000`.Mã sai định dạng: `Lỗi: Mã sản phẩm phải có dạng NK và 4 chữ số`.Trùng mã: `Lỗi: Mã sản phẩm đã có: <mã>`.Tên rỗng hoặc >40 ký tự: `Lỗi: Tên sản phẩm phải có từ 1 đến 40 ký tự`. Dữ liệu sai thì không thêm vào `catalog` và `codes`. |
| **5. Thoát / nhập sai menu chính**       | Lựa chọn `"5"` hoặc chuỗi khác (`str`)                                            | `"5"`: in `Danh mục có <n> sản phẩm. Tạm biệt!` và kết thúc                                                           | Nhập khác `1`–`5`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.                                                                                                                                                                                                                                                                                                                                                                                                                                              |

## 2. Luồng chương trình và menu phụ

```text
Bắt đầu main()
  1. Khởi tạo catalog = make_catalog(), codes = {item[1] for item in catalog}
  2. Lặp vô hạn:
     a. In menu chính (show_menu()) và đọc choice
     b. Nếu choice == "1": gọi show_rows(catalog)
     c. Nếu choice == "2": gọi filter_menu(catalog)
        - In menu phụ (1-4), đọc sub_choice
        - Bọc xử lý trong try ... except ValueError (in "Lỗi: <thông báo>")
        - "1": check_price(low), check_price(high) -> in_range -> show_rows
        - "2": check_price(price) -> below -> show_rows
        - "3": check_price(price) -> at_least -> show_rows
        - "4": return về menu chính
        - Khác: in "Lỗi: Lựa chọn lọc phải từ 1 đến 4"
     d. Nếu choice == "3":
        - try: check_price(budget) -> best, nxt = suggest(catalog, budget)
               in "Vừa túi tiền nhất: ..." và "Rẻ nhất vượt ngân sách: ..."
        - except ValueError: in "Lỗi: <thông báo>"
     e. Nếu choice == "4":
        - try: đọc price_text, code, name -> item, pos = add_product(...)
               in "Đã thêm <mã> ở vị trí <pos + 1>"
        - except ValueError: in "Lỗi: <thông báo>"
     f. Nếu choice == "5":
        - in "Danh mục có <len(catalog)> sản phẩm. Tạm biệt!" và thoát vòng lặp
     g. Khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

## 3. Mốc tìm cho bisect; bảng vị trí trên dữ liệu mẫu

### Lý do bộ `(giá,)` đứng trước mọi sản phẩm cùng giá

Mỗi phần tử trong `catalog` là bộ 3 phần tử `(giá, mã, tên)`. Trong Python, khi so sánh hai tuple theo thứ tự từ điển (lexicographical order):

- So sánh phần tử đầu (`giá`) trước.
- Nếu `giá` bằng nhau, tuple ngắn hơn `(giá,)` **luôn nhỏ hơn** tuple dài hơn `(giá, mã, tên)` vì hết phần tử để so sánh trước khi tới `mã` và `tên`.
- Do đó, `bisect_left(catalog, (p,))` luôn trả về chỉ số của **phần tử đầu tiên có giá `>= p`** (đứng trước mọi sản phẩm có giá đúng bằng `p`).

### Mốc tìm của từng truy vấn

| Truy vấn                        | Mốc tìm                                                                       | Công thức cắt / lấy kết quả                                                                 |
| -------------------------------- | ------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| `in_range(catalog, low, high)` | `start = bisect_left(catalog, (low,))end = bisect_left(catalog, (high + 1,))` | `catalog[start:end]`                                                                            |
| `below(catalog, price)`        | `end = bisect_left(catalog, (price,))`                                        | `catalog[:end]`                                                                                 |
| `at_least(catalog, price)`     | `start = bisect_left(catalog, (price,))`                                      | `catalog[start:]`                                                                               |
| `suggest(catalog, budget)`     | `split = bisect_left(catalog, (budget + 1,))`                                 | `(catalog[split - 1] if split > 0 else None, catalog[split] if split < len(catalog) else None)` |
| `add_product(...)`             | `pos = bisect_left(catalog, (price, clean_code, clean_name))`                 | `catalog.insert(pos, item)`                                                                     |

### Bảng vị trí trên dữ liệu mẫu (8 sản phẩm, chỉ số `0..7`)

Dữ liệu mẫu `make_catalog()`:

- `[0]` `(2490000, "NK1007", ...)`
- `[1]` `(3990000, "NK1002", ...)`
- `[2]` `(3990000, "NK1005", ...)`
- `[3]` `(6490000, "NK1001", ...)`
- `[4]` `(8990000, "NK1004", ...)`
- `[5]` `(8990000, "NK1008", ...)`
- `[6]` `(12990000, "NK1003", ...)`
- `[7]` `(24990000, "NK1006", ...)`

| Mốc giá `p` | `bisect_left(catalog, (p,))` | Ý nghĩa                                                                                    |
| --------------- | ------------------------------ | -------------------------------------------------------------------------------------------- |
| `3.990.000`   | `1`                          | Đứng ngay trước `NK1002` (sản phẩm đầu tiên có giá `>= 3.990.000`)            |
| `4.000.000`   | `3`                          | Đứng sau nhóm `3.990.000` (`NK1002`, `NK1005`), trước `NK1001` (`6.490.000`)  |
| `8.990.000`   | `4`                          | Đứng ngay trước `NK1004` (sản phẩm đầu tiên có giá `>= 8.990.000`)            |
| `9.000.000`   | `6`                          | Đứng sau nhóm `8.990.000` (`NK1004`, `NK1008`), trước `NK1003` (`12.990.000`) |

## 4. Mốc "giá đến + 1"

Vì `giá` là số nguyên:

- Điều kiện `giá <= high` tương đương với `giá < high + 1`.
- Dùng `bisect_left(catalog, (high + 1,))` tìm đúng chỉ số đầu tiên có `giá >= high + 1`, tức là **ngay sau sản phẩm cuối cùng có giá bằng `high`**. Khi cắt `catalog[start:end]`, toàn bộ sản phẩm có giá đúng bằng `high` đều được giữ lại.
- Ngược lại, nếu dùng `bisect_right(catalog, (high,))` thì sẽ **bị sai** ở những phần tử có giá đúng bằng `high`: do tuple 1 phần tử `(high,)` luôn **nhỏ hơn** tuple 3 phần tử `(high, code, name)`, nên `bisect_right(catalog, (high,))` sẽ dừng lại **trước** toàn bộ các sản phẩm có giá bằng `high` (trả về cùng chỉ số với `bisect_left(catalog, (high,))`), làm loại mất tất cả sản phẩm ở đúng biên trên `high`.

## 5. Big-O

Gọi $n$ là số sản phẩm trong danh mục và $k$ là số sản phẩm trả về trong kết quả lọc:

- **Tìm biên bằng `bisect_left`:** $O(\log n)$ phép so sánh.
- **`suggest(catalog, budget)`:** chỉ gọi 1 lần `bisect_left` và truy cập chỉ số trực tiếp $\Rightarrow$ **$O(\log n)$** thời gian, **$O(1)$** bộ nhớ phụ.
- **`in_range`, `below`, `at_least`:** tìm biên $O(\log n)$ + cắt lát (tạo list mới chứa $k$ phần tử) $O(k)$ $\Rightarrow$ **$O(\log n + k)$** thời gian và **$O(k)$** bộ nhớ phụ. (Với $n = 100.000$, chỉ tốn ~17 phép so sánh để tìm vị trí, chạy rất nhanh trong giới hạn 2 giây.)
- **`add_product`:** kiểm tra trùng mã trong `set` là $O(1)$ trung bình, tìm vị trí chèn bằng `bisect_left` là $O(\log n)$, nhưng thao tác `catalog.insert(insert_idx, item)` trên `list` Python phải dịch chuyển các phần tử phía sau nên độ phức tạp tổng thể là **$O(n)$** thời gian.
