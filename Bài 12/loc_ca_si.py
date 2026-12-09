class Node:
    def __init__(self, value):
        self.value = value
        self.next = None


class ArtistPlaylist:
    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def _normalize_artist(self, artist):
        return artist.strip().title()

    def _extract_artist(self, song_str):
        return song_str.split(" - ")[2]

    def add_song(self, code, title, artist):
        clean_code = code.strip().upper()
        clean_title = title.strip()
        clean_artist = self._normalize_artist(artist)

        song_str = f"{clean_code} - {clean_title} - {clean_artist}"
        new_node = Node(song_str)

        if self.tail is None:
            # Danh sách đang trống: cả head và tail đều trỏ vào node mới
            self.head = new_node
            self.tail = new_node
        else:
            # Nối node mới vào sau tail hiện tại và cập nhật tail
            self.tail.next = new_node # type: ignore
            self.tail = new_node

        self.size += 1
        return f"Đã thêm: {song_str}"

    def count_by_artist(self, artist):
        target_artist = self._normalize_artist(artist)
        count = 0
        curr = self.head

        while curr is not None:
            if self._extract_artist(curr.value) == target_artist:
                count += 1
            curr = curr.next

        return count

    def remove_by_artist(self, artist):
        target_artist = self._normalize_artist(artist)
        removed_count = 0

        # Bước 1: Gỡ toàn bộ các bài của ca sĩ nằm liên tiếp ở đầu danh sách
        while self.head is not None and self._extract_artist(self.head.value) == target_artist:
            self.head = self.head.next
            self.size -= 1
            removed_count += 1

        # Nếu danh sách rỗng (ban đầu đã rỗng hoặc vừa xóa sạch toàn bộ bài)
        if self.head is None:
            self.tail = None
            if removed_count == 0:
                return f"Không có bài nào của {target_artist}."
            return f"Đã bỏ {removed_count} bài của {target_artist}."

        # Bước 2: Duyệt từ node head đầu tiên được giữ lại để gỡ các node ở giữa/cuối
        curr = self.head
        while curr.next is not None:
            if self._extract_artist(curr.next.value) == target_artist:
                # Bắc cầu qua node bị xóa; không bước curr để kiểm tra tiếp node liền sau
                curr.next = curr.next.next
                self.size -= 1
                removed_count += 1
            else:
                curr = curr.next

        # Bước 3: Cập nhật lại tail là node cuối cùng còn lại trong danh sách
        self.tail = curr

        if removed_count == 0:
            return f"Không có bài nào của {target_artist}."
        return f"Đã bỏ {removed_count} bài của {target_artist}."

    def to_lines(self):
        if self.head is None:
            return ["Danh sách phát đang trống."]

        lines = []
        curr = self.head
        index = 1
        while curr is not None:
            lines.append(f"{index}. {curr.value}")
            curr = curr.next
            index += 1

        return lines


if __name__ == "__main__":
    pl = ArtistPlaylist()
    print(pl.add_song(" zm001 ", " Bình minh trên phố ", " hoàng lan "))
    print(pl.add_song("zm002", "Mưa đêm", "HOÀNG LAN"))
    print(pl.add_song("zm003", "Đường về nhà", "minh khôi"))
    print(pl.add_song("zm004", "Phố cũ", "Hoàng Lan"))
    print(pl.add_song("zm005", "Gió qua thềm", "thu an"))
    print(pl.add_song("zm006", "Ngày nắng", "Thu An"))

    print("Số bài của Hoàng Lan:", pl.count_by_artist("hoàng lan"))
    print(pl.remove_by_artist("  HOÀNG LAN  "))
    for line in pl.to_lines():
        print(line)

    print(pl.remove_by_artist("Hoàng Lan"))
    print(pl.remove_by_artist("Thu An"))
    print(f"Số bài: {pl.size} | bài cuối: {pl.tail.value}") # type: ignore

    print(pl.add_song("ZM007", "Đêm thành phố", "Minh Khôi"))
    print(pl.remove_by_artist("Minh Khôi"))
    for line in pl.to_lines():
        print(line)