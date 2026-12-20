"""Mục 3.3a: kiểm tra an toàn của mô hình chốt bằng GOLDEN SỐ NGUYÊN (= FPGA) + ngưỡng margin + bỏ phiếu K/N.

Câu hỏi: khi người dùng giơ một tờ trước camera, thiết bị có ĐỌC SAI không, và đọc sai thành mệnh giá nào?
evaluate.simulate_videos chấm mỗi video là MỘT lần giơ tờ. Video tự quay dài 20 giây – vài phút nên quá ít lần thử.
Script này cắt mỗi video thành các ĐOẠN dài --doan giây, coi mỗi đoạn là một lần giơ tờ mới (bộ bỏ phiếu bắt đầu lại),
rồi chạy đúng thuật toán bo_phieu.py trên chuỗi khung của từng đoạn.

Chạy (trong class2_money/):
    python model/kiem_tra_an_toan.py                                   # M16_64c_ck5_s2_w4f8, nguồn single_b04 + single
    python model/kiem_tra_an_toan.py --run E8_64c_ck5_q8 --doan 3

Ghi docs/an_toan_<run>.md: theo nguồn (đọc sai, đọc được, chưa rõ, im lặng, cận trên 95% của đọc sai), theo mệnh giá,
và bảng các cặp đọc sai (thật -> đọc ra). Chỉ dùng tập TEST của các nguồn tự quay.

Giả định (ghi lại trong báo cáo):
  - Khung trích mỗi --buoc khung từ video --fps-video khung/giây (xu_ly_video.py: 3 khung ở 30 khung/giây = 10 lần nhìn/giây).
    FPGA chạy M16 khoảng 7–8 khung/giây (ước), nên số lần nhìn mỗi giây trong mô phỏng hơi cao hơn thực tế.
  - Khung mờ đã bị bỏ khi trích, nên chuỗi khung trong mỗi đoạn có chỗ hở (thực tế thiết bị vẫn nhìn các khung đó).
"""

import argparse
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="M16_64c_ck5_s2_w4f8")
    ap.add_argument("--nguon", default="single_b04,single", help="nguồn tự quay (có thứ tự khung), cách nhau dấu phẩy")
    ap.add_argument("--doan", type=float, default=5.0, help="độ dài một lần giơ tờ (giây)")
    ap.add_argument("--fps-video", type=float, default=30.0)
    ap.add_argument("--buoc", type=int, default=3, help="xu_ly_video --step")
    a = ap.parse_args()

    q = config.export_dir_for(a.run) / "qparams.npz"
    meta, layers = golden_int.load_meta(q), golden_int.load_qparams(q)
    thr, thr_src = evaluate.load_thresholds(a.run)
    pred = evaluate.int_predictor(layers, meta["img"], meta["gray"])
    nguon = [s for s in a.nguon.split(",") if s]
    ds = segment_ds(data.load_sources(nguon), a.doan, a.fps_video, a.buoc)
    test = data.split(ds)["test"]
    eff_fps = a.fps_video / a.buoc

    lines = [f"# Kiểm tra an toàn `{a.run}` (golden số nguyên + bỏ phiếu)", "",
             f"> Tự sinh bởi `python model/kiem_tra_an_toan.py --run {a.run} --nguon {a.nguon} --doan {a.doan:g}`. "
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
    doc = config.CLASS_ROOT / "docs" / f"an_toan_{a.run}.md"
    doc.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"✓ Đã ghi {doc.relative_to(config.CLASS_ROOT)}")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
