"""Mạng FOMO cho Class 2: chỉ có tích chập, đầu ra là một lưới, mỗi ô cho điểm của 5 lớp (nền + 4 loại xe).

    ảnh (C, S, S) --conv3x3+BN+ReLU+pool--> (c1, S/2) --...+pool--> (c2, S/4) --...+pool--> (c3, S/8)
                  --conv3x3+BN+ReLU--> (c4, S/8) --conv1x1--> (5, S/8, S/8)

Không có lớp Linear ở cuối, nên đầu ra giữ bố cục không gian: ô (i, j) của lưới ứng với vùng 8x8 điểm ảnh
(8i..8i+7, 8j..8j+7) của ảnh vào. Head conv 1x1 chính là một lớp Linear c4 -> 5 dùng chung cho mọi ô.
BatchNorm chỉ dùng lúc huấn luyện; quantize.py gộp nó vào trọng số conv trước khi lượng tử hóa.

Chạy:  python model/net.py [--arch F8] [--img 96] [--rgb]   -> in số tham số, số MAC và trường tiếp nhận
"""

import argparse

import torch
import torch.nn as nn

import config


class FomoNet(nn.Module):
    def __init__(self, channels=config.ARCHS[config.DEFAULT_ARCH], in_ch=1, num_classes=config.NUM_CLASSES):
        super().__init__()
        layers, c_in = [], in_ch
        for i, c in enumerate(channels):
            layers += [nn.Conv2d(c_in, c, 3, padding=1, bias=False), nn.BatchNorm2d(c), nn.ReLU(inplace=True)]
            if i < 3:                                   # 3 lần pool -> stride 8
                layers.append(nn.MaxPool2d(2))
            c_in = c
        self.features = nn.Sequential(*layers)
        self.head = nn.Conv2d(c_in, num_classes, 1)    # conv 1x1, có bias, không ReLU (ra logit)

    def forward(self, x):
        return self.head(self.features(x))


def build(arch, gray):
    return FomoNet(config.ARCHS[arch], in_ch=1 if gray else 3)


def count_params(model):
    return sum(p.numel() for p in model.parameters())


def deploy_params(arch, gray):
    """Số tham số sau khi gộp BN (con số phần cứng phải lưu): trọng số conv + bias mỗi kênh + head."""
    chans, c_in, n = config.ARCHS[arch], 1 if gray else 3, 0
    for c in chans:
        n += c_in * c * 9 + c
        c_in = c
    return n + c_in * config.NUM_CLASSES + config.NUM_CLASSES


def mac_per_layer(arch, img_size, gray):
    """Số phép nhân-cộng (MAC) từng tầng cho một ảnh. Conv tính ở độ phân giải TRƯỚC pool."""
    chans, c_in, s, out = config.ARCHS[arch], 1 if gray else 3, img_size, []
    for i, c in enumerate(chans):
        out.append((f"conv{i + 1}", s * s * c * c_in * 9))
        c_in = c
        if i < 3:
            s //= 2
    out.append(("head", s * s * config.NUM_CLASSES * c_in))
    return out


def receptive_field():
    """Trường tiếp nhận của một ô đầu ra (điểm ảnh): conv3x3 cộng 2*bước nhảy, pool cộng 1*bước nhảy."""
    rf, jump = 1, 1
    for i in range(4):
        rf += 2 * jump
        if i < 3:
            rf += jump
            jump *= 2
    return rf


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arch", default=config.DEFAULT_ARCH, choices=list(config.ARCHS))
    ap.add_argument("--img", type=int, default=config.IMG_SIZE)
    ap.add_argument("--rgb", action="store_true")
    a = ap.parse_args()
    gray = not a.rgb
    m = build(a.arch, gray)
    y = m(torch.zeros(1, 1 if gray else 3, a.img, a.img))
    macs = mac_per_layer(a.arch, a.img, gray)
    total = sum(v for _, v in macs)
    print(f"{a.arch}, ảnh {a.img}x{a.img} {'xám' if gray else 'RGB'} -> đầu ra {tuple(y.shape[1:])}")
    print(f"Tham số khi huấn luyện (có BN): {count_params(m):,}   sau khi gộp BN: {deploy_params(a.arch, gray):,}")
    for name, v in macs:
        print(f"  {name:6s} {v:>12,} MAC")
    print(f"  tổng   {total:>12,} MAC")
    for dsp in (16, 32):
        print(f"  thời gian tính cận dưới @20 MHz, {dsp} DSP: {total / dsp / 20e6 * 1e3:.1f} ms")
    print(f"Trường tiếp nhận mỗi ô: {receptive_field()} x {receptive_field()} điểm ảnh")


if __name__ == "__main__":
    main()
