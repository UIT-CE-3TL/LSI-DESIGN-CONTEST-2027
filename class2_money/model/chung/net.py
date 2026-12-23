"""Các mạng phân loại tờ tiền (chế độ 1): ảnh vuông -> 10 logit (nền + 9 mệnh giá).

    ảnh (C,S,S) --[conv3x3 + BN + ReLU (+ MaxPool2x2)] x n--> (c_cuối, s, s) --flatten--> --Linear--> 10 logit

Kiến trúc mô tả trong config.ARCHS: mỗi tầng (số kênh ra, có MaxPool không). Ví dụ M8 = 8P-16P-32P-32P,
D8 = M8 + conv 64 ở 4x4 (không pool), B3c = 16P-32P-64P-128 (giống Class 1).
Chỉ dùng Conv 3x3, ReLU, MaxPool 2x2, Linear, đúng bộ phép toán cả repo dùng (CLAUDE.md).
BatchNorm chỉ dùng lúc huấn luyện; qat.py gộp nó vào trọng số conv trước khi lượng tử hóa.

Chạy:  python model/chung/net.py [--arch M8] [--img 64] [--gray]   -> số tham số, MAC từng tầng, thời gian ước lượng
       python model/chung/net.py --all                            -> bảng mọi kiến trúc trong config.ARCHS
Phần đếm tham số/MAC chỉ cần thư viện chuẩn; phần dựng mạng cần PyTorch.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse

import config

try:
    import torch
    import torch.nn as nn
except ImportError:                     # vẫn in được bảng tham số/MAC khi máy chưa có PyTorch
    torch, nn = None, None


if nn is not None:
    class MoneyNet(nn.Module):
        def __init__(self, spec=config.ARCHS[config.DEFAULT_ARCH], in_ch=3, img=config.IMG_SIZE,
                     num_classes=config.NUM_CLASSES):
            super().__init__()
            layers, c_in, side = [], in_ch, img
            for c, pool in spec:                        # mỗi tầng: conv 3x3 -> BN -> ReLU (-> MaxPool)
                layers += [nn.Conv2d(c_in, c, 3, padding=1, bias=False), nn.BatchNorm2d(c), nn.ReLU(inplace=True)]
                if pool:
                    layers.append(nn.MaxPool2d(2))
                    side //= 2
                c_in = c
            self.features = nn.Sequential(*layers)
            self.fc = nn.Linear(c_in * side * side, num_classes)   # flatten theo thứ tự (kênh, hàng, cột)

        def forward(self, x):
            return self.fc(torch.flatten(self.features(x), 1))


def check_img(arch, img):
    k = 2 ** config.n_pool(arch)
    if img % k:
        raise SystemExit(f"Kiến trúc {arch} có {config.n_pool(arch)} lần pool: cạnh ảnh phải chia hết cho {k}")


def build(arch, img, gray):
    check_img(arch, img)
    return MoneyNet(config.ARCHS[arch], in_ch=1 if gray else 3, img=img)


def layer_table(arch, img, gray):
    """List (tên, kênh vào, kênh ra, cạnh ảnh vào, có pool, số tham số sau gộp BN, MAC) cho từng tầng."""
    c_in, s, rows = 1 if gray else 3, img, []
    for i, (c, pool) in enumerate(config.ARCHS[arch]):
        rows.append((f"conv{i + 1}", c_in, c, s, pool, c_in * c * 9 + c, s * s * c * c_in * 9))
        c_in, s = c, s // 2 if pool else s
    n_in = c_in * s * s
    rows.append(("fc", n_in, config.NUM_CLASSES, s, False, n_in * config.NUM_CLASSES + config.NUM_CLASSES,
                 n_in * config.NUM_CLASSES))
    return rows


def deploy_params(arch, img, gray):
    return sum(r[5] for r in layer_table(arch, img, gray))


def total_macs(arch, img, gray):
    return sum(r[6] for r in layer_table(arch, img, gray))


def max_act_bytes(arch, img, gray):
    """Bản đồ đặc trưng uint8 lớn nhất phải giữ trong BRAM (đầu vào hoặc đầu ra một tầng, sau pool nếu gộp pool)."""
    c_in, s, best = 1 if gray else 3, img, img * img * (1 if gray else 3)
    for c, pool in config.ARCHS[arch]:
        s_out = s // 2 if pool else s
        best = max(best, c * s_out * s_out)
        c_in, s = c, s_out
    return best


def spec_text(arch):
    return "-".join(f"{c}{'P' if p else ''}" for c, p in config.ARCHS[arch])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arch", default=config.DEFAULT_ARCH, choices=list(config.ARCHS))
    ap.add_argument("--img", type=int, default=config.IMG_SIZE)
    ap.add_argument("--gray", action="store_true")
    ap.add_argument("--all", action="store_true", help="in bảng tóm tắt mọi kiến trúc ở ảnh 32, 48, 64")
    a = ap.parse_args()
    if a.all:
        print(f"{'kiến trúc':10s} {'tầng':24s} {'ảnh':>4s} {'tham số':>9s} {'triệu MAC':>10s} {'KB int8':>8s}")
        for arch in config.ARCHS:
            for img in (32, 48, 64):
                if img % 2 ** config.n_pool(arch):
                    continue
                p = deploy_params(arch, img, False)
                print(f"{arch:10s} {spec_text(arch):24s} {img:4d} {p:9,d} {total_macs(arch, img, False) / 1e6:10.2f} "
                      f"{p / 1000:8.1f}")
        return
    check_img(a.arch, a.img)
    rows = layer_table(a.arch, a.img, a.gray)
    print(f"{a.arch} ({spec_text(a.arch)}), ảnh {a.img}x{a.img} {'xám' if a.gray else 'màu'} -> {config.NUM_CLASSES} logit")
    print(f"  {'tầng':6s} {'vào':>5s} {'ra':>4s} {'cạnh':>5s} {'pool':>5s} {'tham số':>9s} {'MAC':>12s}")
    for name, ci, co, s_, pool, p, m in rows:
        print(f"  {name:6s} {ci:5d} {co:4d} {s_:5d} {'có' if pool else '':>5s} {p:9,d} {m:12,d}")
    total = total_macs(a.arch, a.img, a.gray)
    print(f"  tổng   {'':22s} {deploy_params(a.arch, a.img, a.gray):9,d} {total:12,d}")
    print(f"  bản đồ đặc trưng lớn nhất: {max_act_bytes(a.arch, a.img, a.gray):,} byte")
    if torch is not None:
        m = build(a.arch, a.img, a.gray)
        y = m(torch.zeros(1, 1 if a.gray else 3, a.img, a.img))
        print(f"Tham số khi huấn luyện (có BN): {sum(p.numel() for p in m.parameters()):,}; đầu ra {tuple(y.shape)}")
    for lanes in (16, 32, 64):
        print(f"  thời gian tính cận dưới @20 MHz, {lanes} làn MAC: {total / lanes / 20e6 * 1e3:.1f} ms")
    in_bytes = a.img * a.img * (1 if a.gray else 3)
    print(f"  ảnh vào {in_bytes:,} byte -> SPI 5 MHz khoảng {(in_bytes + 1) * 8 / 5e6 * 1e3:.1f} ms")


if __name__ == "__main__":
    main()
