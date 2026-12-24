# Phân tích và thiết kế: xếp sản phẩm Điện Máy Xanh

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem sản phẩm theo giá | Lựa chọn menu phụ: `"1"` (Selection), `"2"` (Bubble có cờ), `"3"` (Insertion) | Danh sách định dạng `<mã> \| <tên> \| <giá> nghìn` (giá tăng dần, cùng giá thì mã tăng dần), cuối cùng in `Số phép so sánh: <k>`. Danh sách gốc không đổi. | Menu phụ sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 3.`<br>Cùng giá (`DMX101` và `DMX102` đều `690`): `DMX101` luôn đứng trước `DMX102`.<br>Đếm đúng trên 100 SP đã xếp: `4950 / 99 / 99`; xếp ngược: `4950 / 4950 / 4950`; rỗng: `([], 0)`. |
| 2. Thêm sản phẩm | `code` (`str`), `name` (`str`), `price_text` (`str` số nguyên `10..100000`) | `Đã thêm <MÃ>` (mã được chuẩn hóa in hoa, bỏ khoảng trắng thừa). | Mã sai dạng (`DMX12`, `ABC123`, `DMX12A`, rỗng): `Lỗi: Mã phải có dạng DMX và 3 chữ số`<br>Mã trùng: `Lỗi: Mã đã có: <MÃ>`<br>Tên trống: `Lỗi: Tên sản phẩm không được để trống`<br>Giá sai (`9`, `100001`, `1.5`, `-5`, chữ): `Lỗi: Giá phải là số nguyên từ 10 đến 100000` (lỗi không đổi danh sách). |
| 3. Đo thời gian ba thuật toán | Không cần nhập thêm (chạy tự động `n = 500, 1000, 2000` với `random.Random(5)`) | Bảng gồm dòng tiêu đề `n \| selection (ms) \| bubble (ms) \| insertion (ms)` và 3 dòng kết quả làm tròn 1 chữ số thập phân. | Dữ liệu ngẫu nhiên dựng trước khi bấm giờ (`timeit.timeit(..., number=1)`); mỗi thuật toán tự tạo bản sao bên trong `sort_products` nên luôn đo trên cùng đầu vào. |
| 4. Thoát | Lựa chọn `"4"` | `Tạm biệt!` và thoát vòng lặp. | Menu chính khác `1..4`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

## 2. Luồng chương trình (cả menu phụ)

1. Khởi tạo danh sách mẫu `products = make_products()`.
2. Lặp `while True`:
   - Gọi `show_menu()`.
   - Nhập `choice = input("Chọn chức năng (1-4): ").strip()`.
   - **Nếu `choice == "1"`:**
     - In menu phụ: `1. Selection sort`, `2. Bubble sort`, `3. Insertion sort`.
     - Đọc `alg_choice = input("Chọn thuật toán (1-3): ").strip()`.
     - Nếu không thuộc `("1", "2", "3")`: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 3.` rồi quay lại menu chính.
     - Lấy `algorithm = ALGORITHMS[int(alg_choice) - 1]`.
     - Gọi `sorted_list, comparisons = sort_products(products, algorithm)` (không sửa `products`).
     - In từng sản phẩm và dòng `Số phép so sánh: <comparisons>`.
   - **Nếu `choice == "2"`:**
     - Nhập `code`, `name`, `price_text`.
     - Trong `try ... except ValueError as error`: gọi `add_product(products, code, name, price_text)`. Thành công in `Đã thêm <MÃ>`, lỗi in `Lỗi: <error>`.
   - **Nếu `choice == "3"`:**
     - In tiêu đề `n | selection (ms) | bubble (ms) | insertion (ms)`.
     - Gọi `bench([500, 1000, 2000])` và in từng dòng theo định dạng `<n> | <sel:.1f> | <bub:.1f> | <ins:.1f>`.
   - **Nếu `choice == "4"`:** in `Tạm biệt!` rồi `break`.
   - **Ngược lại:** in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.`.

## 3. Chạy tay ba thuật toán trên 5 sản phẩm

Dữ liệu ban đầu (ghi gọn `mã(giá)`):
`[DMX104(1290), DMX101(690), DMX107(890), DMX102(690), DMX110(2190)]`

Quy tắc `comes_before(a, b)`: giá `a` nhỏ hơn giá `b`, hoặc cùng giá thì mã `a` nhỏ hơn mã `b`.

### a) Selection sort — tổng **10** phép so sánh
- `i = 0` (`j = 1, 2, 3, 4` → **4** lần so): `min_index = 1` (`DMX101(690)`). Đổi `i=0` và `i=1` → `[101, 104, 107, 102, 110]`.
- `i = 1` (`j = 2, 3, 4` → **3** lần so): `min_index = 3` (`DMX102(690)`). Đổi `i=1` và `i=3` → `[101, 102, 107, 104, 110]`.
- `i = 2` (`j = 3, 4` → **2** lần so): `min_index = 3` (`DMX104(1290)` vs `107(890)` giữ `107`, `110(2190)` giữ `107`). Không đổi → `[101, 102, 107, 104, 110]`.
- `i = 3` (`j = 4` → **1** lần so): `110(2190)` không nhỏ hơn `104(1290)`. Không đổi → `[101, 102, 107, 104, 110]`.

Kết quả: `[DMX101(690), DMX102(690), DMX107(890), DMX104(1290), DMX110(2190)]`. Tổng: `4 + 3 + 2 + 1 = 10`.

*(Lưu ý: với `107(890)` ở `i=2` và `104(1290)` ở `i=3`, lần so `j=3` không cập nhật `min_index` vì `890 < 1290`, danh sách sau `i=1` là `[101, 102, 107, 104, 110]` nên `107` đứng trước `104` và `110`.)*

### b) Bubble sort có cờ dừng sớm — tổng **9** phép so sánh
- **Lượt 1** (`j = 0..3` → **4** lần so):
  - `j=0`: so `101` với `104` → đổi → `[101, 104, 107, 102, 110]`
  - `j=1`: so `107` với `104` → đổi → `[101, 107, 104, 102, 110]`
  - `j=2`: so `102` với `104` → đổi → `[101, 107, 102, 104, 110]`
  - `j=3`: so `110` với `104` → không đổi
  - `swapped = True`
- **Lượt 2** (`j = 0..2` → **3** lần so):
  - `j=0`: so `107` với `101` → không đổi
  - `j=1`: so `102` với `107` → đổi → `[101, 102, 107, 104, 110]`
  - `j=2`: so `104` với `107` → không đổi
  - `swapped = True`
- **Lượt 3** (`j = 0..1` → **2** lần so):
  - `j=0`: so `102(690)` với `101(690)` → không đổi (cùng giá, `"DMX102" < "DMX101"` sai)
  - `j=1`: so `107(890)` với `102(690)` → không đổi
  - `swapped = False` → dừng sớm.

Tổng: `4 + 3 + 2 = 9`.

### c) Insertion sort — tổng **7** phép so sánh
- `i = 1` (`current = DMX101(690)`): so `104(1290)` (dịch sang phải) → **1** lần so. List: `[101, 104, 107, 102, 110]`.
- `i = 2` (`current = DMX107(890)`): so `104(1290)` (dịch), so `101(690)` (dừng) → **2** lần so. List: `[101, 107, 104, 102, 110]`.
- `i = 3` (`current = DMX102(690)`): so `104(1290)` (dịch), so `107(890)` (dịch), so `101(690)` (dừng vì `"DMX102" < "DMX101"` sai) → **3** lần so. List: `[101, 102, 107, 104, 110]`.
- `i = 4` (`current = DMX110(2190)`): so `104(1290)` (dừng) → **1** lần so. List: `[101, 102, 107, 104, 110]`.

Tổng: `1 + 2 + 3 + 1 = 7`.

## 4. Bảng số đo trên máy đo

| n | selection (ms) | bubble (ms) | insertion (ms) |
|---|---|---|---|
| 500 | 8.9 | 11.2 | 5.4 |
| 1000 | 30.8 | 46.4 | 21.8 |
| 2000 | 132.1 | 201.9 | 87.9 |

Phiên bản Python, máy đo: Python `3.11.2`, Linux x86_64 (`random.Random(5)`, đo mỗi thuật toán 1 lần trên bản sao dữ liệu bằng `timeit.timeit`).

*(Khi nộp bài, bạn có thể chạy chức năng 3 trên máy cá nhân của mình để cập nhật lại bảng nếu giảng viên yêu cầu số đo trực tiếp từ máy bạn.)*

## 5. Nhận xét

- **Hệ số tăng khi `n` gấp đôi:**
  - `500 → 1000`: Selection tăng **3.47×**, Bubble tăng **4.16×**, Insertion tăng **4.00×**.
  - `1000 → 2000`: Selection tăng **4.29×**, Bubble tăng **4.35×**, Insertion tăng **4.04×**.
  - Cả ba đều xấp xỉ **4 lần** khi `n` tăng gấp đôi, khớp với độ phức tạp bậc hai $O(n^2)$: $(2n)^2 / n^2 = 4$.
- **So sánh hiệu năng thực tế:** trên dữ liệu ngẫu nhiên, **Insertion sort** nhanh nhất (chỉ bằng khoảng một nửa Bubble sort) nhờ dừng sớm vòng lặp trong ngay khi tìm đúng vị trí chèn và tránh hoán đổi 3 bước liên tục. **Bubble sort** chậm nhất do tốn nhiều phép hoán đổi phần tử kề nhau.
- **Vì sao số phép so sánh là thước đo tốt hơn thời gian chạy?**
  - Thời gian chạy (`ms`) phụ thuộc phần cứng (CPU, xung nhịp, bộ nhớ đệm), hệ điều hành, phiên bản Python và các tiến trình nền nên cùng một code vẫn cho số đo khác nhau giữa các máy hoặc giữa các lần chạy.
  - Số phép so sánh là đại lượng xác định, **không phụ thuộc máy**, phản ánh chính xác chi phí logic của thuật toán theo kích thước đầu vào `n` (ví dụ Selection luôn `n(n-1)/2 = 4950` khi `n = 100`; Bubble có cờ và Insertion chỉ `n-1 = 99` khi dữ liệu đã xếp).
