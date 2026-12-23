"""Hướng C (14/12): "giáo viên" YOLOv8n tìm tờ tiền, CHỈ dùng để gắn hộp (nhãn vị trí) cho khung tự quay.

Vì sao: mạng phân loại bị cảnh nền đánh lừa (NHAT_KY 14/12, 06:40). Hướng C = bộ tìm tờ L8 (chạy trên FPGA) cắt sát tờ rồi mới
phân loại. Muốn L8 và bộ phân loại học được trên camera của nhóm thì khung tự quay cần HỘP quanh tờ – 53 nghìn khung không gắn tay
được. Giáo viên YOLOv8n (học trên các bộ công khai CÓ HỘP: monhauvd, blindtrix; KHÔNG dùng hoang1910 vì là bộ test) gắn hộp tự động;
người xem lại bằng ảnh soát. YOLO không chạy trên thiết bị, chỉ là công cụ gắn nhãn (ghi rõ trong báo cáo).

Cài (một lần):  pip install ultralytics
Chạy (trong class2_money/):
    python model/du_lieu/tim_to_yolo.py --tao              # dựng bộ dữ liệu YOLO một lớp "tờ" ở data/class2_money/yolo_to/
    python model/du_lieu/tim_to_yolo.py --hoc              # học YOLOv8n (CPU, imgsz 320, 30 epoch; khoảng 2–3 giờ trên laptop)
    python model/du_lieu/tim_to_yolo.py --gan-nhan         # gắn hộp cho mọi khung trong data/class2_money/frames/ -> hop_giao_vien.csv
    python model/du_lieu/tim_to_yolo.py --xem              # ảnh soát model/out/giao_vien_XX.jpg (khung val/test tự quay + hộp)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse
import csv
import random

import cv2
import numpy as np

import config
import prepare_public
import prepare_single

YDIR = config.DATA_DIR / "yolo_to"
RUN_DIR = config.DATA_DIR / "yolo_runs"
BEST = RUN_DIR / "giao_vien" / "weights" / "best.pt"
FRAMES = config.DATA_DIR / "frames"
OUT_CSV = FRAMES / "hop_giao_vien.csv"
NGUON = ("monhauvd", "blindtrix")          # có hộp; hoang1910 là bộ test nên không dùng


def build():
    rng = random.Random(2027)
    n = {"train": 0, "val": 0}
    for name in NGUON:
        kind, sub, _, _ = prepare_public.SOURCES[name]
        root = prepare_public.RAW / name / sub
        if not root.exists():
            print(f"  ! thiếu {root}, bỏ qua {name}")
            continue
        items = prepare_public.load_yolo(root)
        keys = sorted({it["key"] for it in items})
        val_keys = set(rng.sample(keys, max(1, len(keys) // 10)))   # 10% ảnh gốc làm val (bản tăng cường đi cùng ảnh gốc)
        for i, it in enumerate(items):
            sp = "val" if it["key"] in val_keys else "train"
            if not it["label_file"].exists():
                continue
            lines = []
            for ln in it["label_file"].read_text().splitlines():
                p = ln.split()
                if len(p) == 5:
                    lines.append("0 " + " ".join(p[1:]))           # một lớp: "tờ"
            stem = f"{name}_{i:05d}"
            (YDIR / "images" / sp).mkdir(parents=True, exist_ok=True)
            (YDIR / "labels" / sp).mkdir(parents=True, exist_ok=True)
            dst = YDIR / "images" / sp / (stem + it["path"].suffix.lower())
            if not dst.exists():
                dst.symlink_to(it["path"].resolve())
            (YDIR / "labels" / sp / (stem + ".txt")).write_text("\n".join(lines) + ("\n" if lines else ""))
            n[sp] += 1
    (YDIR / "data.yaml").write_text(f"path: {YDIR}\ntrain: images/train\nval: images/val\nnames:\n  0: to\n")
    print(f"✓ Bộ YOLO một lớp ở {YDIR}: train {n['train']} ảnh, val {n['val']} ảnh. Tiếp theo: --hoc")


def train(epochs, imgsz):
    from ultralytics import YOLO
    model = YOLO("yolov8n.pt")                       # khởi tạo từ bản học sẵn COCO (tải tự động lần đầu)
    model.train(data=str(YDIR / "data.yaml"), epochs=epochs, imgsz=imgsz, batch=32, device="cpu", workers=4,
                project=str(RUN_DIR), name="giao_vien", exist_ok=True, seed=2027, verbose=False, plots=True)
    print(f"✓ Giáo viên: {BEST}. Tiếp theo: --gan-nhan")


def frame_dirs():
    return sorted(p for p in FRAMES.iterdir() if p.is_dir())


def label(conf_min):
    from ultralytics import YOLO
    model = YOLO(str(BEST))
    rows, stat = [], {"tien": [0, 0], "nen": [0, 0]}
    for vdir in frame_dirs():
        files = sorted(vdir.glob("*.jpg"))
        is_bg = prepare_single.parse_video(vdir.name)[0] == config.BG
        blank = set()
        f = vdir / "khong_co_to.txt"
        if f.exists():
            blank = {ln.strip() for ln in f.read_text(encoding="utf-8").splitlines() if ln.strip()}
        for i in range(0, len(files), 64):
            batch = files[i:i + 64]
            for path, r in zip(batch, model.predict([str(p) for p in batch], imgsz=256, conf=conf_min, verbose=False,
                                                    device="cpu")):
                b = r.boxes
                has = len(b) > 0
                key = "nen" if (is_bg or path.name in blank) else "tien"
                stat[key][0] += 1
                stat[key][1] += int(has)
                if has:
                    j = int(b.conf.argmax())
                    x0, y0, x1, y1 = (float(v) for v in b.xyxy[j])
                    rows.append((path.name, vdir.name, f"{x0:.1f}", f"{y0:.1f}", f"{x1:.1f}", f"{y1:.1f}",
                                 f"{float(b.conf[j]):.3f}", len(b)))
        print(f"  {vdir.name}: {len(files)} khung")
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["file", "video", "x0", "y0", "x1", "y1", "conf", "so_hop"])
        w.writerows(rows)
    t, n = stat["tien"], stat["nen"]
    print(f"✓ {OUT_CSV}: khung có tiền tìm được hộp {t[1]}/{t[0]} ({100 * t[1] / max(t[0], 1):.1f}%); "
          f"khung nền bị báo có hộp {n[1]}/{n[0]} ({100 * n[1] / max(n[0], 1):.1f}%). Tiếp theo: --xem")


def sheet(n_per=60, seed=0):
    rows = {r["file"]: r for r in csv.DictReader(open(OUT_CSV, encoding="utf-8"))}
    split = {}
    for r in csv.DictReader(open(config.DATA_DIR / "split.csv", encoding="utf-8")):
        split[r["video"]] = r.get("split", "")
    rng = random.Random(seed)
    pool = []
    for vdir in frame_dirs():
        if split.get(vdir.name, "train") in ("val", "test"):
            files = sorted(vdir.glob("*.jpg"))
            pool += rng.sample(files, min(4, len(files)))
    rng.shuffle(pool)
    config.OUT_DIR.mkdir(parents=True, exist_ok=True)
    for s in range(0, min(len(pool), 4 * n_per), n_per):
        tiles = []
        for p in pool[s:s + n_per]:
            im = cv2.resize(cv2.imread(str(p)), (160, 160))
            r = rows.get(p.name)
            if r:
                k = 160 / 256
                cv2.rectangle(im, (int(float(r["x0"]) * k), int(float(r["y0"]) * k)),
                              (int(float(r["x1"]) * k), int(float(r["y1"]) * k)), (0, 255, 0), 2)
                txt = f"{float(r['conf']):.2f}"
            else:
                txt = "khong hop"
            cv2.rectangle(im, (0, 0), (159, 13), (0, 0, 0), -1)
            cv2.putText(im, f"{p.parent.name.split('_thang')[0]} {txt}", (2, 10), cv2.FONT_HERSHEY_SIMPLEX, 0.32,
                        (255, 255, 255), 1)
            tiles.append(np.pad(im, ((1, 1), (1, 1), (0, 0)), constant_values=255))
        while len(tiles) % 10:
            tiles.append(np.full_like(tiles[0], 255))
        out = config.OUT_DIR / f"giao_vien_{s // n_per + 1:02d}.jpg"
        cv2.imwrite(str(out), np.concatenate([np.concatenate(tiles[i:i + 10], 1) for i in range(0, len(tiles), 10)], 0),
                    [cv2.IMWRITE_JPEG_QUALITY, 88])
        print(f"Ảnh soát: {out.relative_to(config.CLASS_ROOT)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tao", action="store_true")
    ap.add_argument("--hoc", action="store_true")
    ap.add_argument("--gan-nhan", action="store_true")
    ap.add_argument("--xem", action="store_true")
    ap.add_argument("--epochs", type=int, default=30)
    ap.add_argument("--imgsz", type=int, default=320)
    ap.add_argument("--conf", type=float, default=0.25)
    a = ap.parse_args()
    if a.tao:
        build()
    if a.hoc:
        train(a.epochs, a.imgsz)
    if a.gan_nhan:
        label(a.conf)
    if a.xem:
        sheet()
    if not (a.tao or a.hoc or a.gan_nhan or a.xem):
        ap.print_help()


if __name__ == "__main__":
    main()
