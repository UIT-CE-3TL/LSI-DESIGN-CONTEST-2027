"""Chạy mô hình trên ảnh thật (một file hoặc cả thư mục), vẽ chấm vị trí xe và số xe mỗi loại.

Chạy:
    python model/predict_image.py --run F8_96g anh.jpg            # mô hình float
    python model/predict_image.py --run F8_96g --int thu_muc/     # mô hình số nguyên (giống FPGA)
    python model/predict_image.py --run F8_96g --roi 200,0,720 anh.jpg   # chỉ xét vùng vuông x0,y0,cạnh

Ảnh được xử lý ĐÚNG như trên Pi (preprocess.prepare_input): cắt vùng quan sát vuông (mặc định ô vuông ở giữa),
thu về cạnh 96/128, đổi sang xám. Ảnh kết quả ghi vào model/out/<tên ảnh>_<run>.png (không commit).
"""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import config
import postprocess
import preprocess

EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
COLORS = {1: (255, 64, 64), 2: (255, 210, 0), 3: (0, 160, 255), 4: (60, 220, 90)}   # ô tô, xe máy, buýt, tải


def draw(frame, roi, dets, counts, img_size, label):
    """Vẽ lên khung gốc: khung vùng quan sát, chấm tại tâm mỗi xe, dòng đếm ở góc trên."""
    im = Image.fromarray(frame)
    d = ImageDraw.Draw(im)
    x0, y0, s = roi
    k = s / img_size * config.STRIDE                    # 1 ô lưới = k điểm ảnh của khung gốc
    d.rectangle([x0, y0, x0 + s - 1, y0 + s - 1], outline=(255, 255, 255), width=2)
    r = max(3, int(k * 0.35))
    for c, cx, cy in dets:
        px, py = x0 + cx * k, y0 + cy * k
        d.ellipse([px - r, py - r, px + r, py + r], fill=COLORS[int(c)], outline=(0, 0, 0))
    text = "  ".join(f"{config.CLASSES[c]}: {counts[c]}" for c in range(1, config.NUM_CLASSES))
    d.rectangle([0, 0, im.width, 18], fill=(0, 0, 0))
    d.text((4, 3), f"{label} | {text}", fill=(255, 255, 255))
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path", help="file ảnh hoặc thư mục ảnh")
    ap.add_argument("--run", required=True)
    ap.add_argument("--int", action="store_true", help="dùng golden model số nguyên")
    ap.add_argument("--roi", default=None, help="vùng quan sát vuông 'x0,y0,cạnh' theo điểm ảnh khung gốc")
    ap.add_argument("--merge", action="store_true", help="gộp các ô cùng lớp kề nhau thành một xe")
    a = ap.parse_args()

    target = Path(a.path)
    files = sorted(p for p in target.rglob("*") if p.suffix.lower() in EXTS) if target.is_dir() else [target]
    roi = tuple(int(v) for v in a.roi.split(",")) if a.roi else None
    if a.int:
        import golden_int
        qfile = config.export_dir_for(a.run) / "qparams.npz"
        meta, layers = golden_int.load_meta(qfile), golden_int.load_qparams(qfile)
        size, gray = meta["img"], meta["gray"]
        predict = lambda x: golden_int.class_maps(x[None], layers, gray)[0]
    else:
        import torch
        import evaluate
        model, ck = evaluate.load_model(a.run)
        size, gray = ck["img"], ck["gray"]

        def predict(x):
            t = torch.from_numpy(np.ascontiguousarray(x[None] if x.ndim == 2 else x.transpose(2, 0, 1)))
            with torch.no_grad():
                return postprocess.argmax_map(model(t[None].float() / 256.0)[0].numpy())

    config.OUT_DIR.mkdir(parents=True, exist_ok=True)
    label = f"{a.run} ({'int' if a.int else 'float'})"
    for f in files:
        frame = np.asarray(Image.open(f).convert("RGB"))
        x, used_roi = preprocess.prepare_input(frame, size, gray, roi)
        dets = postprocess.detect(predict(x), a.merge)
        counts = postprocess.count(dets, config.NUM_CLASSES)
        out = config.OUT_DIR / f"{f.stem}_{a.run}{'_int' if a.int else ''}.png"
        draw(frame, used_roi, dets, counts, size, label).save(out)
        summary = ", ".join(f"{config.CLASS_VI[c]} {counts[c]}" for c in range(1, config.NUM_CLASSES))
        print(f"{f.name}: {summary}  -> {out.relative_to(config.CLASS_ROOT).as_posix()}")


if __name__ == "__main__":
    main()
