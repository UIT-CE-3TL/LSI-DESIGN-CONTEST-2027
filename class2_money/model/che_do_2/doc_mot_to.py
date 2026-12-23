"""Hướng C, bước 3.2d: chấm CHẾ ĐỘ 1 trọn chuỗi trên video tự quay – khung -> bộ tìm tờ L8 -> cắt sát tờ -> phân loại.

So sánh ba cách trên cùng các khung (tờ t04 khu b01 = val; tờ t05–t06 khu b02 = test):
    thang   : phân loại thẳng ô vuông giữa (cách cũ, ví dụ M16_64c_ck3_s2)
    chuoi   : L8 tìm tờ (tờ lớn nhất) -> cắt từ khung 256x256 -> bộ phân loại học trên ảnh cắt; L8 không thấy tờ -> "nền" (im lặng)
    hop_gv  : như chuoi nhưng cắt theo hộp giáo viên YOLO (trần trên của phần phân loại khi tìm tờ hoàn hảo)

Chạy (trong class2_money/):
    python model/che_do_2/doc_mot_to.py --finder L8_96g_tq --clf M16_64c_cat --thang M16_64c_ck3_s2
    python model/che_do_2/doc_mot_to.py ... --split val
Ghi docs/ket_qua/doc_mot_to_<split>.md (bảng theo điều kiện quay: đúng %, đọc ra mệnh giá khác %, khung nền đúng %; rủi ro/độ phủ ở ngưỡng T
của từng bộ phân loại).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse
import csv
import re

import numpy as np
from PIL import Image

import config
import doc_tong
import finder
import golden_int
import prepare_public as pp
import prepare_single
import preprocess
import evaluate

FRAME_RE = re.compile(r"^(?P<video>.+)_(?P<idx>\d{6})$")
FRAMES = config.DATA_DIR / "frames"


def frames_of(split, step):
    splits = {r["video"].strip(): r["split"].strip() for r in prepare_single.read_csv(config.DATA_DIR / "split.csv")}
    out = []
    for vdir in sorted(p for p in FRAMES.iterdir() if p.is_dir()):
        if splits.get(vdir.name) != split:
            continue
        label, _, _, cond = prepare_single.parse_video(vdir.name)
        blank = {ln.strip() for ln in (vdir / "khong_co_to.txt").read_text(encoding="utf-8").splitlines()} \
            if (vdir / "khong_co_to.txt").exists() else set()
        dropped = {ln.strip() for ln in (vdir / "bo_khung.txt").read_text(encoding="utf-8").splitlines()} \
            if (vdir / "bo_khung.txt").exists() else set()
        files = [f for f in sorted(vdir.glob("*.jpg")) if FRAME_RE.match(f.stem) and f.name not in dropped][::step]
        for f in files:
            out.append((f, config.BG if (label == config.BG or f.name in blank) else label, cond))
    return out


def teacher_boxes():
    f = FRAMES / "hop_giao_vien.csv"
    return {r["file"]: tuple(float(r[k]) for k in ("x0", "y0", "x1", "y1"))
            for r in csv.DictReader(open(f, encoding="utf-8"))} if f.exists() else {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--finder", default="L8_96g_tq")
    ap.add_argument("--clf", required=True, help="bộ phân loại học trên ảnh cắt (nguồn cat/single)")
    ap.add_argument("--thang", default=None, help="bộ phân loại cũ để so (phân loại thẳng ô vuông giữa)")
    ap.add_argument("--int", action="store_true", help="golden số nguyên cho mọi mạng (= FPGA)")
    ap.add_argument("--split", default="test", choices=["val", "test"])
    ap.add_argument("--buoc", type=int, default=2, help="chấm 1 khung mỗi BUOC khung")
    a = ap.parse_args()

    items = frames_of(a.split, a.buoc)
    y = np.array([it[1] for it in items])
    cond = np.array([it[2] for it in items])
    print(f"{len(items)} khung tự quay ({a.split}), 1/{a.buoc} khung")
    imgs256 = [np.asarray(Image.open(it[0]).convert("RGB")) for it in items]
    full96 = np.stack([preprocess.to_store(im) for im in imgs256])

    # ---- bộ tìm tờ + hệ số cạnh hiệu chuẩn trên val của bộ nhiều tờ (như doc_tong) ----
    va = finder.load_multi("val")
    k_side = doc_tong.calibrate(va, doc_tong.finder_maps(a.finder, va["images"], a.int))
    maps = doc_tong.finder_maps(a.finder, full96, a.int)
    hop = teacher_boxes()

    results = {}
    for name in ("chuoi", "hop_gv", "thang"):
        run = a.thang if name == "thang" else a.clf
        if run is None:
            continue
        clf, img_size, gray = doc_tong.load_classifier(run, a.int)
        crops, has = [], np.zeros(len(items), bool)
        for i, im in enumerate(imgs256):
            s = im.shape[0] / finder.SIZE
            if name == "thang":
                crops.append(preprocess.to_net(full96[i], img_size, gray))
                has[i] = True
                continue
            if name == "chuoi":
                dets = finder.detect(maps[i])
                if not dets:
                    continue
                cx, cy, side = max(dets, key=lambda d: d[2])          # tờ lớn nhất (chế độ 1: một tờ)
                sq = pp.crop_square(im, cx * s, cy * s, pp.CROP_MARGIN * k_side * side * s)
            else:
                b = hop.get(items[i][0].name)
                if b is None:
                    continue
                x0, y0, x1, y1 = b
                sq = pp.crop_square(im, (x0 + x1) / 2, (y0 + y1) / 2, pp.CROP_MARGIN * max(x1 - x0, y1 - y0))
            crops.append(preprocess.to_net(pp.to96(sq), img_size, gray))
            has[i] = True
        cls = np.zeros(len(items), np.int64)
        margin = np.full(len(items), np.inf)                     # không thấy tờ -> "nền" chắc chắn (im lặng)
        if crops:
            logits = np.concatenate([clf(np.stack(crops[j:j + 512])) for j in range(0, len(crops), 512)])
            c, m = golden_int.top2(logits)
            cls[has], margin[has] = c, m
        T = evaluate.load_thresholds(run)[0]["T"]
        results[name] = (cls, margin, T, has)

    lines = [f"# Chế độ 1 trọn chuỗi trên video tự quay ({a.split})", "",
             f"> Tự sinh bởi `python model/che_do_2/doc_mot_to.py --finder {a.finder} --clf {a.clf}"
             f"{' --thang ' + a.thang if a.thang else ''}{' --int' if a.int else ''} --split {a.split}`; "
             f"{len(items)} khung (1/{a.buoc}); hệ số cạnh L8 {k_side:.2f}. "
             "Rủi ro = tỉ lệ đọc SAI mệnh giá trong các khung có tiền được đọc (lớp ≠ nền, margin ≥ T).", "",
             "| Cách | Điều kiện | Số khung | Đúng % | Đọc ra mệnh giá khác % (khung có tiền) | Khung nền đúng % | "
             "Độ phủ % ở T | Rủi ro % ở T | Thấy tờ % (khung có tiền) |", "|---|---|---|---|---|---|---|---|---|"]
    for name, (cls, margin, T, has) in results.items():
        for cd in sorted(set(cond.tolist())) + ["(tất cả)"]:
            k = np.ones(len(y), bool) if cd == "(tất cả)" else (cond == cd)
            money, bg = k & (y > 0), k & (y == 0)
            read = money & (cls > 0) & (margin >= T)
            lines.append(
                f"| {name} | {cd} | {int(k.sum())} | **{100 * (cls[k] == y[k]).mean():.1f}** | "
                f"{100 * ((cls[money] != y[money]) & (cls[money] > 0)).mean() if money.any() else 0:.1f} | "
                + (f"{100 * (cls[bg] == 0).mean():.1f}" if bg.any() else "–") + " | "
                + f"{100 * read.sum() / max(money.sum(), 1):.1f} | "
                + f"{100 * (cls[read] != y[read]).mean() if read.any() else 0:.1f} | "
                + f"{100 * has[money].mean() if money.any() else 0:.1f} |")
    doc = config.DOC_KQ / f"doc_mot_to_{a.split}.md"
    doc.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[4:]))
    print(f"✓ Đã ghi {doc.relative_to(config.CLASS_ROOT)}")


if __name__ == "__main__":
    main()
