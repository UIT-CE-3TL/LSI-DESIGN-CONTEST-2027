"""Nhãn của Class 2: từ hộp bao (bounding box) sang tâm xe, rồi sang lưới ô.

Định dạng dữ liệu trung gian (một file .npz cho mỗi nguồn, ví dụ data/class2/coco.npz):
    images  uint8  (N, S, S, 3)   ảnh vuông RGB, S = config.STORE_SIZE
    objects float32 (M, 6)        mỗi xe một dòng: [chỉ số ảnh, cx, cy, w, h, lớp]
                                  cx, cy, w, h tính bằng điểm ảnh của ảnh vuông S x S; lớp theo config.CLASSES
    view    int8   (N,)           góc camera: 0 trên cao, 1 ngang tầm mắt
    group   str    (N,)           nhóm ảnh (cùng video/camera/ảnh gốc) – chia train/val/test theo nhóm
    source  str                   tên nguồn

Mọi script chuẩn bị dữ liệu (prepare_coco.py, prepare_boxes.py, make_synthetic.py) đều ghi đúng định dạng này,
nên phần huấn luyện không cần biết dữ liệu đến từ đâu.
"""

import numpy as np

import config
import preprocess


def class_index(name):
    """Tên lớp ở bộ dữ liệu nguồn -> chỉ số lớp của mình (1..4), hoặc None nếu bỏ qua."""
    key = str(name).strip().lower().replace("_", " ").replace("-", " ")
    mapped = config.CLASS_MAP.get(key)
    return config.CLASSES.index(mapped) if mapped else None


def tile_and_resize(img, boxes, store_size=config.STORE_SIZE, tile=None):
    """Cắt một ảnh gốc thành các ô vuông và thu về store_size x store_size.

    tile=None: ô vuông cạnh bằng cạnh ngắn của ảnh, phủ hết chiều dài (preprocess.square_tiles).
    tile=N:    lưới ô vuông cạnh N điểm ảnh gốc (preprocess.grid_tiles), cho ảnh chụp rất cao có xe nhỏ.
    img: RGB uint8 (H, W, 3); boxes: list (cx, cy, w, h, lớp) theo điểm ảnh của ảnh gốc.
    Xe được giữ cho ô vuông nào chứa TÂM của nó. Trả về list (ảnh vuông, mảng (k, 5))."""
    h, w = img.shape[:2]
    out = []
    boxes = np.asarray(boxes, dtype=np.float32).reshape(-1, 5)
    tiles = preprocess.square_tiles(w, h) if tile is None else preprocess.grid_tiles(w, h, tile)
    for x0, y0, s in tiles:
        k = store_size / s
        inside = ((boxes[:, 0] >= x0) & (boxes[:, 0] < x0 + s) &
                  (boxes[:, 1] >= y0) & (boxes[:, 1] < y0 + s))
        b = boxes[inside].copy()
        b[:, 0] = (b[:, 0] - x0) * k
        b[:, 1] = (b[:, 1] - y0) * k
        b[:, 2:4] *= k
        tile = preprocess.resize(np.ascontiguousarray(img[y0:y0 + s, x0:x0 + s]), store_size)
        out.append((tile, b))
    return out


def save_source(path, name, images, objects, view, group):
    """Ghi một nguồn dữ liệu theo định dạng trung gian ở đầu file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, images=np.asarray(images, dtype=np.uint8),
                        objects=np.asarray(objects, dtype=np.float32).reshape(-1, 6),
                        view=np.asarray(view, dtype=np.int8), group=np.asarray(group, dtype=str),
                        source=np.asarray(name))


def centers_to_grid(objs, img_size, stride=config.STRIDE, min_px=config.MIN_OBJ_PX):
    """Tâm xe của MỘT ảnh -> nhãn lưới (G, G) int64.

    objs: mảng (k, 5) [cx, cy, w, h, lớp] theo điểm ảnh của ảnh vào mạng (img_size x img_size).
    - Ô chứa tâm xe nhận chỉ số lớp của xe; các ô còn lại là 0 (nền).
    - Hai xe rơi vào cùng một ô: giữ xe có hộp lớn hơn (đếm số lần trùng để báo cáo).
    - Xe quá nhỏ (cạnh lớn nhất < min_px): ô đó nhận IGNORE (loss bỏ qua, mạng đoán gì cũng không phạt).
    Trả về (lưới, số xe hợp lệ, số lần trùng ô)."""
    g = img_size // stride
    grid = np.zeros((g, g), dtype=np.int64)
    n_valid = n_collide = 0
    order = np.argsort(-(objs[:, 2] * objs[:, 3])) if len(objs) else []
    for i in order:                                     # xe lớn trước -> xe nhỏ cùng ô bị tính là trùng
        cx, cy, w, h, c = objs[i]
        gx, gy = int(cx // stride), int(cy // stride)
        if not (0 <= gx < g and 0 <= gy < g):
            continue
        if max(w, h) < min_px:
            if grid[gy, gx] == 0:
                grid[gy, gx] = config.IGNORE
            continue
        if grid[gy, gx] > 0:
            n_collide += 1
            continue
        grid[gy, gx] = int(c)
        n_valid += 1
    return grid, n_valid, n_collide


def split_objects(objs, min_px=config.MIN_OBJ_PX):
    """Tách xe hợp lệ và xe quá nhỏ (dùng khi đánh giá: dự đoán trùng xe quá nhỏ không tính là sai)."""
    big = np.maximum(objs[:, 2], objs[:, 3]) >= min_px
    return objs[big], objs[~big]
