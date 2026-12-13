"""Vòng CHUNG KẾT: với vài kiến trúc tốt nhất của vòng sàng lọc, làm trọn quy trình đến số nguyên rồi so sánh.

Chạy (trong class2_money/, trên laptop vì lâu):
    python model/chung_ket.py --only D8_64c,M8_64c                        # mặc định 40 epoch, 2 seed
    nohup python -u model/chung_ket.py --only D8_64c,M8_64c > ~/chung_ket.log 2>&1 &
    python model/chung_ket.py --only D8_64c,M8_64c --skip-train           # chỉ chấm lại những gì đã có

Với mỗi biến thể (tên như trong thi_nghiem.VARIANTS), các bước giống hệt gõ tay:
  1. train.py float, mọi nguồn thật (kể cả pub_blindtrix nếu có), seed 2027 (tag ck) và 2028 (tag ck_s2)
  2. lấy seed có đúng val cao hơn -> <best>
  3. quantize.py --run <best>                                  PTQ int8      -> export_<best>/
  4. train.py --qat --wbits 8 --from <best>; quantize.py       QAT int8      -> export_<best>_q8/
  5. train.py --qat --wbits 4 --first-last 8 --from <best>; quantize.py   QAT int4 (conv1, fc int8) -> export_<best>_w4f8/
  6. chon_nguong.py cho từng bản số nguyên (chọn T, K/N trên VAL)
  7. chấm bằng golden số nguyên (= FPGA): đúng val, đúng TEST khác nguồn, rủi ro/độ phủ ở ngưỡng đã chọn, đọc sai sau bỏ phiếu
Kết quả: docs/chung_ket.md (tự sinh, không sửa tay) và mục "Chung kết" trong results.md.
Bản xuất .mem cho RTL (export.py) chạy riêng cho mạng được chốt: python model/export.py --run <tên>.
"""

import argparse
import datetime
import json
import subprocess
import sys

import numpy as np

import config
import data
import evaluate
import golden_int
import net
import report
import thi_nghiem

PY = [sys.executable, "-u"]
M = config.CLASS_ROOT / "model"


def sh(*args):
    print(">>", " ".join(str(a) for a in args), flush=True)
    subprocess.run([*PY, *map(str, args)], check=True)


def ck_val(run):
    import torch
    return torch.load(config.CKPT_DIR / f"{run}.pt", map_location="cpu", weights_only=False)["val_acc"]


def int_metrics(run):
    q = config.export_dir_for(run) / "qparams.npz"
    meta, layers = golden_int.load_meta(q), golden_int.load_qparams(q)
    ds = data.load_sources(meta["sources"])
    parts = data.split(ds)
    pred = evaluate.int_predictor(layers, meta["img"], meta["gray"])
    thr, _ = evaluate.load_thresholds(run)
    rv = evaluate.evaluate_frames(ds, parts["val"], pred)
    vote = evaluate.simulate_videos(ds, rv, **thr)
    out = {"run": run, "du_lieu": config.data_version(meta["sources"]), "acc_val": rv["acc"], "doc_sai": vote["doc_sai"], "doc_duoc": vote["doc_duoc"], "T": thr["T"],
           "K": thr["K"], "N": thr["N"], "wbits": max(L["wbits"] for L in layers), "how": meta.get("how", ""),
           "kb": sum(L["w"].size * L["wbits"] / 8 + L["b"].size * 4 for L in layers) / 1000}
    if len(parts["test"]):
        rt = evaluate.evaluate_frames(ds, parts["test"], pred)
        out["acc_test"] = rt["acc"]
        out["risk"], out["cover"], out["bg_false"] = thi_nghiem.single_frame_safety(rt, thr["T"])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", required=True, help="biến thể, cách nhau dấu phẩy (xem thi_nghiem.py --list)")
    ap.add_argument("--epochs", type=int, default=40)
    ap.add_argument("--seeds", type=int, default=2, choices=[1, 2, 3])
    ap.add_argument("--qat-epochs", type=int, default=config.QAT_EPOCHS)
    ap.add_argument("--sources", default=None, help="mặc định: mọi nguồn thật trong data/class2_money/")
    ap.add_argument("--skip-train", action="store_true")
    a = ap.parse_args()
    rows = []
    for v in a.only.split(","):
        if v not in thi_nghiem.VARIANTS:
            raise SystemExit(f"Không biết biến thể {v}")
        tags = ["ck", "ck_s2", "ck_s3"][:a.seeds]
        runs = [f"{v}_{t}" for t in tags]
        if not a.skip_train:
            for t, seed in zip(tags, (2027, 2028, 2029)):
                sh(M / "train.py", *thi_nghiem.VARIANTS[v], "--epochs", a.epochs, "--tag", t, "--seed", seed,
                   *(["--sources", a.sources] if a.sources else []))
        vals = {r: ck_val(r) for r in runs}
        best = max(vals, key=vals.get)
        print(f"{v}: đúng val (float) theo seed {vals} -> chọn {best}", flush=True)
        variants = [best, f"{best}_q8", f"{best}_w4f8"]
        if not a.skip_train:
            sh(M / "quantize.py", "--run", best)
            sh(M / "train.py", "--qat", "--wbits", 8, "--from", best, "--epochs", a.qat_epochs)
            sh(M / "quantize.py", "--run", f"{best}_q8")
            sh(M / "train.py", "--qat", "--wbits", 4, "--first-last", 8, "--from", best, "--epochs", a.qat_epochs)
            sh(M / "quantize.py", "--run", f"{best}_w4f8")
            for r in variants:
                sh(M / "chon_nguong.py", "--run", r)
        arch, img, gray = thi_nghiem.parse_run(v)
        for r in variants:
            o = int_metrics(r)
            o.update(base=v, seeds=vals, macs=net.total_macs(arch, img, gray), spec=net.spec_text(arch),
                     kind={best: "PTQ int8", f"{best}_q8": "QAT int8", f"{best}_w4f8": "QAT int4 (conv1, fc int8)"}[r])
            rows.append(o)
            print(f"   {r}: val {o['acc_val']:.3f} test {o.get('acc_test', float('nan')):.3f} rủi ro {o.get('risk', float('nan')):.3f} "
                  f"đọc sai {o['doc_sai']:.3f}", flush=True)
        write(rows, a)


def write(rows, a):
    pct = thi_nghiem.fmt_pct
    lines = ["| Biến thể | Dữ liệu | Tầng | Bản số nguyên | Trọng số KB | Triệu MAC | Đúng val % | **Đúng test %** | Rủi ro % | Độ phủ % | "
             "Ngưỡng T, K/N | Đọc sai sau bỏ phiếu % (val) | Đọc được % (val) |", "|" + "---|" * 13]
    for o in rows:
        lines.append(f"| `{o['run']}` | {o['du_lieu']} | {o['spec']} | {o['kind']} | {o['kb']:.1f} | {o['macs'] / 1e6:.2f} | {pct(o['acc_val'])} | "
                     f"**{pct(o.get('acc_test'))}** | {pct(o.get('risk'))} | {pct(o.get('cover'))} | {o['T']:.2f}, {o['K']}/{o['N']} | "
                     f"{pct(o['doc_sai'])} | {pct(o['doc_duoc'])} |")
    seeds = "; ".join(f"{o['base']}: " + ", ".join(f"{k} {100 * v:.1f}%" for k, v in o["seeds"].items())
                      for o in rows if o["kind"] == "PTQ int8")
    body = (f"> Ghi bởi `python model/chung_ket.py --only {a.only}` ({a.epochs} epoch, {a.seeds} seed) lúc "
            f"{datetime.datetime.now():%Y-%m-%d %H:%M}. Mọi số là **golden số nguyên** (= kết quả FPGA). Ngưỡng chọn trên val "
            f"(`chon_nguong.py`); rủi ro/độ phủ là MỘT lần nhìn trên test ở ngưỡng T đó.\n\n" + "\n".join(lines) +
            f"\n\nĐúng val (float) theo seed: {seeds}.")
    report.update_section("Chung kết", body)
    doc = config.CLASS_ROOT / "docs" / "chung_ket.md"
    doc.write_text("# Vòng chung kết – bộ phân loại tờ tiền\n\n> File này **tự sinh** bởi `python model/chung_ket.py` – không sửa "
                   "tay. Cách đọc: [`../documentation/12_SO_SANH_KIEN_TRUC.md`](../documentation/12_SO_SANH_KIEN_TRUC.md) mục 5.\n\n"
                   + body + "\n", encoding="utf-8")
    (config.CLASS_ROOT / "model" / "chung_ket.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False, default=float),
                                                                encoding="utf-8")
    print(f"✓ Đã ghi {doc.relative_to(config.CLASS_ROOT)}")


if __name__ == "__main__":
    main()
