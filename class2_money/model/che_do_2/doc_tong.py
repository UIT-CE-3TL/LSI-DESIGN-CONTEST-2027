"""Chế độ 2 trọn chuỗi: ảnh nhiều tờ -> tìm tờ (L8) -> cắt từng tờ -> phân loại (M8/D8/...) -> luật an toàn -> TỔNG TIỀN.

Chạy (trong class2_money/):
    python model/che_do_2/doc_tong.py --finder L8_96g --clf D8_64c                 # float, tập val
    python model/che_do_2/doc_tong.py --finder L8_96g --clf D8_64c --int           # cả hai mạng bằng golden số nguyên (= FPGA)
    python model/che_do_2/doc_tong.py --finder L8_96g --clf D8_64c --oracle        # dùng khung bao THẬT thay bộ tìm tờ
    python model/che_do_2/doc_tong.py ... --split test --write                     # tập test (chỉ khi đã chốt), ghi results.md

Luật an toàn (docs/thiet_ke/TONG_QUAN.md, bo_phieu.py): chỉ ĐỌC TỔNG khi mọi tờ tìm được đều "chắc"
(lớp ≠ nền và margin ≥ T). Có một tờ không chắc -> nói "có tờ chưa rõ, tách ra đưa lại" (từ chối). Không thấy tờ nào
-> im lặng. Ở đây chấm MỘT ảnh (chưa bỏ phiếu nhiều khung): trên Pi, tổng còn phải giống nhau ở K/N khung mới đọc.

Chỉ số (trên các ảnh có ít nhất một tờ):
    đọc đúng tổng · ĐỌC SAI TỔNG (nguy hiểm nhất) · từ chối · đếm đúng số tờ.
Cạnh ô cắt: bộ tìm tờ ước lượng cạnh tờ từ số ô; hệ số đổi sang ô cắt giống lúc huấn luyện bộ phân loại
(1,15 × cạnh dài khung bao) được HIỆU CHUẨN trên tập val (trung vị cạnh thật / cạnh ước lượng) rồi dùng cho mọi tập.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse

import numpy as np

import config
import finder
import golden_int
import preprocess
import prepare_multi
import prepare_public as pp
import report


def load_classifier(run, use_int):
    if use_int:
        q = config.export_dir_for(run) / "qparams.npz"
        meta, layers = golden_int.load_meta(q), golden_int.load_qparams(q)
        scale = golden_int.logit_scale(layers)
        return (lambda x: golden_int.predict(x, layers, meta["gray"])[2] / scale), meta["img"], meta["gray"]
    import torch
    import data
    import evaluate
    model, ck = evaluate.load_model(run)

    def f(x):
        with torch.no_grad():
            return model(torch.stack([data.to_tensor(v, ck["gray"]) for v in x])).double().numpy()
    return f, ck["img"], ck["gray"]


def finder_maps(run, images, use_int):
    if use_int:
        q = config.export_dir_for(run) / "qparams.npz"
        meta, layers = golden_int.load_meta(q), golden_int.load_qparams(q)
        x = np.stack([finder.to_input(v, not meta["gray"]) for v in images])
        return np.concatenate([golden_int.infer(x[i:i + 256], layers, meta["gray"]).argmax(1) for i in range(0, len(x), 256)])
    model, ck = finder.load_finder(run)
    return finder.predict_maps(model, images, ck["color"])


def calibrate(d, maps):
    """Trung vị (cạnh dài khung bao thật / cạnh ước lượng) trên các tờ ghép được."""
    r = []
    for i in range(len(d["images"])):
        gt, dets = finder.boxes_of(d, i), finder.detect(maps[i])
        for di, gi in finder.match(dets, gt)[3]:
            r.append(max(gt[gi][2], gt[gi][3]) / dets[di][2])
    return float(np.median(r)) if r else 1.0


def run_pipeline(d, maps, clf, img_size, gray, T, k_side, oracle=False):
    rows = []
    for i in range(len(d["images"])):
        gt = finder.boxes_of(d, i)
        if oracle:
            dets = [(cx, cy, max(w, h) / k_side) for cx, cy, w, h, _ in gt]
        else:
            dets = finder.detect(maps[i])
        crops = []
        if dets:
            orig = pp.read_rgb(config.DATA_DIR / d["path"][i])
            x0, y0, side96 = d["roi"][i]
            s = side96 / finder.SIZE
            for cx, cy, side in dets:                    # tọa độ 96 -> ảnh gốc, cạnh cắt = 1,15 × cạnh dài ước lượng
                sq = pp.crop_square(orig, x0 + cx * s, y0 + cy * s, pp.CROP_MARGIN * k_side * side * s)
                crops.append(preprocess.to_net(pp.to96(sq), img_size, gray))
        if crops:
            logits = clf(np.stack(crops))
            cls, margin = golden_int.top2(logits)
        else:
            cls, margin = np.zeros(0, int), np.zeros(0)
        sure = (cls > 0) & (margin >= T)
        truth = int(sum(config.DENOMS[int(c)] for c in gt[:, 4]))
        if len(dets) == 0:
            decision, said = "im_lang", None
        elif not sure.all():
            decision, said = "tu_choi", None
        else:
            said = int(sum(config.DENOMS[int(c)] for c in cls))
            decision = "dung" if said == truth else "sai"
        rows.append({"n_gt": len(gt), "n_det": len(dets), "truth": truth, "said": said, "decision": decision})
    return rows


def summarize(rows):
    money = [r for r in rows if r["n_gt"] > 0]
    n = max(len(money), 1)
    f = lambda k: sum(r["decision"] == k for r in money) / n
    return {"n": len(money), "dung": f("dung"), "sai": f("sai"), "tu_choi": f("tu_choi"), "im_lang": f("im_lang"),
            "dem_dung": sum(r["n_det"] == r["n_gt"] for r in money) / n,
            "tien_sai_tb": float(np.mean([abs(r["said"] - r["truth"]) for r in money if r["decision"] == "sai"]))
            if any(r["decision"] == "sai" for r in money) else 0.0}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--finder", default="L8_96g")
    ap.add_argument("--clf", required=True, help="lượt chạy của bộ phân loại, ví dụ D8_64c")
    ap.add_argument("--int", action="store_true", help="dùng golden số nguyên cho cả hai mạng")
    ap.add_argument("--oracle", action="store_true", help="dùng khung bao thật (đo riêng phần phân loại)")
    ap.add_argument("--T", type=float, default=None, help="ngưỡng margin; mặc định lấy từ export_<clf>/nguong.json")
    ap.add_argument("--split", default="val", choices=["val", "test"])
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    if a.T is None:
        import evaluate
        a.T = evaluate.load_thresholds(a.clf)[0]["T"]
    clf, img_size, gray = load_classifier(a.clf, a.int)
    va = finder.load_multi("val")
    k_side = calibrate(va, finder_maps(a.finder, va["images"], a.int))
    d = va if a.split == "val" else finder.load_multi("test")
    maps = finder_maps(a.finder, d["images"], a.int)
    rows = run_pipeline(d, maps, clf, img_size, gray, a.T, k_side, a.oracle)
    s = summarize(rows)
    kind = ("khung bao thật + " if a.oracle else f"{a.finder} + ") + a.clf + (" (số nguyên)" if a.int else " (float)")
    print(f"Chế độ 2 – {kind} – tập {a.split}: {s['n']} ảnh có tiền; T = {a.T:.2f}; hệ số cạnh {k_side:.2f}")
    print(f"   đọc đúng tổng {s['dung']:.3f} | ĐỌC SAI TỔNG {s['sai']:.3f} | từ chối {s['tu_choi']:.3f} | "
          f"im lặng {s['im_lang']:.3f} | đếm đúng số tờ {s['dem_dung']:.3f} | tiền sai TB {s['tien_sai_tb']:,.0f} đ")
    by_n = {}
    for r in rows:
        if r["n_gt"]:
            by_n.setdefault(min(r["n_gt"], 5), []).append(r)
    lines = []
    for k in sorted(by_n):
        ss = summarize(by_n[k])
        lines.append(f"| {k}{'+' if k == 5 else ''} | {ss['n']} | {ss['dung']:.3f} | {ss['sai']:.3f} | {ss['tu_choi']:.3f} | {ss['dem_dung']:.3f} |")
        print(f"   ảnh {k}{'+' if k == 5 else ''} tờ: {ss['n']:4d}  đúng {ss['dung']:.3f}  sai {ss['sai']:.3f}  từ chối {ss['tu_choi']:.3f}")
    if a.write:
        body = (f"> Ghi bởi `python model/che_do_2/doc_tong.py --finder {a.finder} --clf {a.clf}{' --int' if a.int else ''}"
                f"{' --oracle' if a.oracle else ''} --split {a.split} --write`. Một ảnh, chưa bỏ phiếu; T = {a.T:.2f}.\n\n"
                f"| Chỉ số | Giá trị |\n|---|---|\n| Ảnh có tiền | {s['n']} |\n| Đọc đúng tổng | **{s['dung']:.3f}** |\n"
                f"| **Đọc sai tổng** | **{s['sai']:.3f}** |\n| Từ chối (\"có tờ chưa rõ\") | {s['tu_choi']:.3f} |\n"
                f"| Im lặng (không thấy tờ nào) | {s['im_lang']:.3f} |\n| Đếm đúng số tờ | {s['dem_dung']:.3f} |\n\n"
                "| Số tờ trong ảnh | Số ảnh | Đúng tổng | Sai tổng | Từ chối | Đếm đúng |\n|---|---|---|---|---|---|\n"
                + "\n".join(lines))
        report.update_section(f"Chế độ 2 – {kind}, tập {a.split}", body)


if __name__ == "__main__":
    main()
