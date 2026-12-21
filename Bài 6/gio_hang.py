"""Nghiệp vụ giỏ hàng cho module Hasaki Cart Merge CLI."""

from __future__ import annotations

import re
import sys

MAX_SO_LUONG = 50
MIN_SO_LUONG = 1
_MAU_SKU = re.compile(r"^[A-Za-z0-9]{4,10}$")
_MAU_DONG = re.compile(r"^\s*([A-Za-z0-9]{4,10})\s+[xX]\s*([+-]?\d+(?:\.\d+)?)\s*$")


def tao_gio_hang_mau() -> dict[str, int]:
    """Khởi tạo giỏ hàng ban đầu theo yêu cầu nghiệp vụ."""
    return {
        "SRM0101": 2,
        "TONER22": 1,
    }


def _phan_tich_dong(dong: str) -> tuple[bool, str, int]:
    """Kiểm tra và tách một dòng sản phẩm dạng '<SKU> x<SỐ>'.

    Trả về (hop_le, sku_chuan_hoa, so_luong). Nếu không hợp lệ, sku_chuan_hoa là ''.
    """
    if not dong or not dong.strip():
        return False, "", 0

    khop = _MAU_DONG.match(dong)
    if not khop:
        return False, "", 0

    sku = khop.group(1).upper()
    phan_so = khop.group(2)

    # Từ chối số thập phân hoặc ký tự không phải số nguyên dương thuần túy
    if not phan_so.isdigit():
        return False, "", 0

    so_luong = int(phan_so)
    if so_luong < MIN_SO_LUONG or so_luong > MAX_SO_LUONG or not _MAU_SKU.match(sku):
        return False, "", 0

    return True, sku, so_luong


def xem_gio(gio_hang: dict[str, int]) -> str:
    """Chức năng 1 — Xem giỏ, giữ nguyên thứ tự thêm lần đầu."""
    if not gio_hang:
        return "Giỏ hàng trống."
    return ", ".join(f"{sku} x{so_luong}" for sku, so_luong in gio_hang.items())


def them_san_pham(gio_hang: dict[str, int], dong: str) -> tuple[bool, str]:
    """Chức năng 2 — Thêm một sản phẩm vào giỏ.

    Trả về (thanh_cong, thong_bao). Không gọi input() hay print().
    """
    hop_le, sku, so_luong = _phan_tich_dong(dong)
    if not hop_le:
        return False, f"Dòng sản phẩm sai dạng: {dong}"

    so_luong_hien_tai = gio_hang.get(sku, 0)
    tong_moi = so_luong_hien_tai + so_luong
    if tong_moi > MAX_SO_LUONG:
        return False, f"Mỗi sản phẩm tối đa 50 cái: {sku}"

    gio_hang[sku] = tong_moi
    return True, f"Giỏ có {sku} x{tong_moi}."


def bo_san_pham(gio_hang: dict[str, int], ma_sku: str) -> tuple[bool, str]:
    """Chức năng 3 — Bỏ một sản phẩm khỏi giỏ theo SKU."""
    sku = ma_sku.strip().upper()
    if sku not in gio_hang:
        return False, f"Giỏ không có {sku}"

    del gio_hang[sku]
    return True, f"Đã bỏ {sku} khỏi giỏ."


def dan_nhieu_dong(gio_hang: dict[str, int], chuoi_nhieu_dong: str) -> tuple[bool, str]:
    """Chức năng 4 — Dán nhiều dòng cách nhau dấu chấm phẩy ';'.

    Kiểm tra toàn bộ trước khi áp dụng; nếu có bất kỳ dòng nào lỗi thì giỏ không đổi.
    """
    cac_dong = chuoi_nhieu_dong.split(";")
    du_kien: dict[str, int] = dict(gio_hang)

    for dong in cac_dong:
        hop_le, sku, so_luong = _phan_tich_dong(dong)
        if not hop_le:
            return False, f"Dòng sản phẩm sai dạng: {dong}"

        tong_moi = du_kien.get(sku, 0) + so_luong
        if tong_moi > MAX_SO_LUONG:
            return False, f"Mỗi sản phẩm tối đa 50 cái: {sku}"

        du_kien[sku] = tong_moi

    gio_hang.clear()
    gio_hang.update(du_kien)
    return True, xem_gio(gio_hang)


def do_bo_nho(kich_thuoc_n: list[int] | tuple[int, ...] = (1000, 10000, 100000)) -> list[dict[str, int]]:
    """Chức năng 5 — Đo sys.getsizeof của list, set, dict chứa cùng n SKU."""
    ket_qua: list[dict[str, int]] = []

    for n in kich_thuoc_n:
        # Tạo sẵn chuỗi SKU ngoài cấu trúc cần đo để chỉ tính kích thước vùng chứa
        danh_sach_sku = [f"SKU{i:06d}" for i in range(n)]
        ds_list = list(danh_sach_sku)
        tap_set = set(danh_sach_sku)
        tu_dien_dict = {sku: 1 for sku in danh_sach_sku}

        ket_qua.append(
            {
                "n": n,
                "list": sys.getsizeof(ds_list),
                "set": sys.getsizeof(tap_set),
                "dict": sys.getsizeof(tu_dien_dict),
            }
        )

    return ket_qua