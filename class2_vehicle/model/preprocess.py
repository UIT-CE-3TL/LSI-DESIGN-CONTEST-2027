"""Tiền xử lý ảnh dùng chung cho huấn luyện, đánh giá và chương trình trên Raspberry Pi.

Pi và Python phải xử lý ảnh GIỐNG HỆT nhau (cùng cách cắt, cùng cách thu nhỏ, cùng công thức ảnh xám),
nếu không ảnh gửi sang FPGA sẽ khác ảnh mà mô hình đã học. Vì vậy cả hai cùng import file này.
Chỉ dùng NumPy và Pillow (Pi cài sẵn được, không cần PyTorch).
"""

import numpy as np
from PIL import Image


def to_gray(rgb):
    """RGB uint8 (..., H, W, 3) -> ảnh xám uint8 (..., H, W) bằng số nguyên:
        Y = (77 R + 150 G + 29 B) >> 8     (xấp xỉ 0,299 R + 0,587 G + 0,114 B, tổng hệ số = 256)
    Dùng số nguyên để Pi, Python và (nếu cần) FPGA cho cùng một kết quả."""
    rgb = rgb.astype(np.uint32)
    y = (77 * rgb[..., 0] + 150 * rgb[..., 1] + 29 * rgb[..., 2]) >> 8
    return y.astype(np.uint8)


def resize(img, size):
    """Thu/phóng ảnh vuông uint8 về size x size bằng nội suy song tuyến (bilinear) của Pillow."""
    if img.shape[0] == size and img.shape[1] == size:
        return img
    return np.asarray(Image.fromarray(img).resize((size, size), Image.BILINEAR), dtype=np.uint8)


def square_tiles(w, h):
    """Chia một khung hình w x h thành các ô vuông cạnh min(w, h) phủ hết chiều dài.
    Ví dụ khung 16:9 -> 2 ô vuông chồng nhau một phần. Trả về list (x0, y0, cạnh)."""
    s = min(w, h)
    n = int(np.ceil(max(w, h) / s - 1e-9))
    if n <= 1:
        return [((w - s) // 2, (h - s) // 2, s)]
    step = (max(w, h) - s) / (n - 1)
    if w >= h:
        return [(int(round(i * step)), 0, s) for i in range(n)]
    return [(0, int(round(i * step)), s) for i in range(n)]


def grid_tiles(w, h, side):
    """Chia khung w x h thành lưới ô vuông cạnh `side` (điểm ảnh gốc) phủ hết khung, các ô chồng nhau đều.
    Dùng cho ảnh chụp rất cao (drone, camera trên tòa nhà) có xe rất nhỏ: cắt ô nhỏ rồi mới thu về 128,
    để xe không bị thu nhỏ quá mức. Trả về list (x0, y0, cạnh)."""
    side = min(side, w, h)

    def starts(length):
        n = int(np.ceil(length / side - 1e-9))
        if n <= 1:
            return [(length - side) // 2]
        step = (length - side) / (n - 1)
        return [int(round(i * step)) for i in range(n)]
    return [(x, y, side) for y in starts(h) for x in starts(w)]


def crop_roi(frame, roi=None):
    """Cắt vùng quan sát từ khung hình RGB (H, W, 3).
    roi = (x0, y0, cạnh) theo điểm ảnh của khung gốc; None -> ô vuông ở giữa khung.
    Trả về (ảnh vuông, (x0, y0, cạnh)) để vẽ kết quả ngược lại lên khung gốc."""
    h, w = frame.shape[:2]
    if roi is None:
        s = min(w, h)
        roi = ((w - s) // 2, (h - s) // 2, s)
    x0, y0, s = roi
    return frame[y0:y0 + s, x0:x0 + s], roi


def prepare_input(frame_rgb, img_size, gray, roi=None):
    """Khung hình RGB -> ảnh đưa vào mạng (uint8): cắt vùng quan sát, thu nhỏ, đổi sang xám nếu cần.
    Trả về (ảnh (S,S) hoặc (S,S,3), roi)."""
    sq, roi = crop_roi(frame_rgb, roi)
    small = resize(np.ascontiguousarray(sq), img_size)
    return (to_gray(small) if gray else small), roi
