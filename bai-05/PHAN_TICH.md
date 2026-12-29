
# Phân tích và thiết kế: sao kê BIDV

## 1. Input / Output

| Chức năng                                    | Dữ liệu nhập (kiểu)                                     | Kết quả in ra khi hợp lệ                                                                                                                         | Thông báo trong các bẫy                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| ---------------------------------------------- | ----------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **1. Xem sao kê**                       | Lựa chọn `"1"` (`str`)                                | In toàn bộ `statement.rows` theo dạng `<ngày>                                                                                                  | <mã>                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| **2. Thêm giao dịch**                  | `date_text`, `amount_text`, `note` (`str`)          | Chèn vào đúng vị trí theo ngày (sau các giao dịch cùng ngày), tăng `next_no`, in `Đã thêm <mã> ở vị trí <i>` (chỉ số từ 0) | **Bẫy 4 (ngày cũ / cùng ngày):** chèn đúng chỗ, sau các giao dịch cùng ngày; `dates` luôn khớp `rows`.Ngày sai: `Lỗi: Ngày phải có dạng YYYY-MM-DD`.Số tiền sai (`0`, chữ, `1.5`, ngoài `-500000000..500000000`, `--5`): `Lỗi: Số tiền phải là số nguyên khác 0, từ -500000000 đến 500000000`.Nội dung rỗng hoặc >30 ký tự: `Lỗi: Nội dung phải có từ 1 đến 30 ký tự`. Dữ liệu sai thì không thêm và không tăng `next_no`. |
| **3. Tra giao dịch theo khoảng ngày** | `start_text`, `end_text` (`str` dạng `YYYY-MM-DD`) | In các giao dịch trong `[start, end]` và dòng `Có <k></k> giao dịch                                                                          | tiền vào <…>                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| **4. Đo so sánh hai cách tra**        | Lựa chọn `"4"` (`str`)                                | In bảng `n                                                                                                                                          | duyệt cả sổ (ms)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| **5. Thoát / nhập sai menu**           | Lựa chọn `"5"` hoặc chuỗi khác (`str`)             | `"5"`: in `Sổ có <n> giao dịch. Tạm biệt!` và kết thúc                                                                                   | Nhập khác `1`–`5`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`                                                                                                                                                                                                                                                                                                                                                                                                                   |

## 2. Luồng chương trình

```text
Bắt đầu main()
  1. Khởi tạo statement = Statement(make_rows())
     (gồm rows, dates = [r[0] for r in rows], next_no = len(rows) + 1)
  2. Lặp vô hạn:
     a. Gọi show_menu(), đọc choice
     b. Nếu choice == "1": gọi show_rows(statement.rows)
     c. Nếu choice == "2":
        - try: đọc date_text, amount_text, note
               gọi code, insert_idx = statement.add(date_text, amount_text, note)
               in "Đã thêm <code> ở vị trí <insert_idx>"
        - except ValueError: in "Lỗi: <thông báo>"
     d. Nếu choice == "3":
        - try: đọc start_text, end_text
               lấy found_rows = statement.period(start_text, end_text)
               tính total_in, total_out và in show_rows(found_rows)
               in "Có <k> giao dịch | tiền vào <money(total_in)> | tiền ra <money(total_out)>"
        - except ValueError: in "Lỗi: <thông báo>"
     e. Nếu choice == "4":
        - In tiêu đề "n | duyệt cả sổ (ms) | bisect (ms)"
        - Gọi benchmark() và in từng dòng "n | scan_ms | bisect_ms"
     f. Nếu choice == "5":
        - In "Sổ có <len(statement.rows)> giao dịch. Tạm biệt!" và thoát vòng lặp
     g. Khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

## 3. Chọn bisect_left / bisect_right; bảng hai mốc

- **Mốc đầu khoảng (`start_date`):** dùng **`bisect_left(self.dates, start_date)`** để tìm chỉ số của giao dịch **đầu tiên** có ngày `>= start_date`, không bỏ sót các giao dịch cùng ngày ở đầu khoảng.
- **Mốc sau cuối khoảng (`end_date`):** dùng **`bisect_right(self.dates, end_date)`** để tìm chỉ số ngay **sau** giao dịch cuối cùng có ngày `<= end_date`, nhờ đó khi cắt `self.rows[left_idx:right_idx]` sẽ giữ đủ mọi giao dịch cùng ngày ở cuối khoảng.
- **Vị trí thêm giao dịch (`date`):** dùng **`bisect_right(self.dates, date)`** để giao dịch mới cùng ngày luôn đứng **sau** các giao dịch đã có của ngày đó (giữ đúng thứ tự phát sinh).

### Bảng hai mốc trên dữ liệu mẫu (8 giao dịch, chỉ số `0..7`)

`dates` = `["2026-12-01", "2026-12-01", "2026-12-03", "2026-12-05", "2026-12-05", "2026-12-05", "2026-12-08", "2026-12-10"]`

| Khoảng ngày                                      | `left = bisect_left(dates, start)` | `right = bisect_right(dates, end)` | Số giao dịch (`right - left`) | Các mã trả về                  |
| -------------------------------------------------- | ------------------------------------ | ------------------------------------ | --------------------------------- | ---------------------------------- |
| **Bẫy 1:** `2026-12-01` → `2026-12-05` | `0`                                | `6`                                | `6`                             | `GD0001`..`GD0006`             |
| **Bẫy 1:** `2026-12-05` → `2026-12-05` | `3`                                | `6`                                | `3`                             | `GD0004`, `GD0005`, `GD0006` |
| **Bẫy 2:** `2026-12-06` → `2026-12-07` | `6`                                | `6`                                | `0`                             | `[]`                             |
| **Bẫy 2:** `2026-11-01` → `2026-11-30` | `0`                                | `0`                                | `0`                             | `[]`                             |
| **Bẫy 2:** sổ rỗng `dates = []`         | `0`                                | `0`                                | `0`                             | `[]`                             |

## 4. List dates song song

- **Vì sao cần `dates` riêng:** trong `rows`, mỗi phần tử là tuple `(ngày, mã, số tiền, nội dung)`. Nếu gọi trực tiếp `bisect_left(rows, (date,))` hoặc `bisect_right(rows, (date,))`, `bisect_right` sẽ bị sai với các ngày trùng vì tuple ngắn `(date,)` luôn nhỏ hơn tuple dài `(date, mã, số tiền, nội dung)`. List `dates` song song chỉ chứa chuỗi ngày `YYYY-MM-DD`, nên `bisect_left`/`bisect_right` so sánh trực tiếp chuỗi ngày (chính xác và nhanh hơn, không phải tạo tuple tạm hay truyền `key`).
- **Cái giá phải trả khi thêm giao dịch:** phải duy trì đồng bộ hai list (`self.dates.insert(insert_idx, date)` và `self.rows.insert(insert_idx, ...)`), tốn thêm bộ nhớ lưu `dates` và mỗi lần chèn vào giữa sổ phải dịch chuyển phần tử ở cả hai list nên độ phức tạp thêm giao dịch vẫn là **$O(n)$**.

## 5. Số đo và Big-O

Phiên bản Python, máy đo: **Python 3.11.2** (môi trường Linux sandbox VM, `queries = 200`, `seed = 20`).

| `n` (số giao dịch) | `period_scan` — duyệt cả sổ (ms) | `Statement.bounds` — `bisect` (ms) | Tỉ lệ nhanh hơn |
| ---------------------- | -------------------------------------- | --------------------------------------- | ------------------ |
| `20000`              | `186.0`                              | `0.58`                                | ~`321` lần      |
| `40000`              | `426.7`                              | `0.56`                                | ~`762` lần      |
| `80000`              | `898.0`                              | `0.60`                                | ~`1497` lần     |

- **Big-O của `period_scan`:** **$O(n)$** cho mỗi lần tra (duyệt hết cả sổ). Với $q$ lần tra: **$O(q \cdot n)$**.
- **Big-O của `bounds`:** **$O(\log n)$** cho mỗi lần tra (gồm 2 lần tìm kiếm nhị phân trên `dates`). Với $q$ lần tra: **$O(q \cdot \log n)$**. (Khi cắt lát bằng `period`, độ phức tạp là $O(\log n + k)$ với $k$ là số giao dịch trong khoảng.)
- **Nhận xét khi `n` gấp đôi:** thời gian của `period_scan` tăng xấp xỉ **gấp đôi** (`186.0` → `426.7` → `898.0` ms), đúng với tăng trưởng tuyến tính $O(n)$. Trong khi đó thời gian của `bounds` gần như **không đổi** (`0.58` → `0.56` → `0.60` ms), vì $\log_2(n)$ chỉ tăng thêm 1 bước so sánh mỗi khi `n` tăng gấp đôi.
