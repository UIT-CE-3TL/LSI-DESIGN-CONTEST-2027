"""Chọn ngưỡng tin cậy T và số phiếu K/N trên tập VAL (không bao giờ trên test), vẽ đường risk–coverage.

Chạy (trong class2_money/):
    python model/danh_gia/chon_nguong.py --run M8_64c            # dùng golden số nguyên nếu đã có export_M8_64c/qparams.npz
    python model/danh_gia/chon_nguong.py --run M8_64c --float    # dùng mô hình float
    python model/danh_gia/chon_nguong.py --run M8_64c --target 0.005

Cách chọn (docs/thiet_ke/HUAN_LUYEN_DANH_GIA.md mục 4.3):
  1. Tính (lớp, margin) cho mọi khung val MỘT lần.
  2. Với mỗi bộ (T, K, N) trong một lưới nhỏ, chạy bo_phieu.py trên từng video val.
  3. Giữ các bộ có tỉ lệ đọc sai <= --target và KHÔNG đọc nhầm lần nào trên video nền.
  4. Trong số đó lấy bộ có tỉ lệ đọc được cao nhất (hòa thì đọc nhanh hơn, rồi T lớn hơn cho an toàn).
Kết quả ghi vào model/exports/export_<run>/nguong.json; Pi và evaluate.py đọc file này.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse
import json

import numpy as np

import config
import data
import evaluate
import golden_int
import report

KN = [(3, 5), (4, 5), (4, 7), (5, 7), (6, 9), (7, 9)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--float", action="store_true", help="dùng mô hình float thay vì golden số nguyên")
    ap.add_argument("--target", type=float, default=config.TARGET_WRONG, help="tỉ lệ đọc sai tối đa chấp nhận")
    a = ap.parse_args()

    qfile = config.export_dir_for(a.run) / "qparams.npz"
    use_int = qfile.exists() and not a.float
    if use_int:
        meta, layers = golden_int.load_meta(qfile), golden_int.load_qparams(qfile)
        img, gray, sources = meta["img"], meta["gray"], meta["sources"]
        predictor = evaluate.int_predictor(layers, img, gray)
    else:
        model, ck = evaluate.load_model(a.run)
        img, gray, sources = ck["img"], ck["gray"], ck["sources"]
        predictor = evaluate.float_predictor(model, img, gray)
    ds = data.load_sources(sources)
    idx = data.split(ds)["val"]
    res = evaluate.evaluate_frames(ds, idx, predictor)

    money_margins = res["margin"][res["cls"] > 0]
    qs = np.quantile(money_margins, np.linspace(0, 0.6, 13)) if len(money_margins) else np.array([0.0])
    t_grid = np.unique(np.round(np.concatenate([[0.0], qs, [0.5, 1, 2, 3, 4, 6, 8]]), 3))
    results = []
    for T in t_grid:
        for K, N in KN:
            v = evaluate.simulate_videos(ds, res, float(T), K, N)
            results.append({"T": float(T), "K": K, "N": N, **{k: v[k] for k in
                            ("doc_sai", "doc_duoc", "chua_ro", "t_tb", "nham_nen", "n_money", "n_bg")}})
    ok = [r for r in results if r["doc_sai"] <= a.target and r["nham_nen"] == 0]
    if ok:
        best = max(ok, key=lambda r: (r["doc_duoc"], -np.nan_to_num(r["t_tb"], nan=99), r["T"]))
        note = f"đạt mục tiêu đọc sai <= {a.target} và không đọc nhầm trên nền"
    else:
        best = min(results, key=lambda r: (r["nham_nen"], r["doc_sai"], -r["doc_duoc"]))
        note = f"KHÔNG bộ nào đạt mục tiêu đọc sai <= {a.target}: lấy bộ ít đọc sai nhất. Cần thêm dữ liệu/sửa mô hình"
        print("CẢNH BÁO:", note)

    out_dir = config.export_dir_for(a.run)
    out_dir.mkdir(parents=True, exist_ok=True)
    rec = {"run": a.run, "model": "golden số nguyên" if use_int else "float", "split": "val", "target": a.target,
           "T": best["T"], "K": best["K"], "N": best["N"], "leave": config.LEAVE_FRAMES,
           "unsure": config.UNSURE_FRAMES, "val": {k: best[k] for k in ("doc_sai", "doc_duoc", "chua_ro", "t_tb", "nham_nen")},
           "note": note}
    (out_dir / "nguong.json").write_text(json.dumps(rec, indent=2, ensure_ascii=False), encoding="utf-8")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    for K, N in KN:
        pts = sorted((r["doc_duoc"], r["doc_sai"]) for r in results if (r["K"], r["N"]) == (K, N))
        ax.plot([p[0] for p in pts], [p[1] for p in pts], "o-", ms=3, label=f"K/N = {K}/{N}")
    ax.plot(best["doc_duoc"], best["doc_sai"], "k*", ms=14, label=f"chọn: T={best['T']:.2f}, {best['K']}/{best['N']}")
    ax.axhline(a.target, color="red", ls="--", lw=1, label=f"mục tiêu đọc sai {a.target}")
    ax.set_xlabel("tỉ lệ đọc được (đúng)")
    ax.set_ylabel("tỉ lệ đọc sai")
    ax.set_title(f"Risk–coverage trên val – {a.run} ({rec['model']})", fontsize=10)
    ax.legend(fontsize=7)
    fig.tight_layout()
    config.FIG_RISK.mkdir(parents=True, exist_ok=True)
    figpath = config.FIG_RISK / f"risk_coverage_{a.run}.png"
    fig.savefig(figpath, dpi=120)
    plt.close(fig)

    print(f"Đã thử {len(results)} bộ (T, K, N) trên {best['n_money']} video tiền + {best['n_bg']} video nền (val).")
    print(f"Chọn: T = {best['T']:.3f}, K/N = {best['K']}/{best['N']} – {note}")
    print(f"  đọc sai {best['doc_sai']:.3f}, đọc được {best['doc_duoc']:.3f}, chưa rõ {best['chua_ro']:.3f}, "
          f"thời gian TB {best['t_tb']:.2f} s, đọc nhầm trên nền {best['nham_nen']}")
    body = (f"> Ghi bởi `python model/danh_gia/chon_nguong.py --run {a.run}{' --float' if a.float else ''} --target {a.target}` – "
            f"mô hình {rec['model']}, tập val.\n\n"
            f"Chọn **T = {best['T']:.3f}, K/N = {best['K']}/{best['N']}** ({note}). Trên val: đọc sai {best['doc_sai']:.3f}, "
            f"đọc được {best['doc_duoc']:.3f}, chưa rõ {best['chua_ro']:.3f}, thời gian TB {best['t_tb']:.2f} s, "
            f"đọc nhầm trên nền {best['nham_nen']}.\n\nĐường risk–coverage: `{figpath.relative_to(config.CLASS_ROOT).as_posix()}`; "
            f"ngưỡng: `{(out_dir / 'nguong.json').relative_to(config.CLASS_ROOT).as_posix()}`.")
    report.update_section(f"Chọn ngưỡng {a.run}", body)
    print(f"✓ Đã ghi {(out_dir / 'nguong.json').relative_to(config.CLASS_ROOT).as_posix()} và {figpath.name}")


if __name__ == "__main__":
    main()
