"""Module xử lý nghiệp vụ Nhật ký quẹt thẻ - Viettel Tower."""

import timeit


# --- HÀM CÓ SẴN ---
def make_logs():
    """Trả về bản sao 8 lượt quẹt mẫu từ 07:50 đến 13:30."""
    return [
        ["VT1024", 470],   # 07:50
        ["VT2048", 485],   # 08:05
        ["VT1024", 510],   # 08:30
        ["VT3001", 535],   # 08:55
        ["VT2048", 550],   # 09:10
        ["VT1024", 720],   # 12:00
        ["VT3001", 725],   # 12:05
        ["VT4096", 810],   # 13:30
    ]


def make_big_logs(n):
    """Tạo nhật ký giả lập gồm n lượt quẹt xếp tăng dần theo thời gian."""
    cards = ["VT1024", "VT2048", "VT3001", "VT4096", "VT5120"]
    logs = []
    for i in range(n):
        card = cards[i % len(cards)]
        minutes = (i * 1440) // n
        logs.append([card, minutes])
    return logs


# --- HÀM TIỆN ÍCH & NGHIỆP VỤ ---
def format_minutes(minutes):
    """Chuyển đổi số phút từ 00:00 sang chuỗi định dạng HH:MM."""
    hour = minutes // 60
    minute = minutes % 60
    return f"{hour:02d}:{minute:02d}"


def parse_time(time_str):
    """Kiểm tra định dạng HH:MM (00:00 - 23:59) và trả về tổng số phút, hoặc None nếu sai."""
    if not isinstance(time_str, str):
        return None
    text = time_str.strip()
    if len(text) != 5 or text[2] != ":":
        return None

    hh_part = text[:2]
    mm_part = text[3:]
    if not (hh_part.isdigit() and mm_part.isdigit()):
        return None

    hour = int(hh_part)
    minute = int(mm_part)
    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        return None

    return hour * 60 + minute


def is_valid_card(card_id):
    """Kiểm tra mã thẻ hợp lệ: gồm 'VT' và đúng 4 chữ số."""
    if not isinstance(card_id, str):
        return False
    text = card_id.strip().upper()
    return len(text) == 6 and text.startswith("VT") and text[2:].isdigit()


def get_recent_logs(logs, k):
    """Trả về danh sách tối đa k lượt quẹt gần nhất (mới nhất đứng trước)."""
    if isinstance(k, bool) or not isinstance(k, int) or k <= 0:
        return None

    total = len(logs)
    limit = k if k < total else total
    recent = []
    for idx in range(total - 1, total - 1 - limit, -1):
        recent.append(logs[idx])
    return recent


def add_log(logs, card_id, time_str):
    """Thêm lượt quẹt mới vào cuối nhật ký sau khi kiểm tra hợp lệ.

    Trả về tuple (ok: bool, message: str).
    """
    if not is_valid_card(card_id):
        return False, "Lỗi: Mã thẻ phải gồm VT và 4 chữ số"

    minutes = parse_time(time_str)
    if minutes is None:
        return False, "Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59"

    if logs and minutes < logs[-1][1]:
        last_time = format_minutes(logs[-1][1])
        return False, f"Lỗi: Giờ quẹt không được sớm hơn lượt trước ({last_time})"

    clean_card = card_id.strip().upper()
    logs.append([clean_card, minutes])
    return True, f"Đã ghi lượt quẹt: {format_minutes(minutes)} | {clean_card}"


def count_card_logs(logs, card_id):
    """Đếm số lượt quẹt của một mã thẻ.

    Trả về tuple (ok: bool, result_or_error: int | str).
    """
    if not is_valid_card(card_id):
        return False, "Lỗi: Mã thẻ phải gồm VT và 4 chữ số"

    target = card_id.strip().upper()
    count = 0
    for entry in logs:
        if entry[0] == target:
            count += 1
    return True, count


def busiest_hour(logs):
    """Tìm khung giờ có nhiều lượt quẹt nhất với bộ nhớ phụ O(1).

    Bằng nhau ưu tiên khung giờ sớm hơn. Trả về (None, 0) nếu nhật ký rỗng.
    """
    if not logs:
        return None, 0

    hour_counts = [0] * 24
    for entry in logs:
        hour_counts[entry[1] // 60] += 1

    max_hour = 0
    max_count = hour_counts[0]
    for hour in range(1, 24):
        if hour_counts[hour] > max_count:
            max_count = hour_counts[hour]
            max_hour = hour

    return max_hour, max_count


def benchmark(sizes=(20000, 40000, 80000), loops=20):
    """Đo thời gian thực thi (ms) của hai thao tác tra cứu trên dữ liệu giả lập."""
    results = []
    prev_card_ms = None
    prev_hour_ms = None

    for n in sizes:
        sample_logs = make_big_logs(n)

        t_card = timeit.timeit(
            lambda: count_card_logs(sample_logs, "VT1024"),
            number=loops,
        )
        card_ms = (t_card / loops) * 1000

        t_hour = timeit.timeit(
            lambda: busiest_hour(sample_logs),
            number=loops,
        )
        hour_ms = (t_hour / loops) * 1000

        card_ratio = (card_ms / prev_card_ms) if prev_card_ms else None
        hour_ratio = (hour_ms / prev_hour_ms) if prev_hour_ms else None

        results.append(
            {
                "n": n,
                "card_ms": card_ms,
                "card_ratio": card_ratio,
                "hour_ms": hour_ms,
                "hour_ratio": hour_ratio,
            }
        )

        prev_card_ms = card_ms
        prev_hour_ms = hour_ms

    return results