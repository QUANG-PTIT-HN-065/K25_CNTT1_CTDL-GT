import time
from xep_pallet import (
    count_calls,
    layouts,
    ways_cached,
    ways_loop,
    ways_naive,
)


def parse_positive_int(raw_str, max_limit):
    """Kiểm tra chuỗi nhập vào có phải số nguyên trong [1, max_limit] không."""
    cleaned = raw_str.strip()
    if not cleaned.isdigit():
        return None
    val = int(cleaned)
    if 1 <= val <= max_limit:
        return val
    return None


def print_main_menu():
    print("===== VINAMILK BÌNH DƯƠNG - XẾP PALLET =====")
    print("1. Số cách xếp một dãy kệ")
    print("2. Số lời gọi của bản không nhớ")
    print("3. Liệt kê các cách xếp")
    print("4. Đo bản không nhớ và bản lru_cache")
    print("5. Thoát")


def handle_count_ways():
    raw_n = input("Chiều dài dãy kệ (m): ")
    n = parse_positive_int(raw_n, 1000)
    if n is None:
        print("Lỗi: Chiều dài phải là số nguyên từ 1 đến 1000 mét.")
        return

    if n <= 400:
        result = ways_cached(n)
        method_label = "lru_cache"
    else:
        result = ways_loop(n)
        method_label = "vòng lặp"

    result_str = str(result)
    if len(result_str) > 30:
        display_val = f"số có {len(result_str)} chữ số"
    else:
        display_val = result_str

    print(f"Dãy {n} m có {display_val} cách xếp (tính bằng {method_label}).")


def handle_count_calls():
    raw_n = input("Chiều dài dãy kệ (m): ")
    n = parse_positive_int(raw_n, 30)
    if n is None:
        print("Lỗi: Chiều dài phải là số nguyên từ 1 đến 30 mét.")
        return

    calls = count_calls(n)
    print(f"Dãy {n} m cần {calls} lời gọi hàm.")


def handle_list_layouts():
    raw_n = input("Chiều dài dãy kệ (m): ")
    n = parse_positive_int(raw_n, 8)
    if n is None:
        print("Lỗi: Chiều dài phải là số nguyên từ 1 đến 8 mét.")
        return

    all_layouts = layouts(n)
    print(f"Dãy {n} m có {len(all_layouts)} cách xếp:")
    for idx, plan in enumerate(all_layouts, start=1):
        plan_str = "-".join(str(p) for p in plan)
        print(f"  {idx}. {plan_str}")


def handle_benchmark():
    print("n | không nhớ (ms) | lru_cache (ms)")
    for n in (20, 24, 28):
        t0 = time.perf_counter()
        ways_naive(n)
        naive_ms = (time.perf_counter() - t0) * 1000

        ways_cached.cache_clear()
        t0 = time.perf_counter()
        ways_cached(n)
        cached_ms = (time.perf_counter() - t0) * 1000

        print(f"{n} | {naive_ms:.1f} | {cached_ms:.3f}")


def main():
    while True:
        print_main_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            handle_count_ways()
        elif choice == "2":
            handle_count_calls()
        elif choice == "3":
            handle_list_layouts()
        elif choice == "4":
            handle_benchmark()
        elif choice == "5":
            print("Đã thoát chương trình.")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()