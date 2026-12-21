from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

from gio_hang import (
    bo_san_pham,
    dan_nhieu_dong,
    do_bo_nho,
    tao_gio_hang_mau,
    them_san_pham,
    xem_gio,
)


def kiem_tra_bay_1_trung_khac_kieu() -> None:
    """Bẫy 1: Trùng viết khác kiểu cộng dồn và giữ nguyên vị trí cũ."""
    gio = tao_gio_hang_mau()
    ok, msg = them_san_pham(gio, "srm0101 x3")
    assert ok is True
    assert msg == "Giỏ có SRM0101 x5."
    assert list(gio.keys()) == ["SRM0101", "TONER22"]
    assert gio["SRM0101"] == 5


def kiem_tra_bay_2_vuot_50() -> None:
    """Bẫy 2: Tổng vượt 50 bị từ chối, giữ nguyên số lượng cũ."""
    gio = tao_gio_hang_mau()
    them_san_pham(gio, "srm0101 x3")  # Đang là 5
    ok, msg = them_san_pham(gio, "SRM0101 x46")  # 5 + 46 = 51 > 50
    assert ok is False
    assert msg == "Mỗi sản phẩm tối đa 50 cái: SRM0101"
    assert gio["SRM0101"] == 5


def kiem_tra_bay_3_dan_co_dong_loi() -> None:
    """Bẫy 3: Dán nhiều dòng có lỗi thì không dòng nào được thêm."""
    gio = tao_gio_hang_mau()
    ok, msg = dan_nhieu_dong(gio, "LIP001 x4;KEM x2;MASK01 x1")
    assert ok is False
    assert msg == "Dòng sản phẩm sai dạng: KEM x2", f"Thực tế nhận được: {msg!r}"
    assert "LIP001" not in gio
    assert "MASK01" not in gio
    assert xem_gio(gio) == "SRM0101 x2, TONER22 x1"


def kiem_tra_bay_4_dong_sai_dang() -> None:
    """Bẫy 4: Các trường hợp dòng sai dạng và bỏ sản phẩm."""
    gio = tao_gio_hang_mau()
    cac_dong_sai = [
        "SRM0101 2",          # thiếu x
        "AB x2",              # SKU quá ngắn (< 4)
        "SKU12345678 x2",     # SKU quá dài (> 10)
        "SKU_1234 x2",        # ký tự lạ '_'
        "SRM0101 x0",         # số lượng 0
        "SRM0101 x51",        # số lượng 51
        "SRM0101 x1.5",       # số lượng thập phân
        "SRM0101 x1 x2",      # thừa dấu x
        "",                   # dòng rỗng
    ]
    for dong in cac_dong_sai:
        ok, msg = them_san_pham(gio, dong)
        assert ok is False
        assert msg == f"Dòng sản phẩm sai dạng: {dong}"

    ok_xoa_loi, msg_xoa_loi = bo_san_pham(gio, "KHONGCO")
    assert ok_xoa_loi is False
    assert msg_xoa_loi == "Giỏ không có KHONGCO"

    ok_xoa_dung, msg_xoa_dung = bo_san_pham(gio, "  toner22 ")
    assert ok_xoa_dung is True
    assert "TONER22" not in gio
    assert msg_xoa_dung


def kiem_tra_bay_5_hieu_nang_va_bo_nho() -> None:
    """Bẫy 5: 100.000 lần thêm vào giỏ 20.000 sản phẩm trong <= 2 giây + đo bộ nhớ."""
    ket_qua_nho = do_bo_nho([1000, 10000, 100000])
    assert [row["n"] for row in ket_qua_nho] == [1000, 10000, 100000]
    for row in ket_qua_nho:
        assert row["set"] > row["list"]
        assert row["dict"] > row["list"]

    gio_si: dict[str, int] = {}
    ds_dong = [f"SP{i:05d} x1" for i in range(20000)]

    bat_dau = time.perf_counter()
    for idx in range(100000):
        dong = ds_dong[idx % 20000]
        ok, _ = them_san_pham(gio_si, dong)
        if not ok:
            # Khi SKU đạt 50 cái, reset lại để tiếp tục đo đủ 100.000 lượt thêm hợp lệ
            sku = dong.split(" ")[0]
            gio_si[sku] = 1
    thoi_gian = time.perf_counter() - bat_dau

    assert len(gio_si) == 20000
    assert thoi_gian <= 2.0, f"Quá chậm: {thoi_gian:.3f}s"

    # Chạy thật main.py với chuỗi input gồm thao tác hợp lệ, dữ liệu sai, menu sai và thoát
    du_lieu_nhap = (
        "\n".join(
            [
                "1",
                "2",
                "srm0101 x3",
                "2",
                "SRM0101 x46",
                "2",
                "KEM x2",
                "4",
                "NEW001 x2; BAD x1",
                "3",
                "NOPE99",
                "5",
                "99",
                "6",
            ]
        )
        + "\n"
    )

    thu_muc_hien_tai = Path(__file__).resolve().parent
    tien_trinh = subprocess.run(
        [sys.executable, str(thu_muc_hien_tai / "main.py")],
        input=du_lieu_nhap,
        text=True,
        capture_output=True,
        timeout=10,
        check=False,
    )

    assert tien_trinh.returncode == 0
    stdout = tien_trinh.stdout
    assert "SRM0101 x2, TONER22 x1" in stdout
    assert "Giỏ có SRM0101 x5." in stdout
    assert "Lỗi: Mỗi sản phẩm tối đa 50 cái: SRM0101" in stdout
    assert "Lỗi: Dòng sản phẩm sai dạng: KEM x2" in stdout
    assert "Lỗi: Giỏ không có NOPE99" in stdout
    assert "n | list (byte) | set (byte) | dict (byte)" in stdout
    assert "100000 |" in stdout


def main() -> None:
    """Chạy toàn bộ các bài kiểm tra."""
    kiem_tra_bay_1_trung_khac_kieu()
    kiem_tra_bay_2_vuot_50()
    kiem_tra_bay_3_dan_co_dong_loi()
    kiem_tra_bay_4_dong_sai_dang()
    kiem_tra_bay_5_hieu_nang_va_bo_nho()
    print("TAT CA 5 KIEM TRA DEU DAT.")


if __name__ == "__main__":
    main()