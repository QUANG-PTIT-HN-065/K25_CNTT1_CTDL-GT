
from __future__ import annotations

from gio_hang import (
    add_item,
    memory_report,
    merge_lines,
    remove_item,
    tao_gio_hang_mau,
    xem_gio,
)


def in_menu_chinh() -> None:
    """In menu chính của chương trình."""
    print("===== HASAKI - GIỎ HÀNG =====")
    print("1. Xem giỏ")
    print("2. Thêm sản phẩm")
    print("3. Bỏ sản phẩm")
    print("4. Dán nhiều dòng từ bảng tính")
    print("5. Đo bộ nhớ list, set, dict")
    print("6. Thoát")


def in_bang_bo_nho(du_lieu: list[dict[str, int]]) -> None:
    """In bảng kết quả đo bộ nhớ theo định dạng chuẩn."""
    print("n | list (byte) | set (byte) | dict (byte)")
    for dong in du_lieu:
        print(f"{dong['n']} | {dong['list']} | {dong['set']} | {dong['dict']}")


def chay_chuong_trinh() -> None:
    """Chạy vòng lặp tương tác chính, không dừng vì lỗi nhập liệu."""
    gio_hang = tao_gio_hang_mau()
    in_menu_chinh()

    while True:
        lua_chon = input("Chọn chức năng (1-6): ").strip()

        if lua_chon == "1":
            print(xem_gio(gio_hang))
            print()
            in_menu_chinh()
        elif lua_chon == "2":
            dong = input("Sản phẩm: ")
            ok, thong_bao = add_item(gio_hang, dong)
            print(thong_bao if ok else f"Lỗi: {thong_bao}")
            print()
            in_menu_chinh()
        elif lua_chon == "3":
            ma_sku = input("Mã SKU: ")
            ok, thong_bao = remove_item(gio_hang, ma_sku)
            print(thong_bao if ok else f"Lỗi: {thong_bao}")
            print()
            in_menu_chinh()
        elif lua_chon == "4":
            chuoi_dong = input("Danh sách sản phẩm (;): ")
            ok, thong_bao = merge_lines(gio_hang, chuoi_dong)
            print(thong_bao if ok else f"Lỗi: {thong_bao}")
            print()
            in_menu_chinh()
        elif lua_chon == "5":
            bang = memory_report([1000, 10000, 100000])
            in_bang_bo_nho(bang)
            print()
            in_menu_chinh()
        elif lua_chon == "6":
            break
        else:
            print("Lỗi: Lựa chọn chức năng không hợp lệ. Vui lòng chọn từ 1 đến 6.")
            print()
            in_menu_chinh()


if __name__ == "__main__":
    chay_chuong_trinh()