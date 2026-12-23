"""Ảnh GHÉP nhiều tờ cho bộ tìm tờ L8 (chế độ 2) – chỉ dùng để HUẤN LUYỆN, không bao giờ dùng để chấm.

Chạy (trong class2_money/):   python model/du_lieu/make_composite.py [--n 3000]
Đầu ra: data/class2_money/multi/composite.npz (cùng định dạng với prepare_multi.py; tất cả split = train).

Cách ghép: lấy một ảnh nền thật (ảnh nhãn "nền" của các bộ công khai, tập train), dán 1–5 tờ cắt từ ảnh nhiều tờ
của tập train (theo khung bao), mỗi tờ phóng/thu ngẫu nhiên, xoay 0/90/180/270 độ, đặt ngẫu nhiên, cho phép đè lên
nhau một phần (≤ 25% diện tích tờ bị che). Khung bao của tờ dán chính là nhãn. Ảnh có 1–2 tờ: một nửa số ảnh dán tờ
LỚN (cạnh dài 55–94 điểm ảnh), giống tờ cầm sát camera.
Vì sao cần: dữ liệu thật nhiều tờ ít (khoảng 1.000 ảnh train) và chủ yếu là tờ xếp thẳng hàng trên bàn; ảnh ghép
cho thêm nền lạ, số tờ, cỡ tờ và vị trí đa dạng hơn. Ảnh thật vẫn là nguồn chính và là thứ duy nhất dùng để chấm.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse

import numpy as np

import config
import data
import prepare_multi

SIZE = prepare_multi.SIZE


def note_crops(d):
    """Cắt các tờ từ ảnh 96x96 tập train theo khung bao. Trả về list (ảnh tờ, lớp)."""
    out = []
    for i, cx, cy, w, h, c in d["boxes"]:
        if d["split"][int(i)] != "train" or min(w, h) < 6:
            continue
        x0, y0 = int(max(0, round(cx - w / 2))), int(max(0, round(cy - h / 2)))
        x1, y1 = int(min(SIZE, round(cx + w / 2))), int(min(SIZE, round(cy + h / 2)))
        if x1 - x0 >= 6 and y1 - y0 >= 6:
            out.append((d["images"][int(i)][y0:y1, x0:x1].copy(), int(c)))
    return out


def main():
    import cv2
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=3000)
    ap.add_argument("--seed", type=int, default=config.SEED)
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    d = prepare_multi.load(("monhauvd",))
    crops = note_crops(d)
    ds = data.load_sources([s for s in data.available_sources() if s.startswith("pub_") and s != "pub_hoang1910"])
    bg_idx = np.nonzero((ds["label"] == config.BG) & (ds["split"] == "train"))[0]
    print(f"{len(crops)} tờ cắt từ ảnh train, {len(bg_idx)} ảnh nền train")
    images, boxes = [], []
    for n in range(a.n):
        canvas = cv2.resize(ds["images"][rng.choice(bg_idx)], (SIZE, SIZE)).astype(np.uint8)
        placed = []
        k_notes = int(rng.integers(1, 6))
        big = k_notes <= 2 and rng.random() < 0.5         # 12/12: thêm tờ LỚN (cầm sát camera), bộ tìm tờ hay tách đôi tờ lớn
        for _ in range(k_notes):
            img, c = crops[rng.integers(len(crops))]
            for _ in range(int(rng.integers(4))):
                img = np.rot90(img)
            h, w = img.shape[:2]
            if big:
                s = rng.uniform(55, 94) / max(h, w)         # cạnh dài 55–94 điểm ảnh trên khung 96
                w2, h2 = int(np.clip(w * s, 10, 94)), int(np.clip(h * s, 10, 94))
            else:
                s = rng.uniform(0.8, 1.8)
                w2, h2 = int(np.clip(w * s, 10, 70)), int(np.clip(h * s, 10, 70))
            img = cv2.resize(np.ascontiguousarray(img), (w2, h2))
            for _ in range(20):                               # thử vài vị trí, bỏ nếu bị che quá 25%
                x0, y0 = int(rng.integers(0, SIZE - w2 + 1)), int(rng.integers(0, SIZE - h2 + 1))
                ok = True
                for px, py, pw, ph in placed:
                    ix = max(0, min(x0 + w2, px + pw) - max(x0, px))
                    iy = max(0, min(y0 + h2, py + ph) - max(y0, py))
                    if ix * iy > 0.25 * min(w2 * h2, pw * ph):
                        ok = False
                        break
                if ok:
                    canvas[y0:y0 + h2, x0:x0 + w2] = img
                    placed.append((x0, y0, w2, h2))
                    boxes.append((n, x0 + w2 / 2, y0 + h2 / 2, w2, h2, c))
                    break
        images.append(canvas)
    out = prepare_multi.MULTI_DIR / "composite.npz"
    np.savez(out, images=np.stack(images), boxes=np.array(boxes, np.float32), path=np.full(a.n, "composite"),
             roi=np.zeros((a.n, 3), np.float32), group=np.array([f"comp{i}" for i in range(a.n)]),
             split=np.full(a.n, "train"))
    print(f"✓ {a.n} ảnh ghép, {len(boxes)} tờ -> {out.relative_to(config.DATA_DIR)}")
    sheet = np.concatenate([np.concatenate(images[r * 8:(r + 1) * 8], 1) for r in range(4)], 0)
    config.OUT_DIR.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(config.OUT_DIR / "composite_mau.jpg"), cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR))
    print(f"Ảnh xem thử: {(config.OUT_DIR / 'composite_mau.jpg').relative_to(config.CLASS_ROOT)}")


if __name__ == "__main__":
    main()
