"""Lượng tử hóa bộ phân loại tờ tiền về số nguyên và kiểm tra khớp từng bit (cùng cách làm với Class 1).

Chạy (trong class2_money/):
    python model/luong_tu/quantize.py --run M8_64c                 # PTQ int8 từ mạng float
    python model/luong_tu/quantize.py --run M8_64c --wbits 4       # PTQ int4 (để thấy vì sao cần QAT), ghi vào export_M8_64c_ptq4
    python model/luong_tu/quantize.py --run M8_64c_w4              # mạng QAT: dùng đúng thang đã cố định khi huấn luyện

Các bước:
  1. Lấy mạng đã gộp BN (mạng float: gộp ở đây; mạng QAT: đã gộp sẵn) và kiểm tra gộp BN không đổi kết quả.
  2. Chọn thang: mạng QAT dùng thang đã cố định lúc QAT; mạng float thì hiệu chuẩn trên ảnh train (phân vị 99,99%
     của activation) và chọn số bit phần lẻ là LŨY THỪA CỦA 2 cho trọng số và activation từng tầng.
  3. Làm tròn trọng số về int8/int4, bias về int32, tính shift từng tầng (qat.quantize_layers).
  4. Kiểm tra: độ chính xác số nguyên so với float, và golden_int.py khớp từng bit với một cách tính thứ hai
     bằng PyTorch (float64).

Kết quả:
  model/exports/export_<run>/qparams.npz    tham số số nguyên (golden_int.py, export.py, Pi đọc file này)
  model/exports/export_<run>/qparams.json   bản dễ đọc
  model/results.md                  mục "Lượng tử hóa <run>"
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse
import json

import numpy as np
import torch
import torch.nn.functional as F

import config
import data
import evaluate
import golden_int
import qat
import report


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
    """Cách tính thứ hai, độc lập với golden_int.py: conv2d/linear của PyTorch trên float64.
    Số nguyên nhỏ hơn 2^53 biểu diễn chính xác trong float64, nên kết quả phải trùng từng bit."""
    x = torch.from_numpy(x_int.astype(np.float64))
    for q in q_layers:
        w, b = torch.from_numpy(q["w"].astype(np.float64)), torch.from_numpy(q["b"].astype(np.float64))
        if q["type"] == "conv":
            s = q["shift"]
            x = torch.floor((F.conv2d(x, w, b, padding=1) + 2 ** (s - 1)) / 2 ** s).clamp(0, 255)
            if q["pool"]:
                x = F.max_pool2d(x, 2)
        elif q["type"] == "head":
            x = F.conv2d(x, w[:, :, None, None], b)
        else:
            x = F.linear(torch.flatten(x, 1), w, b)
    return x.numpy().astype(np.int64)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, help="lượt chạy float (PTQ) hoặc QAT, ví dụ M8_64c, M8_64c_w4")
    ap.add_argument("--wbits", type=int, default=8, choices=[8, 4], help="chỉ dùng cho PTQ (mạng float)")
    ap.add_argument("--split", default="val", choices=["val", "test"], help="tập dùng để so độ chính xác")
    a = ap.parse_args()

    model, ck = evaluate.load_model(a.run)
    img, gray = ck["img"], ck["gray"]
    ds = data.load_sources(ck["sources"])
    parts = data.split(ds)
    idx = parts[a.split]
    is_qat = ck.get("kind") == "qat"
    to_x = lambda ids: torch.stack([data.to_tensor(v, gray) for v in data.plain_batch(ds, ids, img, gray)])

    # 1) Mạng đã gộp BN
    if is_qat:
        layers, qcfg = model.to_layers(), ck["qcfg"]
        print(f"[1] Mạng QAT ({ck['wbits']} bit): đã gộp BN từ lúc QAT, dùng thang cố định của QAT")
        run_out, how = a.run, "QAT"
    else:
        layers = qat.fold_bn(model)
        folded = qat.FoldedNet(layers).double().eval()
        with torch.no_grad():
            x = to_x(idx[:64]).double()
            diff = (model.double()(x) - folded(x, quant=False)).abs().max().item()
        model.float()
        print(f"[1] Gộp BN: sai khác logit lớn nhất {diff:.2e}")
        # 2) Hiệu chuẩn + chọn thang
        rng = np.random.default_rng(config.SEED)
        calib = to_x(rng.choice(parts["train"], min(config.CALIB_IMAGES, len(parts["train"])), replace=False))
        qcfg = qat.choose_qcfg(layers, qat.FoldedNet(layers).calib_amax(calib), a.wbits)
        run_out = a.run if a.wbits == 8 else f"{a.run}_ptq4"
        how = f"PTQ int{a.wbits}"

    # 3) Làm tròn về số nguyên
    q_layers = qat.quantize_layers(layers, qcfg)
    bad = [q["name"] for q in q_layers if q["type"] == "conv" and q["shift"] <= 0]
    if bad:
        print(f"CẢNH BÁO: shift <= 0 ở {bad} (golden vẫn tính đúng bằng dịch trái, nhưng RTL phải hỗ trợ)")
    meta = {"run": run_out, "from_ckpt": a.run, "how": how, "arch": ck["arch"], "img": img, "gray": gray,
            "classes": config.CLASSES, "denoms": config.DENOMS, "sources": ck["sources"],
            "f_logit": q_layers[-1]["f_acc"],
            "input": f"pixel uint8, f=8 (x = pixel/256), {'ảnh xám Y=(77R+150G+29B)>>8' if gray else 'R,G,B xen kẽ theo từng điểm ảnh'}"}
    out_dir = config.export_dir_for(run_out)
    save_qparams(q_layers, meta, out_dir)
    print(f"[2-3] Tham số từng tầng ({how}):")
    rows = []
    for q in q_layers:
        extra = (f"f_out {q['f_out']:2d} shift {q['shift']:2d} +pool" if q["type"] == "conv" else "(logit int32)")
        print(f"   {q['name']:6s} int{q['wbits']:<2d} f_in {q['f_in']:2d} fw {q['fw']:2d} -> {extra}  "
              f"trọng số {int(q['w'].min())}..{int(q['w'].max())}")
        rows.append(f"| {q['name']} | int{q['wbits']} | {q['f_in']} | {q['fw']} | {q.get('f_out', '–')} | "
                    f"{q.get('shift', '–')} | {int(q['w'].min())}..{int(q['w'].max())} |")

    # 4) Kiểm tra
    ql = golden_int.load_qparams(out_dir / "qparams.npz")
    res_f = evaluate.evaluate_frames(ds, idx, evaluate.float_predictor(model, img, gray))
    res_i = evaluate.evaluate_frames(ds, idx, evaluate.int_predictor(ql, img, gray))
    imgs = data.plain_batch(ds, idx[:64], img, gray)
    g = golden_int.infer(imgs, ql, gray)
    t = torch_int_forward(q_layers, golden_int.to_nchw(imgs, gray))
    same = bool((g == t).all())
    agree = float((res_f["cls"] == res_i["cls"]).mean())
    label_f = "QAT (làm tròn giả)" if is_qat else "float"
    print(f"[4] Độ chính xác tập {a.split}: {label_f} {res_f['acc']:.4f}  số nguyên {res_i['acc']:.4f}  "
          f"(chênh {res_i['acc'] - res_f['acc']:+.4f})")
    print(f"    golden_int và PyTorch khớp từng bit trên 64 ảnh: {'CÓ' if same else 'KHÔNG'}")
    print(f"    tỉ lệ khung có lớp dự đoán giống nhau ({label_f} và số nguyên): {agree:.1%}")
    n_w = sum(q["w"].size for q in q_layers)
    kb = sum(q["w"].size * q["wbits"] / 8 + q["b"].size * 4 for q in q_layers) / 1000
    body = (f"> Ghi bởi `python model/luong_tu/quantize.py --run {a.run}{f' --wbits {a.wbits}' if not is_qat else ''}` – {how}.\n\n"
            "| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |\n|---|---|---|---|---|---|---|\n"
            + "\n".join(rows) +
            f"\n\n{n_w:,} trọng số, khoảng {kb:.1f} KB (kể cả bias int32). Độ chính xác từng khung tập {a.split}: "
            f"{label_f} {res_f['acc']:.4f}, số nguyên {res_i['acc']:.4f} (chênh {res_i['acc'] - res_f['acc']:+.4f}); "
            f"{agree:.1%} khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: {'có' if same else 'KHÔNG'}.")
    report.update_section(f"Lượng tử hóa {run_out}", body)
    print(f"✓ Đã ghi {out_dir.relative_to(config.CLASS_ROOT).as_posix()}/qparams.npz và mục trong results.md")


if __name__ == "__main__":
    main()
