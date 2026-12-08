"""Đánh giá mô hình đếm xe: Precision / Recall / F1 theo lớp và theo góc camera, sai số đếm (MAE).

Chạy:
    python model/evaluate.py --run F8_96g                 # mô hình float, tập test
    python model/evaluate.py --run F8_96g --int           # mô hình số nguyên (golden_int, cần quantize.py trước)
    python model/evaluate.py --run F8_96g --write         # ghi bảng vào model/results.md

Quy tắc chấm (giống mục "Đánh giá" của lộ trình):
  - Dự đoán = các ô sáng (postprocess.detect; --merge: gộp ô kề nhau thành cụm). Nhãn = tâm xe đủ lớn.
  - Một dự đoán ĐÚNG (TP) khi cùng lớp với một xe và ô của hai bên lệch không quá MATCH_CELLS ô theo
    mỗi chiều. Mỗi xe chỉ ghép với một dự đoán (ghép tham lam theo khoảng cách gần nhất).
  - Dự đoán thừa (FP): không ghép được với xe nào. Riêng dự đoán nằm cạnh một xe quá nhỏ thì bỏ qua.
  - Xe bị sót (FN): không có dự đoán nào ghép được.
  - P = TP/(TP+FP), R = TP/(TP+FN), F1 = 2PR/(P+R).
  - MAE theo lớp: trung bình mỗi ảnh của tổng |số xe đếm được − số xe thật| qua 4 lớp (nhầm loại bị tính 2 lần).
  - MAE tổng: trung bình |tổng số xe đếm được − tổng số xe thật| mỗi ảnh, không xét loại xe. So với "TB xe/ảnh"
    (số xe có nhãn trung bình mỗi ảnh): đoán 0 xe cho mọi ảnh thì MAE tổng bằng đúng con số này.
"""

import argparse

import numpy as np
import torch

import config
import data
import labels
import net
import postprocess


# ---- Ghép dự đoán với nhãn ---------------------------------------------------------------------
def match(dets, gt, ignored, radius=config.MATCH_CELLS, class_aware=True):
    """dets, gt: (n, 3) [lớp, cx, cy] tính bằng ô; ignored: (q, 2) [cx, cy] của xe quá nhỏ.
    Trả về (tp, fp, fn) là mảng độ dài NUM_CLASSES (theo lớp của nhãn với tp/fn, của dự đoán với fp)."""
    k = config.NUM_CLASSES
    tp, fp, fn = np.zeros(k, int), np.zeros(k, int), np.zeros(k, int)
    dc, gc = np.floor(dets[:, 1:3]).astype(int), np.floor(gt[:, 1:3]).astype(int)
    pairs = []
    for i in range(len(dets)):
        for j in range(len(gt)):
            if class_aware and dets[i, 0] != gt[j, 0]:
                continue
            if np.abs(dc[i] - gc[j]).max() <= radius:
                pairs.append((float(np.hypot(*(dets[i, 1:3] - gt[j, 1:3]))), i, j))
    used_d, used_g = set(), set()
    for _, i, j in sorted(pairs):
        if i not in used_d and j not in used_g:
            used_d.add(i)
            used_g.add(j)
            tp[int(gt[j, 0])] += 1
    ic = np.floor(ignored).astype(int).reshape(-1, 2)
    for i in range(len(dets)):
        if i in used_d:
            continue
        if len(ic) and (np.abs(ic - dc[i]).max(axis=1) <= radius).any():
            continue                                    # nằm cạnh xe quá nhỏ: không tính là sai
        fp[int(dets[i, 0])] += 1
    for j in range(len(gt)):
        if j not in used_g:
            fn[int(gt[j, 0])] += 1
    return tp, fp, fn


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)


# ---- Chạy mô hình ------------------------------------------------------------------------------
def load_model(run):
    ck = torch.load(config.CKPT_DIR / f"{run}.pt", map_location="cpu", weights_only=False)
    model = net.build(ck["arch"], ck["gray"])
    model.load_state_dict(ck["state_dict"])
    model.eval()
    return model, ck


def float_predictor(model):
    def run(batch_imgs, gray):
        x = torch.stack([data.to_tensor(im, gray) for im in batch_imgs])
        with torch.no_grad():
            logits = model(x).numpy()
        return [postprocess.argmax_map(l) for l in logits]
    return run


def int_predictor(qlayers):
    import golden_int

    def run(batch_imgs, gray):
        return list(golden_int.class_maps(np.stack(batch_imgs), qlayers, gray))
    return run


def evaluate(ds, idx, predictor, size, gray, merge=False, batch=128):
    """Chấm trên các ảnh idx. Trả về dict kết quả tổng, theo lớp, theo góc camera, MAE và danh sách lưới."""
    k = config.NUM_CLASSES
    agg = {v: np.zeros((3, k), int) for v in ("all", *config.VIEW_VI)}
    loc = np.zeros(3, int)                              # bỏ qua loại xe, chỉ xét vị trí
    abs_err, abs_total, n_gt, maps = [], [], [], []
    for s in range(0, len(idx), batch):
        part = idx[s:s + batch]
        items = [data.plain(ds["images"][j], ds["objs"][j], size) for j in part]
        cmaps = predictor([im for im, _ in items], gray)
        for j, (_, objs), cm in zip(part, items, cmaps):
            maps.append(cm)
            big, small = labels.split_objects(objs)
            gt = np.c_[big[:, 4], big[:, :2] / config.STRIDE].astype(np.float32)
            ign = small[:, :2] / config.STRIDE
            dets = postprocess.detect(cm, merge)
            tp, fp, fn = match(dets, gt, ign)
            for key in ("all", int(ds["view"][j])):
                if key in agg:
                    agg[key] += np.stack([tp, fp, fn])
            loc += np.array(match(dets, gt, ign, class_aware=False)).sum(1)
            pc = postprocess.count(dets, k)[1:]
            gc = np.bincount(gt[:, 0].astype(int), minlength=k)[1:k]
            abs_err.append(np.abs(pc - gc).sum())
            abs_total.append(abs(int(pc.sum()) - int(gc.sum())))
            n_gt.append(int(gc.sum()))
    return {"agg": agg, "loc": loc, "mae": float(np.mean(abs_err)) if abs_err else 0.0,
            "mae_total": float(np.mean(abs_total)) if abs_total else 0.0,
            "gt_mean": float(np.mean(n_gt)) if n_gt else 0.0, "n": len(idx), "maps": maps}


def table(res):
    """Bảng markdown: F1 theo lớp (cột) và theo góc camera (dòng)."""
    k = config.NUM_CLASSES
    head = "| Góc camera | Số xe có nhãn | " + " | ".join(f"F1 {config.CLASS_VI[c]}" for c in range(1, k)) \
           + " | P chung | R chung | F1 chung |\n|" + "---|" * (k + 4) + "\n"
    rows = []
    for key, name in [("all", "tất cả"), *config.VIEW_VI.items()]:
        a = res["agg"][key]
        if a.sum() == 0:
            continue
        f1s = []
        for c in range(1, k):
            tp, fp, fn = a[:, c]
            f1s.append("–" if tp + fp + fn == 0 else f"{prf(tp, fp, fn)[2]:.3f}")
        p, r, f = prf(*a[:, 1:].sum(1))
        rows.append(f"| {name} | {int(a[[0, 2], 1:].sum())} | " + " | ".join(f1s)
                    + f" | {p:.3f} | {r:.3f} | **{f:.3f}** |")
    p, r, f = prf(*res["loc"])
    foot = (f"\n\nChỉ xét vị trí, bỏ qua loại xe: P {p:.3f}, R {r:.3f}, "
            f"F1 {f:.3f}.\n\nSai số đếm trên {res['n']} ảnh: MAE theo lớp {res['mae']:.2f}, "
            f"MAE tổng số xe {res['mae_total']:.2f} (trung bình {res['gt_mean']:.2f} xe có nhãn mỗi ảnh).")
    return head + "\n".join(rows) + foot


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, help="tên lượt chạy, ví dụ F8_96g")
    ap.add_argument("--int", action="store_true", help="dùng mô hình số nguyên (golden_int)")
    ap.add_argument("--split", default="test", choices=["train", "val", "test"])
    ap.add_argument("--sources", default=None, help="mặc định: các nguồn đã dùng khi huấn luyện")
    ap.add_argument("--merge", action="store_true", help="gộp các ô cùng lớp kề nhau thành một xe")
    ap.add_argument("--write", action="store_true", help="ghi bảng vào model/results.md")
    a = ap.parse_args()

    model, ck = load_model(a.run)
    sources = a.sources.split(",") if a.sources else ck["sources"]
    ds = data.load_sources(sources)
    idx = data.split(ds)[a.split]
    if a.int:
        import golden_int
        predictor = int_predictor(golden_int.load_qparams(config.export_dir_for(a.run) / "qparams.npz"))
    else:
        predictor = float_predictor(model)
    res = evaluate(ds, idx, predictor, ck["img"], ck["gray"], merge=a.merge)
    kind = ("số nguyên" if a.int else "float") + (", gộp ô" if a.merge else "")
    title = f"Đánh giá {a.run} ({kind}, tập {a.split}, nguồn {','.join(sources)})"
    print(title)
    print(table(res))
    if a.write:
        import report
        report.update_section(title, table(res))
        print(f"✓ Đã ghi vào {config.RESULTS_FILE.relative_to(config.REPO_ROOT)}")


if __name__ == "__main__":
    main()
