"""Chấm điểm bộ phân loại tờ tiền: từng khung và SAU BỎ PHIẾU (điều người dùng thật sự nghe).

Chạy (trong class2_money/):
    python model/chung/evaluate.py --run M8_64c                     # mô hình float, tập val
    python model/chung/evaluate.py --run M8_64c --int --write       # golden số nguyên (= FPGA), ghi results.md
    python model/chung/evaluate.py --run M8_64c --int --split test  # CHỈ chạy test khi đã chốt mô hình và ngưỡng

Báo cáo (xem docs/thiet_ke/HUAN_LUYEN_DANH_GIA.md mục 4):
  1) Từng khung: độ chính xác, theo lớp, theo điều kiện (cond), ma trận nhầm lẫn, số tiền sai trung bình.
  2) Sau bỏ phiếu (bo_phieu.py chạy lại trên chuỗi khung của từng video, theo đúng thứ tự thời gian):
       tỉ lệ đọc sai, tỉ lệ đọc được, tỉ lệ "chưa rõ", thời gian đến khi đọc, số lần đọc nhầm trên video nền.
Ngưỡng (T, K, N) lấy từ model/exports/export_<run>/nguong.json nếu có (do chon_nguong.py ghi), không thì lấy mặc định
trong config.py.

PyTorch chỉ cần khi chấm mô hình float; chấm golden (--int) chỉ cần NumPy.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse
import json

import numpy as np

import bo_phieu
import config
import data
import golden_int
import report


# ---- Nạp mô hình và tạo hàm dự đoán ------------------------------------------------------------
def load_model(run):
    """Checkpoint float (MoneyNet) hoặc QAT (FoldedNet có qcfg). Trả về (model, checkpoint)."""
    import torch
    import net
    import qat
    ck = torch.load(config.CKPT_DIR / f"{run}.pt", map_location="cpu", weights_only=False)
    if ck.get("kind") == "qat":
        model = qat.FoldedNet(ck["layers"])
        model.load_state_dict(ck["state_dict"])
        model.qcfg = ck["qcfg"]
    else:
        model = net.build(ck["arch"], ck["img"], ck["gray"])
        model.load_state_dict(ck["state_dict"])
    model.eval()
    return model, ck


def float_predictor(model, img, gray, batch=512):
    """Hàm (ds, idx) -> logit số thực (N, 10). Mô hình QAT thì chạy với làm tròn giả."""
    import torch

    def predict(ds, idx):
        out = []
        with torch.no_grad():
            for i in range(0, len(idx), batch):
                x = data.plain_batch(ds, idx[i:i + batch], img, gray)
                t = torch.stack([data.to_tensor(v, gray) for v in x])
                out.append(model(t).double().numpy())
        return np.concatenate(out) if out else np.zeros((0, config.NUM_CLASSES))
    return predict


def int_predictor(layers, img, gray):
    """Hàm (ds, idx) -> logit của golden số nguyên, đổi sang số thực (chia 2^f_logit) để so được với float."""
    scale = golden_int.logit_scale(layers)

    def predict(ds, idx):
        x = data.plain_batch(ds, idx, img, gray)
        return golden_int.predict(x, layers, gray)[2] / scale
    return predict


def load_thresholds(run):
    f = config.export_dir_for(run) / "nguong.json"
    if f.exists():
        d = json.loads(f.read_text(encoding="utf-8"))
        return {"T": d["T"], "K": d["K"], "N": d["N"]}, str(f.relative_to(config.CLASS_ROOT))
    return {"T": config.MARGIN_T, "K": config.VOTE_K, "N": config.VOTE_N}, "mặc định trong config.py"


# ---- Chấm từng khung ---------------------------------------------------------------------------
def evaluate_frames(ds, idx, predictor):
    logits = predictor(ds, idx)
    cls, margin = golden_int.top2(logits)
    y = ds["label"][idx]
    conf = np.zeros((config.NUM_CLASSES, config.NUM_CLASSES), np.int64)
    np.add.at(conf, (y, cls), 1)
    den = np.array(config.DENOMS)
    wrong_money = (y > 0) & (cls > 0) & (cls != y)
    return {"idx": idx, "y": y, "cls": cls, "margin": margin, "logits": logits, "conf": conf,
            "acc": float((cls == y).mean()) if len(y) else 0.0,
            "per_class": [float((cls[y == c] == c).mean()) if (y == c).any() else float("nan")
                          for c in range(config.NUM_CLASSES)],
            "money_err": float(np.abs(den[cls[wrong_money]] - den[y[wrong_money]]).mean()) if wrong_money.any() else 0.0,
            "n_wrong_money": int(wrong_money.sum())}


# ---- Mô phỏng bỏ phiếu trên từng video ---------------------------------------------------------
def simulate_videos(ds, res, T, K, N, fps=config.FRAME_FPS):
    """Chạy bo_phieu trên chuỗi khung của từng video (theo cột frame). Trả về dict chỉ số + chi tiết từng video."""
    idx = res["idx"]
    videos = {}
    for k, j in enumerate(idx):
        videos.setdefault(ds["video"][j], []).append((int(ds["frame"][j]), k))
    rows, den = [], np.array(config.DENOMS)
    for v, items in videos.items():
        items.sort()
        ks = [k for _, k in items]
        label = int(res["y"][ks[0]])
        events = bo_phieu.mo_phong([(res["cls"][k], res["margin"][k]) for k in ks], T=T, K=K, N=N)
        reads = [(i, c) for i, e, c in events if e == "doc"]
        unsure = any(e == "chua_ro" for _, e, _ in events)
        wrong = [c for _, c in reads if c != label]
        first_ok = next((i for i, c in reads if c == label), None)
        rows.append({"video": str(v), "label": label, "reads": [c for _, c in reads], "unsure": unsure,
                     "wrong": bool(wrong), "correct": bool(reads) and not wrong and reads[0][1] == label,
                     "t_read": (first_ok + 1) / fps if first_ok is not None else None,
                     "money_err": int(max(abs(den[c] - den[label]) for c in wrong)) if wrong and label > 0 else 0,
                     "frames": len(ks), "cond": str(ds["cond"][idx[ks[0]]])})
    money = [r for r in rows if r["label"] > 0]
    bg = [r for r in rows if r["label"] == 0]
    n = max(len(money), 1)
    t = [r["t_read"] for r in money if r["t_read"] is not None]
    bg_hours = sum(r["frames"] for r in bg) / fps / 3600
    false_alarm = sum(len(r["reads"]) for r in bg)
    return {"rows": rows, "n_money": len(money), "n_bg": len(bg),
            "doc_sai": sum(r["wrong"] for r in money) / n,
            "doc_duoc": sum(r["correct"] for r in money) / n,
            "chua_ro": sum(r["unsure"] and not r["reads"] for r in money) / n,
            "im_lang": sum(not r["reads"] and not r["unsure"] for r in money) / n,
            "t_tb": float(np.mean(t)) if t else float("nan"),
            "doc_lap": sum(max(0, len(r["reads"]) - 1) for r in money if not r["wrong"]),
            "nham_nen": false_alarm, "nham_nen_moi_gio": false_alarm / bg_hours if bg_hours else 0.0,
            "tien_sai_tb": float(np.mean([r["money_err"] for r in money if r["wrong"]])) if any(r["wrong"] for r in money) else 0.0}


# ---- In và ghi kết quả -------------------------------------------------------------------------
def frame_table(ds, res):
    lines = ["| Lớp | Số khung | Đúng |", "|---|---|---|"]
    for c in range(config.NUM_CLASSES):
        n = int((res["y"] == c).sum())
        if n:
            lines.append(f"| {config.CLASS_VI[c]} | {n} | {res['per_class'][c]:.3f} |")
    conds = ds["cond"][res["idx"]]
    lines += ["", "| Điều kiện | Số khung | Đúng |", "|---|---|---|"]
    for cnd in np.unique(conds):
        m = conds == cnd
        lines.append(f"| {cnd} | {int(m.sum())} | {float((res['cls'][m] == res['y'][m]).mean()):.3f} |")
    return "\n".join(lines)


def vote_table(v, thr):
    return ("| Chỉ số (sau bỏ phiếu) | Giá trị |\n|---|---|\n"
            f"| Ngưỡng | T = {thr['T']:.2f}, K/N = {thr['K']}/{thr['N']} |\n"
            f"| Video có tiền / video nền | {v['n_money']} / {v['n_bg']} |\n"
            f"| **Tỉ lệ đọc sai** | **{v['doc_sai']:.3f}** |\n"
            f"| Tỉ lệ đọc được (đúng) | {v['doc_duoc']:.3f} |\n"
            f"| Tỉ lệ \"chưa rõ\" (không đọc mệnh giá nào) | {v['chua_ro']:.3f} |\n"
            f"| Im lặng hẳn (không đọc, không nói chưa rõ) | {v['im_lang']:.3f} |\n"
            f"| Thời gian đến khi đọc đúng (TB, giây ở {config.FRAME_FPS} khung/giây) | {v['t_tb']:.2f} |\n"
            f"| Số tiền sai TB mỗi lần đọc sai (đồng) | {v['tien_sai_tb']:,.0f} |\n"
            f"| Đọc lặp cùng một tờ | {v['doc_lap']} |\n"
            f"| Đọc nhầm trên video nền | {v['nham_nen']} lần ({v['nham_nen_moi_gio']:.1f} lần/giờ) |")


def plot_confusion(conf, title, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6.4, 5.6))
    norm = conf / np.maximum(conf.sum(1, keepdims=True), 1)
    ax.imshow(norm, cmap="Blues", vmin=0, vmax=1)
    for i in range(conf.shape[0]):
        for j in range(conf.shape[1]):
            if conf[i, j]:
                ax.text(j, i, str(conf[i, j]), ha="center", va="center", fontsize=7,
                        color="white" if norm[i, j] > 0.5 else "black")
    ax.set_xticks(range(config.NUM_CLASSES), config.CLASS_VI, rotation=60, fontsize=8)
    ax.set_yticks(range(config.NUM_CLASSES), config.CLASS_VI, fontsize=8)
    ax.set_xlabel("dự đoán")
    ax.set_ylabel("thật")
    ax.set_title(title, fontsize=10)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=120)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, help="tên lượt chạy, ví dụ M8_64c")
    ap.add_argument("--int", action="store_true", help="dùng golden số nguyên (export_<run>/qparams.npz)")
    ap.add_argument("--split", default="val", choices=["train", "val", "test"])
    ap.add_argument("--sources", default=None, help="mặc định: các nguồn đã dùng khi huấn luyện")
    ap.add_argument("--write", action="store_true", help="ghi bảng vào model/results.md và hình ma trận nhầm lẫn")
    a = ap.parse_args()

    if a.int:
        qfile = config.export_dir_for(a.run) / "qparams.npz"
        meta = golden_int.load_meta(qfile)
        layers = golden_int.load_qparams(qfile)
        img, gray, sources = meta["img"], meta["gray"], meta["sources"]
        predictor = int_predictor(layers, img, gray)
    else:
        model, ck = load_model(a.run)
        img, gray, sources = ck["img"], ck["gray"], ck["sources"]
        predictor = float_predictor(model, img, gray)
    ds = data.load_sources(a.sources.split(",") if a.sources else sources)
    idx = data.split(ds)[a.split]
    res = evaluate_frames(ds, idx, predictor)
    thr, thr_src = load_thresholds(a.run)
    v = simulate_videos(ds, res, **thr)
    kind = "số nguyên (golden = FPGA)" if a.int else "float"
    print(f"{a.run} – {kind} – tập {a.split}: {len(idx)} khung, độ chính xác từng khung {res['acc']:.4f}")
    print(frame_table(ds, res))
    print(f"\nSố tiền sai TB khi nhầm mệnh giá (từng khung): {res['money_err']:,.0f} đồng trên {res['n_wrong_money']} khung")
    print(f"\nNgưỡng bỏ phiếu: {thr_src}")
    print(vote_table(v, thr))
    if a.write:
        name = f"{a.run}_{'int' if a.int else 'float'}_{a.split}"
        fig = config.FIG_CONF / f"confusion_{name}.png"
        plot_confusion(res["conf"], f"{a.run} {kind}, tập {a.split}", fig)
        body = (f"> Ghi bởi `python model/chung/evaluate.py --run {a.run}{' --int' if a.int else ''} --split {a.split} "
                f"--write` – nguồn {', '.join(ds['sources'])}; ngưỡng: {thr_src}.\n\n"
                f"Độ chính xác từng khung: **{res['acc']:.4f}** ({len(idx)} khung). Số tiền sai TB khi nhầm mệnh giá: "
                f"{res['money_err']:,.0f} đồng.\n\n{frame_table(ds, res)}\n\n{vote_table(v, thr)}\n\n"
                f"Ma trận nhầm lẫn: `{fig.relative_to(config.CLASS_ROOT).as_posix()}`")
        report.update_section(f"Đánh giá {a.run} ({kind}, tập {a.split})", body)
        print(f"✓ Đã ghi results.md và {fig.relative_to(config.CLASS_ROOT).as_posix()}")


if __name__ == "__main__":
    main()
