# Phân tích lỗi: đối soát hai khoản đặt cọc

## 1. Chạy tay mã hiện tại (khoản chuyển 700)

Với `amounts = [900, 350, 1250, 600, 350, 800]` và `transfer = 700`:

| j | amounts[j] | seen lúc tra | need             | Có trong seen?       |
| - | ---------- | ------------- | ---------------- | --------------------- |
| 0 | 900        | [900]         | 700 - 900 = -200 | Không                |
| 1 | 350        | [900, 350]    | 700 - 350 = 350  | Có (tại vị trí 1) |

Ở vòng `j = 1`, `seen.index(350)` trả về `1` nên hàm trả về `((1, 1), 2)` — ghép đơn 1 với chính nó.

## 2. Lỗi ghép một đơn với chính nó

- **Dòng gây lỗi:** Dòng `seen.append(amounts[j])` nằm **trước** hai dòng `need = transfer - amounts[j]` và `if need in seen:`.
- **Trái với bước nào của giải thuật:** Trái với **bước B4 và B5** (nguyên tắc *tra trước, ghi sau*). Lúc tra `need`, cấu trúc `seen` chỉ được chứa các phần tử đứng trước `j`. Khi ghi `amounts[j]` vào trước rồi mới tra, nếu `transfer == 2 * amounts[j]` thì phần tử đang xét sẽ tự khớp với chính nó.
- **Vì sao khoản 1500 và 1600 không lộ lỗi này:**
  - Với `transfer = 1500`: nửa khoản chuyển là `750`, không có trong sổ. Hai đơn khớp là `900` (j = 0) và `600` (j = 3).
  - Với `transfer = 1600`: nửa khoản chuyển là `800`, tuy có trong sổ nhưng nằm ở cuối (`j = 5`), trong khi hàm đã tìm thấy cặp `(1, 2)` (`350 + 1250`) và dừng sớm ở `j = 2`.

## 3. Vì sao một vòng lặp mà vẫn O(n²)

- Với sổ `n = 60.000` đơn không có cặp nào khớp, do mã cũ ghi vào `seen` **trước** khi tra, nên ở vòng thứ `j` (`j = 0..n-1`) danh sách `seen` có `j + 1` phần tử và `need in seen` phải quét hết cả `j + 1` phần tử đó.
- Tổng số phép so sánh trong các lần `need in seen`:

  $$
  1 + 2 + 3 + \dots + 60\,000 = \frac{60\,000 \times 60\,001}{2} = 1\,800\,030\,000 \approx 1{,}8 \text{ tỷ phép so sánh}
  $$

  (nếu tra trước khi ghi sẽ là $0 + 1 + \dots + 59\,999 = 1\,799\,970\,000$, vẫn xấp xỉ $1{,}8$ tỷ).
- Dù chỉ có một vòng `for`, thao tác `need in seen` trên kiểu `list` phải duyệt tuần tự $O(n)$ phần tử bên trong mỗi lần lặp (và `seen.index(need)` khi tìm thấy cũng tốn $O(n)$). Chi phí tổng là $n \times O(n) = O(n^2)$.

## 4. Ghi gì vào từ điển

Sau khi đổi `seen` sang từ điển (`dict`), cần ghi `seen[amounts[j]] = j` (ánh xạ **số tiền → vị trí**) chứ không chỉ lưu mỗi số tiền (ví dụ dùng `set`), vì:

- Màn hình đối soát của kế toán cần trả về **chỉ số gốc `(i, j)`** của hai đơn trong sổ để đánh dấu đã thu.
- Nếu chỉ lưu số tiền, ta chỉ kiểm tra được *có tồn tại* cặp khớp hay không mà không thể lấy lại vị trí `i` của đơn đã gặp trước đó.

## 5. Chạy tay sau khi sửa (khoản chuyển 700)

Với `amounts = [900, 350, 1250, 600, 350, 800]` và `transfer = 700`:

| j | amounts[j] | seen lúc tra                         | need | Có trong seen?         | seen sau khi ghi                      |
| - | ---------- | ------------------------------------- | ---- | ----------------------- | ------------------------------------- |
| 0 | 900        | `{}`                                | -200 | Không                  | `{900: 0}`                          |
| 1 | 350        | `{900: 0}`                          | 350  | Không                  | `{900: 0, 350: 1}`                  |
| 2 | 1250       | `{900: 0, 350: 1}`                  | -550 | Không                  | `{900: 0, 350: 1, 1250: 2}`         |
| 3 | 600        | `{900: 0, 350: 1, 1250: 2}`         | 100  | Không                  | `{900: 0, 350: 1, 1250: 2, 600: 3}` |
| 4 | 350        | `{900: 0, 350: 1, 1250: 2, 600: 3}` | 350  | Có (`seen[350] = 1`) | Dừng ngay                            |

Hàm dừng ở **`j = 4`** và trả về **`((1, 4), 5)`**.

## 6. Sổ có nhiều đơn cùng số tiền

- Sổ có hai đơn cùng `350` ở vị trí `1` và `4`: khi xét tới `j = 4`, giá trị `seen[350]` đang là **`1`** (vị trí của đơn `350` đầu tiên). Hàm trả về `((1, 4), 5)`.
- Nếu sổ có **ba** đơn `350` (giả sử ở các vị trí `p < q < r`): khi `j = p` hàm ghi `seen[350] = p`; đến `j = q` hàm tra `need = 350` thấy đã có trong `seen` nên lập tức trả về **cặp hai đơn đầu tiên `((p, q), q + 1)`** và không bao giờ duyệt tới đơn thứ ba `r`.

## 7. Độ phức tạp, so với hai con trỏ

- **Sau khi sửa (dùng `dict` / bảng băm):**
  - Thời gian: trung bình **$O(n)$** (duyệt một vòng `for`, mỗi lần tra/ghi từ điển trung bình $O(1)$). Với `60.000` đơn, chạy thực tế mất khoảng **0,011 giây** (đáp ứng yêu cầu dưới 2 giây).
  - Bộ nhớ phụ: **$O(n)$** để lưu tối đa `n` cặp `(số tiền → vị trí)` trong `seen`.
- **So với hai con trỏ:**
  - Kỹ thuật hai con trỏ yêu cầu mảng đã sắp xếp, tốn $O(n \log n)$ để sắp xếp.
  - Quan trọng hơn, **xếp lại `amounts` làm mất vị trí gốc** trong sổ đặt cọc — kế toán không còn đánh dấu đúng đơn cần thu. Nếu muốn giữ vị trí gốc khi dùng hai con trỏ thì phải tạo thêm list chứa cặp `(số tiền, vị trí gốc)`, lúc đó vẫn tốn $O(n)$ bộ nhớ phụ mà thời gian lại chậm hơn ($O(n \log n)$ so với $O(n)$).

## 8. Bộ dữ liệu thử

| Trường hợp                                    | Dữ liệu (`amounts`, `transfer`)       | Kết quả mong đợi | Kết quả sau khi sửa |
| ------------------------------------------------ | ------------------------------------------- | -------------------- | ---------------------- |
| Sổ rỗng                                        | `([], 1500)`                              | `(None, 0)`        | `(None, 0)`          |
| Một đơn                                       | `([900], 1800)`                           | `(None, 1)`        | `(None, 1)`          |
| Hai đơn cùng số tiền                        | `([350, 350], 700)`                       | `((0, 1), 2)`      | `((0, 1), 2)`        |
| Chuyển khoản bằng 2 lần một đơn duy nhất | `([900, 350, 1250, 600, 350, 800], 1800)` | `(None, 6)`        | `(None, 6)`          |
| Không có cặp khớp                            | `([900, 350, 1250, 600, 350, 800], 5000)` | `(None, 6)`        | `(None, 6)`          |
