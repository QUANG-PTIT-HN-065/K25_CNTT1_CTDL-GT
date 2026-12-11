import os
import subprocess
import sys

from dat_coc import (
    PreorderList,
    cancel_at,
    deposit,
    make_list,
    parse_position,
    prioritize,
    to_text,
)


def test_muc_1_khoi_tao_va_xem_toan_bo():
    ds = make_list()
    assert ds.count() == 5
    assert ds.head.value == "KH101"
    assert ds.tail.value == "KH105"
    assert to_text(ds) == "KH101 -> KH102 -> KH103 -> KH104 -> KH105 -> None"
    print("[PASS] Mục 1: Khởi tạo make_list() và to_text()")


def test_muc_2_xem_trang_va_bay_trang_cuoi():
    ds = make_list()
    assert ds.page(1, 3) == [(1, "KH101"), (2, "KH102"), (3, "KH103")]
    # Bẫy 3: Trang cuối bắt đầu ở n - 1 chỉ có 2 khách
    assert ds.page(4, 3) == [(4, "KH104"), (5, "KH105")]
    assert ds.page(5, 3) == [(5, "KH105")]
    print("[PASS] Mục 2: Xem trang 3 khách và bẫy trang cuối")


def test_muc_3_dat_coc_va_bay_rong():
    ds = make_list()
    ok, msg = deposit(ds, "kh106")
    assert ok and msg == "Đã nhận cọc của KH106, vị trí 6."
    assert ds.tail.value == "KH106" and ds.count() == 6

    # Bẫy 2: Thêm vào danh sách rỗng -> head và tail cùng trỏ node mới
    empty_ds = PreorderList()
    ok_empty, msg_empty = deposit(empty_ds, "KH201")
    assert ok_empty and msg_empty == "Đã nhận cọc của KH201, vị trí 1."
    assert empty_ds.head is empty_ds.tail and empty_ds.head.value == "KH201"
    print("[PASS] Mục 3: Khách đặt cọc (add_last / deposit) và bẫy danh sách rỗng")


def test_muc_4_chen_uu_tien_va_cap_nhat_head_tail():
    ds = make_list()
    # Chèn đầu (vị trí 1) -> đổi head
    ok1, msg1 = prioritize(ds, "KH001", "1")
    assert ok1 and msg1 == "Đã chèn KH001 vào vị trí 1."
    assert ds.head.value == "KH001"

    # Chèn giữa (vị trí 3)
    ok2, msg2 = prioritize(ds, "KH050", "3")
    assert ok2 and msg2 == "Đã chèn KH050 vào vị trí 3."

    # Bẫy 1: Chèn cuối (vị trí n + 1 = 8) -> đổi tail
    ok3, msg3 = prioritize(ds, "KH999", "8")
    assert ok3 and msg3 == "Đã chèn KH999 vào vị trí 8."
    assert ds.tail.value == "KH999" and ds.count() == 8
    print("[PASS] Mục 4: Chèn ưu tiên đầu, giữa, n + 1 và cập nhật head/tail")


def test_muc_5_huy_suat_va_kiem_tra_du_lieu_loi():
    ds = make_list()
    # Bẫy 1: Hủy vị trí n (cuối) -> lùi tail về KH104
    ok_last, msg_last = cancel_at(ds, "5")
    assert ok_last and msg_last == "Đã hủy suất của KH105 tại vị trí 5."
    assert ds.tail.value == "KH104" and ds.count() == 4

    # Hủy vị trí 1 (đầu) -> đổi head sang KH102
    ok_first, msg_first = cancel_at(ds, "1")
    assert ok_first and msg_first == "Đã hủy suất của KH101 tại vị trí 1."
    assert ds.head.value == "KH102" and ds.count() == 3

    # Bẫy 4 & 5: Dữ liệu sai
    assert parse_position("0", 3) is None
    assert parse_position("4", 3) is None
    assert parse_position("abc", 3) is None

    ok_bad_code, msg_bad_code = deposit(ds, "ABC")
    assert not ok_bad_code and msg_bad_code == "Mã khách không hợp lệ."

    ok_dup, msg_dup = deposit(ds, "kh102")
    assert not ok_dup and msg_dup == "Mã khách đã tồn tại."

    empty_ds = PreorderList()
    ok_empty_cancel, msg_empty_cancel = cancel_at(empty_ds, "1")
    assert not ok_empty_cancel and msg_empty_cancel == "Danh sách đang trống."
    print("[PASS] Mục 5: Hủy suất (head/tail) và kiểm tra bẫy dữ liệu lỗi")


def test_muc_6_chay_cli_main():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    main_path = os.path.join(current_dir, "main.py")

    inputs = "\n".join([
        "1", "1",           # Xem toàn bộ
        "1", "2", "4",      # Xem trang từ vị trí 4 (chỉ có 4, 5)
        "1", "x",           # Menu phụ sai
        "9",                # Menu chính sai
        "2", "kh106",       # Đặt cọc hợp lệ -> vị trí 6
        "2", "kh106",       # Đặt cọc trùng mã
        "2", "sai_ma",      # Đặt cọc sai định dạng
        "3", "KH001", "1",  # Chèn ưu tiên đầu
        "3", "KH888", "99", # Chèn ưu tiên sai vị trí (1 đến 8)
        "4", "7",           # Hủy cuối (KH106)
        "4", "0",           # Hủy sai vị trí (1 đến 6)
        "1", "1",           # Kiểm tra lại toàn bộ danh sách sau thao tác
        "5",                # Thoát
    ]) + "\n"

    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"

    proc = subprocess.run(
        [sys.executable, main_path],
        cwd=current_dir,
        input=inputs,
        text=True,
        encoding="utf-8",
        env=env,
        capture_output=True,
        check=True,
    )
    out = proc.stdout

    expected_snippets = [
        "KH101 -> KH102 -> KH103 -> KH104 -> KH105 -> None",
        "Tổng: 5 khách",
        "4. KH104",
        "5. KH105",
        "Lựa chọn không hợp lệ.",
        "Đã nhận cọc của KH106, vị trí 6.",
        "Mã khách đã tồn tại.",
        "Mã khách không hợp lệ.",
        "Đã chèn KH001 vào vị trí 1.",
        "Vị trí không hợp lệ (1 đến 8).",
        "Đã hủy suất của KH106 tại vị trí 7.",
        "Vị trí không hợp lệ (1 đến 6).",
        "KH001 -> KH101 -> KH102 -> KH103 -> KH104 -> KH105 -> None",
        "Tổng: 6 khách",
    ]
    for snippet in expected_snippets:
        assert snippet in out, f"Thiếu thông báo mong đợi: {snippet}"

    print("[PASS] Mục 6: Chạy tự động main.py với các kịch bản hợp lệ & bẫy lỗi")


if __name__ == "__main__":
    test_muc_1_khoi_tao_va_xem_toan_bo()
    test_muc_2_xem_trang_va_bay_trang_cuoi()
    test_muc_3_dat_coc_va_bay_rong()
    test_muc_4_chen_uu_tien_va_cap_nhat_head_tail()
    test_muc_5_huy_suat_va_kiem_tra_du_lieu_loi()
    test_muc_6_chay_cli_main()
    print("\nTẤT CẢ 6 MỤC KIỂM TRA ĐỀU ĐẠT!")