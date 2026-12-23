"""Mục 2.6, bước 0: tạo danh_sach_to.csv và danh_sach_buoi.csv cho đợt quay 13/12/2026 (một buổi, đổi vị trí).

Chạy (trong class2_money/):
    python model/du_lieu/tao_danh_sach.py            # tạo 2 file trong data/class2_money/ (không ghi đè file đã có)
    python model/du_lieu/tao_danh_sach.py --ghi-de   # ghi đè

Cách chia (docs/thiet_ke/DU_LIEU.md mục 2b), mỗi mệnh giá 6 tờ:
    t01, t02, t03 -> train      t04 -> val      t05, t06 -> test
Video nền (nen_x_<buổi>_thang_<vị trí>):
    b01 (tường, tối, ghế) -> train, riêng b01_ghe -> val      b02 (bếp, ban công) -> test
    b03 (tường + đèn cố định): nen_x_b03_thang_trong -> train, _trongval -> val, _trongtest -> test
    b04 (bạn quay, tường + đèn cố định): tờ t07 -> train, t08 -> test (riêng 5.000 chỉ có 1 tờ: t07 -> test); nen_x_b04_ban_trong -> train, _trongtay -> test
prepare_single.py đọc 2 file này để tự tạo split.csv (video -> tập).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse
import csv

import config

NOTE_SPLIT = {"t01": "train", "t02": "train", "t03": "train", "t04": "val", "t05": "test", "t06": "test",
              # buổi b04 (19/12, bạn của nhóm quay ở nhà mình: tường + đèn cố định, giữ tờ yên; 2 tờ mỗi mệnh giá)
              "t07": "train", "t08": "test"}
# Ngoại lệ theo (mệnh giá, mã tờ). Buổi b04: bạn chỉ có MỘT tờ 5.000 (19/12) -> tờ đó dùng làm test để tập test b04 đủ 9
# mệnh giá; 5.000 trong train vẫn có từ t01–t03 và dữ liệu công khai. Không có dòng 5000 t08 (tờ không tồn tại).
NOTE_OVERRIDE = {("5000", "t07"): "test"}
NOTE_MISSING = {("5000", "t08")}
SESSION_SPLIT = [("b01", "train"), ("b02", "test"), ("b01_ghe", "val"),
                 # buổi b03 (15/12, tường + đèn cố định, giữ tờ yên): tờ chia theo mã tờ như trên; ba video nền chia theo tên vị trí
                 ("b03_trong", "train"), ("b03_trongval", "val"), ("b03_trongtest", "test"),
                 # buổi b04: nền tường trống -> train, nền có bàn tay không cầm tờ -> test
                 ("b04_trong", "train"), ("b04_trongtay", "test")]


def write(path, header, rows, force):
    if path.exists() and not force:
        print(f"  = {path} đã có, giữ nguyên (thêm --ghi-de để ghi lại)")
        return
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"  ✓ {path} ({len(rows)} dòng)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ghi-de", action="store_true")
    a = ap.parse_args()
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    denoms = [c for c in config.CLASSES if c != "nen"]
    notes = [(d, t, NOTE_OVERRIDE.get((d, t), s)) for d in denoms for t, s in NOTE_SPLIT.items()
             if (d, t) not in NOTE_MISSING]
    write(config.DATA_DIR / "danh_sach_to.csv", ["menh_gia", "ma_to", "tap"], notes, a.ghi_de)
    write(config.DATA_DIR / "danh_sach_buoi.csv", ["ma_buoi", "tap"], SESSION_SPLIT, a.ghi_de)
    print("Tiếp theo: python model/du_lieu/xu_ly_video.py ../data/class2_money/videos --kiem-tra")


if __name__ == "__main__":
    main()
