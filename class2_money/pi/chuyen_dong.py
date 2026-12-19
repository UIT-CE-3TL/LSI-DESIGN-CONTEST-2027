"""Phát hiện chuyển động rất nhẹ cho trạng thái CHỜ (CNN không chạy).

Cách làm: thu khung về ảnh xám nhỏ 80x60, so với khung trước; nếu tỉ lệ điểm ảnh thay đổi nhiều (> diff_level)
vượt quá `ty_le` thì coi là có chuyển động lớn (ví dụ tay đưa tiền vào). Chỉ dùng NumPy và Pillow.
"""

import numpy as np
from PIL import Image


class PhatHienChuyenDong:
    def __init__(self, ty_le=0.08, diff_level=25, size=(80, 60)):
        self.ty_le, self.diff_level, self.size, self.prev = ty_le, diff_level, size, None

    def cap_nhat(self, frame_rgb):
        """Trả về (có chuyển động?, tỉ lệ điểm ảnh thay đổi)."""
        small = np.asarray(Image.fromarray(frame_rgb).convert("L").resize(self.size, Image.BILINEAR), dtype=np.int16)
        if self.prev is None:
            self.prev = small
            return False, 0.0
        frac = float((np.abs(small - self.prev) > self.diff_level).mean())
        self.prev = small
        return frac > self.ty_le, frac
