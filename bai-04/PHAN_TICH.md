
# Phân tích và thiết kế: bảng kê bưu phẩm Viettel Post

## 1. Input / Output

| Chức năng                                  | Dữ liệu nhập (kiểu)                                                                    | Kết quả in ra khi hợp lệ                                                                                                                              | Thông báo trong các bẫy                                                                                                                                                                                                                                                                                                                                                                    |
| -------------------------------------------- | ------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **1. Xem các bưu cục**              | Lựa chọn `"1"` (`str`)                                                               | Từng dòng `<stt>. <tên bưu cục>: <số bưu phẩm> bưu phẩm` (đếm từ 1)                                                                        | Không có bưu cục: không in dòng nào. Bưu cục rỗng: in `<stt>. <tên>: 0 bưu phẩm`.                                                                                                                                                                                                                                                                                               |
| **2. Nhận bưu phẩm**                | Lựa chọn `"2"`; `office_text` (`str`), `code` (`str`), `time_text` (`str`) | `Đã nhận <MÃ> tại bưu cục <tên>` (mã được chuẩn hóa chữ hoa, bưu cục bỏ khoảng trắng thừa; thêm vào cuối list bưu cục đích) | Kiểm tra theo đúng thứ tự (Bẫy 4):1. `Lỗi: Bưu cục phải từ 1 đến <k>`2. `Lỗi: Mã bưu phẩm phải có dạng VP và 4 chữ số`3. `Lỗi: Mã bưu phẩm đã có: <MÃ>`4. `Lỗi: Giờ phải có dạng HH:MM từ 06:00 đến 21:00`5. `Lỗi: Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (<giờ>)`                                             |
| **3. Xem bảng kê chung**             | Lựa chọn `"3"` (`str`)                                                               | Từng dòng `<stt>. <HH:MM> \| <MÃ>` và dòng cuối `Tổng <n> bưu phẩm, <c> phép so sánh`. Không sửa dữ liệu từng bưu cục (Bẫy 3).      | Bẫy 1: cùng giờ, bưu cục đứng trước đi trước (`VP1001` trước `VP1002` ở `07:10`).Bẫy 2: không bưu cục hoặc mọi bưu cục rỗng -> in `Tổng 0 bưu phẩm, 0 phép so sánh`. Một bưu cục -> trả về list mới, không trỏ cùng vùng nhớ với list gốc.Bẫy 5: không dùng `sort()`/`sorted()`, 20 bưu cục 40.000 bưu phẩm xong trong < 3 giây. |
| **4. Xem bưu phẩm trong khung giờ** | Lựa chọn `"4"`; `start_text` (`str`), `end_text` (`str`)                       | Các dòng `<stt>. <HH:MM> \| <MÃ>` có `start <= giờ <= end` (tính cả hai đầu)                                                                  | Giờ sai định dạng/ngoài 06:00–21:00: `Lỗi: Giờ phải có dạng HH:MM từ 06:00 đến 21:00`.Khung giờ ngược: `Lỗi: Giờ bắt đầu không được muộn hơn giờ kết thúc`.Không có bưu phẩm phù hợp: `Không có bưu phẩm trong khung giờ này`.                                                                                                                |
| **5. Thoát**                          | Lựa chọn `"5"` (`str`)                                                               | `Tạm biệt!` và kết thúc chương trình                                                                                                            | Nếu nhập lựa chọn ngoài `1`–`5`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và lặp lại menu.                                                                                                                                                                                                                                                              |

## 2. Luồng chương trình

````text
Bắt đầu
  Khởi tạo offices = make_offices()
  Lặp vô hạn:
    Hiển thị menu chính (show_menu)
    Đọc choice = input("Chọn chức năng (1-5): ").strip()
    Nếu choice == "1":
      Với mỗi (stt, (tên, danh_sách)) trong offices (đếm từ 1):
        In "<stt>. <tên>: <len(danh_sách)> bưu phẩm"
    Ngược lại nếu choice == "2":
      Đọc office_text, code, time_text
      Thử:
        (mã, tên) = add_parcel(offices, office_text, code, time_text)
        In "Đã nhận <mã> tại bưu cục <tên>"
      Bắt ValueError as err:
        In "Lỗi: <err>"
    Ngược lại nếu choice == "3":
      (rows, comparisons) = merge_all(offices)
      Gọi show_rows(rows)
      In "Tổng <len(rows)> bưu phẩm, <comparisons> phép so sánh"
    Ngược lại nếu choice == "4":
      Đọc start_text, end_text
      Thử:
        rows = in_window(offices, start_text, end_text)
        Nếu rows không rỗng: gọi show_rows(rows)
        Ngược lại: in "Không có bưu phẩm trong khung giờ này"
      Bắt ValueError as err:
        In "Lỗi: <err>"
    Ngược lại nếu choice == "5":
      In "Tạm biệt!"
      Thoát vòng lặp
    Ngược lại:
      In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
Kết thúc
````

**Thứ tự kiểm tra trong `add_parcel` (Bẫy 4):** số bưu cục -> định dạng mã (`VP` + 4 chữ số) -> trùng mã trên mọi bưu cục -> định dạng giờ (`check_time`) -> giờ không sớm hơn bưu phẩm cuối của bưu cục đích. Lỗi nào gặp trước sẽ báo `ValueError` ngay, không kiểm tra các bước sau.

## 3. Trộn lần lượt: giải thuật, lưu đồ, chạy tay

### Giải thuật `merge_two(left, right)`

1. Khởi tạo `merged = []`, `left_index = 0`, `right_index = 0`, `comparisons = 0`.
2. Khi cả `left_index < len(left)` và `right_index < len(right)`:
   - Tăng `comparisons` lên 1.
   - Nếu `left[left_index][0] <= right[right_index][0]`: thêm `left[left_index]` vào `merged`, tăng `left_index`.
   - Ngược lại: thêm `right[right_index]` vào `merged`, tăng `right_index`.
3. Nối phần còn lại của `left[left_index:]` (nếu có) và `right[right_index:]` (nếu có) vào `merged` (không phát sinh thêm phép so sánh).
4. Trả về `(merged, comparisons)`.

### Giải thuật `merge_all(offices)`

1. Khởi tạo `result = []` và `total_comparisons = 0`.
2. Duyệt lần lượt từng cặp `(_, parcels)` trong `offices`:
   - Gọi `result, step_comparisons = merge_two(result, parcels)`.
   - Cộng dồn `total_comparisons += step_comparisons`.
3. Trả về `(result, total_comparisons)`.

*(Lưu ý: khi `offices` có 1 bưu cục, `merge_two([], parcels)` không chạy vòng lặp so sánh và chép bằng `merged.extend(parcels)`, nên trả về list mới và 0 phép so sánh.)*

### Lưu đồ `merge_all`

```mermaid
flowchart TD
    A(["Bắt đầu merge_all(offices)"]) --> B["result = [], total_comparisons = 0"]
    B --> C{"Còn bưu cục chưa trộn?"}
    C -- "Có" --> D["Lấy parcels của bưu cục tiếp theo"]
    D --> E["result, step_comparisons = merge_two(result, parcels)"]
    E --> F["total_comparisons += step_comparisons"]
    F --> C
    C -- "Không" --> G(["Trả về (result, total_comparisons)"])
```

### Chạy tay trên dữ liệu mẫu `make_offices()`

Dữ liệu ban đầu:

- **Bưu cục 1 — Cầu Giấy:** `[(07:10, VP1001), (08:40, VP1004), (10:05, VP1007)]`
- **Bưu cục 2 — Hà Đông:** `[(07:10, VP1002), (09:00, VP1005)]`
- **Bưu cục 3 — Long Biên:** `[(06:55, VP1003), (08:40, VP1006), (11:30, VP1008)]`

**Bước 1 — Trộn `[]` với Cầu Giấy:**

- Vòng lặp `while` không chạy do `left` rỗng. Chép nguyên 3 phần tử của Cầu Giấy sang list mới.
- So sánh bước 1: **0** | Tổng cộng: **0**
- Kết quả: `[07:10 VP1001, 08:40 VP1004, 10:05 VP1007]`

**Bước 2 — Trộn kết quả bước 1 với Hà Đông:**

1. `07:10 <= 07:10` (Đúng) -> lấy `VP1001` (left)
2. `08:40 <= 07:10` (Sai) -> lấy `VP1002` (right)
3. `08:40 <= 09:00` (Đúng) -> lấy `VP1004` (left)
4. `10:05 <= 09:00` (Sai) -> lấy `VP1005` (right), hết `right`

- Nối phần còn lại của `left`: `VP1007`.
- So sánh bước 2: **4** | Tổng cộng: `0 + 4 =` **4**
- Kết quả: `[07:10 VP1001, 07:10 VP1002, 08:40 VP1004, 09:00 VP1005, 10:05 VP1007]`

**Bước 3 — Trộn kết quả bước 2 với Long Biên:**

1. `07:10 <= 06:55` (Sai) -> lấy `VP1003` (right)
2. `07:10 <= 08:40` (Đúng) -> lấy `VP1001` (left)
3. `07:10 <= 08:40` (Đúng) -> lấy `VP1002` (left)
4. `08:40 <= 08:40` (Đúng) -> lấy `VP1004` (left)
5. `09:00 <= 08:40` (Sai) -> lấy `VP1006` (right)
6. `09:00 <= 11:30` (Đúng) -> lấy `VP1005` (left)
7. `10:05 <= 11:30` (Đúng) -> lấy `VP1007` (left), hết `left`

- Nối phần còn lại của `right`: `VP1008`.
- So sánh bước 3: **7** | Tổng cộng: `4 + 7 =` **11**
- Kết quả cuối cùng: `[06:55 VP1003, 07:10 VP1001, 07:10 VP1002, 08:40 VP1004, 08:40 VP1006, 09:00 VP1005, 10:05 VP1007, 11:30 VP1008]`

Tổng kết số phép so sánh sau từng bưu cục: **0 -> 4 -> 11**.

## 4. Quy định cùng giờ

Quy định nghiệp vụ yêu cầu: nếu hai bưu phẩm có cùng giờ nhận, bưu phẩm thuộc bưu cục đứng trước trong danh sách `offices` phải xuất hiện trước.

Tính chất này được đảm bảo nhờ kết hợp hai yếu tố:

1. **Thứ tự trộn tuần tự:** ở bước $i$, `result` (bên `left`) chỉ chứa bưu phẩm từ các bưu cục $1, 2, \dots, i - 1$; danh sách mới (bên `right`) chứa bưu phẩm của bưu cục $i$. Mọi bưu phẩm bên `left` đều thuộc bưu cục đứng trước bưu phẩm bên `right`.
2. **Điều kiện `<=` trong `merge_two`:** khi `left[left_index][0] == right[right_index][0]`, biểu thức `left[left_index][0] <= right[right_index][0]` trả về `True`, nên thuật toán luôn chọn phần tử bên `left` trước. Nhờ vậy, thứ tự tương đối đã có trong `result` được giữ nguyên (tính ổn định), và mọi bưu phẩm của bưu cục đứng trước luôn nằm trước bưu phẩm cùng giờ của bưu cục đứng sau.

Nếu đổi `<=` thành `<`, khi hai bưu phẩm cùng giờ (`VP1001` và `VP1002` cùng `07:10`), phần tử bên `right` sẽ bị lấy trước và vi phạm quy định đối soát.

## 5. Chi phí khi có k bưu cục

Giả sử có $k$ bưu cục, mỗi bưu cục có $m$ bưu phẩm. Với cách trộn lần lượt từng bưu cục vào `result`:

- Lần 1: `result` có $m$ phần tử (chép $m$ phần tử).
- Lần 2: trộn $m$ với $m$ -> chép $2m$ phần tử.
- Lần 3: trộn $2m$ với $m$ -> chép $3m$ phần tử.
- ...
- Lần $k$: trộn $(k-1)m$ với $m$ -> chép $km$ phần tử.

Tổng số phần tử được chép qua $k$ lần trộn là:

$$
T(k, m) = m + 2m + 3m + \dots + km = m \cdot \frac{k(k + 1)}{2} \approx \frac{k^2 \cdot m}{2}
$$

Như vậy, chi phí trộn lần lượt tăng theo $O(k^2 \cdot m)$ cả về số lần chép phần tử lẫn số phép so sánh trong trường hợp xấu nhất.

*(Thực nghiệm trên máy chấm với `kiem_tra.py`: $k = 20$, $m = 2{.}000$ tương ứng $40{.}000$ bưu phẩm tạo ra **417.927** phép so sánh và chạy xong trong khoảng **0,057 giây**, đạt yêu cầu dưới 3 giây.)*

### Cách trộn khác tốn ít chi phí hơn

Thay vì trộn dồn lần lượt vào một list ngày càng dài, có thể áp dụng **trộn theo cặp nhị phân (chia để trị)**: ở mỗi vòng, ghép hai danh sách kề nhau để trộn thành một danh sách lớn hơn, lặp lại cho đến khi còn đúng một danh sách duy nhất (hoặc dùng **min-heap k-way merge** lưu phần tử đầu của mỗi bưu cục kèm chỉ số bưu cục để giữ đúng thứ tự cùng giờ). Khi đó mỗi bưu phẩm chỉ đi qua khoảng $\lceil \log_2 k \rceil$ tầng trộn, giảm tổng số phần tử được chép và số phép so sánh từ $O(k^2 \cdot m)$ xuống $O(k \cdot m \log k)$.
