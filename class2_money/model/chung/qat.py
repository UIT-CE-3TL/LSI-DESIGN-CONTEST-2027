"""Lượng tử hóa dùng chung: gộp BN, chọn thang lũy thừa của 2, làm tròn giả để huấn luyện kèm lượng tử hóa (QAT).
Dùng cho cả bộ phân loại (net.py, tầng cuối "fc") và bộ tìm tờ (finder.py, tầng cuối "head" = conv 1x1 từng ô).

Dùng ở hai nơi:
  - train.py --qat:  tinh chỉnh mạng khi trọng số/activation bị làm tròn giả về int8 hoặc int4 (QAT);
  - quantize.py:     lượng tử hóa thật (ra số nguyên) từ mạng float (PTQ) hoặc từ mạng QAT.

Ý chính của QAT ở đây: phép làm tròn giả GIỐNG HỆT golden_int.py, nên mạng QAT và golden cho cùng kết quả.
    trọng số:   w_q = clamp(round(w·2^fw), −qmax, qmax) / 2^fw            (qmax = 127 với int8, 7 với int4)
    bias:       b_q = round(b·2^f_acc) / 2^f_acc,   f_acc = f_in + fw
    activation: a_q = clamp(floor(acc·2^f_out + 0.5), 0, 255) / 2^f_out   (= (acc_int + 2^(s−1)) >> s của golden)
    ảnh vào:    x = pixel/256 đã nằm đúng lưới f = 8, không cần làm tròn.
Ở bước truyền ngược, phép làm tròn được coi như hàm đồng nhất (straight-through estimator, STE): gradient đi thẳng.
Mọi thang là lũy thừa của 2 (chỉ có fw, f_out là số nguyên), nên phần cứng chỉ cần dịch bit.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

import config

INPUT_FRAC = 8              # ảnh vào: x = pixel / 2^8


# ---- Gộp BatchNorm -----------------------------------------------------------------------------
def fold_bn(model):
    """MoneyNet (float, có BN) -> list tầng float64 đã gộp BN: dict name, type, w, b, pool.
    BN lúc suy luận: y = γ·(z − μ)/√(σ²+ε) + β. Đặt k = γ/√(σ²+ε):  W' = k·W,  b' = k·(b − μ) + β."""
    mods, layers, i, idx = list(model.features), [], 0, 1
    while i < len(mods):
        conv, bn = mods[i], mods[i + 1]
        w = conv.weight.detach().double().numpy()
        b = conv.bias.detach().double().numpy() if conv.bias is not None else np.zeros(w.shape[0])
        k = (bn.weight / torch.sqrt(bn.running_var + bn.eps)).detach().double().numpy()
        w = w * k[:, None, None, None]
        b = k * (b - bn.running_mean.detach().double().numpy()) + bn.bias.detach().double().numpy()
        i += 3                                          # conv, bn, relu
        pool = i < len(mods) and isinstance(mods[i], nn.MaxPool2d)
        i += int(pool)
        layers.append({"name": f"conv{idx}", "type": "conv", "w": w, "b": b, "pool": bool(pool)})
        idx += 1
    if hasattr(model, "head"):                          # bộ tìm tờ (finder.py): conv 1x1 cho từng ô của lưới
        w = model.head.weight.detach().double().numpy()
        layers.append({"name": "head", "type": "head", "w": w.reshape(w.shape[0], w.shape[1]),
                       "b": model.head.bias.detach().double().numpy(), "pool": False})
    else:
        layers.append({"name": "fc", "type": "fc", "w": model.fc.weight.detach().double().numpy(),
                       "b": model.fc.bias.detach().double().numpy(), "pool": False})
    return layers


# ---- Làm tròn giả (dùng trong QAT) -------------------------------------------------------------
def round_ste(x):
    return x + (torch.round(x) - x).detach()


def floor_half_ste(x):
    """floor(x + 0.5) – cách làm tròn của golden (cộng nửa rồi dịch phải)."""
    return x + (torch.floor(x + 0.5) - x).detach()


def fq_weight(w, fw, bits):
    qmax = 2 ** (bits - 1) - 1
    return torch.clamp(round_ste(w * 2.0 ** fw), -qmax, qmax) / 2.0 ** fw


def fq_act(acc, f_out):
    return torch.clamp(floor_half_ste(acc * 2.0 ** f_out), 0, 255) / 2.0 ** f_out


class FoldedNet(nn.Module):
    """Mạng đã gộp BN (conv có bias, không BN). quant=True thì chạy với làm tròn giả theo self.qcfg."""

    def __init__(self, layers):
        super().__init__()
        self.names = [L["name"] for L in layers]
        self.types = [L["type"] for L in layers]
        self.pools = [bool(L["pool"]) for L in layers]
        self.w = nn.ParameterList([nn.Parameter(torch.tensor(L["w"], dtype=torch.float32)) for L in layers])
        self.b = nn.ParameterList([nn.Parameter(torch.tensor(L["b"], dtype=torch.float32)) for L in layers])
        self.qcfg = None                                # list dict wbits, fw, f_out (đặt bởi set_qcfg)

    def forward(self, x, quant=None):
        quant = (self.qcfg is not None) if quant is None else quant
        f_in = INPUT_FRAC
        for i, (t, pool) in enumerate(zip(self.types, self.pools)):
            w, b = self.w[i], self.b[i]
            if quant:
                q = self.qcfg[i]
                w = fq_weight(w, q["fw"], q["wbits"])
                f_acc = f_in + q["fw"]
                b = round_ste(b * 2.0 ** f_acc) / 2.0 ** f_acc
            if t == "conv":
                x = F.conv2d(x, w, b, padding=1)
                x = fq_act(x, self.qcfg[i]["f_out"]) if quant else F.relu(x)
                if pool:
                    x = F.max_pool2d(x, 2)
                if quant:
                    f_in = self.qcfg[i]["f_out"]
            elif t == "head":                           # conv 1x1 = Linear dùng chung cho mọi ô
                x = F.conv2d(x, w[:, :, None, None], b)
            else:
                x = F.linear(torch.flatten(x, 1), w, b)
        return x

    def to_layers(self):
        """Trọng số hiện tại -> list tầng float64 (để quantize.py lượng tử hóa thật)."""
        return [{"name": n, "type": t, "pool": p, "w": w.detach().double().numpy(), "b": b.detach().double().numpy()}
                for n, t, p, w, b in zip(self.names, self.types, self.pools, self.w, self.b)]

    @torch.no_grad()
    def calib_amax(self, x):
        """Phân vị PERCENTILE của activation (sau ReLU, trước pool) từng tầng conv, chạy float."""
        out = []
        for i, (t, pool) in enumerate(zip(self.types, self.pools)):
            if t != "conv":
                break
            y = F.relu(F.conv2d(x, self.w[i], self.b[i], padding=1))
            out.append(float(np.percentile(y.numpy(), config.PERCENTILE)))
            x = F.max_pool2d(y, 2) if pool else y
        return out


# ---- Chọn thang lũy thừa của 2 -----------------------------------------------------------------
def frac_bits_for(max_abs, q_max):
    """Số bit phần lẻ f lớn nhất sao cho max_abs · 2^f <= q_max."""
    return int(np.floor(np.log2(q_max / max(max_abs, 1e-12))))


def choose_fw(w, bits):
    """Thử f0 (không cắt giá trị nào) và f0+1 (cắt vài trọng số lớn nhất nhưng lưới mịn gấp đôi),
    lấy cái có sai số bình phương nhỏ hơn. Với int4 lưới rất thô nên lựa chọn này đáng kể."""
    qmax = 2 ** (bits - 1) - 1
    f0 = frac_bits_for(np.abs(w).max(), qmax)
    err = {f: float(np.mean((np.clip(np.round(w * 2.0 ** f), -qmax, qmax) / 2.0 ** f - w) ** 2)) for f in (f0, f0 + 1)}
    return min(err, key=err.get)


def choose_qcfg(layers, a_maxes, wbits, first_last_bits=None):
    """Chọn (wbits, fw, f_out) cho từng tầng. first_last_bits: giữ conv1 và fc ở số bit này (ví dụ 8 khi wbits=4)."""
    qcfg, n = [], len(layers)
    for i, L in enumerate(layers):
        bits = first_last_bits if (first_last_bits and i in (0, n - 1)) else wbits
        q = {"wbits": int(bits), "fw": choose_fw(L["w"], bits)}
        if L["type"] == "conv":
            q["f_out"] = frac_bits_for(a_maxes[i], 255)
        qcfg.append(q)
    return qcfg


def quantize_layers(layers, qcfg):
    """Lượng tử hóa thật: list tầng float64 + qcfg -> list tầng số nguyên (định dạng golden_int.py)."""
    out, f_in = [], INPUT_FRAC
    for L, q in zip(layers, qcfg):
        qmax = 2 ** (q["wbits"] - 1) - 1
        fw, f_acc = q["fw"], f_in + q["fw"]
        wq = np.clip(np.round(L["w"] * 2.0 ** fw), -qmax, qmax).astype(np.int8)    # int4 cũng lưu trong int8
        bq = np.round(L["b"] * 2.0 ** f_acc).astype(np.int64)
        assert np.abs(bq).max() < 2 ** 31, f"bias tầng {L['name']} tràn int32"
        d = {"name": L["name"], "type": L["type"], "wbits": q["wbits"], "f_in": f_in, "fw": fw, "f_acc": f_acc,
             "w": wq, "b": bq.astype(np.int32), "pool": bool(L["pool"])}
        if L["type"] == "conv":
            d.update(f_out=q["f_out"], shift=f_acc - q["f_out"])
            f_in = q["f_out"]
        out.append(d)
    return out
