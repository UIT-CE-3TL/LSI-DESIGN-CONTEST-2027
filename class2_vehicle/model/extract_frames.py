"""Trích khung hình từ video (tự quay hoặc tải trên mạng) để gán nhãn tâm xe.

Chạy (trong class2_vehicle/):
    python model/extract_frames.py ~/video/cau01.mp4 --out ../data/class2/video_frames/cau01
    python model/extract_frames.py cau01.mp4 --out ... --every 2 --start 30 --end 150
    python model/extract_frames.py cau01.mp4 --out ... --roi 600,200,720 --size 512

  --every S      lấy 1 khung mỗi S giây (mặc định 1). Khung liên tiếp gần giống nhau, lấy dày không có thêm thông tin.
  --start/--end  chỉ lấy trong khoảng giây này. Đoạn để CHIẾU LÚC DEMO thì không trích, giữ nguyên để mạng chưa từng thấy.
  --roi x0,y0,c  cắt sẵn vùng quan sát vuông (điểm ảnh của khung gốc), giống vùng Pi sẽ cắt lúc demo.
  --size N       thu ảnh đã cắt về N x N (mặc định giữ nguyên), cho nhẹ ổ đĩa và dễ gán nhãn.

Tên file: <prefix>_<số khung>.jpg, prefix mặc định là tên video. prepare_boxes.py gom nhóm theo phần tên trước số
khung, nên mọi khung của cùng một video rơi vào cùng train hoặc cùng test (không rò rỉ).
Không cần ffmpeg: dùng OpenCV có sẵn trong requirements.txt.
"""

import argparse
from pathlib import Path

import cv2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--out", required=True, help="thư mục ghi ảnh")
    ap.add_argument("--every", type=float, default=1.0, help="số giây giữa hai khung lấy ra")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float, default=None)
    ap.add_argument("--roi", default=None, help="vùng vuông 'x0,y0,cạnh' theo điểm ảnh khung gốc")
    ap.add_argument("--size", type=int, default=None, help="thu ảnh về size x size")
    ap.add_argument("--prefix", default=None, help="tiền tố tên file (mặc định: tên video)")
    a = ap.parse_args()

    src = Path(a.video).expanduser()
    cap = cv2.VideoCapture(str(src))
    if not cap.isOpened():
        raise SystemExit(f"Không mở được video {src}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    out = Path(a.out).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    prefix = a.prefix or src.stem
    roi = tuple(int(v) for v in a.roi.split(",")) if a.roi else None
    step = max(1, int(round(a.every * fps)))
    first = int(a.start * fps)
    last = int(a.end * fps) if a.end else total
    n, shape = 0, (0, 0)
    for idx in range(first, last, step):
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, frame = cap.read()
        if not ok:
            break
        if roi:
            x0, y0, s = roi
            frame = frame[y0:y0 + s, x0:x0 + s]
        if a.size:
            frame = cv2.resize(frame, (a.size, a.size), interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(out / f"{prefix}_{idx:06d}.jpg"), frame, [cv2.IMWRITE_JPEG_QUALITY, 92])
        n, shape = n + 1, frame.shape[:2]
    h, w = shape
    print(f"✓ {src.name}: {total / fps:.0f} giây, {fps:.0f} khung/giây -> {n} ảnh {w}x{h} trong {out}")


if __name__ == "__main__":
    main()
