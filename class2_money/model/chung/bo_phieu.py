"""Bỏ phiếu nhiều lần nhìn: quyết định KHI NÀO thiết bị được nói, và nói gì.

Dùng chung cho chương trình trên Pi (pi/money_reader.py) và cho phần chấm điểm (evaluate.py mô phỏng lại đúng
thuật toán này trên chuỗi khung của từng video). Chỉ dùng thư viện chuẩn.

Nguyên tắc: đọc sai nguy hiểm hơn không đọc.
  - Một lần nhìn là "chắc" khi lớp ≠ nền và margin (logit nhất − nhì, đơn vị số thực) ≥ T.
  - Chỉ nói mệnh giá c khi trong N lần nhìn gần nhất có ít nhất K lần "chắc" và cùng là c.
  - Đã nói c rồi thì KHÔNG nói lại c cho tới khi tờ rời khung (thấy nền LEAVE lần liên tiếp).
    Nếu kết quả chắc chắn đổi sang mệnh giá khác (đủ K/N) thì nói mệnh giá mới.
  - Có tiền trước camera (không phải nền) quá UNSURE lần mà chưa quyết được thì nói "chưa rõ, đưa lại gần" một lần.

Ví dụ:
    bp = BoPhieu(T=2.0, K=5, N=7)
    for lop, margin in ket_qua_tung_khung:
        su_kien = bp.cap_nhat(lop, margin)      # None, ("doc", lớp) hoặc ("chua_ro", None)

Ngưỡng theo lớp (20/12, kiem_tra_an_toan.py --theo-lop): T có thể là dict {lớp: ngưỡng}. Lớp nào không có trong dict
dùng ngưỡng của khóa 0 (ngưỡng chung). Ví dụ bp = BoPhieu(T={0: 2.0, 5: 3.5}, K=4, N=7): đọc ra 20.000 cần margin ≥ 3,5.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

from collections import deque

import config


class BoPhieu:
    def __init__(self, T=config.MARGIN_T, K=config.VOTE_K, N=config.VOTE_N, leave=config.LEAVE_FRAMES,
                 unsure=config.UNSURE_FRAMES):
        if not 1 <= K <= N:
            raise ValueError("cần 1 <= K <= N")
        self.T, self.K, self.N, self.leave, self.unsure = T, K, N, leave, unsure
        self.reset()

    def nguong(self, lop):
        """Ngưỡng margin để một lần nhìn ra lớp `lop` được tính là "chắc"."""
        if isinstance(self.T, dict):
            return self.T.get(lop, self.T[0])
        return self.T

    def reset(self):
        self.window = deque(maxlen=self.N)  # mỗi phần tử: lớp nếu "chắc", -1 nếu không chắc, 0 nếu nền
        self.spoken = None                  # mệnh giá vừa đọc (để không đọc lặp)
        self.bg_run = 0                     # số lần thấy nền liên tiếp
        self.money_run = 0                  # số lần thấy "có gì đó" liên tiếp mà chưa quyết
        self.said_unsure = False

    def cap_nhat(self, lop, margin):
        """Nhận kết quả một lần nhìn. Trả về None, ("doc", lớp) hoặc ("chua_ro", None)."""
        lop = int(lop)
        if lop == config.BG:
            vote = 0
        else:
            vote = lop if margin >= self.nguong(lop) else -1
        self.window.append(vote)

        if vote == 0:                       # nền: đếm để biết tờ đã rời khung chưa
            self.bg_run += 1
            if self.bg_run >= self.leave:      # tờ đã rời khung: quên hết phiếu của tờ cũ
                self.spoken, self.money_run, self.said_unsure = None, 0, False
                self.window.clear()
            return None
        self.bg_run = 0

        counts = {}
        for v in self.window:
            if v > 0:
                counts[v] = counts.get(v, 0) + 1
        best = max(counts, key=counts.get) if counts else None
        if best is not None and counts[best] >= self.K:
            self.money_run = 0
            if best != self.spoken:
                self.spoken = best
                return ("doc", best)
            return None

        if self.spoken is None:
            self.money_run += 1
            if self.money_run >= self.unsure and not self.said_unsure:
                self.said_unsure = True
                return ("chua_ro", None)
        return None


def mo_phong(chuoi, **tham_so):
    """Chạy bỏ phiếu trên một chuỗi (lớp, margin) theo thời gian. Trả về list (chỉ số khung, sự kiện, lớp)."""
    bp = BoPhieu(**tham_so)
    out = []
    for i, (lop, margin) in enumerate(chuoi):
        ev = bp.cap_nhat(lop, margin)
        if ev:
            out.append((i, ev[0], ev[1]))
    return out
