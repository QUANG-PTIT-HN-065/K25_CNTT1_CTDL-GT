import subprocess
import sys
import time
from pathlib import Path

from don_thuoc import (
    build_phone_index,
    cancel_order,
    create_order,
    get_next_order_number,
    list_customer_orders,
    make_book,
    top_medicine_for_customer,
)


def assert_raises_message(func, expected_msg, *args, **kwargs):
    """Kiểm tra hàm ném ValueError với thông báo đúng từng chữ."""
    try:
        func(*args, **kwargs)
    except ValueError as exc:
        assert str(exc) == expected_msg, f"Mong đợi '{expected_msg}', nhận '{exc}'"
        return
    raise AssertionError(f"Kỳ vọng ValueError('{expected_msg}') nhưng không có lỗi nào xảy ra")


def test_trap_1_duplicate_medicine_case_insensitive():
    """Bẫy 1: Thuốc lặp viết khác kiểu bị từ chối."""
    book = make_book()
    by_phone = build_phone_index(book)
    next_num = get_next_order_number(book)

    assert_raises_message(
        create_order,
        "Thuốc lặp trong đơn: PARA",
        book,
        by_phone,
        next_num,
        "0987654321",
        "PARA x1, VITC x2, para x3",
    )


def test_trap_2_malformed_lines():
    """Bẫy 2: Các trường hợp dòng thuốc sai dạng."""
    book = make_book()
    by_phone = build_phone_index(book)
    next_num = get_next_order_number(book)

    bad_cases = [
        ("AMOX 2", "Dòng thuốc sai dạng: AMOX 2"),
        ("PARA x0", "Dòng thuốc sai dạng: PARA x0"),
        ("PARA x11", "Dòng thuốc sai dạng: PARA x11"),
        ("A x1", "Dòng thuốc sai dạng: A x1"),
        ("ABCDEFGHI x1", "Dòng thuốc sai dạng: ABCDEFGHI x1"),
        ("PA_RA x1", "Dòng thuốc sai dạng: PA_RA x1"),
        ("PARA x1, , VITC x2", "Dòng thuốc sai dạng: "),
    ]

    for items_str, expected_msg in bad_cases:
        assert_raises_message(
            create_order,
            expected_msg,
            book,
            by_phone,
            next_num,
            "0987654321",
            items_str,
        )


def test_trap_3_continuous_order_ids():
    """Bẫy 3: Đơn lỗi không làm mã đơn nhảy số."""
    book = make_book()
    by_phone = build_phone_index(book)
    next_num = get_next_order_number(book)
    assert next_num == 4

    assert_raises_message(
        create_order,
        "Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0",
        book,
        by_phone,
        next_num,
        "12345",
        "PARA x1",
    )
    assert_raises_message(
        create_order,
        "Thuốc lặp trong đơn: PARA",
        book,
        by_phone,
        next_num,
        "0912345678",
        "PARA x1, para x2",
    )
    assert_raises_message(
        create_order,
        "Dòng thuốc sai dạng: AMOX 2",
        book,
        by_phone,
        next_num,
        "0912345678",
        "AMOX 2",
    )

    order_id, next_num = create_order(
        book, by_phone, next_num, "091 234 5678", "AMOX x2, PARA x1"
    )
    assert order_id == "DT0004"
    assert next_num == 5
    assert list_customer_orders(by_phone, "0912345678") == ["DT0001", "DT0003", "DT0004"]
    assert top_medicine_for_customer(by_phone=by_phone, book=book, phone="0912345678") == ("VITC", 4)


def test_trap_4_cancel_all_and_recancel():
    """Bẫy 4: Hủy hết đơn của khách và hủy lại đơn đã hủy."""
    book = make_book()
    by_phone = build_phone_index(book)

    cancel_order(book, by_phone, "DT0002")
    assert_raises_message(
        list_customer_orders,
        "Khách 0987654321 chưa có đơn",
        by_phone,
        "0987654321",
    )
    assert_raises_message(
        top_medicine_for_customer,
        "Khách 0987654321 chưa có đơn",
        book,
        by_phone,
        "0987654321",
    )
    assert_raises_message(
        cancel_order,
        "Không có đơn DT0002",
        book,
        by_phone,
        "DT0002",
    )


def test_trap_5_chain_scale_and_cli_simulation():
    """Bẫy 5: 30.000 đơn, 3.000 khách, 3.000 lần tra < 3s + chạy main.py."""
    book = {}
    by_phone = {}
    next_num = 1

    phones = [f"09{i:08d}" for i in range(3000)]
    for idx in range(30000):
        phone = phones[idx % 3000]
        order_id, next_num = create_order(book, by_phone, next_num, phone, "PARA x1, VITC x2")

    start = time.perf_counter()
    for q in range(3000):
        target_phone = phones[(q * 7) % 3000]
        orders = list_customer_orders(by_phone, target_phone)
        top_code, top_qty = top_medicine_for_customer(book, by_phone, target_phone)
        assert len(orders) == 10
        assert top_code == "VITC" and top_qty == 20
    elapsed = time.perf_counter() - start
    assert elapsed < 3.0, f"Tra cứu 3.000 lần quá chậm: {elapsed:.3f}s"

    script_path = Path(__file__).resolve().parent / "main.py"
    cli_inputs = "\n".join(
        [
            "2",
            "0912345678",
            "1",
            "2",
            "0912345678",
            "2",
            "1",
            "0987654321",
            "PARA x1, VITC x2, para x3",
            "1",
            "0987654321",
            "AMOX 2",
            "1",
            "123",
            "PARA x1",
            "3",
            "DT0002",
            "2",
            "0987654321",
            "3",
            "DT0002",
            "99",
            "4",
        ]
    ) + "\n"

    result = subprocess.run(
        [sys.executable, str(script_path)],
        input=cli_inputs,
        text=True,
        capture_output=True,
        check=True,
    )
    out = result.stdout
    assert "Các đơn: DT0001, DT0003" in out
    assert "Mua nhiều nhất: VITC (4)" in out
    assert "Lỗi: Thuốc lặp trong đơn: PARA" in out
    assert "Lỗi: Dòng thuốc sai dạng: AMOX 2" in out
    assert "Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0" in out
    assert "Lỗi: Khách 0987654321 chưa có đơn" in out
    assert "Lỗi: Không có đơn DT0002" in out


def main():
    test_trap_1_duplicate_medicine_case_insensitive()
    test_trap_2_malformed_lines()
    test_trap_3_continuous_order_ids()
    test_trap_4_cancel_all_and_recancel()
    test_trap_5_chain_scale_and_cli_simulation()
    print("OK - Đạt cả 5 mục kiểm tra.")


if __name__ == "__main__":
    main()