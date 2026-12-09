"""Gộp BatchNorm và lượng tử hóa mạng đếm xe về số nguyên (cùng cách làm với Class 1).

Chạy:  python model/quantize.py --run F8_96g [--conv1-bits 16]

Các bước:
  1. Gộp BN vào trọng số/bias của conv đứng trước -> mạng chỉ còn Conv 3x3, ReLU, MaxPool, Conv 1x1.
  2. Hiệu chuẩn: chạy 1.000 ảnh train qua mạng float, đo phân vị 99,99% của activation từng tầng.
  3. Chọn số bit phần lẻ là LŨY THỪA CỦA 2 cho trọng số và activation từng tầng, nên phép đổi thang
     trong phần cứng chỉ là dịch phải (không cần bộ nhân).
  4. Làm tròn trọng số về int8 (conv1 có thể int16), bias về int32; tính shift từng tầng.
  5. Kiểm tra: F1 của bản số nguyên so với bản float, và so khớp từng bit giữa golden_int.py với một cách
     tính thứ hai bằng PyTorch.

Kết quả:
  model/export_<run>/qparams.npz    tham số số nguyên (golden_int.py, export.py đọc file này)
  model/export_<run>/qparams.json   bản dễ đọc
  model/results.md                  mục "Lượng tử hóa <run>"
"""

import argparse
import json

import numpy as np
import torch
import torch.nn.functional as F

import config
import data
import evaluate
import golden_int
import report

PERCENTILE = 99.99      # bỏ 0,01% giá trị lớn bất thường khi chọn thang activation


def fold_bn(model):
    """Trả về list tầng float64 sau khi gộp BN.
    BN lúc suy luận: y = gamma * (z - mean) / sqrt(var + eps) + beta. Đặt k = gamma / sqrt(var + eps):
        W' = k * W,   b' = k * (b - mean) + beta     (mỗi kênh ra một hệ số k)."""
    mods, layers, i, idx = list(model.features), [], 0, 1
    while i < len(mods):
        conv, bn = mods[i], mods[i + 1]
        w = conv.weight.detach().double().numpy()
        b = conv.bias.detach().double().numpy() if conv.bias is not None else np.zeros(w.shape[0])
        k = (bn.weight / torch.sqrt(bn.running_var + bn.eps)).detach().double().numpy()
        w = w * k[:, None, None, None]
        b = k * (b - bn.running_mean.detach().double().numpy()) + bn.bias.detach().double().numpy()
        i += 3                                          # conv, bn, relu
        pool = i < len(mods) and isinstance(mods[i], torch.nn.MaxPool2d)
        i += int(pool)
        layers.append({"name": f"conv{idx}", "type": "conv", "w": w, "b": b, "pool": pool})
        idx += 1
    h = model.head
    layers.append({"name": "head", "type": "head", "w": h.weight.detach().double().numpy()[:, :, 0, 0],
                   "b": h.bias.detach().double().numpy()})
    return layers


def float_forward(layers, x):
    """Mạng đã gộp BN chạy bằng số thực. x: (N,C,S,S) float64 = pixel/256. Trả về logit (N,5,G,G)."""
    for L in layers:
        w, b = torch.from_numpy(L["w"]), torch.from_numpy(L["b"])
        if L["type"] == "conv":
            x = F.relu(F.conv2d(x, w, b, padding=1))
            if L["pool"]:
                x = F.max_pool2d(x, 2)
        else:
            x = torch.einsum("nchw,kc->nkhw", x, w) + b[None, :, None, None]
    return x


def calib_amax(layers, x):
    out = []
    with torch.no_grad():
        for L in layers:
            if L["type"] != "conv":
                break
            y = F.relu(F.conv2d(x, torch.from_numpy(L["w"]), torch.from_numpy(L["b"]), padding=1))
            out.append(float(np.percentile(y.numpy(), PERCENTILE)))
            x = F.max_pool2d(y, 2) if L["pool"] else y
    return out


def frac_bits_for(max_abs, q_max):
    """Số bit phần lẻ f lớn nhất sao cho max_abs * 2^f <= q_max."""
    return int(np.floor(np.log2(q_max / max(max_abs, 1e-12))))


def quantize(layers, calib_x, conv1_bits=8):
    a_maxes = calib_amax(layers, calib_x)
    q_layers, f_in = [], 8                              # ảnh vào: pixel/256 -> 8 bit phần lẻ
    for i, L in enumerate(layers):
        wbits = conv1_bits if i == 0 else 8
        w_max = 2 ** (wbits - 1) - 1
        fw = frac_bits_for(np.abs(L["w"]).max(), w_max)
        wq = np.clip(np.round(L["w"] * 2.0 ** fw), -w_max - 1, w_max).astype(np.int8 if wbits == 8 else np.int16)
        f_acc = f_in + fw
        bq = np.round(L["b"] * 2.0 ** f_acc).astype(np.int64)
        assert np.abs(bq).max() < 2 ** 31, f"bias tầng {L['name']} tràn int32"
        q = {"name": L["name"], "type": L["type"], "wbits": wbits, "f_in": f_in, "fw": fw, "f_acc": f_acc,
             "w": wq, "b": bq.astype(np.int32)}
        if L["type"] == "conv":
            f_out = frac_bits_for(a_maxes[i], 255)
            q.update(f_out=f_out, shift=f_acc - f_out, a_max=a_maxes[i], pool=bool(L["pool"]))
            assert q["shift"] > 0, f"shift tầng {L['name']} không dương"
            f_in = f_out
        q_layers.append(q)
    return q_layers


def save_qparams(q_layers, meta_extra, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    meta = {**meta_extra, "layers": [{k: v for k, v in q.items() if k not in ("w", "b")} for q in q_layers]}
    arrays = {}
    for i, q in enumerate(q_layers):
        arrays[f"w{i}"], arrays[f"b{i}"] = q["w"], q["b"]
        meta["layers"][i].update(w_shape=list(q["w"].shape), w_range=[int(q["w"].min()), int(q["w"].max())],
                                 b_range=[int(q["b"].min()), int(q["b"].max())])
    np.savez(out_dir / "qparams.npz", meta=json.dumps(meta), **arrays)
    (out_dir / "qparams.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")


def torch_int_forward(q_layers, x_int):
    """Cách tính thứ hai, độc lập với golden_int.py: conv2d của PyTorch trên float64.
    Số nguyên nhỏ hơn 2^53 biểu diễn chính xác trong float64, nên kết quả phải trùng từng bit."""
    x = torch.from_numpy(x_int.astype(np.float64))
    for q in q_layers:
        w, b = torch.from_numpy(q["w"].astype(np.float64)), torch.from_numpy(q["b"].astype(np.float64))
        if q["type"] == "conv":
            s = q["shift"]
            x = torch.floor((F.conv2d(x, w, b, padding=1) + 2 ** (s - 1)) / 2 ** s).clamp(0, 255)
            if q["pool"]:
                x = F.max_pool2d(x, 2)
        else:
            x = torch.einsum("nchw,kc->nkhw", x, w) + b[None, :, None, None]
    return x.numpy().astype(np.int64)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, help="tên lượt chạy, ví dụ F8_96g")
    ap.add_argument("--conv1-bits", type=int, choices=[8, 16], default=8)
    ap.add_argument("--split", default="test", choices=["val", "test"], help="tập dùng để so F1")
    a = ap.parse_args()

    model, ck = evaluate.load_model(a.run)
    size, gray = ck["img"], ck["gray"]
    ds = data.load_sources(ck["sources"])
    parts = data.split(ds)
    idx = parts[a.split]
    to_x = lambda ids: torch.stack([data.to_tensor(data.plain(ds["images"][j], ds["objs"][j], size)[0], gray)
                                    for j in ids]).double()

    # 1) Gộp BN và kiểm tra
    layers = fold_bn(model)
    with torch.no_grad():
        x = to_x(idx[:64])
        diff = (model(x.float()).double() - float_forward(layers, x)).abs().max().item()
    print(f"[1] Gộp BN: sai khác logit lớn nhất {diff:.2e}")

    # 2–4) Hiệu chuẩn + lượng tử hóa
    rng = np.random.default_rng(config.SEED)
    calib = to_x(rng.choice(parts["train"], min(1000, len(parts["train"])), replace=False))
    q_layers = quantize(layers, calib, a.conv1_bits)
    meta = {"run": a.run, "arch": ck["arch"], "img": size, "gray": gray, "stride": config.STRIDE,
            "classes": config.CLASSES, "sources": ck["sources"],
            "input": f"pixel uint8, f=8 (x = pixel/256), {'ảnh xám Y=(77R+150G+29B)>>8' if gray else 'R,G,B'}"}
    out_dir = config.export_dir_for(a.run)
    save_qparams(q_layers, meta, out_dir)
    print("[2-4] Tham số từng tầng:")
    rows = []
    for q in q_layers:
        extra = (f"f_out {q['f_out']:2d} shift {q['shift']:2d}{' +pool' if q['pool'] else ''}"
                 if q["type"] == "conv" else "(logit int32)")
        print(f"   {q['name']:6s} int{q['wbits']:<2d} f_in {q['f_in']:2d} fw {q['fw']:2d} -> {extra}")
        rows.append(f"| {q['name']} | int{q['wbits']} | {q['f_in']} | {q['fw']} | "
                    f"{q.get('f_out', '–')} | {q.get('shift', '–')} | {'có' if q.get('pool') else 'không'} |")

    # 5) Kiểm tra: F1 float (đã gộp BN) và F1 số nguyên; so khớp từng bit
    ql = golden_int.load_qparams(out_dir / "qparams.npz")
    res_f = evaluate.evaluate(ds, idx, evaluate.float_predictor(model), size, gray)
    res_i = evaluate.evaluate(ds, idx, evaluate.int_predictor(ql), size, gray)
    f1_f = evaluate.prf(*res_f["agg"]["all"][:, 1:].sum(1))[2]
    f1_i = evaluate.prf(*res_i["agg"]["all"][:, 1:].sum(1))[2]
    imgs = np.stack([data.plain(ds["images"][j], ds["objs"][j], size)[0] for j in idx[:50]])
    g = golden_int.infer(imgs, ql, gray)
    t = torch_int_forward(q_layers, golden_int.to_nchw(imgs, gray))
    same = bool((g == t).all())
    same_maps = float(np.mean([(a_ == b_).all() for a_, b_ in zip(res_f["maps"], res_i["maps"])]))
    print(f"[5] F1 tập {a.split}: float {f1_f:.3f}  số nguyên {f1_i:.3f}  (chênh {f1_i - f1_f:+.3f})")
    print(f"    golden_int và PyTorch khớp từng bit trên 50 ảnh: {'CÓ' if same else 'KHÔNG'}")
    print(f"    tỉ lệ ảnh có lưới mã lớp float và số nguyên giống hệt: {same_maps:.1%}")

    body = (f"> Ghi bởi `python model/quantize.py --run {a.run} --conv1-bits {a.conv1_bits}`.\n\n"
            "| Tầng | Trọng số | f_in | fw | f_out | shift | Pool |\n|---|---|---|---|---|---|---|\n"
            + "\n".join(rows) +
            f"\n\nF1 tập {a.split}: float {f1_f:.3f}, số nguyên {f1_i:.3f} (chênh {f1_i - f1_f:+.3f}). "
            f"golden_int khớp từng bit với cách tính PyTorch: {'có' if same else 'KHÔNG'}.")
    report.update_section(f"Lượng tử hóa {a.run}", body)
    print(f"✓ Đã ghi {out_dir.relative_to(config.CLASS_ROOT).as_posix()}/qparams.npz và mục trong results.md")


if __name__ == "__main__":
    main()
