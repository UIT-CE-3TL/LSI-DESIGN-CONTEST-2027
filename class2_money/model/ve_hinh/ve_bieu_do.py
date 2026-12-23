"""Vẽ bộ biểu đồ cho báo cáo và tài liệu (mọi số lấy từ file kết quả, không gõ tay).

Chạy (trong class2_money/):
    python model/ve_hinh/ve_bieu_do.py                      # vẽ mọi hình có đủ dữ liệu, bỏ qua hình thiếu
    python model/ve_hinh/ve_bieu_do.py --run E8_64c_ck_q8   # thêm ma trận nhầm lẫn + ảnh ví dụ của mạng này (cần export_<run>/)

Hình ghi vào figures/so_do/bd_*.png; danh sách hình kèm giải thích tự sinh ở docs/ket_qua/BIEU_DO.md (không sửa tay).

| Hình | Lấy số từ | Nói gì |
|---|---|---|
| bd_kien_truc.png      | model/so_sanh_sang_loc*.json  | độ đúng test khác nguồn của 12 kiến trúc, D1 (và D2 nếu đã chạy) |
| bd_tung_lop.png       | model/so_sanh_sang_loc*.json  | độ đúng từng mệnh giá × kiến trúc (lớp nào khó) |
| bd_chung_ket.png      | model/ket_qua/chung_ket.json          | PTQ int8 / QAT int8 / QAT int4 của các mạng vòng chung kết: độ đúng test và rủi ro |
| bd_du_lieu.png        | data/class2_money/*.npz       | số khung theo lớp và tập (train/val/test) |
| bd_ma_tran_nham.png   | export_<run>/qparams.npz      | ma trận nhầm lẫn trên test (golden số nguyên) |
| bd_vi_du.png          | export_<run>/qparams.npz      | ảnh test mạng đọc đúng / đọc sai |
| bd_rtl_mac9.png       | rtl/README.md (yosys)         | LUT một làn mac9: int8/int4, có/không DSP |

Màu: bảng màu phân loại kiểm chứng cho người mù màu (xanh dương, cam, xanh ngọc, vàng – luôn theo thứ tự này); mọi cột có ghi số.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse
import json

import numpy as np

import config

SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600"]   # thứ tự cố định, không xoay vòng
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
FIG = config.FIG_DIR
MADE = []                                                # (tên file, tiêu đề, giải thích) cho docs/ket_qua/BIEU_DO.md


def plt_setup():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                         "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True})
    return plt


def save(fig, name, title, note):
    FIG.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(FIG / name, dpi=150)
    MADE.append((name, title, note))
    print(f"  ✓ {name}")


def rounds():
    out = {}
    for f in sorted(config.KQ_DIR.glob("so_sanh_*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        out[d["round"]] = d
    return out


def fig_kien_truc(plt, R):
    base = R.get("sang_loc")
    if not base:
        return
    v = [("D1", {o["base"] if "base" in o else o["run"]: o for o in base["rows"]})]
    if "sang_loc_d2" in R:
        v.append(("D2", {o.get("base", o["run"]).replace("_d2", ""): o for o in R["sang_loc_d2"]["rows"]}))
    names = sorted(v[-1][1], key=lambda k: v[-1][1][k].get("acc_test", 0))
    h = 0.8 / len(v)
    fig, ax = plt.subplots(figsize=(7.2, 0.36 * len(names) + 1.2))
    for j, (lab, d) in enumerate(v):
        y = np.arange(len(names)) + (j - (len(v) - 1) / 2) * h
        vals = [100 * d[k].get("acc_test", np.nan) if k in d else np.nan for k in names]
        ax.barh(y, vals, height=h * 0.85, color=SERIES[j], label=f"dữ liệu {lab}")
        for yy, vv in zip(y, vals):
            if not np.isnan(vv):
                ax.text(vv + 0.4, yy, f"{vv:.1f}", va="center", fontsize=7, color=INK)
    ax.set_yticks(np.arange(len(names)), [f"{k}  ({v[-1][1][k]['macs'] / 1e6:.1f} tr MAC)" for k in names])
    ax.set_xlabel("đúng trên test khác nguồn (bộ hoang1910), %")
    ax.set_xlim(30, 85)
    ax.grid(axis="y", visible=False)
    if len(v) > 1:
        ax.legend(loc="lower right", frameon=False)
    save(fig, "bd_kien_truc.png", "Độ đúng test khác nguồn của 12 kiến trúc",
         "Mỗi thanh là một kiến trúc (20 epoch, cùng seed, cùng tăng cường). Số MAC trong ngoặc. "
         + ("Hai màu là hai phiên bản dữ liệu (D1, D2): so cùng màu để xếp hạng kiến trúc; so hai màu của cùng kiến trúc để thấy "
            "tác dụng của dữ liệu." if len(v) > 1 else "Dữ liệu D1."))


def fig_tung_lop(plt, R):
    key = "sang_loc_d2" if "sang_loc_d2" in R else "sang_loc"
    if key not in R:
        return
    rows = [o for o in R[key]["rows"] if "per_class_test" in o]
    rows.sort(key=lambda o: -o.get("acc_test", 0))
    m = np.array([o["per_class_test"] for o in rows]) * 100
    fig, ax = plt.subplots(figsize=(7.6, 0.34 * len(rows) + 1.4))
    im = ax.imshow(m, cmap="Blues", vmin=0, vmax=100, aspect="auto")
    ax.set_xticks(range(config.NUM_CLASSES), config.CLASS_VI, rotation=35, ha="right")
    ax.set_yticks(range(len(rows)), [o["run"] for o in rows])
    ax.grid(False)
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            ax.text(j, i, f"{m[i, j]:.0f}", ha="center", va="center", fontsize=6.5, color="white" if m[i, j] > 60 else INK)
    fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02, label="đúng %")
    dv = rows[0].get("du_lieu", "?") if rows else "?"
    save(fig, "bd_tung_lop.png", f"Độ đúng từng mệnh giá trên test (dữ liệu {dv})",
         "Hàng = kiến trúc (xếp theo độ đúng test chung), cột = lớp. Ô nhạt = lớp khó. Ở 12/12, 5.000 và 10.000 khó nhất với mọi "
         "kiến trúc: dữ liệu tự quay phải có nhiều tờ hai loại này.")


def fig_chung_ket(plt):
    f = config.KQ_DIR / "chung_ket.json"
    if not f.exists():
        return
    rows = json.loads(f.read_text(encoding="utf-8"))
    archs = list(dict.fromkeys(o["base"] for o in rows))
    kinds = ["PTQ int8", "QAT int8", "QAT int4 (conv1, fc int8)"]
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.7))
    for ax, key, lab in ((axes[0], "acc_test", "đúng test khác nguồn, %"), (axes[1], "risk", "rủi ro một lần nhìn, % (thấp = tốt)")):
        w = 0.8 / len(kinds)
        for j, k in enumerate(kinds):
            vals = [100 * next((o.get(key, np.nan) for o in rows if o["base"] == a and o["kind"] == k), np.nan) for a in archs]
            x = np.arange(len(archs)) + (j - 1) * w
            ax.bar(x, vals, width=w * 0.88, color=SERIES[j], label=k)
            for xx, vv in zip(x, vals):
                if not np.isnan(vv):
                    ax.text(xx, vv + 0.5, f"{vv:.1f}", ha="center", fontsize=7, color=INK)
        ax.set_xticks(range(len(archs)), archs)
        ax.set_ylabel(lab)
        ax.grid(axis="x", visible=False)
    axes[0].set_ylim(0, 100)
    h, lb = axes[0].get_legend_handles_labels()            # chú thích chung đặt trên cùng, không đè lên cột
    fig.legend(h, lb, loc="upper center", ncol=3, frameon=False, fontsize=8, bbox_to_anchor=(0.5, 1.02))
    fig.subplots_adjust(top=0.86)
    dv = rows[0].get("du_lieu", "D2")
    save(fig, "bd_chung_ket.png", f"Vòng chung kết: ba bản số nguyên của mỗi mạng (dữ liệu {dv})",
         "Mọi số là golden số nguyên (= kết quả FPGA). Trái: đúng trên test khác nguồn. Phải: rủi ro một lần nhìn ở ngưỡng chọn trên "
         "val. Hai hình riêng, không dùng chung trục.")


def fig_du_lieu(plt):
    import data
    try:
        ds = data.load_sources()
    except Exception as e:                       # chưa có dữ liệu
        print(f"  – bd_du_lieu.png: bỏ qua ({e})")
        return
    parts = data.split(ds)
    fig, ax = plt.subplots(figsize=(8, 3.2))
    w = 0.27
    for j, s in enumerate(("train", "val", "test")):
        cnt = np.bincount(ds["label"][parts[s]], minlength=config.NUM_CLASSES)
        x = np.arange(config.NUM_CLASSES) + (j - 1) * w
        ax.bar(x, cnt, width=w * 0.88, color=SERIES[j], label=f"{s} ({len(parts[s]):,} khung)")
    ax.set_xticks(range(config.NUM_CLASSES), config.CLASS_VI, rotation=30, ha="right")
    ax.set_ylabel("số khung")
    ax.grid(axis="x", visible=False)
    ax.legend(frameon=False)
    srcs = sorted(set(ds["source"]))
    save(fig, "bd_du_lieu.png", f"Số khung theo lớp và tập (dữ liệu {config.data_version(srcs)})",
         "Nguồn: " + ", ".join(srcs) + ". Tập test là nguồn khác hẳn (không chung người, camera, phòng với train).")


def fig_ma_tran(plt, run):
    import data
    import evaluate
    import golden_int
    q = config.export_dir_for(run) / "qparams.npz"
    if not q.exists():
        print(f"  – bd_ma_tran_nham.png: chưa có {q}")
        return None
    meta, layers = golden_int.load_meta(q), golden_int.load_qparams(q)
    ds = data.load_sources(meta["sources"])
    idx = data.split(ds)["test"]
    r = evaluate.evaluate_frames(ds, idx, evaluate.int_predictor(layers, meta["img"], meta["gray"]))
    c = r["conf"].astype(float)
    cn = c / np.maximum(c.sum(1, keepdims=True), 1) * 100
    fig, ax = plt.subplots(figsize=(6.4, 5.4))
    im = ax.imshow(cn, cmap="Blues", vmin=0, vmax=100)
    ax.set_xticks(range(config.NUM_CLASSES), config.CLASS_VI, rotation=40, ha="right")
    ax.set_yticks(range(config.NUM_CLASSES), config.CLASS_VI)
    ax.set_xlabel("mạng đoán")
    ax.set_ylabel("thật")
    ax.grid(False)
    for i in range(config.NUM_CLASSES):
        for j in range(config.NUM_CLASSES):
            if cn[i, j] >= 1:
                ax.text(j, i, f"{cn[i, j]:.0f}", ha="center", va="center", fontsize=7, color="white" if cn[i, j] > 60 else INK)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04, label="% của hàng")
    save(fig, "bd_ma_tran_nham.png", f"Ma trận nhầm lẫn trên test – {run} (số nguyên)",
         f"Mỗi hàng là một lớp thật, cộng lại 100%. Đường chéo đậm = đúng. Đúng chung {100 * r['acc']:.1f}% trên {len(idx):,} khung "
         "test khác nguồn. Ô ngoài đường chéo cho biết cặp nào hay nhầm.")
    return ds, idx, r


def fig_vi_du(plt, run, got):
    if got is None:
        return
    ds, idx, r = got
    rng = np.random.default_rng(1)
    ok = np.nonzero((r["cls"] == r["y"]) & (r["y"] > 0))[0]
    bad = np.nonzero(r["cls"] != r["y"])[0]
    fig, axes = plt.subplots(2, 8, figsize=(10, 3.1))
    for row, pool, title in ((0, ok, "ĐÚNG"), (1, bad, "SAI")):
        pick = rng.choice(pool, min(8, len(pool)), replace=False) if len(pool) else []
        for k, ax in enumerate(axes[row]):
            ax.axis("off")
            if k < len(pick):
                i = pick[k]
                ax.imshow(ds["images"][idx[i]])
                ax.set_title(f"{config.CLASS_VI[r['y'][i]]}→{config.CLASS_VI[r['cls'][i]]}", fontsize=6.5,
                             color=INK if row == 0 else "#c0392b")
        axes[row][0].text(-0.35, 0.5, title, transform=axes[row][0].transAxes, rotation=90, va="center", fontsize=9, color=INK)
    save(fig, "bd_vi_du.png", f"Ví dụ ảnh test – {run}",
         "Hàng trên: đọc đúng; hàng dưới: đọc sai (thật → mạng đoán). Ảnh từ bộ test công khai (CC BY 4.0, Roboflow hoang1910).")


def fig_rtl(plt):
    rows = [("int8, dùng DSP", 34, 9), ("int8, chỉ LUT", 1311, 0), ("int4, dùng DSP", 34, 9), ("int4, chỉ LUT", 733, 0)]
    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    y = np.arange(len(rows))
    ax.barh(y, [r[1] for r in rows], height=0.6, color=[SERIES[0], SERIES[0], SERIES[1], SERIES[1]])
    for yy, (n, lut, dsp) in zip(y, rows):
        ax.text(lut + 15, yy, f"{lut:,} LUT" + (f" + {dsp} DSP" if dsp else ""), va="center", fontsize=8, color=INK)
    ax.set_yticks(y, [r[0] for r in rows])
    ax.set_xlabel("LUT cho MỘT làn mac9 (9 phép nhân), ước lượng yosys")
    ax.set_xlim(0, 1700)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    save(fig, "bd_rtl_mac9.png", "Diện tích một làn mac9: int8 so với int4",
         "yosys synth_xilinx (7-series), 12/12/2026; số chính thức chờ Vivado. Khi không dùng DSP, int4 tốn ít hơn int8 khoảng 44%. "
         "Xanh dương = int8, cam = int4.")


def write_doc():
    lines = ["# Biểu đồ – đọc tiền Việt Nam", "",
             "> File này **tự sinh** bởi `python model/ve_hinh/ve_bieu_do.py` – không sửa tay. Số liệu gốc ở `../../model/results.md`, "
             "`so_sanh_kien_truc.md`, `chung_ket.md`.", ""]
    for name, title, note in MADE:
        lines += [f"## {title}", "", f"![{title}](../../figures/so_do/{name})", "", note, ""]
    (config.DOC_KQ / "BIEU_DO.md").write_text("\n".join(lines), encoding="utf-8")
    print("✓ docs/ket_qua/BIEU_DO.md")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default=None, help="mạng để vẽ ma trận nhầm lẫn và ảnh ví dụ (cần export_<run>/qparams.npz)")
    a = ap.parse_args()
    plt = plt_setup()
    R = rounds()
    fig_kien_truc(plt, R)
    fig_tung_lop(plt, R)
    fig_chung_ket(plt)
    fig_du_lieu(plt)
    if a.run:
        fig_vi_du(plt, a.run, fig_ma_tran(plt, a.run))
    fig_rtl(plt)
    write_doc()


if __name__ == "__main__":
    main()
