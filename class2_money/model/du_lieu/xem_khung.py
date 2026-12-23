"""Xem nhanh các khung đã trích và đánh dấu khung KHÔNG THẤY TỜ TIỀN (đầu/cuối video, tờ ra khỏi khung).

Chạy (trong class2_money/; cần OpenCV bản có cửa sổ):
    python model/du_lieu/xem_khung.py ../data/class2_money/frames/b02

Phím:
    n / Space   khung sau          p   khung trước
    x           đánh dấu / bỏ đánh dấu "không thấy tờ" (viền đỏ)
    v           nhảy sang video kế tiếp
    q           lưu và thoát
Kết quả lưu ở <thư mục>/khong_co_to.txt (mỗi dòng một tên file). prepare_single.py đổi các khung này thành lớp nền.
Khung chỉ thấy MỘT PHẦN tờ (vẫn nhận ra được) thì KHÔNG đánh dấu: đó là dữ liệu khó có ích.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse
from pathlib import Path

import cv2
import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--zoom", type=int, default=3, help="phóng ảnh để dễ nhìn")
    a = ap.parse_args()
    folder = Path(a.folder).expanduser()
    files = sorted(f for f in folder.iterdir() if f.suffix.lower() in {".jpg", ".jpeg", ".png"})
    if not files:
        raise SystemExit(f"Không có ảnh trong {folder}")
    mark_file = folder / "khong_co_to.txt"
    marked = set(mark_file.read_text(encoding="utf-8").split()) if mark_file.exists() else set()
    video_of = lambda f: f.stem.rsplit("_", 1)[0]
    i = 0
    while True:
        f = files[i]
        img = cv2.imread(str(f))
        img = cv2.resize(img, None, fx=a.zoom, fy=a.zoom, interpolation=cv2.INTER_NEAREST)
        if f.name in marked:
            cv2.rectangle(img, (0, 0), (img.shape[1] - 1, img.shape[0] - 1), (0, 0, 255), 8)
        bar = np.zeros((40, img.shape[1], 3), np.uint8)
        cv2.putText(bar, f"{i + 1}/{len(files)} {f.name[:48]}", (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
        cv2.putText(bar, "x: khong thay to  n/p: sau/truoc  v: video sau  q: luu", (6, 34), cv2.FONT_HERSHEY_SIMPLEX,
                    0.4, (180, 180, 180), 1)
        cv2.imshow("xem_khung", np.vstack([bar, img]))
        k = cv2.waitKey(0) & 0xFF
        if k in (ord("n"), ord(" ")):
            i = min(i + 1, len(files) - 1)
        elif k == ord("p"):
            i = max(i - 1, 0)
        elif k == ord("x"):
            marked ^= {f.name}
        elif k == ord("v"):
            cur = video_of(f)
            while i < len(files) - 1 and video_of(files[i]) == cur:
                i += 1
        elif k == ord("q"):
            break
    mark_file.write_text("\n".join(sorted(marked)) + ("\n" if marked else ""), encoding="utf-8")
    cv2.destroyAllWindows()
    print(f"✓ {len(marked)} khung được đánh dấu không thấy tờ -> {mark_file}")


if __name__ == "__main__":
    main()
