"""Mục H5 (21/12): kiểm tra FPGA thật trên ZERO7 bằng 20 ảnh kiểm thử của mô hình chốt, chạy trên Raspberry Pi 5.

Pi gửi từng ảnh qua SPI (lệnh RUN), chờ STATUS, đọc RESULT và LOGITS, rồi so với golden số nguyên do export.py ghi sẵn
(testvec/imgXX_result.mem, imgXX_fc.mem). Khớp hết nghĩa là FPGA thật cho kết quả y hệt mô phỏng và golden_int.py.

Chạy (trên Pi, trong class2_money/ của repo):
    python3 pi/kiem_tra_fpga.py                       # bước 1: chỉ đọc STATUS (kiểm tra dây và bitstream)
    python3 pi/kiem_tra_fpga.py --n 20                # bước 2: 20 ảnh kiểm thử
Cần: sudo raspi-config (bật SPI), python3-spidev, numpy, và "spidev.bufsiz=65536" trong /boot/firmware/cmdline.txt
(một ảnh 12.289 byte phải đi trong MỘT giao dịch; bufsiz mặc định 4096 sẽ cắt làm 4 giao dịch và FPGA nhận sai).
"""

import argparse
import time
from pathlib import Path

import numpy as np

from spi_link import CMD_LOGITS, CMD_STATUS, SpiLink

ROOT = Path(__file__).resolve().parents[1]


def read_mem(path, bits):
    v = np.array([int(x, 16) for x in Path(path).read_text().split()], dtype=np.int64)
    return np.where(v >= 1 << (bits - 1), v - (1 << bits), v) if bits else v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="M16_64c_ck5_s2_w4f8")
    ap.add_argument("--n", type=int, default=0, help="số ảnh kiểm thử (0 = chỉ đọc STATUS)")
    ap.add_argument("--spi-mhz", type=float, default=4.0)
    a = ap.parse_args()

    tv = ROOT / "model" / "exports" / f"export_{a.run}" / "testvec"
    link = SpiLink(speed_hz=int(a.spi_mhz * 1e6))
    st = [link.spi.xfer2([CMD_STATUS, 0])[1] for _ in range(5)]
    print(f"STATUS đọc 5 lần: {[hex(x) for x in st]}")
    if any(x not in (0, 1) for x in st):
        print("  ✗ STATUS phải là 0x0 hoặc 0x1. 0xff hoặc giá trị lạ: kiểm tra bitstream đã nạp, CE0 (D9), MISO (A7), SPI đã bật.")
        return
    print("  ✓ FPGA trả lời STATUS đúng định dạng.")
    bad, times = 0, []
    for i in range(a.n):
        chw = read_mem(tv / f"img{i:02d}_input.mem", 0).astype(np.uint8).reshape(3, 64, 64)
        img = np.ascontiguousarray(chw.transpose(1, 2, 0))          # (hàng, cột, kênh) như ảnh camera
        exp_cls, exp_margin = read_mem(tv / f"img{i:02d}_result.mem", 0)[:2]
        exp_logit = read_mem(tv / f"img{i:02d}_fc.mem", 32)
        t0 = time.perf_counter()
        cls, margin, cycles = link.infer(img)
        dt = time.perf_counter() - t0
        raw = link.spi.xfer2([CMD_LOGITS, 0] + [0] * 40)
        logit = np.array([int.from_bytes(bytes(raw[2 + 4 * k: 6 + 4 * k]), "big", signed=True) for k in range(10)])
        ok = cls == exp_cls and margin == exp_margin and np.array_equal(logit, exp_logit)
        bad += not ok
        times.append(dt)
        print(f"  {'PASS' if ok else 'FAIL'} ảnh {i:02d}: lớp {cls} (golden {exp_cls}), margin {margin} (golden {exp_margin}), "
              f"logit {'khớp' if np.array_equal(logit, exp_logit) else 'SAI'}, FPGA {cycles} chu kỳ, Pi đo {1000 * dt:.1f} ms")
    if a.n:
        print(f"{'PASS' if bad == 0 else 'FAIL'} FPGA thật: {a.n - bad}/{a.n} ảnh khớp golden; "
              f"thời gian một ảnh (gửi + tính + đọc) trung bình {1000 * np.mean(times):.1f} ms")
    link.close()


if __name__ == "__main__":
    main()
