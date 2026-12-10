import os
import subprocess
import sys

from lenh_cho import (
    Node,
    TransferQueue,
    benchmark_dequeue,
    make_line,
    measure_memory_bytes,
    money,
)


def test_1_make_line_and_view():
    q = make_line()
    assert q.size == 4
    assert q.head is not None and q.head.code == "LC0001"
    assert q.tail is not None and q.tail.code == "LC0004"
    assert q.total_amount() == 138_250_000
    assert money(q.total_amount()) == "138.250.000đ"
    print("[PASS] Mục 1: make_line() và hiển thị danh sách mẫu.")


def test_2_fifo_and_drain_refill():
    q = make_line()
    code5 = q.add_last("1500207778889", 5_000_000)
    assert code5 == "LC0005"
    assert q.size == 5
    assert q.tail is not None and q.tail.code == "LC0005"

    # Xử lý vượt quá số lệnh hiện có (k = 10 > 5)
    processed = q.process_k(10)
    assert [node.code for node in processed] == [
        "LC0001",
        "LC0002",
        "LC0003",
        "LC0004",
        "LC0005",
    ]
    assert q.size == 0
    assert q.head is None
    assert q.tail is None

    # Bẫy 1: Nhập lại sau khi đã lấy hết -> mã phải là LC0006, không dùng lại LC0001
    code6 = q.add_last("1500207778889", 200_000)
    assert code6 == "LC0006"
    assert q.head is not None and q.head.code == "LC0006"
    assert q.tail is not None and q.tail.code == "LC0006"
    assert q.size == 1
    print("[PASS] Mục 2: FIFO, lấy hết về None và cấp mã tiếp theo LC0006.")


def test_3_benchmark_and_memory():
    bench = benchmark_dequeue((10_000, 20_000, 40_000))
    assert len(bench) == 3
    for n, list_ms, linked_ms in bench:
        assert list_ms >= 0 and linked_ms >= 0

    list_b, node_b = measure_memory_bytes()
    assert list_b > 0 and node_b > list_b
    print(f"[PASS] Mục 3: Benchmark & đo bộ nhớ (list={list_b}B, node={node_b}B).")


def test_4_edge_cases_unit():
    q = TransferQueue()
    assert q.remove_first() is None
    assert q.process_k(3) == []
    assert q.to_lines() == ["Không có lệnh chờ."]
    print("[PASS] Mục 4: Xử lý danh sách rỗng an toàn.")


def test_5_cli_integration():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    main_path = os.path.join(base_dir, "main.py")

    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"

    inputs = "\n".join(
        [
            "1",                              # Xem 4 lệnh ban đầu
            "2", "1500207778889", "5000000",  # Nhập hợp lệ LC0005
            "2", "15002077", "100000",        # Lỗi STK không đủ 13 chữ số
            "2", "1500207778889", "5000",     # Lỗi tiền < 10.000
            "2", "1500207778889", "12.5",     # Lỗi tiền thập phân
            "3", "abc",                       # Lỗi k không phải số nguyên dương
            "3", "10",                        # Xử lý hết 5 lệnh
            "3",                              # Lỗi xử lý khi hết lệnh
            "2", "1500207778889", "100000",   # Nhập tiếp sau khi rỗng -> LC0006
            "4",                              # Đo benchmark & bộ nhớ
            "9",                              # Lựa chọn menu sai
            "5",                              # Thoát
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
        "Tổng: 4 lệnh, 138.250.000đ",
        "Đã nhập LC0005: 5.000.000đ. Còn 5 lệnh chờ.",
        "Lỗi: Số tài khoản phải gồm 13 chữ số",
        "Lỗi: Số tiền phải là số nguyên từ 10.000 đến 500.000.000",
        "Lỗi: Số lệnh cần xử lý phải là số nguyên dương",
        "Đã xử lý 5 lệnh. Còn 0 lệnh chờ.",
        "Lỗi: Không còn lệnh chờ để xử lý.",
        "Đã nhập LC0006: 100.000đ. Còn 1 lệnh chờ.",
        "n | pop(0) (ms) | remove_first (ms)",
        "Bộ nhớ mỗi phần tử: list ",
        "Lựa chọn không hợp lệ.",
    ]
    for snippet in expected_snippets:
        assert snippet in out, f"Thiếu thông báo: {snippet}"

    print("[PASS] Mục 5: Chạy tự động main.py qua toàn bộ kịch bản và bẫy lỗi.")


if __name__ == "__main__":
    test_1_make_line_and_view()
    test_2_fifo_and_drain_refill()
    test_3_benchmark_and_memory()
    test_4_edge_cases_unit()
    test_5_cli_integration()
    print("TẤT CẢ 5 MỤC KIỂM TRA ĐỀU ĐẠT!")