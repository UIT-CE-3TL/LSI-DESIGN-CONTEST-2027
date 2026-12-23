"""Hướng C, bước 3.2c/3.2d: từ khung tự quay + hộp của giáo viên YOLO (frames/hop_giao_vien.csv) tạo HAI bộ dữ liệu:

  data/class2_money/multi/single.npz   cho bộ tìm tờ L8 (cùng dạng prepare_multi.py): CẢ KHUNG thu về 96x96 + hộp tờ.
                                       Lấy 1 khung mỗi --buoc khung (khung liền nhau gần như trùng). Khung có tiền mà giáo viên
                                       KHÔNG tìm được hộp thì bỏ (không biết tờ ở đâu); khung nền giữ, không hộp.
  data/class2_money/cat/single.npz     cho bộ phân loại (cùng cột với single.npz): ô vuông CẮT SÁT TỜ theo hộp (cạnh =
                                       CROP_MARGIN × cạnh dài hộp, như ảnh cắt của các bộ công khai), thu về 96x96.
                                       Khung nền: một ô ngẫu nhiên (cạnh 30–80% khung) – giống chỗ bộ tìm tờ có thể báo nhầm.
                                       Tên nguồn khi học: "cat/single" (nằm trong thư mục con nên không tự lẫn vào "mọi nguồn").

Chạy (trong class2_money/, sau tim_to_yolo.py --gan-nhan):
    python model/du_lieu/prepare_hop.py                    # --conf 0.4 (bỏ hộp giáo viên kém chắc), --canh-min 0.25, --buoc 2

Lọc hộp giáo viên (soát ảnh 14/12): giáo viên hay báo nhầm NHÃN DÁN TỦ LẠNH ở bếp và các vật nhỏ thành "tờ" (hộp nhỏ). Tờ thật
trong khung tự quay luôn chiếm ít nhất khoảng 1/4 cạnh khung, nên bỏ hộp có cạnh dài < --canh-min × cạnh khung.
Rồi:
    python model/che_do_2/finder.py train --tag tq          # L8_96g_tq: học thêm khung tự quay (multi/single.npz tự được gộp)
    python model/huan_luyen/train.py --arch M16 --img 64 --sources pub_anh10010,pub_blindtrix,pub_hoang1910,pub_monhauvd,pub_trongdat102,cat/single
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
import prepare_multi
import prepare_public as pp
import prepare_single
import preprocess

FRAME_RE = re.compile(r"^(?P<video>.+)_(?P<idx>\d{6})$")
FRAMES = config.DATA_DIR / "frames"
CAT_DIR = config.DATA_DIR / "cat"


def read_list(vdir, name):
    f = vdir / name
    return {ln.strip() for ln in f.read_text(encoding="utf-8").splitlines() if ln.strip()} if f.exists() else set()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--conf", type=float, default=0.4, help="bỏ hộp giáo viên có độ tin cậy thấp hơn")
    ap.add_argument("--buoc", type=int, default=2, help="bộ tìm tờ: lấy 1 khung mỗi BUOC khung")
    ap.add_argument("--canh-min", type=float, default=0.25, help="bỏ hộp có cạnh dài < tỉ lệ này × cạnh khung (256)")
    a = ap.parse_args()
    boxes, n_small = {}, 0
    for r in csv.DictReader(open(FRAMES / "hop_giao_vien.csv", encoding="utf-8")):
        if float(r["conf"]) >= a.conf:
            b = tuple(float(r[k]) for k in ("x0", "y0", "x1", "y1"))
            if max(b[2] - b[0], b[3] - b[1]) < a.canh_min * 256:
                n_small += 1
                continue
            boxes[r["file"]] = b
    splits = {r["video"].strip(): r["split"].strip() for r in prepare_single.read_csv(config.DATA_DIR / "split.csv")}
    rng = np.random.default_rng(config.SEED)

    cat = {k: [] for k in ("images", "label", "note", "session", "video", "frame", "cond", "split")}
    mul = {"images": [], "boxes": [], "path": [], "roi": [], "group": [], "split": []}
    n_skip = 0
    for vdir in sorted(p for p in FRAMES.iterdir() if p.is_dir()):
        if vdir.name not in splits:
            continue
        label, note, session, cond = prepare_single.parse_video(vdir.name)
        blank, dropped = read_list(vdir, "khong_co_to.txt"), read_list(vdir, "bo_khung.txt")
        files = sorted(f for f in vdir.glob("*.jpg") if FRAME_RE.match(f.stem) and f.name not in dropped)
        for order, f in enumerate(files):
            lab, nt = (config.BG, "nen_x") if (label == config.BG or f.name in blank) else (label, note)
            img = np.asarray(Image.open(f).convert("RGB"))
            h, w = img.shape[:2]
            b = boxes.get(f.name)
            if lab != config.BG and b is None:
                n_skip += 1
                continue
            # ---- bộ phân loại: ô cắt sát tờ ----
            if lab != config.BG:
                x0, y0, x1, y1 = b
                sq = pp.crop_square(img, (x0 + x1) / 2, (y0 + y1) / 2, pp.CROP_MARGIN * max(x1 - x0, y1 - y0))
            else:
                side = rng.uniform(0.3, 0.8) * min(h, w)
                sq = pp.crop_square(img, rng.uniform(side / 2, w - side / 2), rng.uniform(side / 2, h - side / 2), side)
            for k, v in zip(cat, (pp.to96(sq), lab, nt, session, vdir.name, order, cond, splits[vdir.name])):
                cat[k].append(v)
            # ---- bộ tìm tờ: cả khung + hộp ----
            if order % a.buoc == 0:
                k_img = len(mul["images"])
                s = config.STORE_SIZE / min(h, w)
                mul["images"].append(preprocess.to_store(img))
                if lab != config.BG:
                    x0, y0, x1, y1 = b
                    mul["boxes"].append((k_img, (x0 + x1) / 2 * s, (y0 + y1) / 2 * s, (x1 - x0) * s, (y1 - y0) * s, lab))
                mul["path"].append(str(f))
                mul["roi"].append((0.0, 0.0, float(min(h, w))))
                mul["group"].append(vdir.name)
                mul["split"].append(splits[vdir.name])
        print(f"  {vdir.name}: {len(files)} khung")
    CAT_DIR.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(CAT_DIR / "single.npz", images=np.stack(cat["images"]), label=np.array(cat["label"], np.int64),
                        note=np.array(cat["note"]), session=np.array(cat["session"]), video=np.array(cat["video"]),
                        frame=np.array(cat["frame"], np.int64), cond=np.array(cat["cond"]), split=np.array(cat["split"]))
    prepare_multi.MULTI_DIR.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(prepare_multi.MULTI_DIR / "single.npz", images=np.stack(mul["images"]),
                        boxes=np.array(mul["boxes"], np.float32).reshape(-1, 6), path=np.array(mul["path"]),
                        roi=np.array(mul["roi"], np.float32), group=np.array(mul["group"]), split=np.array(mul["split"]))
    lab = np.array(cat["label"])
    print(f"✓ cat/single.npz: {len(lab)} ô cắt ({int((lab > 0).sum())} có tiền, {int((lab == 0).sum())} nền); "
          f"bỏ {n_skip} khung có tiền không có hộp dùng được (conf ≥ {a.conf}, cạnh ≥ {a.canh_min:.2f} khung; "
          f"{n_small} hộp bị loại vì quá nhỏ).")
    print(f"✓ multi/single.npz: {len(mul['images'])} khung cho bộ tìm tờ ({len(mul['boxes'])} hộp).")


if __name__ == "__main__":
    main()
