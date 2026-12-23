"""Chạy bộ phân loại trên ảnh thật (một ảnh, nhiều ảnh, hoặc cả thư mục), in mệnh giá + margin, vẽ kết quả.

Chạy (trong class2_money/):
    python model/danh_gia/predict_image.py --run M8_64c anh_tien.jpg              # mô hình float
    python model/danh_gia/predict_image.py --run M8_64c --int ~/anh_tien/         # golden số nguyên (= FPGA), cả thư mục

Ảnh đi qua ĐÚNG bước tiền xử lý của Pi (preprocess.prepare_input: cắt ô vuông giữa, thu về 96 rồi 64).
Ảnh đã vẽ (khung gốc + ô vuông đưa vào mạng + kết quả) ghi vào model/out/. "chắc" = lớp khác nền và margin >= T
(T lấy từ export_<run>/nguong.json nếu có).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import config
import evaluate
import golden_int
import preprocess


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--run", required=True)
    ap.add_argument("--int", action="store_true", help="dùng golden số nguyên")
    a = ap.parse_args()
    files = []
    for p in map(Path, a.paths):
        p = p.expanduser()
        files += sorted(f for f in p.rglob("*") if f.suffix.lower() in {".jpg", ".jpeg", ".png", ".bmp"}) if p.is_dir() else [p]
    if a.int:
        qfile = config.export_dir_for(a.run) / "qparams.npz"
        meta, layers = golden_int.load_meta(qfile), golden_int.load_qparams(qfile)
        img, gray = meta["img"], meta["gray"]
        scale = golden_int.logit_scale(layers)
        run_logits = lambda x: golden_int.predict(x, layers, gray)[2] / scale
    else:
        import torch
        import data
        model, ck = evaluate.load_model(a.run)
        img, gray = ck["img"], ck["gray"]

        def run_logits(x):
            with torch.no_grad():
                return model(torch.stack([data.to_tensor(v, gray) for v in x])).double().numpy()
    thr, _ = evaluate.load_thresholds(a.run)
    config.OUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"{'ảnh':30s} {'dự đoán':>9s} {'margin':>7s}  ghi chú")
    for f in files:
        frame = np.asarray(Image.open(f).convert("RGB"))
        x, roi = preprocess.prepare_input(frame, img, gray)
        cls, margin = golden_int.top2(run_logits(x[None]))
        c, m = int(cls[0]), float(margin[0])
        sure = c != config.BG and m >= thr["T"]
        note = "nền (im lặng)" if c == config.BG else ("chắc" if sure else f"không chắc (< T = {thr['T']:.2f})")
        print(f"{f.name[:30]:30s} {config.CLASS_VI[c]:>9s} {m:7.2f}  {note}")
        im = Image.fromarray(frame)
        d = ImageDraw.Draw(im)
        x0, y0, s = roi
        d.rectangle([x0, y0, x0 + s - 1, y0 + s - 1], outline=(255, 255, 255), width=max(2, s // 150))
        d.rectangle([0, 0, im.width, 22], fill=(0, 0, 0))
        d.text((6, 4), f"{config.CLASS_VI[c]}  margin {m:.2f}  {note}", fill=(0, 255, 0) if sure else (255, 200, 0))
        im.save(config.OUT_DIR / f"{f.stem}_ketqua.png")
    print(f"✓ Ảnh đã vẽ trong {config.OUT_DIR}")


if __name__ == "__main__":
    main()
