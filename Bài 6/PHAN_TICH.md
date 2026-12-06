# Phân Tích & Thiết Kế Module Xếp Pallet Vinamilk (`xep_pallet.py` & `main.py`)

## 1. Phân tích Input / Output & Xử lý Edge Cases

| Chức năng | Input | Output (Trường hợp thường) | Xử lý Edge Cases (Bẫy dữ liệu) |
| :--- | :--- | :--- | :--- |
| **1. Số cách xếp một dãy kệ** | Chiều dài `n` (`str` nhập từ bàn phím, hợp lệ: số nguyên `1..1000`). | • Nếu `n <= 400`: gọi `ways_cached(n)`.<br>• Nếu `n > 400`: gọi `ways_loop(n)`.<br>• In `Dãy <n> m có <kết quả> cách xếp (tính bằng <phương pháp>).` | • **Bẫy 1 (Cơ sở):** `n = 1` $\rightarrow$ `1`, `n = 2` $\rightarrow$ `2`.<br>• **Bẫy 2 (Dãy dài):** `n = 1000` dùng vòng lặp trả về số có `209` chữ số tức thì, không `RecursionError`. Nếu số chữ số `> 30`, thay giá trị bằng `số có <k> chữ số`.<br>• **Bẫy 3 (Ngoài khoảng):** Nhập chữ, số âm, `0` hoặc `> 1000` $\rightarrow$ in `Lỗi: Chiều dài phải là số nguyên từ 1 đến 1000 mét.` |
| **2. Số lời gọi bản không nhớ** | Chiều dài `n` (`str` nhập từ bàn phím, hợp lệ: số nguyên `1..30`). | Gọi `count_calls(n)` (tính bằng công thức đệ quy $C(n) = 1 + C(n-1) + C(n-2)$) và in số lời gọi hàm. | • **Bẫy 1 (Cơ sở):** `count_calls(1) = 1`, `count_calls(2) = 1`.<br>• **Bẫy 3 (Ngoài khoảng):** Ngoài `1..30` hoặc không phải số nguyên $\rightarrow$ in `Lỗi: Chiều dài phải là số nguyên từ 1 đến 30 mét.` |
| **3. Liệt kê các cách xếp** | Chiều dài `n` (`str` nhập từ bàn phím, hợp lệ: số nguyên `1..8`). | Gọi `layouts(n)` trả về danh sách các phương án xếp (ưu tiên nhánh đặt pallet `1` mét trước nhánh `2` mét). | • **Bẫy 4 (Không trùng):** Với `n = 8`, trả về đúng `34` phương án phân biệt.<br>• **Bẫy 3 (Ngoài khoảng):** Ngoài `1..8` hoặc không phải số nguyên $\rightarrow$ in `Lỗi: Chiều dài phải là số nguyên từ 1 đến 8 mét.` |
| **4. Đo hiệu năng** | Không nhập thêm tham số (chạy cố định `n = 20, 24, 28`). | Xóa cache trước mỗi lần đo, tính thời gian (ms) của `ways_naive(n)` và `ways_cached(n)`, in bảng đối chiếu. | • Đảm bảo gọi `ways_cached.cache_clear()` trước mỗi mốc `n` để đo đúng thời gian tính mới từ đầu. |
| **5. Thoát & Menu chính** | Lựa chọn menu (`"1"` đến `"5"`). | Thoát vòng lặp chương trình khi chọn `"5"`. | • **Bẫy 5 (Menu sai):** Nhập ngoài `1..5` $\rightarrow$ in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và hiển thị lại menu. |

### Luồng chương trình chính (`main.py`)

```text
LẶP VÔ HẠN:
    IN menu chính (1..5)
    NHẬP choice
    NẾU choice == "1": kiểm tra số nguyên 1..1000 -> chọn ways_cached (n <= 400) hoặc ways_loop (n > 400) -> định dạng >30 chữ số -> IN kết quả
    NGƯỢC LẠI NẾU choice == "2": kiểm tra số nguyên 1..30 -> gọi count_calls(n) -> IN kết quả
    NGƯỢC LẠI NẾU choice == "3": kiểm tra số nguyên 1..8 -> gọi layouts(n) -> IN danh sách phương án
    NGƯỢC LẠI NẾU choice == "4": lặp n trong [20, 24, 28], đo ways_naive và ways_cached (sau cache_clear) -> IN bảng ms
    NGƯỢC LẠI NẾU choice == "5": THOÁT vòng lặp
    NGƯỢC LẠI: IN "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

---

## 2. Cây lời gọi của `ways_naive(5)` & Phân tích tốc độ tăng trưởng

```text
                        ways(5)
                       /       \
                ways(4)         ways(3)
               /       \       /       \
        ways(3)     ways(2)  ways(2)  ways(1)
       /       \
ways(2)         ways(1)
```

* **Các lời gọi bị lặp lại:**
  * `ways(3)` bị tính lại **2 lần**.
  * `ways(2)` bị tính lại **3 lần**.
  * `ways(1)` bị tính lại **2 lần**.
  * Tổng cộng `ways_naive(5)` tốn **9 lời gọi hàm** (trong khi chỉ có 5 giá trị phân biệt từ 1 đến 5).

* **Bảng số lời gọi của `ways_naive(n)`:**

| Chiều dài $n$ | Số lời gọi `count_calls(n)` | Tỷ lệ tăng so với $n-1$ |
| :--- | :--- | :--- |
| **10** | `109` | — |
| **20** | `13.529` | $\approx 1,618$ lần mỗi bước |
| **25** | `150.049` | $\approx 1,618$ lần mỗi bước |
| **30** | `1.664.079` | $\approx 1,618$ lần mỗi bước |

* **Khi `n` tăng thêm 1, số lời gọi tăng bao nhiêu lần?**
  Do công thức $C(n) = 1 + C(n-1) + C(n-2)$ tuân theo quy luật dãy Fibonacci, khi $n$ tăng thêm `1`, số lời gọi tăng xấp xỉ **tỷ lệ vàng** $\varphi = \frac{1 + \sqrt{5}}{2} \approx 1,618$ **lần** (độ phức tạp thời gian hàm mũ $O(\varphi^n) \approx O(1,618^n)$).

---

## 3. Cơ chế của `lru_cache`, giới hạn ngăn xếp & Số đo thực tế

* **Vì sao `lru_cache` nhanh hơn (mỗi `n` tính mấy lần)?**
  `functools.lru_cache` lưu trữ kết quả trả về của từng đối số `n` vào bảng băm (dictionary) trong bộ nhớ. Khi lời gọi đệ quy gặp lại một giá trị `n` đã tính trước đó, hàm lấy ngay kết quả từ cache trong $O(1)$ thay vì rẽ nhánh tính lại cây con. Nhờ đó, **mỗi giá trị từ $1$ đến $n$ chỉ được tính đúng 1 lần duy nhất**, giảm độ phức tạp thời gian từ $O(1,618^n)$ xuống còn $O(n)$.
* **Vì sao `ways_cached` vẫn gặp `RecursionError` khi `n` lớn (ví dụ $n = 1.000$)?**
  Để tính `ways_cached(1000)` khi cache đang trống, hàm phải gọi liên tiếp xuống `ways_cached(999)` $\rightarrow$ `ways_cached(998)` $\rightarrow \dots \rightarrow$ `ways_cached(1)` trước khi bất kỳ lời gọi nào kịp trả về kết quả. Chuỗi gọi lồng nhau này tạo ra **1.000 khung ngăn xếp (stack frames)** cùng lúc, vượt quá giới hạn độ sâu đệ quy mặc định của Python (`1.000` tầng, bao gồm cả các frame khởi động chương trình), dẫn đến lỗi `RecursionError`.
* **Bảng số đo Chức năng 4 (đo thực tế trên môi trường Python):**

| `n` | không nhớ (`ms`) | `lru_cache` (`ms`) |
| :--- | :--- | :--- |
| **20** | `2.246` | `0.0186` |
| **24** | `15.339` | `0.0170` |
| **28** | `104.952` | `0.0194` |