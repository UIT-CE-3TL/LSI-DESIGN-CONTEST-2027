"""Mạng phân loại tờ tiền M8 (chế độ 1): ảnh 64x64 -> 10 logit (nền + 9 mệnh giá).

    ảnh (C,64,64) --[conv3x3 + BN + ReLU + MaxPool2x2] x 4--> (c4, 4, 4) --flatten--> c4*16 --Linear--> 10 logit

Chỉ dùng Conv 3x3, ReLU, MaxPool 2x2, Linear, đúng bộ phép toán cả repo dùng (CLAUDE.md). Phần thân giống F8 của
class2_vehicle (8-16-32-32 kênh) nên các khối RTL dùng lại được; khác ở chỗ conv4 cũng có MaxPool và cuối là Linear.
BatchNorm chỉ dùng lúc huấn luyện; qat.py gộp nó vào trọng số conv trước khi lượng tử hóa.

Chạy:  python model/net.py [--arch M8] [--img 64] [--gray]   -> in số tham số, MAC từng tầng, thời gian ước lượng
Phần đếm tham số/MAC chỉ cần thư viện chuẩn; phần dựng mạng cần PyTorch.
"""

import argparse

import config

try:
    import torch
    import torch.nn as nn
except ImportError:                     # vẫn in được bảng tham số/MAC khi máy chưa có PyTorch
    torch, nn = None, None


if nn is not None:
    class MoneyNet(nn.Module):
        def __init__(self, channels=config.ARCHS[config.DEFAULT_ARCH], in_ch=3, img=config.IMG_SIZE,
                     num_classes=config.NUM_CLASSES):
            super().__init__()
            layers, c_in = [], in_ch
            for c in channels:                          # 4 khối conv, khối nào cũng có MaxPool
                layers += [nn.Conv2d(c_in, c, 3, padding=1, bias=False), nn.BatchNorm2d(c), nn.ReLU(inplace=True),
                           nn.MaxPool2d(2)]
                c_in = c
            self.features = nn.Sequential(*layers)
            side = img // 2 ** config.N_POOL
            self.fc = nn.Linear(c_in * side * side, num_classes)   # flatten theo thứ tự (kênh, hàng, cột)

        def forward(self, x):
            return self.fc(torch.flatten(self.features(x), 1))


def build(arch, img, gray):
    return MoneyNet(config.ARCHS[arch], in_ch=1 if gray else 3, img=img)


def layer_table(arch, img, gray):
    """List (tên, kênh vào, kênh ra, cạnh ảnh vào, số tham số sau gộp BN, MAC) cho từng tầng."""
    chans, c_in, s, rows = config.ARCHS[arch], 1 if gray else 3, img, []
    for i, c in enumerate(chans):
        rows.append((f"conv{i + 1}", c_in, c, s, c_in * c * 9 + c, s * s * c * c_in * 9))
        c_in, s = c, s // 2
    n_in = c_in * s * s
    rows.append(("fc", n_in, config.NUM_CLASSES, s, n_in * config.NUM_CLASSES + config.NUM_CLASSES,
                 n_in * config.NUM_CLASSES))
    return rows


def deploy_params(arch, img, gray):
    return sum(r[4] for r in layer_table(arch, img, gray))


def total_macs(arch, img, gray):
    return sum(r[5] for r in layer_table(arch, img, gray))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arch", default=config.DEFAULT_ARCH, choices=list(config.ARCHS))
    ap.add_argument("--img", type=int, default=config.IMG_SIZE)
    ap.add_argument("--gray", action="store_true")
    a = ap.parse_args()
    if a.img % 2 ** config.N_POOL:
        raise SystemExit(f"--img phải chia hết cho {2 ** config.N_POOL}")
    rows = layer_table(a.arch, a.img, a.gray)
    print(f"{a.arch}, ảnh {a.img}x{a.img} {'xám' if a.gray else 'màu'} -> {config.NUM_CLASSES} logit")
    print(f"  {'tầng':6s} {'vào':>5s} {'ra':>4s} {'cạnh':>5s} {'tham số':>9s} {'MAC':>12s}")
    for name, ci, co, s, p, m in rows:
        print(f"  {name:6s} {ci:5d} {co:4d} {s:5d} {p:9,d} {m:12,d}")
    total = total_macs(a.arch, a.img, a.gray)
    print(f"  tổng   {'':16s} {deploy_params(a.arch, a.img, a.gray):9,d} {total:12,d}")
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
