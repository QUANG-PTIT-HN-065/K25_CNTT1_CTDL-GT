from functools import lru_cache


def ways_naive(n):
    """Tính số cách xếp dãy kệ dài n mét bằng đệ quy thuần túy (không vòng lặp)."""
    if n <= 2:
        return n
    return ways_naive(n - 1) + ways_naive(n - 2)


@lru_cache(maxsize=None)
def ways_cached(n):
    """Tính số cách xếp dãy kệ dài n mét bằng đệ quy có nhớ (lru_cache)."""
    if n <= 2:
        return n
    return ways_cached(n - 1) + ways_cached(n - 2)


def ways_loop(n):
    """Tính số cách xếp dãy kệ dài n mét bằng vòng lặp (O(n) thời gian, O(1) bộ nhớ)."""
    if n <= 2:
        return n
    prev_two, prev_one = 1, 2
    for _ in range(3, n + 1):
        prev_two, prev_one = prev_one, prev_two + prev_one
    return prev_one


def count_calls(n):
    """Tính số lời gọi hàm của ways_naive(n) bằng đệ quy (không chạy ways_naive)."""
    if n <= 2:
        return 1
    return 1 + count_calls(n - 1) + count_calls(n - 2)


def layouts(n):
    """Liệt kê tất cả các cách xếp dãy kệ dài n mét (pallet 1m đứng trước pallet 2m)."""
    if n == 0:
        return [[]]
    if n == 1:
        return [[1]]
    if n == 2:
        return [[1, 1], [2]]

    # Nhánh bắt đầu bằng pallet 1m trước, sau đó đến nhánh bắt đầu bằng pallet 2m
    with_one = [[1] + rest for rest in layouts(n - 1)]
    with_two = [[2] + rest for rest in layouts(n - 2)]
    return with_one + with_two