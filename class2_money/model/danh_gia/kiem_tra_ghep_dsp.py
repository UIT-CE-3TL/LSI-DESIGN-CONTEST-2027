"""Kiểm tra số học: ghép hai phép nhân vào một bộ nhân 25x18 của DSP48E1 (ý 11 trong docs/version2/KE_HOACH_V2.md).

Hai kênh ra cùng nhân với một điểm ảnh x (uint8), nên tính được một lần:
    P = (w1 * 2^k + w0) * x = w1*x * 2^k + w0*x
Tách lại: p0 = k bit thấp của P (hiểu là số có dấu), p1 = (P - p0) >> k.

Chỉ chứng minh phép tính đúng và vừa cổng 25 bit. KHÔNG cho biết số LUT, timing: phải viết RTL và chạy Vivado.
Chạy trong class2_money/: python model/danh_gia/kiem_tra_ghep_dsp.py
"""
import numpy as np


def tach(p, k):
    p0 = ((p + (1 << (k - 1))) & ((1 << k) - 1)) - (1 << (k - 1))
    return (p - p0) >> k, p0


def kiem_tra(wmax, k):
    """Duyệt hết mọi (w1, w0, x). Trả về (số ca, số ca sai, số bit cần ở cổng A)."""
    w = np.arange(-wmax, wmax + 1, dtype=np.int64)
    x = np.arange(256, dtype=np.int64)
    w1, w0, xx = np.meshgrid(w, w, x, indexing="ij")
    a = (w1 << k) + w0
    p1, p0 = tach(a * xx, k)
    sai = int(np.count_nonzero((p1 != w1 * xx) | (p0 != w0 * xx)))
    bit = int(np.abs(a).max()).bit_length() + 1
    return a.size, sai, bit


def kiem_tra_tong9(wmax, k, n=2_000_000, seed=0):
    """Cộng 9 tích đã ghép rồi mới tách một lần (ngẫu nhiên + các góc xấu nhất)."""
    rng = np.random.default_rng(seed)
    w1, w0 = (rng.integers(-wmax, wmax + 1, (n, 9)) for _ in range(2))
    x = rng.integers(0, 256, (n, 9))
    for i, (a, b) in enumerate([(1, 1), (1, -1), (-1, 1), (-1, -1)]):
        w1[i], w0[i], x[i] = a * wmax, b * wmax, 255
    p1, p0 = tach((((w1 << k) + w0) * x).sum(1), k)
    return n, int(np.count_nonzero((p1 != (w1 * x).sum(1)) | (p0 != (w0 * x).sum(1))))


if __name__ == "__main__":
    for ten, wmax, k in [("trọng số 4 bit, k=16", 7, 16), ("trọng số 8 bit, k=17", 127, 17)]:
        so, sai, bit = kiem_tra(wmax, k)
        print(f"{ten}: {so:,} ca, sai {sai}, cổng A cần {bit} bit (DSP48E1 có 25)")
        assert sai == 0 and bit <= 25
    so, sai = kiem_tra_tong9(7, 16)
    print(f"trọng số 4 bit, cộng 9 tích rồi tách một lần: {so:,} ca, sai {sai}")
    assert sai == 0
    so, sai = kiem_tra_tong9(127, 17)
    print(f"trọng số 8 bit, cộng 9 tích rồi tách một lần: {so:,} ca, sai {sai} -> phải tách từng tích trước khi cộng")
