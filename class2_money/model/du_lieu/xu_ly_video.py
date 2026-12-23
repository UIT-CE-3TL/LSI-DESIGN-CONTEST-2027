"""Mục 2.6, bước 1: video tự quay -> khung ảnh (một lệnh cho cả thư mục tải từ Drive).

Chạy (trong class2_money/):
    python model/du_lieu/xu_ly_video.py ../data/class2_money/videos                 # mặc định: 1 khung mỗi 3 khung, 4 tiến trình
    python model/du_lieu/xu_ly_video.py ../data/class2_money/videos --step 2        # dày hơn
    python model/du_lieu/xu_ly_video.py ../data/class2_money/videos --kiem-tra      # chỉ kiểm tra tên file, không trích

Đầu vào: thư mục bất kỳ (tìm đệ quy *.mp4, *.mov, và cả file KHÔNG đuôi nếu đầu file là MOV/MP4), ví dụ cấu trúc Drive train/train1, ..., val, test/test1, test/test2, nen.
Tên video theo docs/thiet_ke/DU_LIEU.md:  <mệnh giá>_<mã tờ>_<b01|b02>_<người>[_<vị trí>].mp4   hoặc   nen_x_<b01|b02>_<người>_<vị trí>.mp4
Đầu ra: data/class2_money/frames/<tên video>/<tên video>_<số khung 6 chữ số>.jpg (ô vuông giữa khung, 256×256 – đủ cho ảnh
96×96 lưu trữ; nhẹ ổ đĩa) và data/class2_money/frames/thong_ke_khung.csv (mỗi video: số khung, số khung bỏ vì mờ, độ nét).

Khung MỜ NHÒE HẲN bị bỏ: độ nét = phương sai Laplacian của ảnh xám; khung bị bỏ khi độ nét < max(BLUR_ABS, BLUR_REL × trung vị
độ nét của chính video đó). Khung hơi mờ (rung tay, lật tờ) vẫn giữ: đó là dữ liệu khó có ích. Vì sao cắt ô vuông giữa: Pi cũng
cắt ô vuông giữa khung camera (preprocess.crop_center_square), nên ảnh học giống ảnh lúc dùng.
Tiếp theo: python model/du_lieu/danh_dau_nen.py (đánh dấu đoạn đầu/cuối video không có tiền), rồi python model/du_lieu/prepare_single.py.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse
import csv
import re
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np

import config
import prepare_single

OUT_SIZE = 256
BLUR_ABS = 8.0           # độ nét tuyệt đối tối thiểu (ảnh 256×256)
BLUR_REL = 0.25          # hoặc dưới 25% trung vị độ nét của video
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".avi"}


def is_video(p):
    """Video = file có đuôi trong VIDEO_EXT, HOẶC file không có đuôi mà đầu file là khối 'ftyp' của MOV/MP4.
    Lý do: video tải lên Google Drive từ điện thoại thường mất đuôi .MOV (tên chỉ còn 50000_t03_b01_thang_ghe)."""
    if not p.is_file() or p.name.startswith("."):
        return False
    if p.suffix.lower() in VIDEO_EXT:
        return True
    if p.suffix:                                         # có đuôi khác (.zip, .csv, .txt, ...) -> không phải video
        return False
    try:
        with open(p, "rb") as f:
            head = f.read(12)
    except OSError:
        return False
    return head[4:8] == b"ftyp"                          # MOV (iPhone) và MP4 đều mở đầu bằng [cỡ 4 byte]['ftyp']


def sharpness(gray):
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


def clean_stem(path):
    """Tên video đã chuẩn hóa: bỏ mọi khoảng trắng, gộp nhiều "_" liền nhau thành một.
    Lý do (19/12): video tải lên Drive từ điện thoại hay bị dính dấu cách khi đổi tên ("100000 _t08_...", " 1000_t07...",
    "nen_x__b04_..."; Drive nén zip còn đổi dấu cách cuối tên thành "_": "..._codinh_"). Chuẩn hóa ở đây để không phải nhờ người quay đổi tên lại; file gốc giữ nguyên."""
    return re.sub(r"_+", "_", re.sub(r"\s+", "", path.stem)).strip("_")


def one_video(args):
    path, out_root, step = args
    stem = clean_stem(path)
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        return {"video": stem, "loi": "không mở được video"}
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    frames, scores, idx = [], [], -1
    while True:
        if not cap.grab():
            break
        idx += 1
        if idx % step:
            continue
        ok, bgr = cap.retrieve()
        if not ok:
            break
        h, w = bgr.shape[:2]
        s = min(h, w)
        sq = bgr[(h - s) // 2:(h - s) // 2 + s, (w - s) // 2:(w - s) // 2 + s]
        sq = cv2.resize(sq, (OUT_SIZE, OUT_SIZE), interpolation=cv2.INTER_AREA)
        frames.append((idx, sq))
        scores.append(sharpness(cv2.cvtColor(sq, cv2.COLOR_BGR2GRAY)))
    cap.release()
    if not frames:
        return {"video": stem, "loi": "không đọc được khung nào"}
    med = float(np.median(scores))
    thr = max(BLUR_ABS, BLUR_REL * med)
    out_dir = out_root / stem
    out_dir.mkdir(parents=True, exist_ok=True)
    kept = 0
    for (i, sq), sc in zip(frames, scores):
        if sc < thr:
            continue
        cv2.imwrite(str(out_dir / f"{stem}_{i:06d}.jpg"), sq, [cv2.IMWRITE_JPEG_QUALITY, 92])
        kept += 1
    return {"video": stem, "giay": round(idx / fps, 1), "khung_lay": len(frames), "khung_giu": kept,
            "bo_vi_mo": len(frames) - kept, "do_net_trung_vi": round(med, 1), "nguong_mo": round(thr, 1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("videos", help="thư mục chứa video (tìm đệ quy)")
    ap.add_argument("--out", default=str(config.DATA_DIR / "frames"))
    ap.add_argument("--step", type=int, default=3, help="lấy 1 khung mỗi STEP khung (30 khung/giây, step 3 -> 10 ảnh/giây)")
    ap.add_argument("--jobs", type=int, default=4, help="số video xử lý song song")
    ap.add_argument("--kiem-tra", action="store_true", help="chỉ kiểm tra tên file")
    a = ap.parse_args()
    root = Path(a.videos).expanduser()
    vids = sorted(p for p in root.rglob("*") if is_video(p))
    if not vids:
        raise SystemExit(f"Không thấy video nào trong {root}")
    bad, seen = [], {}
    for p in vids:                                       # 1) kiểm tra tên trước khi tốn thời gian trích
        try:
            prepare_single.parse_video(clean_stem(p))
        except ValueError as e:
            bad.append(f"{p.relative_to(root)}: {e}")
        if clean_stem(p) in seen:
            bad.append(f"trùng tên: {p.relative_to(root)} và {seen[clean_stem(p)]}")
        seen[clean_stem(p)] = p.relative_to(root)
    print(f"{len(vids)} video trong {root}")
    for b in bad:
        print("  ! " + b)
    if bad:
        raise SystemExit(f"{len(bad)} tên file sai quy ước. Đổi tên (docs/thiet_ke/DU_LIEU.md mục 3) rồi chạy lại.")
    print("Tên file: đúng quy ước hết.")
    if a.kiem_tra:
        return
    out_root = Path(a.out).expanduser()
    out_root.mkdir(parents=True, exist_ok=True)
    rows = []
    with Pool(a.jobs) as pool:                           # 2) trích song song
        for k, r in enumerate(pool.imap_unordered(one_video, [(p, out_root, a.step) for p in vids]), 1):
            rows.append(r)
            msg = r.get("loi") or f"{r['khung_giu']}/{r['khung_lay']} khung (bỏ {r['bo_vi_mo']} vì mờ)"
            print(f"  [{k}/{len(vids)}] {r['video']}: {msg}", flush=True)
    rows.sort(key=lambda r: r["video"])
    stat = out_root / "thong_ke_khung.csv"
    keys = ["video", "giay", "khung_lay", "khung_giu", "bo_vi_mo", "do_net_trung_vi", "nguong_mo", "loi"]
    with open(stat, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in keys})
    ok = [r for r in rows if "loi" not in r]
    tot, kept = sum(r["khung_lay"] for r in ok), sum(r["khung_giu"] for r in ok)
    print(f"✓ {len(ok)}/{len(rows)} video, {kept} khung giữ / {tot} khung lấy ({100 * (tot - kept) / max(tot, 1):.1f}% bỏ vì mờ). "
          f"Thống kê: {stat}")
    print("Tiếp theo: python model/du_lieu/danh_dau_nen.py")


if __name__ == "__main__":
    main()
