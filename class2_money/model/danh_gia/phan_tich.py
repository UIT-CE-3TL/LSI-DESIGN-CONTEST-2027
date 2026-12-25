"""Phân tích lỗi của một lượt chạy theo NGUỒN và ĐIỀU KIỆN quay (vị trí), để hiểu vì sao đúng test tự quay thấp (NHAT_KY 14/12).

Chạy (trong class2_money/):
    python model/danh_gia/phan_tich.py --run M16_64c_ck3_s2
    python model/danh_gia/phan_tich.py --run M16_64c_ck3_s2 --nguon single_b04 --hau-to b04   # buổi b04 (bạn quay, 19/12)

Ghi:
    docs/ket_qua/phan_tich_<run>.md                     bảng đúng % theo (tập, nguồn, điều kiện), theo mệnh giá trên tự quay,
                                                và màu/độ sáng trung bình của ảnh từng điều kiện (tìm lệch ánh sáng)
    figures/nham_lan/nham_<run>_single_val.png     ma trận nhầm lẫn, tự quay, tập val (tờ t04, khu b01)
    figures/nham_lan/nham_<run>_single_test.png    ma trận nhầm lẫn, tự quay, tập test (tờ t05–t06, khu b02)
    model/out/loi_<run>.jpg                      48 khung tự quay test bị đọc sai (đúng → đoán) – ảnh của nhóm, KHÔNG commit
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse

import cv2
import numpy as np

import config
import data
import evaluate
import golden_int


def group_table(ds, res, split_name):
    src = ds["source"][res["idx"]]
    cond = ds["cond"][res["idx"]]
    y, c = res["y"], res["cls"]
    rows = []
    for s in sorted(set(src.tolist())):
        for cd in sorted(set(cond[src == s].tolist())):
            k = (src == s) & (cond == cd)
            money = k & (y > 0)
            bg = k & (y == 0)
            bg_cell = f"{100 * (c[bg] == 0).mean():.1f}" if bg.any() else "–"
            wrong = f"{100 * ((c[money] != y[money]) & (c[money] > 0)).mean():.1f}" if money.any() else "–"
            as_bg = f"{100 * (c[money] == 0).mean():.1f}" if money.any() else "–"
            rows.append(f"| {split_name} | {s} | {cd} | {int(k.sum())} | **{100 * (c[k] == y[k]).mean():.1f}** | "
                        f"{wrong} | {as_bg} | {bg_cell} |")
    return rows


def color_table(ds, nguon="single"):
    sel = ds["source"] == nguon
    rows = []
    for sp in ("train", "val", "test"):
        for cd in sorted(set(ds["cond"][sel & (ds["split"] == sp)].tolist())):
            k = np.where(sel & (ds["split"] == sp) & (ds["cond"] == cd))[0]
            if not len(k):
                continue
            sub = ds["images"][k[:: max(1, len(k) // 400)]].reshape(-1, 3).astype(np.float64)
            m = sub.mean(0)
            rows.append(f"| {sp} | {cd} | {len(k)} | {m[0]:.0f} | {m[1]:.0f} | {m[2]:.0f} | {sub.mean():.0f} | "
                        f"{(m[0] - m[2]):+.0f} |")
    return rows


def error_sheet(ds, res, path, n=48, seed=0):
    rng = np.random.default_rng(seed)
    wrong = np.where(res["cls"] != res["y"])[0]
    if not len(wrong):
        return
    pick = rng.choice(wrong, size=min(n, len(wrong)), replace=False)
    tiles = []
    for j in pick:
        im = cv2.cvtColor(ds["images"][res["idx"][j]], cv2.COLOR_RGB2BGR)
        im = cv2.resize(im, (128, 128), interpolation=cv2.INTER_AREA)
        txt = f"{config.CLASS_VI[res['y'][j]]}>{config.CLASS_VI[res['cls'][j]]}"
        cv2.rectangle(im, (0, 0), (127, 14), (0, 0, 0), -1)
        cv2.putText(im, txt, (2, 11), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1)
        tiles.append(np.pad(im, ((1, 1), (1, 1), (0, 0)), constant_values=255))
    while len(tiles) % 8:
        tiles.append(np.full_like(tiles[0], 255))
    sheet = np.concatenate([np.concatenate(tiles[i:i + 8], 1) for i in range(0, len(tiles), 8)], 0)
    path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(path), sheet, [cv2.IMWRITE_JPEG_QUALITY, 90])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="M16_64c_ck3_s2")
    ap.add_argument("--nguon", default="single", help="nguồn tự quay để vẽ ma trận nhầm lẫn, bảng theo mệnh giá, màu")
    ap.add_argument("--hau-to", default="", help="hậu tố tên file ra, ví dụ b04 -> phan_tich_<run>_b04.md (không ghi đè)")
    ap.add_argument("--int", action="store_true",
                    help="chấm bằng golden số nguyên (export_<run>/qparams.npz, = FPGA) thay cho mô hình float; file ra thêm hậu tố _int")
    a = ap.parse_args()
    suf = (f"_{a.hau_to}" if a.hau_to else "") + ("_int" if a.int else "")
    ds = data.load_sources()
    parts = data.split(ds)
    if a.int:                                          # golden số nguyên: chỉ cần NumPy và qparams.npz
        qfile = config.export_dir_for(a.run) / "qparams.npz"
        meta = golden_int.load_meta(qfile)
        pred = evaluate.int_predictor(golden_int.load_qparams(qfile), meta["img"], meta["gray"])
    else:                                              # mô hình float từ checkpoint
        model, ck = evaluate.load_model(a.run)
        pred = evaluate.float_predictor(model, ck["img"], ck["gray"])

    cmd = f"python model/danh_gia/phan_tich.py --run {a.run}" + (f" --nguon {a.nguon}" if a.nguon != "single" else "") + \
        (f" --hau-to {a.hau_to}" if a.hau_to else "") + (" --int" if a.int else "")
    lines = [f"# Phân tích lỗi `{a.run}` theo nguồn và điều kiện quay" + (f" ({a.hau_to})" if a.hau_to else ""), "",
             f"> Tự sinh bởi `{cmd}` ({'golden số nguyên = FPGA' if a.int else 'mô hình float'}, mỗi khung một lần nhìn, chưa ngưỡng). "
             f"Nguồn tự sinh nhận đủ mọi file .npz trong data/class2_money/ (gồm cả nguồn mô hình chưa học).", "",
             "| Tập | Nguồn | Điều kiện | Số khung | Đúng % | Đọc ra mệnh giá khác % (khung có tiền) | Đoán nền % (khung có tiền) | "
             "Nền đoán đúng % |", "|---|---|---|---|---|---|---|---|"]
    res_single = {}
    for sp in ("val", "test"):
        res = evaluate.evaluate_frames(ds, parts[sp], pred)
        lines += group_table(ds, res, sp)
        k = ds["source"][res["idx"]] == a.nguon
        if k.any():
            sub = {key: (v[k] if isinstance(v, np.ndarray) and len(v) == len(k) else v) for key, v in res.items()}
            conf = np.zeros((config.NUM_CLASSES, config.NUM_CLASSES), np.int64)
            np.add.at(conf, (sub["y"], sub["cls"]), 1)
            sub["conf"] = conf
            res_single[sp] = sub
            evaluate.plot_confusion(conf, f"{a.run} – {a.nguon}, {sp}",
                                    config.FIG_CONF / f"nham_{a.run}{'_int' if a.int else ''}_{a.nguon}_{sp}.png")
    lines += ["", f"## Theo mệnh giá, chỉ nguồn `{a.nguon}`", "", "| Mệnh giá | Đúng % val | Đúng % test |",
              "|---|---|---|"]
    for c in range(config.NUM_CLASSES):
        cells = []
        for sp in ("val", "test"):
            r = res_single.get(sp)
            m = (r["y"] == c) if r is not None else None
            cells.append(f"{100 * (r['cls'][m] == c).mean():.1f}" if r is not None and m.any() else "–")
        lines.append(f"| {config.CLASS_VI[c]} | {cells[0]} | {cells[1]} |")
    lines += ["", f"## Màu và độ sáng trung bình của nguồn `{a.nguon}` (ảnh lưu 96×96, giá trị 0–255)", "",
              "| Tập | Điều kiện | Số khung | R | G | B | Sáng (trung bình RGB) | R − B (ám đỏ +, ám xanh −) |",
              "|---|---|---|---|---|---|---|---|"] + color_table(ds, a.nguon)
    lines += ["", f"Ma trận nhầm lẫn: `figures/nham_lan/nham_{a.run}{'_int' if a.int else ''}_{a.nguon}_val.png`, "
                  f"`figures/nham_lan/nham_{a.run}{'_int' if a.int else ''}_{a.nguon}_test.png` (chỉ có khi nguồn có tập đó)."]
    doc = config.DOC_KQ / f"phan_tich_{a.run}{suf}.md"
    doc.write_text("\n".join(lines) + "\n", encoding="utf-8")
    if "test" in res_single:
        error_sheet(ds, {"idx": parts["test"][ds["source"][parts["test"]] == a.nguon], **{
            k: res_single["test"][k] for k in ("y", "cls")}}, config.OUT_DIR / f"loi_{a.run}{suf}.jpg")
    print(f"✓ Đã ghi {doc.relative_to(config.CLASS_ROOT)}, ma trận nhầm lẫn trong figures/, "
          f"ảnh khung đọc sai model/out/loi_{a.run}{suf}.jpg")
    print("\n".join(lines[6:]))


if __name__ == "__main__":
    main()
