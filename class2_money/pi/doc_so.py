"""Đổi số tiền thành câu đọc tiếng Việt, và ghép câu cho chế độ 1 / chế độ 2.

Chạy riêng để tự kiểm tra:   python3 pi/doc_so.py
Chỉ dùng thư viện chuẩn (chạy trên Pi không cần gì thêm).

Quy tắc đọc số (giọng phổ thông):
    21 -> "hai mươi mốt", 25 -> "hai mươi lăm", 15 -> "mười lăm", 24 -> "hai mươi tư", 14 -> "mười bốn",
    105 -> "một trăm lẻ năm", 110 -> "một trăm mười", 10 -> "mười", 1_200_000 -> "một triệu hai trăm nghìn".
Mỗi từ là một file âm thanh ghi sẵn (am_thanh.py): "hai mươi mốt" = hai.wav + muoi.wav + mot_sac.wav ...
"""

DIGITS = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín"]


def doc_ba_so(n, day_du):
    """Đọc số 0..999. day_du=True: nhóm không đứng đầu nên đọc đủ "không trăm", "lẻ" (ví dụ 1.005.000)."""
    tram, chuc, dv = n // 100, (n // 10) % 10, n % 10
    words = []
    if tram or day_du:
        words += [DIGITS[tram], "trăm"]
    if chuc == 0:
        if dv and (tram or day_du):
            words.append("lẻ")
    elif chuc == 1:
        words.append("mười")
    else:
        words += [DIGITS[chuc], "mươi"]
    if dv:
        if dv == 1 and chuc >= 2:
            words.append("mốt")
        elif dv == 5 and chuc >= 1:
            words.append("lăm")
        elif dv == 4 and chuc >= 2:
            words.append("tư")
        else:
            words.append(DIGITS[dv])
    return words


def doc_so(n):
    """Số nguyên >= 0 -> list từ. Ví dụ 110000 -> ['một', 'trăm', 'mười', 'nghìn']."""
    if n == 0:
        return ["không"]
    groups = []
    while n:
        groups.append(n % 1000)
        n //= 1000
    units = ["", "nghìn", "triệu", "tỷ"]
    words = []
    for i in range(len(groups) - 1, -1, -1):
        g = groups[i]
        if g == 0:
            continue
        words += doc_ba_so(g, day_du=bool(words))
        if units[i]:
            words.append(units[i])
    return words


def cau_mot_to(menh_gia):
    """Chế độ 1: 20000 -> 'hai mươi nghìn đồng'."""
    return doc_so(menh_gia) + ["đồng"]


def cau_nhieu_to(menh_gia_list):
    """Chế độ 2: [50000, 50000, 10000] -> 'hai tờ năm mươi nghìn, một tờ mười nghìn, tổng một trăm mười nghìn đồng'.
    Mệnh giá lớn đọc trước. Dấu phẩy là một "từ" riêng (khoảng lặng ngắn khi phát âm thanh)."""
    words = []
    for d in sorted(set(menh_gia_list), reverse=True):
        words += doc_so(menh_gia_list.count(d)) + ["tờ"] + doc_so(d) + [","]
    return words + ["tổng"] + doc_so(sum(menh_gia_list)) + ["đồng"]


def thanh_chu(words):
    return " ".join(words).replace(" ,", ",")


CASES = [(1000, "một nghìn"), (2000, "hai nghìn"), (5000, "năm nghìn"), (10000, "mười nghìn"),
         (20000, "hai mươi nghìn"), (50000, "năm mươi nghìn"), (100000, "một trăm nghìn"),
         (200000, "hai trăm nghìn"), (500000, "năm trăm nghìn"), (15000, "mười lăm nghìn"),
         (21000, "hai mươi mốt nghìn"), (25000, "hai mươi lăm nghìn"), (24000, "hai mươi tư nghìn"),
         (14000, "mười bốn nghìn"), (11000, "mười một nghìn"), (105000, "một trăm lẻ năm nghìn"),
         (110000, "một trăm mười nghìn"), (115000, "một trăm mười lăm nghìn"), (101000, "một trăm lẻ một nghìn"),
         (1000000, "một triệu"), (1200000, "một triệu hai trăm nghìn"), (1005000, "một triệu không trăm lẻ năm nghìn"),
         (2050000, "hai triệu không trăm năm mươi nghìn"), (1500, "một nghìn năm trăm"), (0, "không"),
         (3, "ba"), (10, "mười"), (2, "hai")]


def main():
    bad = 0
    for n, want in CASES:
        got = thanh_chu(doc_so(n))
        ok = got == want
        bad += not ok
        print(f"{'OK ' if ok else 'SAI'} {n:>9,} -> {got}" + ("" if ok else f"   (cần: {want})"))
    s = thanh_chu(cau_nhieu_to([50000, 50000, 10000]))
    want = "hai tờ năm mươi nghìn, một tờ mười nghìn, tổng một trăm mười nghìn đồng"
    bad += s != want
    print(f"{'OK ' if s == want else 'SAI'} chế độ 2 -> {s}")
    print(f"{'OK ' if thanh_chu(cau_mot_to(20000)) == 'hai mươi nghìn đồng' else 'SAI'} chế độ 1 -> {thanh_chu(cau_mot_to(20000))}")
    print("✓ Tất cả đúng" if bad == 0 else f"✗ {bad} trường hợp sai")
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main()
