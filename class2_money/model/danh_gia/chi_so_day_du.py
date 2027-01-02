"""Đủ bộ chỉ số độ chính xác của một mô hình chốt (golden số nguyên = FPGA), theo từng nguồn dữ liệu test.

Chạy (trong class2_money/):
    python model/danh_gia/chi_so_day_du.py --run M16_64c_ck5_s2_w4f8 --sources pub_hoang1910,single,single_b04
Ra: docs/ket_qua/chi_so_<run>.md, model/ket_qua/chi_so_<run>.json và
    figures/nham_lan/nham_<run>_<nguồn>_<tập>.png (ma trận nhầm lẫn: hàng = tờ thật, cột = máy đoán, ô = số ảnh)

Định nghĩa (bài toán phân loại 10 lớp, mỗi ảnh một nhãn), với một lớp c:
    TP = ảnh lớp c đoán đúng là c;  FP = ảnh lớp khác bị đoán thành c;  FN = ảnh lớp c đoán thành lớp khác
    Accuracy  = số ảnh đoán đúng / tổng số ảnh
    Precision = TP / (TP + FP)   "đã đọc là 50.000 thì đúng bao nhiêu phần"
    Recall    = TP / (TP + FN)   "tờ 50.000 đưa vào thì đọc ra được bao nhiêu phần"
    F1        = 2PR / (P + R)
    AP        = diện tích dưới đường precision–recall của lớp c khi hạ dần ngưỡng điểm (điểm = softmax của logit)
    mAP       = trung bình AP của 10 lớp
LƯU Ý: đây là mAP của bài PHÂN LOẠI, không có hộp nên không có IoU. Không so trực tiếp với mAP@0.5 của bài PHÁT HIỆN
(YOLO), nơi một dự đoán chỉ tính đúng khi IoU(hộp đoán, hộp thật) >= 0,5.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np

import config
import data
import evaluate
import golden_int


def average_precision(y, diem):
    """AP một lớp: y (0/1), diem (số thực). Nội suy kiểu COCO/VOC2010: precision lấy bao trên rồi tính diện tích."""
    if not y.any():
        return float("nan")
    thu_tu = np.argsort(-diem, kind="stable")
    y, diem = y[thu_tu], diem[thu_tu]
    cuoi = np.r_[np.nonzero(np.diff(diem))[0], len(y) - 1]      # các ảnh bằng điểm vào cùng một ngưỡng
    tp = np.cumsum(y)[cuoi]
    p, r = tp / (cuoi + 1), tp / y.sum()
    p = np.maximum.accumulate(p[::-1])[::-1]
    return float(np.sum(np.diff(np.r_[0.0, r]) * p))


def chi_so(y, logit):
    """y (N,), logit số thực (N, 10) (= logit số nguyên / 2^f_logit). Trả về dict chỉ số chung và theo lớp."""
    z = np.exp(logit - logit.max(axis=1, keepdims=True))
    xs = z / z.sum(axis=1, keepdims=True)
    doan = golden_int.top2(logit)[0]
    lop = []
    for c in range(config.NUM_CLASSES):
        tp, n, d = int(((doan == c) & (y == c)).sum()), int((y == c).sum()), int((doan == c).sum())
        p, r = tp / d if d else 0.0, tp / n if n else float("nan")
        f1 = 2 * p * r / (p + r) if n and p + r > 0 else (0.0 if n else float("nan"))
        lop.append({"lop": config.CLASS_VI[c], "so_anh": n, "precision": p, "recall": r, "f1": f1,
                    "ap": average_precision((y == c), xs[:, c])})
    co = [k for k in lop if k["so_anh"]]
    tb = {k: float(np.mean([m[k] for m in co])) for k in ("precision", "recall", "f1", "ap")}
    return {"so_anh": len(y), "accuracy": float((doan == y).mean()), "precision": tb["precision"], "recall": tb["recall"],
            "f1": tb["f1"], "map": tb["ap"], "theo_lop": lop, "nham_lan": ma_tran_nham(y, doan).tolist()}


def ma_tran_nham(y, doan):
    """Ma trận (10, 10): ô [thật, đoán] = số ảnh."""
    m = np.zeros((config.NUM_CLASSES,) * 2, dtype=int)
    np.add.at(m, (y, doan), 1)
    return m


def ve_ma_tran(m, tieu_de, duong_dan_png):
    """Màu = phần trăm trong hàng (lớp thật), nên lớp ít ảnh vẫn so được với lớp nhiều ảnh; chữ trong ô = số ảnh."""
    m = np.asarray(m)
    pt = 100 * m / np.maximum(m.sum(axis=1, keepdims=True), 1)
    fig, ax = plt.subplots(figsize=(7.4, 6.4))
    im = ax.imshow(pt, cmap="Blues", vmin=0, vmax=100)
    for i, j in np.argwhere(m > 0):
        ax.text(j, i, f"{m[i, j]:,}".replace(",", "."), ha="center", va="center", fontsize=8,
                color="white" if pt[i, j] > 55 else "black")
    ax.set_xticks(range(config.NUM_CLASSES), config.CLASS_VI, rotation=45, ha="right")
    ax.set_yticks(range(config.NUM_CLASSES), config.CLASS_VI)
    ax.set_xlabel("Máy đoán")
    ax.set_ylabel("Tờ thật")
    ax.set_title(tieu_de, fontsize=11)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03, label="% ảnh của lớp thật")
    fig.tight_layout()
    fig.savefig(duong_dan_png, dpi=150)
    plt.close(fig)


def bang(kq):
    d = ["| Tập test | Số ảnh | Accuracy | Precision | Recall | F1 | mAP (phân loại) |", "|---|---|---|---|---|---|---|"]
    d += [f"| `{s}` | {k['so_anh']:,} | {100*k['accuracy']:.1f} | {100*k['precision']:.1f} | {100*k['recall']:.1f} | "
          f"{100*k['f1']:.1f} | {100*k['map']:.1f} |" for s, k in kq.items()]
    for s, k in kq.items():
        d += ["", f"## Theo mệnh giá: `{s}`", "", "| Lớp | Số ảnh | Precision % | Recall % | F1 % | AP % |", "|---|---|---|---|---|---|"]
        d += [f"| {m['lop']} | {m['so_anh']} | " + " | ".join(f"{100*m[x]:.1f}" for x in ("precision", "recall", "f1", "ap")) + " |"
              for m in k["theo_lop"] if m["so_anh"]]
    return "\n".join(d)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="M16_64c_ck5_s2_w4f8")
    ap.add_argument("--sources", default="pub_hoang1910,single,single_b04")
    ap.add_argument("--split", default="test")
    a = ap.parse_args()
    f = config.export_dir_for(a.run) / "qparams.npz"
    meta, layers = golden_int.load_meta(f), golden_int.load_qparams(f)
    kq = {}
    for s in a.sources.split(","):
        ds = data.load_sources([s])
        idx = data.split(ds)[a.split]
        logit = evaluate.int_predictor(layers, meta["img"], meta["gray"])(ds, idx)
        kq[s] = chi_so(ds["label"][idx], logit)
        ve_ma_tran(kq[s]["nham_lan"], f"{a.run} (golden số nguyên) – {s}, {a.split}, {len(idx)} ảnh",
                   config.FIG_CONF / f"nham_{a.run}_{s}_{a.split}.png")
        print(s, {k: round(v, 4) for k, v in kq[s].items() if k not in ("theo_lop", "nham_lan")})
    dau = (f"# Chỉ số đầy đủ của `{a.run}` (golden số nguyên = FPGA)\n\n> Tự sinh bởi `python model/danh_gia/chi_so_day_du.py --run {a.run} "
           f"--sources {a.sources}`. Mỗi ảnh một lần nhìn, chưa ngưỡng, chưa bỏ phiếu. Precision, Recall, F1, AP là trung bình cộng các lớp "
           "(macro). mAP ở đây là của bài phân loại (không có hộp, không có IoU); định nghĩa ở đầu script.\n\n")
    (config.DOC_KQ / f"chi_so_{a.run}.md").write_text(dau + bang(kq) + "\n", encoding="utf-8")
    (config.KQ_DIR / f"chi_so_{a.run}.json").write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Ghi {config.DOC_KQ / f'chi_so_{a.run}.md'}")


if __name__ == "__main__":
    main()
