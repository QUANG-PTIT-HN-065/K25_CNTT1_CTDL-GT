"""Module xử lý nghiệp vụ Đối soát giao dịch cuối ngày - VNPAY."""

import timeit


# --- HÀM CÓ SẴN ---
def make_books():
    """Trả về bản sao hai sổ giao dịch mẫu (hệ thống, ngân hàng), mỗi sổ 5 giao dịch."""
    sys_book = [
        ["VP1001", 1200000],
        ["VP1002", 500000],
        ["VP1003", 89000],
        ["VP1005", 600000],
        ["VP1006", 1910000],
    ]
    bank_book = [
        ["VP1002", 500000],
        ["VP1001", 1200000],
        ["VP1003", 98000],
        ["VP1004", 94000],
        ["VP1006", 1910000],
    ]
    return sys_book, bank_book


def make_big_books(n):
    """Tạo hai sổ giao dịch giả lập kích thước n với thứ tự khác nhau để đo hiệu năng."""
    sys_book = []
    bank_book = []
    for i in range(n):
        code_sys = f"VP{100000 + i}"
        amount_sys = 10000 + (i % 50) * 1000
        sys_book.append([code_sys, amount_sys])

        # Đảo thứ tự và tạo một vài sai lệch nhỏ ở ngân hàng
        rev_idx = n - 1 - i
        code_bank = f"VP{100000 + rev_idx}"
        amount_bank = 10000 + (rev_idx % 50) * 1000
        if rev_idx % 500 == 1:
            amount_bank += 5000
        if rev_idx == 0:
            code_bank = f"VP{100000 + n}"
        bank_book.append([code_bank, amount_bank])
    return sys_book, bank_book


# --- HÀM TIỆN ÍCH & NGHIỆP VỤ ---
def format_vnd(amount):
    """Định dạng số nguyên thành chuỗi tiền tệ ngăn cách dấu chấm (ví dụ: 4.299.000đ)."""
    return f"{amount:,}".replace(",", ".") + "đ"


def summarize_book(book):
    """Tính số lượng giao dịch và tổng tiền của một sổ."""
    total_amount = 0
    for tx in book:
        total_amount += tx[1]
    return len(book), total_amount


def is_valid_tx_id(tx_id):
    """Kiểm tra mã giao dịch hợp lệ: bắt đầu bằng 'VP' theo sau bởi ít nhất 4 chữ số."""
    if not isinstance(tx_id, str):
        return False
    clean = tx_id.strip().upper()
    return len(clean) >= 6 and clean.startswith("VP") and clean[2:].isdigit()


def add_tx(book, tx_id, amount):
    """Thêm giao dịch mới vào sổ sau khi kiểm tra tính hợp lệ.

    Kiểm tra:
    - Mã giao dịch phải gồm VP và từ 4 chữ số trở lên.
    - Mã giao dịch không được trùng trong sổ hiện tại.
    - Số tiền phải là số nguyên dương.

    Trả về tuple (ok: bool, message: str).
    """
    if not is_valid_tx_id(tx_id):
        return False, "Lỗi: Mã giao dịch phải gồm VP và từ 4 chữ số."

    clean_id = tx_id.strip().upper()
    for tx in book:
        if tx[0] == clean_id:
            return False, f"Lỗi: Mã giao dịch {clean_id} đã tồn tại trong sổ."

    if isinstance(amount, bool) or not isinstance(amount, int) or amount <= 0:
        return False, "Lỗi: Số tiền phải là số nguyên dương."

    book.append([clean_id, amount])
    return True, f"Đã thêm giao dịch {clean_id} ({format_vnd(amount)})."


def reconcile_v1(sys_book, bank_book):
    """Đối soát hai sổ bằng duyệt lồng nhau O(n*m), không làm đổi dữ liệu gốc.

    Trả về tuple (only_sys, only_bank, diff):
    - only_sys: list mã giao dịch chỉ có ở hệ thống (tăng dần).
    - only_bank: list mã giao dịch chỉ có ở ngân hàng (tăng dần).
    - diff: list [mã, tiền_hệ_thống, tiền_ngân_hàng] lệch tiền (tăng dần theo mã).
    """
    only_sys = []
    only_bank = []
    diff = []

    for sys_tx in sys_book:
        code_s, amt_s = sys_tx[0], sys_tx[1]
        found = False
        for bank_tx in bank_book:
            if bank_tx[0] == code_s:
                found = True
                if amt_s != bank_tx[1]:
                    diff.append([code_s, amt_s, bank_tx[1]])
                break
        if not found:
            only_sys.append(code_s)

    for bank_tx in bank_book:
        code_b = bank_tx[0]
        found = False
        for sys_tx in sys_book:
            if sys_tx[0] == code_b:
                found = True
                break
        if not found:
            only_bank.append(code_b)

    only_sys.sort()
    only_bank.sort()
    diff.sort(key=lambda item: item[0])
    return only_sys, only_bank, diff


def reconcile_v2(sys_book, bank_book):
    """Đối soát hai sổ bằng sắp xếp bản sao + hai con trỏ O(n log n), giữ nguyên sổ gốc.

    Trả về tuple (only_sys, only_bank, diff) giống hệt reconcile_v1.
    """
    s_sorted = sorted(sys_book, key=lambda tx: tx[0])
    b_sorted = sorted(bank_book, key=lambda tx: tx[0])

    only_sys = []
    only_bank = []
    diff = []

    i = 0
    j = 0
    len_s = len(s_sorted)
    len_b = len(b_sorted)

    while i < len_s and j < len_b:
        code_s, amt_s = s_sorted[i][0], s_sorted[i][1]
        code_b, amt_b = b_sorted[j][0], b_sorted[j][1]

        if code_s == code_b:
            if amt_s != amt_b:
                diff.append([code_s, amt_s, amt_b])
            i += 1
            j += 1
        elif code_s < code_b:
            only_sys.append(code_s)
            i += 1
        else:
            only_bank.append(code_b)
            j += 1

    while i < len_s:
        only_sys.append(s_sorted[i][0])
        i += 1

    while j < len_b:
        only_bank.append(b_sorted[j][0])
        j += 1

    return only_sys, only_bank, diff


def benchmark(sizes=(1000, 2000, 4000), loops=3):
    """Đo thời gian thực thi (ms) của reconcile_v1 và reconcile_v2 bằng timeit."""
    results = []
    prev_v1_ms = None
    prev_v2_ms = None

    for n in sizes:
        sys_big, bank_big = make_big_books(n)

        t_v1 = timeit.timeit(
            lambda: reconcile_v1(sys_big, bank_big),
            number=loops,
        )
        v1_ms = (t_v1 / loops) * 1000

        t_v2 = timeit.timeit(
            lambda: reconcile_v2(sys_big, bank_big),
            number=loops,
        )
        v2_ms = (t_v2 / loops) * 1000

        v1_ratio = (v1_ms / prev_v1_ms) if prev_v1_ms else None
        v2_ratio = (v2_ms / prev_v2_ms) if prev_v2_ms else None

        results.append(
            {
                "n": n,
                "v1_ms": v1_ms,
                "v1_ratio": v1_ratio,
                "v2_ms": v2_ms,
                "v2_ratio": v2_ratio,
            }
        )

        prev_v1_ms = v1_ms
        prev_v2_ms = v2_ms

    return results