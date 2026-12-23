"""Xếp sản phẩm theo giá ở Điện Máy Xanh bằng ba thuật toán, đếm phép so sánh và đo thời gian."""
import random
import timeit

ALGORITHMS = ["selection", "bubble", "insertion"]


def make_products():
    """Có sẵn. Dữ liệu mẫu: list [mã, tên, giá (nghìn đồng)] theo thứ tự nhập."""
    return [["DMX104", "Nồi cơm điện", 1290], ["DMX101", "Quạt đứng", 690], ["DMX107", "Máy xay sinh tố", 890],
            ["DMX102", "Bàn ủi hơi nước", 690], ["DMX110", "Lò vi sóng", 2190]]


def comes_before(product_a, product_b):
    """Trả True nếu product_a phải đứng trước product_b (giá tăng dần, cùng giá thì mã tăng dần)."""
    if product_a[2] != product_b[2]:
        return product_a[2] < product_b[2]
    return product_a[0].upper() < product_b[0].upper()


def add_product(products, code, name, price_text):
    """Thêm sản phẩm; mã DMX + 3 chữ số, không trùng; giá nguyên từ 10 đến 100000; trả mã."""
    normalized_code = str(code).strip().upper()
    if (
        len(normalized_code) != 6
        or not normalized_code.startswith("DMX")
        or not normalized_code[3:].isascii()
        or not normalized_code[3:].isdigit()
    ):
        raise ValueError("Mã phải có dạng DMX và 3 chữ số")

    if any(item[0].upper() == normalized_code for item in products):
        raise ValueError(f"Mã đã có: {normalized_code}")

    cleaned_name = str(name).strip()
    if not cleaned_name:
        raise ValueError("Tên sản phẩm không được để trống")

    price_str = str(price_text).strip()
    try:
        price = int(price_str)
    except ValueError:
        raise ValueError("Giá phải là số nguyên từ 10 đến 100000")
    if price < 10 or price > 100000:
        raise ValueError("Giá phải là số nguyên từ 10 đến 100000")

    products.append([normalized_code, cleaned_name, price])
    return normalized_code


def sort_products(products, algorithm):
    """(list MỚI xếp giá tăng dần, số phép so sánh hai sản phẩm) theo thuật toán đã chọn; không sửa products."""
    if algorithm not in ALGORITHMS:
        raise ValueError("Thuật toán phải là selection, bubble hoặc insertion")

    # Sao chép sâu để không làm thay đổi danh sách gốc
    items = [item[:] for item in products]
    total = len(items)
    if total == 0:
        return [], 0

    comparisons = 0

    if algorithm == "selection":
        for i in range(total - 1):
            min_index = i
            for j in range(i + 1, total):
                comparisons += 1
                if comes_before(items[j], items[min_index]):
                    min_index = j
            if min_index != i:
                items[i], items[min_index] = items[min_index], items[i]

    elif algorithm == "bubble":
        for i in range(total - 1):
            swapped = False
            for j in range(total - 1 - i):
                comparisons += 1
                if comes_before(items[j + 1], items[j]):
                    items[j], items[j + 1] = items[j + 1], items[j]
                    swapped = True
            # Dừng sớm nếu cả lượt không có hoán đổi nào
            if not swapped:
                break

    elif algorithm == "insertion":
        for i in range(1, total):
            current = items[i]
            j = i - 1
            while j >= 0:
                comparisons += 1
                if comes_before(current, items[j]):
                    items[j + 1] = items[j]
                    j -= 1
                else:
                    break
            items[j + 1] = current

    return items, comparisons


def bench(sizes):
    """Mỗi n trong sizes một dòng (n, ms selection, ms bubble, ms insertion): xếp n sản phẩm ngẫu nhiên (hạt giống 5), mỗi cách 1 lần."""
    rng = random.Random(5)
    results = []
    for n in sizes:
        # Dựng dữ liệu ngẫu nhiên trước khi bấm giờ
        dataset = [[f"DMX{idx % 1000:03d}", f"San pham {idx}", rng.randint(10, 100000)] for idx in range(n)]
        row = [n]
        for alg in ALGORITHMS:
            elapsed_ms = timeit.timeit(lambda a=alg, data=dataset: sort_products(data, a), number=1) * 1000
            row.append(elapsed_ms)
        results.append(tuple(row))
    return results