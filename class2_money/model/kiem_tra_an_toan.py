"""Mục 3.3a: kiểm tra an toàn của mô hình chốt bằng GOLDEN SỐ NGUYÊN (= FPGA) + ngưỡng margin + bỏ phiếu K/N.

Câu hỏi: khi người dùng giơ một tờ trước camera, thiết bị có ĐỌC SAI không, và đọc sai thành mệnh giá nào?
evaluate.simulate_videos chấm mỗi video là MỘT lần giơ tờ. Video tự quay dài 20 giây – vài phút nên quá ít lần thử.
Script này cắt mỗi video thành các ĐOẠN dài --doan giây, coi mỗi đoạn là một lần giơ tờ mới (bộ bỏ phiếu bắt đầu lại),
rồi chạy đúng thuật toán bo_phieu.py trên chuỗi khung của từng đoạn.

Chạy (trong class2_money/):
    python model/kiem_tra_an_toan.py                                   # M16_64c_ck5_s2_w4f8, nguồn single_b04 + single
    python model/kiem_tra_an_toan.py --run E8_64c_ck5_q8 --doan 3
    python model/kiem_tra_an_toan.py --quet        # mục 3.3b: quét ngưỡng trên VAL tự quay -> export_<run>/nguong_an_toan.json
    python model/kiem_tra_an_toan.py --nguong an_toan  # chấm test bằng ngưỡng vừa chọn -> docs/an_toan_<run>_an_toan.md

Ghi docs/an_toan_<run>.md: theo nguồn (đọc sai, đọc được, chưa rõ, im lặng, cận trên 95% của đọc sai), theo mệnh giá,
và bảng các cặp đọc sai (thật -> đọc ra). Chỉ dùng tập TEST của các nguồn tự quay.

Giả định (ghi lại trong báo cáo):
  - Khung trích mỗi --buoc khung từ video --fps-video khung/giây (xu_ly_video.py: 3 khung ở 30 khung/giây = 10 lần nhìn/giây).
    FPGA chạy M16 khoảng 7–8 khung/giây (ước), nên số lần nhìn mỗi giây trong mô phỏng hơi cao hơn thực tế.
  - Khung mờ đã bị bỏ khi trích, nên chuỗi khung trong mỗi đoạn có chỗ hở (thực tế thiết bị vẫn nhìn các khung đó).
"""

import argparse
import json
import math

import numpy as np

import config
import data
import evaluate
import golden_int


def wilson_upper(k, n, z=1.96):
    """Cận trên khoảng tin cậy 95% (Wilson) của tỉ lệ k/n. Dùng khi k nhỏ (k = 0 vẫn cho cận trên > 0)."""
    if n == 0:
        return float("nan")
    p = k / n
    den = 1 + z * z / n
    c = p + z * z / (2 * n)
    r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c + r) / den


def segment_ds(ds, doan, fps_video, buoc):
    """Bản sao nông của ds với cột video = '<video>#<số đoạn>' (mỗi đoạn dài doan giây).
    Cột frame là THỨ TỰ khung đã trích (prepare_single.py), mỗi khung cách nhau buoc khung video, nên một đoạn
    doan giây = doan * fps_video / buoc khung. (Sửa 20/12: bản đầu chia cho fps_video nên mỗi đoạn dài gấp buoc lần.)"""
    seg = (ds["frame"] // max(1, int(round(doan * fps_video / buoc)))).astype(np.int64)
    out = dict(ds)
    out["video"] = np.char.add(np.char.add(ds["video"].astype(str), "#"), seg.astype(str))
    return out


T_GRID = [1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0]
KN_GRID = [(3, 5), (4, 5), (5, 5), (4, 7), (5, 7), (6, 7), (7, 7), (7, 9)]


def quet(ds, pred, a, run, target):
    """Mục 3.3b: thử mọi (T, K, N) trên tập VAL của các nguồn tự quay (đoạn --doan giây), chọn bộ an toàn.
    Luật chọn: đọc sai <= target VÀ không đọc nhầm lần nào trên đoạn nền; trong số đó lấy đọc được cao nhất
    (hòa thì T lớn hơn). Không bộ nào đạt thì lấy bộ có đọc sai thấp nhất và báo rõ."""
    val = data.split(ds)["val"]
    if not len(val):
        raise SystemExit("Các nguồn đã chọn không có tập val.")
    res = evaluate.evaluate_frames(ds, val, pred)
    eff_fps = a.fps_video / a.buoc
    rows = []
    for T in T_GRID:
        for K, N in KN_GRID:
            v = evaluate.simulate_videos(ds, res, T=T, K=K, N=N, fps=eff_fps)
            k_wrong = sum(r["wrong"] for r in v["rows"] if r["label"] > 0)
            rows.append({"T": T, "K": K, "N": N, "n": v["n_money"], "doc_sai": v["doc_sai"],
                         "can_tren": wilson_upper(k_wrong, v["n_money"]), "doc_duoc": v["doc_duoc"],
                         "chua_ro": v["chua_ro"], "im_lang": v["im_lang"], "t_tb": v["t_tb"], "nham_nen": v["nham_nen"]})
    ok = [r for r in rows if r["doc_sai"] <= target and r["nham_nen"] == 0]
    best = max(ok, key=lambda r: (r["doc_duoc"], r["T"])) if ok else min(rows, key=lambda r: (r["doc_sai"], -r["doc_duoc"]))
    lines = [f"# Quét ngưỡng an toàn `{run}` trên VAL tự quay", "",
             f"> Tự sinh bởi `python model/kiem_tra_an_toan.py --run {run} --nguon {a.nguon} --quet`. Golden số nguyên; "
             f"mỗi video val cắt đoạn {a.doan:g} giây = một lần giơ tờ; {res['y'].size} khung val, {rows[0]['n']} lần giơ tờ có tiền. "
             f"Luật chọn: đọc sai ≤ {100 * target:g}% và không đọc nhầm trên nền, rồi lấy đọc được cao nhất.", "",
             f"**Chọn: T = {best['T']:g}, K/N = {best['K']}/{best['N']}**" + ("" if ok else
             " (KHÔNG bộ nào đạt mục tiêu; đây là bộ đọc sai thấp nhất)"), "",
             "| T | K/N | Đọc sai % | Cận trên 95% % | Đọc được % | Chưa rõ % | Im lặng % | Thời gian TB (s) | Đọc nhầm trên nền |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        mark = "**" if r is best else ""
        lines.append(f"| {mark}{r['T']:g}{mark} | {mark}{r['K']}/{r['N']}{mark} | {100 * r['doc_sai']:.1f} | {100 * r['can_tren']:.1f} | "
                     f"{100 * r['doc_duoc']:.1f} | {100 * r['chua_ro']:.1f} | {100 * r['im_lang']:.1f} | {r['t_tb']:.2f} | {r['nham_nen']} |")
    doc = config.CLASS_ROOT / "docs" / f"quet_nguong_{run}.md"
    doc.write_text("\n".join(lines) + "\n", encoding="utf-8")
    out = config.export_dir_for(run) / "nguong_an_toan.json"
    out.write_text(json.dumps({"T": best["T"], "K": best["K"], "N": best["N"], "dat_muc_tieu": bool(ok),
                               "chon_tren": f"val {a.nguon}, đoạn {a.doan:g} giây", "muc_tieu_doc_sai": target,
                               "val": {k: best[k] for k in ("n", "doc_sai", "can_tren", "doc_duoc", "chua_ro", "nham_nen")}},
                              ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"✓ Đã ghi {doc.relative_to(config.CLASS_ROOT)} và {out.relative_to(config.CLASS_ROOT)}")
    print("\n".join(lines[4:]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="M16_64c_ck5_s2_w4f8")
    ap.add_argument("--nguon", default="single_b04,single", help="nguồn tự quay (có thứ tự khung), cách nhau dấu phẩy")
    ap.add_argument("--doan", type=float, default=5.0, help="độ dài một lần giơ tờ (giây)")
    ap.add_argument("--fps-video", type=float, default=30.0)
    ap.add_argument("--buoc", type=int, default=3, help="xu_ly_video --step")
    ap.add_argument("--quet", action="store_true", help="quét ngưỡng trên val, ghi nguong_an_toan.json")
    ap.add_argument("--muc-tieu", type=float, default=0.01, help="tỉ lệ đọc sai tối đa khi --quet")
    ap.add_argument("--nguong", choices=["cu", "an_toan"], default="cu",
                    help="cu = nguong.json (chon_nguong.py), an_toan = nguong_an_toan.json (--quet)")
    a = ap.parse_args()

    q = config.export_dir_for(a.run) / "qparams.npz"
    meta, layers = golden_int.load_meta(q), golden_int.load_qparams(q)
    pred = evaluate.int_predictor(layers, meta["img"], meta["gray"])
    nguon = [s for s in a.nguon.split(",") if s]
    ds = segment_ds(data.load_sources(nguon), a.doan, a.fps_video, a.buoc)
    if a.quet:
        quet(ds, pred, a, a.run, a.muc_tieu)
        return
    if a.nguong == "an_toan":
        f = config.export_dir_for(a.run) / "nguong_an_toan.json"
        if not f.exists():
            raise SystemExit(f"Chưa có {f}. Chạy trước: python model/kiem_tra_an_toan.py --run {a.run} --quet")
        d = json.loads(f.read_text(encoding="utf-8"))
        thr, thr_src = {"T": d["T"], "K": d["K"], "N": d["N"]}, str(f.relative_to(config.CLASS_ROOT))
    else:
        thr, thr_src = evaluate.load_thresholds(a.run)
    test = data.split(ds)["test"]
    eff_fps = a.fps_video / a.buoc

    lines = [f"# Kiểm tra an toàn `{a.run}` (golden số nguyên + bỏ phiếu)", "",
             f"> Tự sinh bởi `python model/kiem_tra_an_toan.py --run {a.run} --nguon {a.nguon} --doan {a.doan:g}"
             f"{' --nguong an_toan' if a.nguong == 'an_toan' else ''}`. "
             f"Ngưỡng T = {thr['T']:.2f}, K/N = {thr['K']}/{thr['N']} (từ {thr_src}). Mỗi video cắt thành đoạn {a.doan:g} giây = "
             f"một lần giơ tờ; {eff_fps:g} lần nhìn/giây. Chỉ tập test.", "",
             "## Theo nguồn", "",
             "| Nguồn | Lần giơ tờ có tiền | **Đọc sai %** | Cận trên 95% đọc sai % | Đọc được (đúng) % | Chưa rõ % | Im lặng % | "
             "Thời gian TB đến khi đọc (s) | Đoạn nền | Lần đọc nhầm trên nền |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    per_denom, pairs = [], {}
    for s in nguon:
        idx = test[ds["source"][test] == s]
        if not len(idx):
            lines.append(f"| {s} | 0 | – | – | – | – | – | – | – | – |")
            continue
        res = evaluate.evaluate_frames(ds, idx, pred)
        v = evaluate.simulate_videos(ds, res, fps=eff_fps, **thr)
        money = [r for r in v["rows"] if r["label"] > 0]
        k_wrong = sum(r["wrong"] for r in money)
        lines.append(f"| {s} | {v['n_money']} | **{100 * v['doc_sai']:.1f}** | {100 * wilson_upper(k_wrong, len(money)):.1f} | "
                     f"{100 * v['doc_duoc']:.1f} | {100 * v['chua_ro']:.1f} | {100 * v['im_lang']:.1f} | {v['t_tb']:.2f} | "
                     f"{v['n_bg']} | {v['nham_nen']} |")
        for c in range(1, config.NUM_CLASSES):
            rc = [r for r in money if r["label"] == c]
            if rc:
                per_denom.append((s, c, len(rc), sum(r["wrong"] for r in rc), sum(r["correct"] for r in rc)))
        for r in v["rows"]:
            for c in r["reads"]:
                if c != r["label"]:
                    key = (s, r["label"], c)
                    pairs[key] = pairs.get(key, 0) + 1

    lines += ["", "## Theo mệnh giá", "", "| Nguồn | Mệnh giá | Lần giơ tờ | Đọc sai % | Đọc được % |", "|---|---|---|---|---|"]
    lines += [f"| {s} | {config.CLASS_VI[c]} | {n} | {100 * w / n:.1f} | {100 * ok / n:.1f} |" for s, c, n, w, ok in per_denom]
    lines += ["", "## Các lần đọc sai (thật → thiết bị đọc ra)", ""]
    if pairs:
        lines += ["| Nguồn | Thật | Đọc ra | Số lần | Chênh lệch tiền (đồng) |", "|---|---|---|---|---|"]
        for (s, y, c), n in sorted(pairs.items(), key=lambda kv: -kv[1]):
            diff = config.DENOMS[c] - config.DENOMS[y]
            lines.append(f"| {s} | {config.CLASS_VI[y]} | {config.CLASS_VI[c]} | {n} | {diff:+,} |".replace(",", "."))
    else:
        lines.append("Không có lần đọc sai nào.")
    lines += ["", "Ghi chú: \"đọc sai\" = trong một lần giơ tờ, thiết bị đọc ra ít nhất một mệnh giá khác mệnh giá thật. "
              "\"Lần đọc nhầm trên nền\" = số lần thiết bị đọc một mệnh giá khi trước camera không có tiền."]
    doc = config.CLASS_ROOT / "docs" / f"an_toan_{a.run}{'_an_toan' if a.nguong == 'an_toan' else ''}.md"
    doc.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"✓ Đã ghi {doc.relative_to(config.CLASS_ROOT)}")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
