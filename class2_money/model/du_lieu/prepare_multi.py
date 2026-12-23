"""Chế độ 2 (nhiều tờ): chuyển ảnh có khung bao của 2 bộ Roboflow công khai thành dữ liệu cho bộ tìm tờ L8.

Chạy (trong class2_money/):   python model/du_lieu/prepare_multi.py

Đầu ra: data/class2_money/multi/<bộ>.npz
    images (N, 96, 96, 3) uint8   cả khung (ô vuông), thu về 96x96 – đầu vào của bộ tìm tờ
    boxes  (M, 6) float32         mỗi tờ một dòng [chỉ số ảnh, cx, cy, w, h, lớp] theo điểm ảnh của ảnh 96x96
    path   (N,) str               đường dẫn ảnh gốc (để cắt từng tờ ở độ phân giải cao khi chấm cả chuỗi chế độ 2)
    roi    (N, 3) float32         ô vuông đã cắt trong ảnh gốc (x0, y0, cạnh) – đổi tọa độ 96 -> ảnh gốc
    group, split (N,) str         CÙNG cách gom nhóm và chia tập với prepare_public.py, nên một ảnh nằm ở val/test
                                  của bộ tìm tờ thì các tờ cắt từ nó cũng nằm ở val/test của bộ phân loại.

Nhãn có sẵn trong bộ Roboflow là khung bao cả tờ. Không biết phần nào bị tờ khác che: coi cả khung là "thân tờ".
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import json

import numpy as np

import config
import prepare_public as pp

MULTI_DIR = config.DATA_DIR / "multi"
SIZE = 96


def convert(name):
    kind, sub, default_split, _ = pp.SOURCES[name]
    root = pp.RAW / name / sub
    if kind != "yolo" or not root.exists():
        print(f"[{name}] bỏ qua")
        return
    items = pp.load_yolo(root)
    names = pp.rf_names(root)
    imgs, boxes, paths, rois, hashes, keys = [], [], [], [], [], []
    for it in items:                                  # cùng thứ tự, cùng điều kiện với prepare_public.convert
        img = pp.read_rgb(it["path"])
        if img is None or not it["label_file"].exists():
            continue
        hsh = pp.dhash(img)
        if default_split != "test" and pp.same_as_test(hsh):
            continue
        h, w = img.shape[:2]
        k = len(hashes)
        hashes.append(hsh)
        keys.append(it["key"])
        side = max(h, w)                              # ảnh Roboflow đã vuông 640x640; ảnh khác thì đệm phản chiếu
        cx, cy = w / 2, h / 2
        sq = pp.crop_square(img, cx, cy, side)
        x0, y0 = cx - side / 2, cy - side / 2
        s = SIZE / side
        imgs.append(pp.to96(sq))
        paths.append(str(it["path"].relative_to(config.DATA_DIR)))
        rois.append((x0, y0, side))
        for c, bx0, by0, bx1, by1 in pp.read_yolo_boxes(it["label_file"], w, h):
            k_cls = pp.denom_class(names[c]) if c < len(names) else None
            if k_cls is None:
                continue
            boxes.append((k, ((bx0 + bx1) / 2 - x0) * s, ((by0 + by1) / 2 - y0) * s, (bx1 - bx0) * s, (by1 - by0) * s, k_cls))
    groups = pp.group_items(hashes, keys)
    split = [pp.split_of(name, int(g), default_split) for g in groups]
    MULTI_DIR.mkdir(parents=True, exist_ok=True)
    out = MULTI_DIR / f"{name}.npz"
    b = np.array(boxes, dtype=np.float32).reshape(-1, 6)
    np.savez(out, images=np.stack(imgs), boxes=b, path=np.array(paths), roi=np.array(rois, dtype=np.float32),
             group=np.array([f"{name}_g{g:05d}" for g in groups]), split=np.array(split))
    n_per = np.bincount(b[:, 0].astype(int), minlength=len(imgs))
    print(f"[{name}] {len(imgs)} ảnh, {len(b)} tờ -> {out.relative_to(config.DATA_DIR)}")
    for sp in ("train", "val", "test"):
        m = np.array(split) == sp
        if m.any():
            hist = np.bincount(np.minimum(n_per[m], 6), minlength=7)
            print(f"   {sp:5s} {int(m.sum()):5d} ảnh; số ảnh có 1/2/3/4/5/6+ tờ: {hist[1:].tolist()}")


def load(names=("monhauvd", "hoang1910", "blindtrix", "single")):
    """Gộp các bộ nhiều tờ. Trả về dict mảng; boxes đã đổi chỉ số ảnh sang chỉ số trong bộ gộp.
    "single" = khung tự quay + hộp giáo viên YOLO (prepare_hop.py), chỉ có khi đã chạy bước đó."""
    parts, off = [], 0
    for n in names:
        f = MULTI_DIR / f"{n}.npz"
        if not f.exists():
            continue
        d = dict(np.load(f))
        d["boxes"] = d["boxes"].copy()
        d["boxes"][:, 0] += off
        d["source"] = np.full(len(d["images"]), n)
        off += len(d["images"])
        parts.append(d)
    if not parts:
        raise FileNotFoundError(f"Chưa có dữ liệu nhiều tờ trong {MULTI_DIR}. Chạy: python model/du_lieu/prepare_multi.py")
    return {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}


def main():
    for n in ("monhauvd", "hoang1910", "blindtrix"):
        convert(n)
    (MULTI_DIR / "README.json").write_text(json.dumps({"size": SIZE, "classes": config.CLASSES}, ensure_ascii=False))


if __name__ == "__main__":
    main()
