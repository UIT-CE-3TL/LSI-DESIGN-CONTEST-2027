"""Sinh vector kiểm thử ngẫu nhiên cho các khối số học của RTL, đáp án tính bằng đúng hàm của model/chung/golden_int.py.

Chạy (trong class2_money/):   python tb/gen_vectors.py          -> tb/vec/*.mem (không commit, sinh lại được)
Mỗi dòng .mem là một số hex, đọc bằng $readmemh. Định dạng từng file ghi ở comment của testbench tương ứng.
"""

from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "model" / "chung"))   # config, preprocess, bo_phieu, golden_int
import golden_int  # noqa: E402

OUT = Path(__file__).resolve().parent / "vec"
SEED = 2027


def hexw(v, bits):
    return format(int(v) & ((1 << bits) - 1), f"0{(bits + 3) // 4}x")


def requant(n=100000):
    """Mỗi dòng 48 bit: {acc int32, shift 8 bit, y mong đợi 8 bit}."""
    rng = np.random.default_rng(SEED)
    acc = np.concatenate([rng.integers(-2**31, 2**31, n // 2), rng.integers(-5000, 300000, n // 2 - 6),
                          [2**31 - 1, -2**31, 0, -1, 255, 256]]).astype(np.int64)
    shift = rng.integers(0, 24, len(acc))
    lines = []
    for a, s in zip(acc, shift):
        y = int(golden_int.requant_relu(np.array([a], np.int64), int(s))[0])
        lines.append(hexw(a, 32) + hexw(s, 8) + hexw(y, 8))
    (OUT / "requant.mem").write_text("\n".join(lines) + "\n")
    return len(lines)


def mac9(wbits, n_pix=3000):
    """Vào: mỗi dòng {first 1, last 1, bias 32, w 9*wbits, x 72} (đệm 0 bên trái cho đủ số chữ số hex).
    Ra (mac9_out_w<wbits>.mem): mỗi điểm ảnh một dòng acc int32 = bias + Σ x·w (tính như golden: int64 rồi so 32 bit)."""
    rng = np.random.default_rng(SEED + wbits)
    qmax = 2 ** (wbits - 1) - 1
    width = 2 + 32 + 9 * wbits + 72
    ins, outs = [], []
    for _ in range(n_pix):
        c = int(rng.integers(1, 33))                     # số kênh vào (số cửa sổ của một điểm ảnh)
        bias = int(rng.integers(-2**20, 2**20))
        x = rng.integers(0, 256, (c, 9))
        w = rng.integers(-qmax, qmax + 1, (c, 9))
        if rng.random() < 0.1:                           # trường hợp biên: x = 255, |w| lớn nhất
            x[:] = 255
            w[:] = rng.choice([-qmax, qmax])
        acc = bias + int((x * w).sum())
        assert -2**31 <= acc < 2**31
        for k in range(c):
            v = (int(k == 0) << (width - 1)) | (int(k == c - 1) << (width - 2)) | ((bias & 0xFFFFFFFF) << (9 * wbits + 72))
            for i in range(9):
                v |= (int(w[k, i]) & ((1 << wbits) - 1)) << (72 + wbits * i)
                v |= int(x[k, i]) << (8 * i)
            ins.append(hexw(v, width))
        outs.append(hexw(acc, 32))
    (OUT / f"mac9_in_w{wbits}.mem").write_text("\n".join(ins) + "\n")
    (OUT / f"mac9_out_w{wbits}.mem").write_text("\n".join(outs) + "\n")
    return len(ins), len(outs)


def argmax(n=20000, k=10):
    """Vào: k logit int32 mỗi nhóm (argmax_in.mem). Ra: mỗi nhóm một dòng 36 bit {lớp 4 bit, margin 32 bit}."""
    rng = np.random.default_rng(SEED + 1)
    logits = rng.integers(-2**31, 2**31, (n, k))
    small = rng.random(n) < 0.5                          # nửa số nhóm: giá trị nhỏ, hay trùng nhau (kiểm tra bằng điểm)
    logits[small] = rng.integers(-3, 4, (int(small.sum()), k))
    big = rng.random(n) < 0.02                           # vài nhóm: giá trị ở hai đầu khoảng int32
    logits[big] = rng.choice([-2**31, 2**31 - 1], (int(big.sum()), k))
    cls, margin = golden_int.top2(logits.astype(np.int64))
    (OUT / "argmax_in.mem").write_text("\n".join(hexw(v, 32) for v in logits.ravel()) + "\n")
    (OUT / "argmax_out.mem").write_text("\n".join(hexw(c, 4) + hexw(m, 32) for c, m in zip(cls, margin)) + "\n")
    return n


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    print("requant:", requant(), "mẫu")
    for wb in (8, 4):
        print(f"mac9 int{wb}:", mac9(wb), "(cửa sổ, điểm ảnh)")
    print("argmax_margin:", argmax(), "nhóm 10 logit")
