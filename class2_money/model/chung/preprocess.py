"""Tiền xử lý ảnh dùng chung cho huấn luyện, đánh giá và chương trình trên Raspberry Pi.

Pi và Python phải xử lý ảnh GIỐNG HỆT nhau, nếu không ảnh gửi sang
FPGA sẽ khác ảnh mà mô hình đã học. Vì vậy cả hai cùng import file này. Chỉ dùng NumPy và Pillow.

Đường đi của một khung hình (cả lúc chuẩn bị dữ liệu lẫn trên Pi):
    khung camera (H, W, 3)  --cắt ô vuông giữa-->  (s, s, 3)  --thu về STORE_SIZE (96)-->  --thu về IMG_SIZE (64)-->
Lúc huấn luyện, bước cuối được thay bằng "cắt ngẫu nhiên + xoay + ... rồi thu về 64" (data.py).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import numpy as np
from PIL import Image

import config


def to_gray(rgb):
    """RGB uint8 (..., H, W, 3) -> ảnh xám uint8 bằng số nguyên: Y = (77 R + 150 G + 29 B) >> 8."""
    rgb = rgb.astype(np.uint32)
    y = (77 * rgb[..., 0] + 150 * rgb[..., 1] + 29 * rgb[..., 2]) >> 8
    return y.astype(np.uint8)


def resize(img, size):
    """Thu/phóng ảnh vuông uint8 về size x size bằng nội suy song tuyến (bilinear) của Pillow."""
    if img.shape[0] == size and img.shape[1] == size:
        return img
    return np.asarray(Image.fromarray(img).resize((size, size), Image.BILINEAR), dtype=np.uint8)


def crop_center_square(frame, roi=None):
    """Cắt vùng vuông từ khung (H, W, 3). roi = (x0, y0, cạnh); None -> ô vuông giữa khung.
    Trả về (ảnh vuông, roi) để vẽ ngược lại lên khung gốc."""
    h, w = frame.shape[:2]
    if roi is None:
        s = min(w, h)
        roi = ((w - s) // 2, (h - s) // 2, s)
    x0, y0, s = roi
    return np.ascontiguousarray(frame[y0:y0 + s, x0:x0 + s]), roi


def to_store(frame_rgb, roi=None):
    """Khung RGB bất kỳ -> ảnh vuông STORE_SIZE x STORE_SIZE uint8 (đúng dạng lưu trong .npz)."""
    sq, _ = crop_center_square(frame_rgb, roi)
    return resize(sq, config.STORE_SIZE)


def to_net(store_img, img_size, gray):
    """Ảnh lưu (STORE_SIZE, STORE_SIZE, 3) -> ảnh vào mạng uint8: (S, S, 3) màu hoặc (S, S) xám."""
    small = resize(store_img, img_size)
    return to_gray(small) if gray else small


def prepare_input(frame_rgb, img_size, gray, roi=None):
    """Khung hình RGB -> ảnh đưa vào mạng (uint8). Trả về (ảnh, roi). Pi gọi đúng hàm này."""
    sq, roi = crop_center_square(frame_rgb, roi)
    return to_net(resize(sq, config.STORE_SIZE), img_size, gray), roi
