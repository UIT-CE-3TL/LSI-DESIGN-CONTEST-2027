"""Mô hình tham chiếu chỉ dùng số nguyên (golden model) của mạng đếm xe.

Đây là "đáp án chuẩn" cho phần cứng: RTL phải cho ra KẾT QUẢ GIỐNG HỆT TỪNG BIT với file này.
Chỉ dùng NumPy và số nguyên (nhân, cộng, dịch bit, so sánh), không có số thực.

Quy ước số (fixed-point), giống Class 1:
    Số thực v được lưu bằng số nguyên q với  v ≈ q × 2^(-f)   (f = số bit phần lẻ)
    Ảnh vào:      q = pixel (uint8 0..255),        f = 8          (v = pixel/256)
    Trọng số:     int8 (riêng conv1 có thể int16), f = fw          (riêng mỗi tầng)
    Bias:         int32,                           f = f_in + fw  (cùng thang với tổng tích lũy)
    Activation:   uint8 (0..255) sau ReLU,         f = f_out      (riêng mỗi tầng)

Tầng conv 3x3 (padding 1 bằng số 0), với mỗi kênh ra o và vị trí (h, w):
    acc = Σ_{c, ky, kx} W[o, c, ky, kx] × x[c, h+ky-1, w+kx-1] + b[o]      (int32)
    y   = (acc + 2^(s-1)) >> s,   s = f_in + fw - f_out                    (chia 2^s, làm tròn)
    y   = min(max(y, 0), 255)                                              (ReLU + bão hòa 8 bit)
    rồi MaxPool 2x2 nếu tầng có pool (conv1..conv3), conv4 không pool.
Head conv 1x1:  logit[k, h, w] = Σ_c W[k, c] × x[c, h, w] + b[k]   (int32, không dịch, không ReLU)
Mã lớp của ô:   argmax_k logit[k, h, w]; bằng điểm thì lấy chỉ số NHỎ hơn.

Chạy:  python model/golden_int.py --run F8_96g     -> F1 số nguyên trên tập test + in khoảng giá trị từng tầng
(cần model/export_<run>/qparams.npz, tạo bởi: python model/quantize.py --run <run>)
"""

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
    """Dịch phải có làm tròn, rồi ReLU + bão hòa về 0..255."""
    if shift > 0:
        acc = (acc + (1 << (shift - 1))) >> shift       # >> của NumPy trên số âm là dịch số học (giữ dấu)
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


def infer(images, layers, gray=True, keep=False):
    """Trả về logit int64 (N, 5, G, G) và (nếu keep=True) đầu ra từng tầng để làm vector kiểm thử cho RTL."""
    x = to_nchw(images, gray)
    trace = [("input", x)]
    for L in layers:
        if L["type"] == "conv":
            x = requant_relu(conv3x3_int(x, L["w"], L["b"]), L["shift"])
            if L["pool"]:
                x = maxpool2(x)
        else:                                           # head conv 1x1
            x = np.einsum("nchw,kc->nkhw", x, L["w"]) + L["b"][None, :, None, None]
        trace.append((L["name"], x))
    return (x, trace) if keep else x


def class_maps(images, layers, gray=True, batch=256):
    """Mã lớp từng ô (N, G, G): argmax theo kênh, bằng điểm lấy chỉ số nhỏ hơn."""
    images = np.asarray(images)
    return np.concatenate([np.argmax(infer(images[i:i + batch], layers, gray), axis=1)
                           for i in range(0, len(images), batch)])


def main():
    import data
    import evaluate
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--split", default="test", choices=["train", "val", "test"])
    a = ap.parse_args()
    qfile = config.export_dir_for(a.run) / "qparams.npz"
    meta, layers = load_meta(qfile), load_qparams(qfile)
    ds = data.load_sources(meta["sources"])
    idx = data.split(ds)[a.split]
    res = evaluate.evaluate(ds, idx, evaluate.int_predictor(layers), meta["img"], meta["gray"])
    print(f"Golden model số nguyên {a.run} – tập {a.split}")
    print(evaluate.table(res))
    img, _ = data.plain(ds["images"][idx[0]], ds["objs"][idx[0]], meta["img"])
    _, trace = infer(img[None], layers, meta["gray"], keep=True)
    print("\nKhoảng giá trị từng tầng (ảnh test đầu tiên):")
    for name, t in trace:
        print(f"  {name:6s} shape {str(t.shape[1:]):15s} min {t.min():9d} max {t.max():9d}")


if __name__ == "__main__":
    main()
