"""Mô hình tham chiếu chỉ dùng số nguyên (golden model) của bộ phân loại tờ tiền M8.

Đây là "đáp án chuẩn" cho phần cứng: RTL phải cho ra KẾT QUẢ GIỐNG HỆT TỪNG BIT với file này. Chương trình trên
Raspberry Pi (backend golden) cũng dùng file này, nên chỉ dùng NumPy (không cần PyTorch).
Đặc điểm: tầng cuối là Linear, đầu ra là (lớp, margin), trọng số có
thể là int4.

Quy ước số (fixed-point), giống cả repo:
    Số thực v được lưu bằng số nguyên q với  v ≈ q × 2^(-f)   (f = số bit phần lẻ)
    Ảnh vào:      q = pixel (uint8 0..255),  f = 8           (v = pixel/256)
    Trọng số:     int8 (−127..127) hoặc int4 (−7..7), f = fw riêng mỗi tầng
    Bias:         int32,                    f = f_in + fw (cùng thang với tổng tích lũy)
    Activation:   uint8 (0..255) sau ReLU,  f = f_out riêng mỗi tầng

Tầng conv 3x3 (padding 1 bằng số 0), mọi tầng conv đều có MaxPool 2x2:
    acc = Σ_{c, ky, kx} W[o, c, ky, kx] × x[c, h+ky-1, w+kx-1] + b[o]      (int32)
    y   = (acc + 2^(s-1)) >> s,   s = f_in + fw - f_out                    (chia 2^s, làm tròn)
    y   = min(max(y, 0), 255)                                              (ReLU + bão hòa 8 bit)
    y   = max của từng ô 2x2                                               (MaxPool)
Tầng fc:  x được trải phẳng theo thứ tự (kênh, hàng, cột);  logit[k] = Σ_i W[k, i] × x[i] + b[k]   (int32)
Tầng head (chỉ có ở bộ tìm tờ L8, finder.py): conv 1x1, logit[k, h, w] = Σ_c W[k, c] × x[c, h, w] + b[k]   (int32)
Kết quả:  lớp = argmax logit (bằng điểm lấy chỉ số NHỎ hơn);  margin = logit lớn nhất − logit lớn nhì  (int32)
          Đổi margin sang số thực (để so với ngưỡng T): margin / 2^f_logit, f_logit = f_acc của tầng fc.

Chạy:  python model/chung/golden_int.py --run M8_64c [--split val]
       -> độ chính xác số nguyên + khoảng giá trị từng tầng (cần model/exports/export_<run>/qparams.npz từ quantize.py)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse
import json

import numpy as np

import config


def load_qparams(path):
    """Đọc tham số số nguyên. Trả về list các tầng (dict), trọng số và bias đổi sang int64."""
    d = np.load(path)
    meta = json.loads(str(d["meta"]))
    return [{**m, "w": d[f"w{i}"].astype(np.int64), "b": d[f"b{i}"].astype(np.int64)}
            for i, m in enumerate(meta["layers"])]


def load_meta(path):
    return json.loads(str(np.load(path)["meta"]))


def requant_relu(acc, shift):
    """Dịch phải có làm tròn, rồi ReLU + bão hòa về 0..255. (shift <= 0 thì dịch trái, không cần làm tròn.)"""
    if shift > 0:
        acc = (acc + (1 << (shift - 1))) >> shift       # >> của NumPy trên số âm là dịch số học (giữ dấu)
    elif shift < 0:
        acc = acc << (-shift)
    return np.clip(acc, 0, 255)


def conv3x3_int(x, w, b):
    """x: (N, C, H, W) int64, w: (O, C, 3, 3), b: (O,) -> acc (N, O, H, W) int64."""
    n, c, h, wd = x.shape
    xp = np.zeros((n, c, h + 2, wd + 2), dtype=np.int64)
    xp[:, :, 1:-1, 1:-1] = x
    acc = np.zeros((n, w.shape[0], h, wd), dtype=np.int64)
    for ky in range(3):
        for kx in range(3):
            acc += np.einsum("nchw,oc->nohw", xp[:, :, ky:ky + h, kx:kx + wd], w[:, :, ky, kx])
    return acc + b[None, :, None, None]


def maxpool2(x):
    n, c, h, w = x.shape
    return x.reshape(n, c, h // 2, 2, w // 2, 2).max(axis=(3, 5))


def to_nchw(images, gray):
    """Ảnh uint8 (N,S,S) xám hoặc (N,S,S,3) màu -> (N,C,S,S) int64. Ảnh màu đưa vào mạng xám thì đổi sang xám."""
    x = np.asarray(images)
    if gray and x.ndim == 4:
        from preprocess import to_gray
        x = to_gray(x)
    if x.ndim == 3:
        return x.astype(np.int64)[:, None]
    return x.astype(np.int64).transpose(0, 3, 1, 2)


def infer(images, layers, gray=False, keep=False):
    """Trả về logit int64 (N, 10) và (nếu keep=True) đầu ra từng tầng để làm vector kiểm thử cho RTL."""
    x = to_nchw(images, gray)
    trace = [("input", x)]
    for L in layers:
        if L["type"] == "conv":
            x = requant_relu(conv3x3_int(x, L["w"], L["b"]), L["shift"])
            if L["pool"]:
                x = maxpool2(x)
        elif L["type"] == "head":                       # bộ tìm tờ: conv 1x1, mỗi ô một bộ logit int32
            x = np.einsum("nchw,kc->nkhw", x, L["w"]) + L["b"][None, :, None, None]
        else:                                           # fc: trải phẳng (kênh, hàng, cột)
            x = x.reshape(len(x), -1) @ L["w"].T + L["b"][None, :]
        trace.append((L["name"], x))
    return (x, trace) if keep else x


def top2(logits):
    """(lớp, margin) từ logit (N, K) số nguyên hoặc số thực. Bằng điểm: argmax của NumPy lấy chỉ số nhỏ hơn."""
    cls = np.argmax(logits, axis=1)
    s = np.sort(logits, axis=1)
    return cls, s[:, -1] - s[:, -2]


def predict(images, layers, gray=False, batch=512):
    """Trả về (lớp (N,), margin int (N,), logit int (N, 10)) – đúng những gì FPGA trả cho Pi."""
    images = np.asarray(images)
    logits = np.concatenate([infer(images[i:i + batch], layers, gray) for i in range(0, len(images), batch)])
    cls, margin = top2(logits)
    return cls, margin, logits


def logit_scale(layers):
    """Hệ số đổi logit số nguyên sang số thực: logit_thực = logit_int / 2^f_logit."""
    return 2.0 ** layers[-1]["f_acc"]


def main():
    import data
    import evaluate
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--split", default="val", choices=["train", "val", "test"])
    a = ap.parse_args()
    qfile = config.export_dir_for(a.run) / "qparams.npz"
    meta, layers = load_meta(qfile), load_qparams(qfile)
    ds = data.load_sources(meta["sources"])
    idx = data.split(ds)[a.split]
    res = evaluate.evaluate_frames(ds, idx, evaluate.int_predictor(layers, meta["img"], meta["gray"]))
    print(f"Golden model số nguyên {a.run} – tập {a.split}: độ chính xác {res['acc']:.4f} trên {len(idx)} khung")
    img = data.plain_batch(ds, idx[:1], meta["img"], meta["gray"])
    _, trace = infer(img, layers, meta["gray"], keep=True)
    print("\nKhoảng giá trị từng tầng (khung đầu tiên của tập):")
    for name, t in trace:
        print(f"  {name:6s} shape {str(t.shape[1:]):15s} min {t.min():9d} max {t.max():9d}")


if __name__ == "__main__":
    main()
