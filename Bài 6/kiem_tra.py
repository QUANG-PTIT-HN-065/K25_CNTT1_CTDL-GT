import os
import subprocess
import sys

from man_hinh_bep import (
    add_order,
    benchmark_keep_last,
    finish_order,
    keep_last_del,
    keep_last_deque,
    keep_last_slice,
    make_board,
)


def test_1_initial_board_and_eviction():
    board = make_board()
    assert len(board.orders) == 5
    assert board.orders[0] == ("JB001", "Gà giòn 2 miếng")
    assert board.orders[-1] == ("JB005", "Kem sundae")

    # Thêm đơn thứ 6 -> màn hình đầy nhưng chưa đẩy đơn nào ra
    ok6, msg6, ev6 = add_order(board, "Cơm gà sốt cay")
    assert ok6 is True
    assert msg6 == "Đã thêm JB006: Cơm gà sốt cay."
    assert ev6 is None
    assert len(board.orders) == 6

    # Bẫy 1: Thêm đơn thứ 7 -> JB001 rời màn hình
    ok7, msg7, ev7 = add_order(board, "Khoai tây chiên")
    assert ok7 is True
    assert msg7 == "Đã thêm JB007: Khoai tây chiên."
    assert ev7 == "JB001"
    assert len(board.orders) == 6
    assert board.orders[0][0] == "JB002"
    print("[PASS] Mục 1: Màn hình mẫu 5 đơn và đẩy đơn cũ nhất JB001 khi vượt 6 đơn.")


def test_2_finish_and_add_without_eviction():
    board = make_board()
    add_order(board, "Cơm gà sốt cay")  # Đủ 6 đơn: JB001..JB006

    # Bẫy 4: Nhập mã chữ thường vẫn hợp lệ
    ok_fin, msg_fin = finish_order(board, "  jb003 ")
    assert ok_fin is True
    assert msg_fin == "Đã hoàn thành đơn JB003."
    assert len(board.orders) == 5

    # Bẫy 2: Sau khi bỏ 1 đơn, thêm đơn mới không đẩy đơn nào ra và mã tiếp tục là JB007
    ok_add, msg_add, ev_add = add_order(board, "Nước ngọt")
    assert ok_add is True
    assert msg_add == "Đã thêm JB007: Nước ngọt."
    assert ev_add is None
    assert len(board.orders) == 6
    print("[PASS] Mục 2: Làm xong đơn (kể cả gõ thường) nhường chỗ cho đơn mới.")


def test_3_keep_last_less_than_n_and_exact():
    # Bẫy 3: Thêm ít hơn N phần tử -> giữ tất cả, đúng thứ tự
    expected_small = [0, 1, 2, 3, 4]
    assert keep_last_del(5, 10) == expected_small
    assert keep_last_slice(5, 10) == expected_small
    assert keep_last_deque(5, 10) == expected_small

    # Thêm nhiều hơn N phần tử -> giữ đúng N phần tử cuối
    expected_window = [6, 7, 8, 9]
    assert keep_last_del(10, 4) == expected_window
    assert keep_last_slice(10, 4) == expected_window
    assert keep_last_deque(10, 4) == expected_window
    print("[PASS] Mục 3: Ba hàm keep_last xử lý đúng cả trường hợp m < N và m >= N.")


def test_4_invalid_inputs_and_benchmark():
    board = make_board()

    # Tên món rỗng hoặc quá 50 ký tự
    ok_empty, _, _ = add_order(board, "    ")
    assert ok_empty is False
    ok_long, _, _ = add_order(board, "A" * 51)
    assert ok_long is False
    assert len(board.orders) == 5

    # Mã đơn không tồn tại
    ok_missing, _ = finish_order(board, "JB999")
    assert ok_missing is False

    # Kiểm tra benchmark trả về đủ 3 mốc 1000, 2000, 4000
    bench = benchmark_keep_last(total_items=20_000, window_sizes=(1_000, 2_000, 4_000))
    assert [row[0] for row in bench] == [1_000, 2_000, 4_000]
    print("[PASS] Mục 4: Bắt lỗi dữ liệu sai và chạy benchmark 3 phương pháp.")


def test_5_cli_integration():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    main_path = os.path.join(base_dir, "main.py")

    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"

    inputs = "\n".join(
        [
            "1",                      # Xem 5 đơn mẫu
            "2", "Cơm gà sốt cay",    # Thêm JB006 (đủ 6/6)
            "2", "Khoai tây chiên",   # Thêm JB007 -> JB001 rời màn hình
            "1",                      # Xem lại màn hình 6/6
            "2", "    ",              # Lỗi tên món trống
            "2", "M" * 60,            # Lỗi tên món quá dài
            "3", "jb002",             # Hoàn thành JB002 (gõ thường)
            "2", "Trà đào",           # Thêm JB008 -> không đẩy đơn nào ra
            "3", "JB999",             # Lỗi mã không có trên màn hình
            "4",                      # Đo 3 cách giữ N đơn gần nhất
            "9",                      # Lỗi menu chính
            "5",                      # Thoát
            "",
        ]
    )

    proc = subprocess.run(
        [sys.executable, main_path],
        cwd=base_dir,
        env=env,
        input=inputs,
        text=True,
        encoding="utf-8",
        capture_output=True,
        check=True,
    )
    out = proc.stdout

    expected_snippets = [
        "Đang hiện 5/6 đơn",
        "Đã thêm JB006: Cơm gà sốt cay.",
        "Đã thêm JB007: Khoai tây chiên.",
        "JB001 rời màn hình.",
        "Đang hiện 6/6 đơn",
        "Lỗi: Tên món không được để trống.",
        "Lỗi: Tên món không được vượt quá 50 ký tự.",
        "Đã hoàn thành đơn JB002.",
        "Đã thêm JB008: Trà đào.",
        "Lỗi: Không tìm thấy đơn JB999 trên màn hình.",
        "n | del items[0] (ms) | cắt lát (ms) | deque (ms)",
        "Lựa chọn không hợp lệ.",
    ]
    for snippet in expected_snippets:
        assert snippet in out, f"Thiếu thông báo mong đợi: {snippet}"

    print("[PASS] Mục 5: Chạy tự động main.py qua toàn bộ kịch bản và bẫy lỗi.")


if __name__ == "__main__":
    test_1_initial_board_and_eviction()
    test_2_finish_and_add_without_eviction()
    test_3_keep_last_less_than_n_and_exact()
    test_4_invalid_inputs_and_benchmark()
    test_5_cli_integration()
    print("TẤT CẢ 5 MỤC KIỂM TRA ĐỀU ĐẠT!")