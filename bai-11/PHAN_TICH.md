# Phân tích và thiết kế: xếp hạng theo đánh giá

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `summary` | `counts: list[int]` (5 số nguyên không âm, tương ứng lượt 1 đến 5 sao) | Bộ `(total_stars, total_reviews)` — VD: `summary([0, 0, 1, 3, 9])` trả `(60, 13)` | Bẫy 1 (`[0, 0, 0, 0, 0]`): trả `(0, 0)`, không chia cho 0 |
| `rank_products` | `products: list[tuple[str, list[int]]]` (danh sách các bộ `(mã, counts)`) | `list[str]` gồm các dòng có hạng định dạng `"{hang}. {ma} \| {tb:.2f} sao \| {luot} đánh giá"`, theo đúng thứ tự: điểm trung bình giảm dần, số lượt giảm dần, mã tăng dần | - List rỗng `[]`: trả `[]`<br>- Bẫy 1 (chưa có đánh giá): đưa vào cuối sau nhóm có hạng, sắp theo mã tăng dần, in `"- {ma} \| chưa có đánh giá"`<br>- Bẫy 2 (số âm / thiếu phần tử): bỏ qua khi xếp, in `"Bỏ qua {ma}: số đánh giá không hợp lệ"` theo thứ tự nhận<br>- Bẫy 3 (bằng điểm): nhiều lượt hơn đứng trước, cùng lượt thì mã nhỏ hơn trước<br>- Bẫy 4 (cùng hiển thị `4.67` nhưng điểm thật khác nhau): so chính xác bằng nhân chéo<br>- Bẫy 5 (1.500 sản phẩm): hoàn tất dưới 3 giây |

## 2. So hai điểm trung bình không dùng phép chia

Giả sử sản phẩm `a` có `(tổng sao, số lượt)` là $(s_1, t_1)$ và sản phẩm `b` có $(s_2, t_2)$.
Thay vì so sánh $\frac{s_1}{t_1}$ với $\frac{s_2}{t_2}$ bằng phép chia (dễ gặp sai số số thực dấu phẩy động hoặc lỗi khi làm tròn như $14/3 \approx 4.6667$ và $467/100 = 4.67$), ta so sánh hai tích số nguyên:
$$s_1 \cdot t_2 \quad \text{và} \quad s_2 \cdot t_1$$

**Chứng minh ngắn gọn:**
Vì cả hai sản phẩm đều nằm trong nhóm **có đánh giá**, nên $t_1 > 0$ và $t_2 > 0$. Do đó tích $t_1 \cdot t_2 > 0$. Nhân cả hai vế của bất đẳng thức với một số dương $t_1 \cdot t_2$ không làm đổi chiều:
$$\frac{s_1}{t_1} > \frac{s_2}{t_2} \iff s_1 \cdot t_2 > s_2 \cdot t_1$$
$$\frac{s_1}{t_1} = \frac{s_2}{t_2} \iff s_1 \cdot t_2 = s_2 \cdot t_1$$

Do Python hỗ trợ số nguyên độ chính xác tùy ý (`int`), phép nhân chéo cho kết quả **chính xác tuyệt đối 100%**.

## 3. Giải thuật từng bước và lưu đồ

**Các bước của `rank_products(products)`:**
- **B1:** Nếu `products` rỗng, trả về `[]`.
- **B2:** Khởi tạo 3 list rỗng: `rated` (có đánh giá), `unrated` (chưa có đánh giá), `skipped` (không hợp lệ).
- **B3:** Duyệt từng cặp `(code, counts)` trong `products`:
  - Nếu `not is_valid_counts(counts)`: thêm `code` vào `skipped`.
  - Ngược lại, gọi `total_stars, total_reviews = summary(counts)`:
    - Nếu `total_reviews == 0`: thêm `code` vào `unrated`.
    - Ngược lại: thêm `(code, total_stars, total_reviews)` vào `rated`.
- **B4:** Sắp xếp `rated` bằng `_insertion_sort` với hàm so sánh `_comes_before` (nhân chéo giảm dần → lượt giảm dần → mã tăng dần).
- **B5:** Sắp xếp `unrated` bằng `_insertion_sort` theo mã tăng dần (`code_a < code_b`).
- **B6:** Duyệt `rated` (đánh số từ 1) tạo các dòng có hạng với `avg_rating = total_stars / total_reviews` làm tròn 2 chữ số thập phân khi hiển thị.
- **B7:** Duyệt `unrated` tạo các dòng `"- {code} | chưa có đánh giá"`.
- **B8:** Duyệt `skipped` (giữ nguyên thứ tự nhận) tạo các dòng `"Bỏ qua {code}: số đánh giá không hợp lệ"`.
- **B9:** Trả về list dòng kết quả.

**Lưu đồ:**
```text
[Bắt đầu]
   │
   ▼
[products rỗng?] ──Có──► [Trả về []]
   │Không
   ▼
[Khởi tạo rated, unrated, skipped]
   │
   ▼
[Duyệt (code, counts) trong products]
   │
   ├──► is_valid_counts(counts) == False ──► skipped.append(code)
   │
   └──► summary(counts) -> (s, t)
           ├── t == 0 ──► unrated.append(code)
           └── t > 0  ──► rated.append((code, s, t))
   │
   ▼
[Insertion sort: rated theo _comes_before]
[Insertion sort: unrated theo code tăng dần]
   │
   ▼
[Tạo dòng: rated (1..k) -> unrated (-) -> skipped (Bỏ qua)]
   │
   ▼
[Trả về lines]
```

## 4. Chọn thuật toán sắp xếp

- **Thuật toán chọn:** **Insertion sort (Sắp xếp chèn)**.
- **Lý do:**
  - Dữ liệu là danh sách sản phẩm trong một danh mục (quy mô tối đa khoảng 1.500 phần tử, phân bố ngẫu nhiên).
  - Trong các thuật toán sắp xếp cơ bản $O(n^2)$ đã học (Bubble, Selection, Insertion), Insertion sort có chi phí trung bình thực tế tốt nhất (~$n^2/4$ phép so sánh), ít thao tác hoán đổi hơn Bubble sort (chỉ dịch phần tử), và tận dụng tốt nếu dữ liệu gần có thứ tự.
  - Với $n = 1.500$ trong Python, Insertion sort hoàn thành chỉ trong vài chục đến vài trăm mili-giây, đáp ứng dễ dàng ngưỡng `< 3 giây` của **Bẫy 5**.
  - Không dùng `sort()` / `sorted()` đúng quy định đề bài.

## 5. Chạy tay kịch bản

| Mã | Tổng sao | Số lượt | Nhóm |
|---|---|---|---|
| `SP201` | 60 | 13 | `rated` (60/13 ≈ 4.62) |
| `SP202` | 9 | 2 | `rated` (9/2 = 4.50) |
| `SP203` | 27 | 6 | `rated` (27/6 = 4.50) |
| `SP204` | 18 | 4 | `rated` (18/4 = 4.50) |
| `SP209` | 0 | 0 | `unrated` |
| `SP205` | 14 | 3 | `rated` (14/3 ≈ 4.67) |
| `SP210` | - | - | `skipped` (`-1` âm) |
| `SP206` | 2 | 2 | `rated` (2/2 = 1.00) |
| `SP207` | 0 | 0 | `unrated` |

**Các lượt sắp xếp `rated` (Insertion sort):**
- Ban đầu: `[SP201(60/13), SP202(9/2), SP203(27/6), SP204(18/4), SP205(14/3), SP206(2/2)]`
- `i = 1` (`SP202`): `9*13 = 117 < 60*2 = 120` → giữ nguyên: `[SP201, SP202, SP203, SP204, SP205, SP206]`
- `i = 2` (`SP203`): cùng điểm `4.50` với `SP202` nhưng `6 > 2` nên chèn trước `SP202`: `[SP201, SP203, SP202, SP204, SP205, SP206]`
- `i = 3` (`SP204`): cùng điểm `4.50`, `4 > 2` (trước `SP202`), `4 < 6` (sau `SP203`): `[SP201, SP203, SP204, SP202, SP205, SP206]`
- `i = 4` (`SP205`): `14/3 > 60/13` (`14*13 = 182 > 60*3 = 180`) → chèn lên đầu: `[SP205, SP201, SP203, SP204, SP202, SP206]`
- `i = 5` (`SP206`): `1.00` nhỏ nhất → giữ nguyên cuối: `[SP205, SP201, SP203, SP204, SP202, SP206]`

**Sắp xếp `unrated`:** `[SP209, SP207]` → `[SP207, SP209]`.
**`skipped`:** giữ nguyên `[SP210]`.

## 6. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `[]` | `[]` | `[]` |
| `[("P9", [0,0,0,0,0]), ("P2", [0,0,0,0,0])]` (Bẫy 1) | `["- P2 \| chưa có đánh giá", "- P9 \| chưa có đánh giá"]` | Khớp |
| `[("P5", [1,2,-1,0,3]), ("P6", [1,2,3])]` (Bẫy 2) | `["Bỏ qua P5: số đánh giá không hợp lệ", "Bỏ qua P6: số đánh giá không hợp lệ"]` | Khớp |
| `[("SP202", [0,0,0,1,1]), ("SP204", [0,0,0,2,2]), ("SP200", [0,0,0,1,1])]` (Bẫy 3) | `SP204` (4 lượt) → `SP200` (2 lượt) → `SP202` (2 lượt) | Khớp |
| `[("X", [0,0,0,1,2]), ("Y", [0,0,0,33,67])]` (Bẫy 4) | `1. Y \| 4.67 sao \| 100 đánh giá`, `2. X \| 4.67 sao \| 3 đánh giá` | Khớp |
| 1.500 sản phẩm ngẫu nhiên (Bẫy 5) | Hoàn thành `< 3s`, đứng đầu đúng sản phẩm cao điểm nhất | Khớp |

## 7. Độ phức tạp

- **`summary(counts)`:** Thời gian $O(1)$ (luôn duyệt cố định 5 mức sao); bộ nhớ phụ $O(1)$ (chỉ dùng 2 biến đếm).
- **`rank_products(products)`:**
  - Thời gian: Gọi $n$ là tổng số sản phẩm, $r$ có đánh giá, $u$ chưa có đánh giá ($r + u \le n$). Tách 3 nhóm $O(n)$; Insertion sort $O(r^2 + u^2) = O(n^2)$ (trường hợp tốt nhất $O(n)$ nếu gần có thứ tự); tạo dòng $O(n)$. Tổng: **$O(n^2)$**.
  - Bộ nhớ phụ: **$O(n)$** (lưu 3 list tạm và list dòng kết quả).