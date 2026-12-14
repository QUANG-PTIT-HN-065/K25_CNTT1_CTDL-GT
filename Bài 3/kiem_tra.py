import os
import subprocess
import sys

from mau_in import LinkedStack, add_template, check_template, clean, make_templates


def test_1_stack_and_default_templates():
    stack = LinkedStack()
    assert stack.is_empty() is True
    assert stack.size() == 0

    stack.push(("{", 1))
    stack.push(("[", 2))
    assert stack.size() == 2
    assert stack.peek() == ("[", 2)
    assert stack.pop() == ("[", 2)
    assert stack.pop() == ("{", 1)
    assert stack.is_empty() is True

    templates = make_templates()
    assert len(templates) == 3
    for tpl in templates:
        ok, msg = check_template(tpl)
        assert ok is True and msg == "Hợp lệ"
    print("[PASS] Mục 1: LinkedStack và 3 mẫu in mặc định hợp lệ.")


def test_2_traps_brackets_and_quotes():
    # Bẫy 1: Đúng số lượng, sai thứ tự ([)]
    ok1, msg1 = check_template("([)]")
    assert ok1 is False
    assert msg1 == "Vị trí 3: dấu ')' không khớp với '[' ở vị trí 2"

    # Bẫy 2: Ngoặc trong nháy kép hợp lệ & nháy kép chưa đóng
    ok2_valid, _ = check_template('"{" "}"')
    assert ok2_valid is True

    ok2_err, msg2_err = check_template('Ghi chú: "chưa đóng {ngoặc}')
    assert ok2_err is False
    assert msg2_err == 'Vị trí 10: dấu \'"\' chưa được đóng'

    # Bẫy 3: Báo lỗi đầu tiên a)(
    ok3, msg3 = check_template("a)(")
    assert ok3 is False
    assert msg3 == "Vị trí 2: dấu ')' không có ngoặc mở tương ứng"

    # Bẫy 4: Còn nhiều ngoặc mở {[(
    ok4, msg4 = check_template("{[(")
    assert ok4 is False
    assert msg4 == "Vị trí 3: dấu '(' chưa được đóng"
    print("[PASS] Mục 2: Vượt qua toàn bộ Bẫy 1, 2, 3, 4.")


def test_3_invalid_length_and_clean():
    assert clean("   abc  ") == "abc"

    ok_empty, msg_empty = check_template("     ")
    assert ok_empty is False
    assert "trống" in msg_empty

    ok_long, msg_long = check_template("a" * 201)
    assert ok_long is False
    assert "200" in msg_long

    ok_exact_200, _ = check_template("a" * 200)
    assert ok_exact_200 is True
    print("[PASS] Mục 3: Kiểm tra biên độ dài 0..200 và hàm clean().")


def test_4_add_template_logic():
    templates = make_templates()
    ok_bad, _ = add_template(templates, "Giảm (10%]")
    assert ok_bad is False
    assert len(templates) == 3

    ok_good, msg_good = add_template(templates, "  Mã giảm giá: [ma_giam_gia]  ")
    assert ok_good is True
    assert len(templates) == 4
    assert templates[-1] == "Mã giảm giá: [ma_giam_gia]"
    assert msg_good == "Đã thêm mẫu in số 4."
    print("[PASS] Mục 4: Thêm mẫu hợp lệ và từ chối mẫu sai.")


def test_5_cli_integration():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    main_path = os.path.join(base_dir, "main.py")

    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"

    inputs = "\n".join(
        [
            "1",                                    # Xem 3 mẫu mặc định
            "3", "2", "Tổng: {tong_tien",           # Chi tiết lỗi ngoặc chưa đóng
            "3", "2", "Giảm (10%]",                 # Chi tiết lỗi ngoặc không khớp
            "3", "1", "Phí ship)",                  # Chỉ báo đúng/sai -> Không hợp lệ
            "3", "1", 'Hợp lệ: "{[(" {ok}',         # Chỉ báo đúng/sai -> Hợp lệ
            "3", "9",                               # Menu phụ sai
            "2", "([)]",                            # Thêm mẫu lỗi -> bị từ chối
            "2", "   ",                             # Thêm mẫu rỗng -> bị từ chối
            "2", "Người nhận: {nguoi_nhan}",        # Thêm mẫu hợp lệ -> mẫu số 4
            "9",                                    # Menu chính sai
            "4",                                    # Thoát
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

    expected_outputs = [
        "1. Khách: {ten_khach} - Đơn [ma_don]",
        "2. Tổng tiền: (tong_tien) đồng",
        '3. Ghi chú: "(không xuất hóa đơn đỏ" {ghi_chu}',
        "Vị trí 7: dấu '{' chưa được đóng",
        "Vị trí 10: dấu ']' không khớp với '(' ở vị trí 6",
        "Không hợp lệ",
        "Hợp lệ",
        "Vị trí 3: dấu ')' không khớp với '[' ở vị trí 2",
        "Lỗi: Mẫu in không được để trống",
        "Đã thêm mẫu in số 4.",
        "Lựa chọn không hợp lệ.",
    ]
    for snippet in expected_outputs:
        assert snippet in out, f"Thiếu chuỗi đầu ra mong đợi: {snippet}"

    print("[PASS] Mục 5: Chạy tự động main.py qua toàn bộ kịch bản và bẫy lỗi.")


if __name__ == "__main__":
    test_1_stack_and_default_templates()
    test_2_traps_brackets_and_quotes()
    test_3_invalid_length_and_clean()
    test_4_add_template_logic()
    test_5_cli_integration()
    print("TẤT CẢ 5 MỤC KIỂM TRA ĐỀU ĐẠT!")