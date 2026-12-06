# Phân Tích & Thiết Kế Module Tính Tiền Điện EVN (`tien_dien.py` & `main.py`)

## 1. Phân tích Input / Output & Xử lý Edge Cases

| Chức năng | Input | Output (Trường hợp thường) | Xử lý Edge Cases (Bẫy) |
| :--- | :--- | :--- | :--- |
| **1. Xem tiền điện** | Lựa chọn menu phụ (`"1"` hoặc `"2"`), mã khách hàng (nếu chọn `"2"`, không phân biệt hoa/thường). | • Chọn `1`: In danh sách tất cả hộ dạng `<Mã> \| <Tên> \| <kWh> kWh \| <Tiền>đ`.<br>• Chọn `2`: In chi tiết từng bậc `Bậc <i>: <kWh> kWh = <Tiền>đ`. | • **Bẫy 1 (Ranh giới bậc):** 50 kWh chỉ tính bậc 1; 51 kWh tính 50 kWh bậc 1 + 1 kWh bậc 2; >400 kWh dồn vào bậc cuối (`limit = None`).<br>• **Bẫy 2 (0 kWh):** Chọn `1` in `0 kWh \| 0đ`; chọn `2` in `Tháng này không dùng điện.`<br>• **Bẫy 3 (Sai mã):** In `Không tìm thấy khách hàng.`<br>• **Bẫy 4 (Sai menu phụ):** In `Lựa chọn không hợp lệ.` |
| **2. Ghi chỉ số mới** | Mã khách hàng (`str`), chỉ số mới (`str` nhập từ bàn phím). | Cập nhật chỉ số mới của hộ trong danh sách và in `Đã ghi <MÃ>: <kWh> kWh, <Tiền>đ.` | • **Bẫy 3:** Mã không tồn tại $\rightarrow$ `Không tìm thấy khách hàng.`<br>• Chỉ số không phải số nguyên $\ge 0$ $\rightarrow$ `Chỉ số phải là số nguyên không âm.`<br>• Chỉ số mới < chỉ số cũ $\rightarrow$ `Chỉ số mới không được nhỏ hơn chỉ số cũ.` (Dữ liệu giữ nguyên). |
| **3. Tổng tiền cả tổ** | Danh sách các hộ `customers`. | In tổng số tiền điện của toàn bộ các hộ trong tổ (định dạng dấu chấm phân cách hàng nghìn). | • Danh sách rỗng hoặc tất cả đều 0 kWh $\rightarrow$ trả về `0đ`. |
| **4. Hộ dùng nhiều điện nhất** | Danh sách các hộ `customers`. | In thông tin hộ có sản lượng điện tiêu thụ lớn nhất. | • Hai hộ có mức tiêu thụ bằng nhau $\rightarrow$ giữ hộ đứng trước.<br>• Danh sách rỗng $\rightarrow$ xử lý an toàn (`None`), không báo lỗi. |
| **5. Thoát & Menu chính** | Lựa chọn menu chính (`"1"` đến `"5"`). | Kết thúc vòng lặp chương trình khi chọn `"5"`. | • **Bẫy 4 (Sai menu chính):** Nhập ký tự/số ngoài `1..5` $\rightarrow$ in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và lặp lại menu. |

---

## 2. Luồng chương trình chính (`main.py`)

```text
KHỞI TẠO customers = make_customers()
LẶP VÔ HẠN:
    IN menu chính (1..5)
    NHẬP choice
    NẾU choice == "1":
        IN menu phụ (1. Tất cả các hộ  2. Chi tiết bậc của một hộ)
        NHẬP sub_choice
        NẾU sub_choice == "1": duyệt và in từng hộ
        NGƯỢC LẠI NẾU sub_choice == "2": nhập mã KH -> tìm hộ -> in chi tiết bậc (hoặc báo không dùng điện / không tìm thấy)
        NGƯỢC LẠI: in "Lựa chọn không hợp lệ."
    NGƯỢC LẠI NẾU choice == "2":
        NHẬP mã KH và chuỗi chỉ số mới -> kiểm tra hợp lệ -> cập nhật & in kết quả (hoặc báo lỗi)
    NGƯỢC LẠI NẾU choice == "3":
        GỌI total_bill(customers) và in tổng tiền
    NGƯỢC LẠI NẾU choice == "4":
        GỌI top_user(customers) và in hộ tiêu thụ nhiều nhất
    NGƯỢC LẠI NẾU choice == "5":
        THOÁT vòng lặp
    NGƯỢC LẠI:
        IN "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

---

## 3. Cấu trúc đệ quy của 4 hàm nghiệp vụ

1. **`bill(kwh, tiers)`**
   * **Trường hợp cơ sở:** `kwh <= 0` hoặc `not tiers` $\rightarrow$ trả về `0`.
   * **Bước đệ quy:** Lấy bậc đầu `(limit, price) = tiers[0]`. Nếu `limit is None` thì `used = kwh`, ngược lại `used = min(kwh, limit)`. Trả về `used * price + bill(kwh - used, tiers[1:])`.
   * **Vì sao dừng:** Mỗi bước đệ quy loại bỏ 1 bậc (`tiers[1:]`) và giảm `kwh` đi `used > 0`, nên chắc chắn chạm điều kiện dừng sau tối đa số bậc hiện có.

2. **`breakdown(kwh, tiers, tier_idx=1)`**
   * **Trường hợp cơ sở:** `kwh <= 0` hoặc `not tiers` $\rightarrow$ trả về danh sách rỗng `[]`.
   * **Bước đệ quy:** Tính `used` và `cost = used * price` của bậc hiện tại, trả về `[(tier_idx, used, cost)] + breakdown(kwh - used, tiers[1:], tier_idx + 1)`.
   * **Vì sao dừng:** Số bậc trong `tiers` giảm dần 1 sau mỗi lần gọi và `kwh` giảm dần về `0`.

3. **`total_bill(customers)`**
   * **Trường hợp cơ sở:** `not customers` (danh sách rỗng) $\rightarrow$ trả về `0`.
   * **Bước đệ quy:** Tính tiền điện hộ đầu tiên `customers[0]` cộng với `total_bill(customers[1:])`.
   * **Vì sao dừng:** Độ dài danh sách `customers` giảm đi `1` sau mỗi lần gọi cho đến khi rỗng.

4. **`top_user(customers)`**
   * **Trường hợp cơ sở:** `not customers` $\rightarrow$ trả về `None`; `len(customers) == 1` $\rightarrow$ trả về `customers[0]`.
   * **Bước đệ quy:** Gọi `best_rest = top_user(customers[1:])`. So sánh sản lượng của `customers[0]` với `best_rest`: nếu `usage(customers[0]) >= usage(best_rest)` thì trả về `customers[0]` (dấu `>=` đảm bảo ưu tiên hộ đứng trước khi bằng nhau), ngược lại trả về `best_rest`.
   * **Vì sao dừng:** Kích thước danh sách giảm `1` ở mỗi tầng đệ quy cho tới khi còn 1 phần tử.

### Chạy tay `bill(230, TIERS)` từng tầng

* **Tầng 1:** `bill(230, [(50, 1893), (50, 1956), (100, 2271), (100, 2860), ...])`
  $\rightarrow$ `used = min(230, 50) = 50` $\rightarrow$ `50 * 1893 + bill(180, tiers[1:])` $= 94.650 + \text{Tầng 2}$
* **Tầng 2:** `bill(180, [(50, 1956), (100, 2271), (100, 2860), ...])`
  $\rightarrow$ `used = min(180, 50) = 50` $\rightarrow$ `50 * 1956 + bill(130, tiers[2:])` $= 97.800 + \text{Tầng 3}$
* **Tầng 3:** `bill(130, [(100, 2271), (100, 2860), ...])`
  $\rightarrow$ `used = min(130, 100) = 100` $\rightarrow$ `100 * 2271 + bill(30, tiers[3:])` $= 227.100 + \text{Tầng 4}$
* **Tầng 4:** `bill(30, [(100, 2860), ...])`
  $\rightarrow$ `used = min(30, 100) = 30` $\rightarrow$ `30 * 2860 + bill(0, tiers[4:])` $= 85.800 + \text{Tầng 5}$
* **Tầng 5 (Cơ sở):** `bill(0, tiers[4:])` $\rightarrow$ `kwh <= 0` $\rightarrow$ trả về `0`.
* **Tổng hợp ngược lại:** $0 + 85.800 + 227.100 + 97.800 + 94.650 = \mathbf{505.350}$.

---

## 4. Phân tích độ sâu đệ quy

* **Độ sâu đệ quy của `bill`:** Phụ thuộc vào **số bậc giá điện** (`len(TIERS)`), không phụ thuộc vào số kWh. Dù một hộ dùng $10\text{ kWh}$ hay $1.000.000\text{ kWh}$, độ sâu đệ quy tối đa chỉ là **6 tầng** (tương ứng 6 bậc của EVN).
* **Độ sâu đệ quy của `total_bill` (và `top_user`):** Phụ thuộc tuyến tính vào **số hộ dân** $N$ (`len(customers)`), cần $N + 1$ khung ngăn xếp (stack frame).
* **Nếu tổ dân phố có 2.000 hộ:** Python mặc định giới hạn độ sâu đệ quy (`sys.getrecursionlimit()`) là **1.000 tầng**. Khi gọi `total_bill` hoặc `top_user` trên 2.000 hộ, chương trình sẽ bị sập với lỗi **`RecursionError: maximum recursion depth exceeded`**. Để xử lý dữ liệu quy mô lớn thực tế, cần chuyển sang dùng vòng lặp thay vì đệ quy.