"""Tạo bộ dữ liệu GIẢ (ảnh đường và xe vẽ bằng hình chữ nhật) để chạy thử toàn bộ pipeline trong vài phút,
trước khi có dữ liệu thật. Kết quả trên dữ liệu giả KHÔNG nói gì về độ chính xác thật; nó chỉ chứng minh
code chạy đúng từ đầu đến cuối (đổi nhãn, huấn luyện, đánh giá, lượng tử hóa, golden, xuất .mem).

Chạy:  python model/make_synthetic.py [--n 2000]      -> data/class2/synthetic.npz
       (kèm 10 ảnh PNG 640x320 ở data/class2/synthetic_png/ để thử chương trình Pi và predict_image.py)

Mỗi loại xe có hình dạng riêng để mạng phân biệt được:
    ô tô    hình chữ nhật vừa, màu ngẫu nhiên, có dải kính tối
    xe máy  hình nhỏ, tối, có chấm sáng (người lái)
    xe buýt hình dài, có dãy cửa sổ
    xe tải  hình dài vừa, đầu xe khác màu thùng xe
Góc "trên cao": xe cùng cỡ; góc "ngang tầm mắt": xe ở gần (phía dưới ảnh) to hơn xe ở xa.
"""

import argparse

import numpy as np

import config
import labels

BASE = {1: (12, 7), 2: (7, 4), 3: (26, 9), 4: (20, 9)}      # (dài, rộng) điểm ảnh ở ảnh 128


def draw_vehicle(img, cls, cx, cy, length, width, horizontal, rng):
    w, h = (length, width) if horizontal else (width, length)
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    x1, y1 = x0 + max(int(round(w)), 2), y0 + max(int(round(h)), 2)
    s = img.shape[0]
    xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x1, s), min(y1, s)
    if xa >= xb or ya >= yb:
        return
    body = rng.integers(40, 230, 3)
    if cls == 2:
        body = rng.integers(10, 60, 3)
    img[ya:yb, xa:xb] = body
    if cls == 1:                                            # dải kính
        if horizontal:
            k = xa + (xb - xa) // 3
            img[ya:yb, k:k + max(1, (xb - xa) // 6)] = 25
        else:
            k = ya + (yb - ya) // 3
            img[k:k + max(1, (yb - ya) // 6), xa:xb] = 25
    elif cls == 2:                                          # người lái
        img[(ya + yb) // 2, (xa + xb) // 2] = 230
    elif cls == 3:                                          # cửa sổ
        if horizontal:
            img[ya + 1:yb - 1, xa:xb:3] = 30
        else:
            img[ya:yb:3, xa + 1:xb - 1] = 30
    elif cls == 4:                                          # đầu xe khác màu
        cab = 255 - body
        if horizontal:
            img[ya:yb, xa:xa + max(2, (xb - xa) // 4)] = cab
        else:
            img[ya:ya + max(2, (yb - ya) // 4), xa:xb] = cab


def make_image(rng, view, s=config.STORE_SIZE):
    img = np.full((s, s, 3), rng.integers(70, 120), dtype=np.float32)
    img += rng.normal(0, 6, img.shape)
    horizontal_road = rng.random() < 0.5
    for k in range(1, 4):                                   # vạch kẻ đường
        p = k * s // 4
        if horizontal_road:
            img[p, ::6] = 210
        else:
            img[::6, p] = 210
    img = np.clip(img, 0, 255).astype(np.uint8)
    objs, boxes = [], []
    for _ in range(rng.integers(3, 16)):
        cls = int(rng.choice([1, 1, 1, 2, 2, 2, 2, 3, 4]))
        cx, cy = rng.uniform(4, s - 4), rng.uniform(4, s - 4)
        scale = rng.uniform(0.8, 1.3) if view == 0 else 0.4 + 1.3 * cy / s
        length, width = BASE[cls][0] * scale, BASE[cls][1] * scale
        horizontal = horizontal_road if view == 0 else True
        w, h = (length, width) if horizontal else (width, length)
        box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
        if any(not (box[2] < b[0] - 1 or box[0] > b[2] + 1 or box[3] < b[1] - 1 or box[1] > b[3] + 1)
               for b in boxes):
            continue                                        # bỏ xe chồng lên xe khác
        boxes.append(box)
        draw_vehicle(img, cls, cx, cy, length, width, horizontal, rng)
        objs.append((cx, cy, w, h, cls))
    return img, objs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=2000, help="số ảnh")
    ap.add_argument("--seed", type=int, default=config.SEED)
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    images, objects, view, group = [], [], [], []
    for i in range(a.n):
        v = i % 2
        img, objs = make_image(rng, v)
        images.append(img)
        objects += [(i, *o) for o in objs]
        view.append(v)
        group.append(f"video{i // 20:03d}")                # 20 ảnh liên tiếp coi như cùng một video
    out = config.DATA_DIR / "synthetic.npz"
    labels.save_source(out, "synthetic", images, objects, view, group)
    png = config.DATA_DIR / "synthetic_png"
    png.mkdir(parents=True, exist_ok=True)
    from PIL import Image
    for k in range(min(10, a.n // 2)):                     # ghép 2 ảnh cạnh nhau thành khung 2:1
        Image.fromarray(np.concatenate([images[2 * k], images[2 * k + 1]], 1)).resize((640, 320)).save(
            png / f"khung{k:02d}.png")
    print(f"✓ Đã ghi {out} : {a.n} ảnh, {len(objects)} xe; ảnh mẫu ở {png}")


if __name__ == "__main__":
    main()
