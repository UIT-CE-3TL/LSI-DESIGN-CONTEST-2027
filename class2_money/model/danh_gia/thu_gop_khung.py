"""Thử cho version 2: cộng logit của N lần nhìn liên tiếp thay vì để từng lần bỏ phiếu. Không tốn thêm phần cứng FPGA.

Chạy (trong class2_money/):   python model/danh_gia/thu_gop_khung.py --run M16_64c_ck5_s2_w4f8 --nguon single_b04
In tỉ lệ đúng của cửa sổ trượt N khung trên tập test theo 2 cách: cộng logit, bỏ phiếu đa số. Chưa có ngưỡng an toàn.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse

import numpy as np

import config
import data
import evaluate
import golden_int


def cua_so(logit, y, video, khung, n):
    """Tỉ lệ đúng trên mọi cửa sổ n khung liên tiếp của từng video: (số cửa sổ, cộng logit, bỏ phiếu đa số)."""
    dung, phieu, tong = 0, 0, 0
    for v in np.unique(video):
        i = np.nonzero(video == v)[0]
        i = i[np.argsort(khung[i])]
        for k in range(len(i) - n + 1):
            w = i[k:k + n]
            tong += 1
            dung += logit[w].sum(0).argmax() == y[w[0]]
            phieu += np.bincount(logit[w].argmax(1), minlength=config.NUM_CLASSES).argmax() == y[w[0]]
    return tong, dung / tong, phieu / tong


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="M16_64c_ck5_s2_w4f8")
    ap.add_argument("--nguon", default="single_b04")
    a = ap.parse_args()
    f = config.export_dir_for(a.run) / "qparams.npz"
    meta, layers = golden_int.load_meta(f), golden_int.load_qparams(f)
    ds = data.load_sources([a.nguon])
    idx = data.split(ds)["test"]
    logit = evaluate.int_predictor(layers, meta["img"], meta["gray"])(ds, idx)
    print("| N | Số cửa sổ | Cộng logit % | Bỏ phiếu đa số % |\n|---|---|---|---|")
    for n in (1, 3, 4, 5, 7):
        t, c, p = cua_so(logit, ds["label"][idx], ds["video"][idx], ds["frame"][idx], n)
        print(f"| {n} | {t} | {100*c:.1f} | {100*p:.1f} |")


if __name__ == "__main__":
    main()
