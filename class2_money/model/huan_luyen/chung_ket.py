"""Vòng CHUNG KẾT: với vài kiến trúc tốt nhất của vòng sàng lọc, làm trọn quy trình đến số nguyên rồi so sánh.

Chạy (trong class2_money/, trên laptop vì lâu):
    python model/huan_luyen/chung_ket.py --only D8_64c,M8_64c                        # mặc định 40 epoch, 2 seed
    nohup python -u model/huan_luyen/chung_ket.py --only D8_64c,M8_64c > ~/chung_ket.log 2>&1 &
    python model/huan_luyen/chung_ket.py --only D8_64c,M8_64c --skip-train           # chỉ chấm lại những gì đã có
    python model/huan_luyen/chung_ket.py --only M16_64c,E8_64c --name d3 --tag ck3   # lượt mới (dữ liệu D3) không ghi đè lượt cũ

--name d3: ghi docs/ket_qua/chung_ket_d3.md, model/ket_qua/chung_ket_d3.json, mục "Chung kết D3" trong results.md (lượt D2 giữ nguyên).
--tag ck3: tên lượt chạy <biến thể>_ck3, _ck3_s2 -> checkpoint/export mới, không đè <biến thể>_ck của lượt D2.
Khi tập test có nhiều nguồn (D3: hoang1910 + tự quay), bảng có thêm cột đúng test và rủi ro TỪNG NGUỒN.

Với mỗi biến thể (tên như trong thi_nghiem.VARIANTS), các bước giống hệt gõ tay:
  1. train.py float, mọi nguồn thật (kể cả pub_blindtrix nếu có), seed 2027 (tag ck) và 2028 (tag ck_s2)
  2. lấy seed có đúng val cao hơn -> <best>
  3. quantize.py --run <best>                                  PTQ int8      -> export_<best>/
  4. train.py --qat --wbits 8 --from <best>; quantize.py       QAT int8      -> export_<best>_q8/
  5. train.py --qat --wbits 4 --first-last 8 --from <best>; quantize.py   QAT int4 (conv1, fc int8) -> export_<best>_w4f8/
  6. chon_nguong.py cho từng bản số nguyên (chọn T, K/N trên VAL)
  7. chấm bằng golden số nguyên (= FPGA): đúng val, đúng TEST khác nguồn, rủi ro/độ phủ ở ngưỡng đã chọn, đọc sai sau bỏ phiếu
Kết quả: docs/ket_qua/chung_ket.md (tự sinh, không sửa tay) và mục "Chung kết" trong results.md.
Bản xuất .mem cho RTL (export.py) chạy riêng cho mạng được chốt: python model/luong_tu/export.py --run <tên>.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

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
M = config.MODEL_DIR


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
        # Từng nguồn test riêng (D3: hoang1910 = khác người/khác camera; single = tự quay, tờ t05-t06 ở khu b02)
        src = ds["source"][rt["idx"]]
        out["test_nguon"] = {}
        for s_name in sorted(set(src.tolist())):
            k = src == s_name
            sub = {"y": rt["y"][k], "cls": rt["cls"][k], "margin": rt["margin"][k]}
            risk, cover, _ = thi_nghiem.single_frame_safety(sub, thr["T"])
            out["test_nguon"][s_name] = {"n": int(k.sum()), "acc": float((sub["cls"] == sub["y"]).mean()), "risk": risk,
                                         "cover": cover}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", required=True, help="biến thể, cách nhau dấu phẩy (xem thi_nghiem.py --list)")
    ap.add_argument("--epochs", type=int, default=40)
    ap.add_argument("--seeds", type=int, default=2, choices=[1, 2, 3])
    ap.add_argument("--qat-epochs", type=int, default=config.QAT_EPOCHS)
    ap.add_argument("--sources", default=None, help="mặc định: mọi nguồn thật trong data/class2_money/")
    ap.add_argument("--skip-train", action="store_true")
    ap.add_argument("--name", default="", help="tên lượt, ví dụ d3 -> chung_ket_d3.md/json (không ghi đè lượt khác)")
    ap.add_argument("--tag", default="ck", help="tiền tố tag lượt chạy: ck -> <biến thể>_ck, _ck_s2, _ck_s3")
    a = ap.parse_args()
    rows = []
    for v in a.only.split(","):
        if v not in thi_nghiem.VARIANTS:
            raise SystemExit(f"Không biết biến thể {v}")
        tags = [a.tag, f"{a.tag}_s2", f"{a.tag}_s3"][:a.seeds]
        runs = [f"{v}_{t}" for t in tags]
        if not a.skip_train:
            for t, seed in zip(tags, (2027, 2028, 2029)):
                sh(M / "huan_luyen" / "train.py", *thi_nghiem.VARIANTS[v], "--epochs", a.epochs, "--tag", t, "--seed", seed,
                   *(["--sources", a.sources] if a.sources else []))
        vals = {r: ck_val(r) for r in runs}
        best = max(vals, key=vals.get)
        print(f"{v}: đúng val (float) theo seed {vals} -> chọn {best}", flush=True)
        variants = [best, f"{best}_q8", f"{best}_w4f8"]
        if not a.skip_train:
            sh(M / "luong_tu" / "quantize.py", "--run", best)
            sh(M / "huan_luyen" / "train.py", "--qat", "--wbits", 8, "--from", best, "--epochs", a.qat_epochs)
            sh(M / "luong_tu" / "quantize.py", "--run", f"{best}_q8")
            sh(M / "huan_luyen" / "train.py", "--qat", "--wbits", 4, "--first-last", 8, "--from", best, "--epochs", a.qat_epochs)
            sh(M / "luong_tu" / "quantize.py", "--run", f"{best}_w4f8")
            for r in variants:
                sh(M / "danh_gia" / "chon_nguong.py", "--run", r)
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
    suffix = f"_{a.name}" if a.name else ""
    title = f"Chung kết {a.name.upper()}" if a.name else "Chung kết"
    lines = ["| Biến thể | Dữ liệu | Tầng | Bản số nguyên | Trọng số KB | Triệu MAC | Đúng val % | **Đúng test %** | Rủi ro % | Độ phủ % | "
             "Ngưỡng T, K/N | Đọc sai sau bỏ phiếu % (val) | Đọc được % (val) |", "|" + "---|" * 13]
    for o in rows:
        lines.append(f"| `{o['run']}` | {o['du_lieu']} | {o['spec']} | {o['kind']} | {o['kb']:.1f} | {o['macs'] / 1e6:.2f} | {pct(o['acc_val'])} | "
                     f"**{pct(o.get('acc_test'))}** | {pct(o.get('risk'))} | {pct(o.get('cover'))} | {o['T']:.2f}, {o['K']}/{o['N']} | "
                     f"{pct(o['doc_sai'])} | {pct(o['doc_duoc'])} |")
    seeds = "; ".join(f"{o['base']}: " + ", ".join(f"{k} {100 * v:.1f}%" for k, v in o["seeds"].items())
                      for o in rows if o["kind"] == "PTQ int8")
    body = (f"> Ghi bởi `python model/huan_luyen/chung_ket.py --only {a.only}` ({a.epochs} epoch, {a.seeds} seed) lúc "
            f"{datetime.datetime.now():%Y-%m-%d %H:%M}. Mọi số là **golden số nguyên** (= kết quả FPGA). Ngưỡng chọn trên val "
            f"(`chon_nguong.py`); rủi ro/độ phủ là MỘT lần nhìn trên test ở ngưỡng T đó.\n\n" + "\n".join(lines) +
            f"\n\nĐúng val (float) theo seed: {seeds}." + per_source_table(rows, pct))
    report.update_section(title, body)
    doc = config.DOC_KQ / f"chung_ket{suffix}.md"
    doc.write_text("# Vòng chung kết – bộ phân loại tờ tiền\n\n> File này **tự sinh** bởi `python model/huan_luyen/chung_ket.py` – không sửa "
                   "tay. Cách đọc: [`../../documentation/12_SO_SANH_KIEN_TRUC.md`](../../documentation/12_SO_SANH_KIEN_TRUC.md) mục 5.\n\n"
                   + body + "\n", encoding="utf-8")
    (config.KQ_DIR / f"chung_ket{suffix}.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False, default=float),
                                                                encoding="utf-8")
    print(f"✓ Đã ghi {doc.relative_to(config.CLASS_ROOT)}")


def per_source_table(rows, pct):
    """Bảng phụ: đúng test / rủi ro / độ phủ theo từng nguồn test (chỉ in khi test có từ 2 nguồn)."""
    srcs = sorted({s for o in rows for s in o.get("test_nguon", {})})
    if len(srcs) < 2:
        return ""
    head = "| Biến thể | Bản số nguyên | " + " | ".join(f"{s}: đúng % | {s}: rủi ro % | {s}: độ phủ %" for s in srcs) + " |"
    lines = ["", "", "**Theo từng nguồn test** (cùng ngưỡng T; số khung: " +
             ", ".join(f"{s} {rows[0]['test_nguon'].get(s, {}).get('n', 0)}" for s in srcs) + "):", "", head,
             "|" + "---|" * (2 + 3 * len(srcs))]
    for o in rows:
        cells = []
        for s in srcs:
            t = o.get("test_nguon", {}).get(s, {})
            cells += [f"**{pct(t.get('acc'))}**", pct(t.get("risk")), pct(t.get("cover"))]
        lines.append(f"| `{o['run']}` | {o['kind']} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


if __name__ == "__main__":
    main()
