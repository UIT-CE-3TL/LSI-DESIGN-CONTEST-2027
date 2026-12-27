"""Chụp MỘT ảnh thử bằng camera Pi: xem khung hình và kiểm tra cháy sáng trước khi demo.

Lưu hai file cạnh nhau: <ten>.jpg (cả khung 640x480) và <ten>_mang.png (đúng ô vuông 64x64 mà mạng nhìn thấy, phóng to).
In độ sáng trung bình, % điểm ảnh >= 250 (cháy) của ô vuông đó, và phơi sáng / gain camera đang dùng.

Chạy (trên Pi, trong class2_money/):
    python3 pi/thu_camera.py                                # phơi sáng tự động, xem camera tự chọn bao nhiêu
    python3 pi/thu_camera.py --phoi-sang 8000 --gain 1      # khóa 8000 micro giây; cháy nhiều thì giảm, tối thì tăng
Chọn được số vừa ý thì dùng lại y hệt: python3 pi/money_reader.py --backend spi --phoi-sang 8000 --gain 1
"""

import argparse
import time
from pathlib import Path

import numpy as np
from PIL import Image

from money_reader import mo_camera, preprocess


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ten", default="thu_camera", help="tên file ra (không đuôi)")
    ap.add_argument("--phoi-sang", type=int, default=None, help="micro giây; bỏ trống = tự động")
    ap.add_argument("--gain", type=float, default=1.0)
    a = ap.parse_args()

    cam = mo_camera(phoi_sang=a.phoi_sang, gain=a.gain)
    time.sleep(1.5)                                     # chờ phơi sáng và cân bằng trắng ổn định
    rgb = np.ascontiguousarray(cam.capture_array()[..., ::-1])      # camera trả B,G,R
    meta = cam.capture_metadata()
    cam.stop()

    x, _ = preprocess.prepare_input(rgb, 64, False)
    Image.fromarray(rgb).save(f"{a.ten}.jpg", quality=92)
    Image.fromarray(np.asarray(x, dtype=np.uint8).reshape(64, 64, 3)).resize((512, 512), Image.NEAREST).save(f"{a.ten}_mang.png")
    print(f"Đã lưu {Path(a.ten).resolve()}.jpg và {a.ten}_mang.png")
    print(f"Độ sáng trung bình {x.mean():.0f}/255, điểm ảnh >= 250: {100 * (x >= 250).mean():.1f} %")
    print(f"Phơi sáng {meta.get('ExposureTime')} micro giây, gain {meta.get('AnalogueGain')}")


if __name__ == "__main__":
    main()
