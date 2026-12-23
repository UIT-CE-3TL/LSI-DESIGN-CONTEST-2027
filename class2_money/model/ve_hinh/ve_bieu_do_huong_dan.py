"""Vẽ các hình cho documentation/00_HUONG_DAN_TOAN_BO.md (21/12/2026).

Khác ve_bieu_do.py (đọc số từ file kết quả), các số ở đây là KẾT QUẢ ĐÃ CHỐT được chép từ các bảng tự sinh trong repo.
Mỗi hàm ghi rõ số lấy từ file nào, để kiểm lại được. Chạy (trong class2_money/):
    python model/ve_hinh/ve_bieu_do_huong_dan.py      -> figures/so_do/hd_*.png

Màu: bảng màu phân loại giống ve_bieu_do.py (xanh dương, cam, xanh ngọc, vàng – luôn theo thứ tự này); mọi cột có ghi số.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import numpy as np

import config
from ve_bieu_do import INK, INK2, SERIES, plt_setup

FIG = config.FIG_DIR


def save(fig, name):
    FIG.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(FIG / name, dpi=150)
    print(f"  ✓ figures/so_do/{name}")


def label_bars(ax, bars, fmt="{:.1f}", dy=0.8):
    for b in bars:
        v = b.get_height()
        if not np.isnan(v):
            ax.text(b.get_x() + b.get_width() / 2, v + dy, fmt.format(v), ha="center", fontsize=7, color=INK)


def fig_b04_menh_gia(plt):
    """docs/ket_qua/phan_tich_M16_64c_ck3_s2_b04.md (D3) và docs/ket_qua/phan_tich_M16_64c_ck5_s2_b04.md (D5): mô hình float, một lần nhìn."""
    lab = ["nền", "1.000", "2.000", "5.000", "10.000", "20.000", "50.000", "100.000", "200.000", "500.000"]
    d3 = [98.4, 77.1, 67.8, 92.5, 85.4, 83.5, 76.0, 80.1, 92.7, 47.0]
    d5 = [97.6, 89.9, 70.7, 93.9, 90.8, 84.3, 70.3, 93.6, 97.1, 64.2]
    fig, ax = plt.subplots(figsize=(9, 3.4))
    x = np.arange(len(lab))
    b1 = ax.bar(x - 0.2, d3, 0.38, color=SERIES[0], label="D3 (chưa học cảnh b04)")
    b2 = ax.bar(x + 0.2, d5, 0.38, color=SERIES[1], label="D5 (có học cảnh b04)")
    label_bars(ax, b1, dy=1)
    label_bars(ax, b2, dy=1)
    ax.set_xticks(x, lab)
    ax.set_ylim(0, 110)
    ax.set_ylabel("khung đọc đúng, %")
    ax.grid(axis="x", visible=False)
    ax.legend(frameon=False, fontsize=8, loc="lower left")
    save(fig, "hd_b04_menh_gia.png")


def fig_nguong(plt):
    """docs/ket_qua/an_toan_M16_64c_ck5_s2_w4f8.md, _an_toan.md, _theo_lop.md: test b04, 48 lần giơ tờ, golden số nguyên."""
    names = ["Cũ\nT=1,49, 3/5", "An toàn chung\nT=2, 4/7", "Theo mệnh giá\nT=2…3,25, 4/7"]
    sai = [6.2, 4.2, 2.1]
    tren = [16.8, 14.0, 10.9]
    duoc = [89.6, 89.6, 87.5]
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.3))
    x = np.arange(3)
    b = axes[0].bar(x, sai, 0.55, color=SERIES[1])
    axes[0].errorbar(x, sai, yerr=[np.zeros(3), np.array(tren) - np.array(sai)], fmt="none", ecolor=INK2, capsize=4, lw=1)
    for xx, v, t in zip(x, sai, tren):
        axes[0].text(xx + 0.08, v + 0.4, f"{v:.1f}", fontsize=8, color=INK)
        axes[0].text(xx + 0.08, t + 0.3, f"cận trên {t:.1f}", fontsize=7, color=INK2)
    axes[0].axhline(1.0, color=INK2, ls="--", lw=0.8)
    axes[0].text(-0.45, 1.3, "mục tiêu 1%", fontsize=7, color=INK2, ha="left")
    axes[0].set_ylabel("đọc sai, % lần giơ tờ (thấp = tốt)")
    axes[0].set_ylim(0, 20)
    b = axes[1].bar(x, duoc, 0.55, color=SERIES[0])
    label_bars(axes[1], b)
    axes[1].set_ylim(0, 100)
    axes[1].set_ylabel("đọc đúng, % lần giơ tờ")
    for ax in axes:
        ax.set_xticks(x, names, fontsize=8)
        ax.grid(axis="x", visible=False)
    save(fig, "hd_nguong.png")


def fig_tai_nguyen(plt):
    """reports/vivado_money_top/money_top_route_utilization.rpt (Vivado 2025.2, sau route, 21/12)."""
    rows = [("DSP48E1", 72, 80), ("RAMB36", 33, 45), ("LUT", 3951, 14600), ("FF", 2288, 29200), ("IOB", 7, 150),
            ("LUT làm bộ nhớ", 0, 5000)]
    fig, ax = plt.subplots(figsize=(8, 2.9))
    y = np.arange(len(rows))[::-1]
    pct = [100 * u / c for _, u, c in rows]
    ax.barh(y, [100] * len(rows), 0.6, color="#eeeeee")
    ax.barh(y, pct, 0.6, color=SERIES[0])
    for yy, (n, u, c), p in zip(y, rows, pct):
        ax.text(min(p, 100) + 1.5, yy, f"{u:,} / {c:,}  ({p:.1f}%)".replace(",", "."), va="center", fontsize=8, color=INK)
    ax.set_yticks(y, [r[0] for r in rows])
    ax.set_xlim(0, 125)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("% tài nguyên XC7S25 đã dùng")
    ax.grid(axis="y", visible=False)
    save(fig, "hd_tai_nguyen.png")


def fig_chu_ky(plt):
    """tb/chay_tb.sh (21/12): số chu kỳ từng tầng conv đo riêng bằng tb_conv_engine; tổng money_core 2.584.200 chu kỳ/ảnh."""
    lab = ["conv1\n3→16, 64×64", "conv2\n16→32, 32×32", "conv3\n32→64, 16×16", "conv4\n64→64, 8×8", "fc + điều khiển"]
    cyc = [378994, 882210, 868882, 433802]
    cyc.append(2584200 - sum(cyc))
    mac = [1769472, 4718592, 4718592, 2359296, 10240]
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.2))
    x = np.arange(len(lab))
    b = axes[0].bar(x, [c / 1e3 for c in cyc], 0.6, color=SERIES[0])
    for bb, c in zip(b, cyc):
        axes[0].text(bb.get_x() + bb.get_width() / 2, c / 1e3 + 15, f"{c / 20e3:.1f} ms", ha="center", fontsize=7, color=INK)
    axes[0].set_ylabel("nghìn chu kỳ (20 MHz)")
    b = axes[1].bar(x, [m / 1e6 for m in mac], 0.6, color=SERIES[2])
    label_bars(axes[1], b, fmt="{:.2f}", dy=0.08)
    axes[1].set_ylabel("triệu MAC")
    for ax in axes:
        ax.set_xticks(x, lab, fontsize=7)
        ax.grid(axis="x", visible=False)
    save(fig, "hd_chu_ky_tang.png")


def fig_nguon(plt):
    """docs/ket_qua/chung_ket_d3.md, docs/ket_qua/chung_ket_d5.md: M16 PTQ int8, golden số nguyên, theo nguồn test."""
    src = ["hoang1910\n(ảnh công khai)", "tự quay b02\n(bếp, ban công)", "b04\n(tường cố định)"]
    d3 = [86.5, 38.9, np.nan]
    d5 = [85.9, 36.9, 83.3]
    fig, ax = plt.subplots(figsize=(7, 3.1))
    x = np.arange(3)
    b1 = ax.bar(x - 0.2, d3, 0.38, color=SERIES[0], label="D3")
    b2 = ax.bar(x + 0.2, d5, 0.38, color=SERIES[1], label="D5 (+ b04)")
    label_bars(ax, b1)
    label_bars(ax, b2)
    ax.text(2 - 0.2, 3, "D3 chưa có\nb04 trong test", ha="center", fontsize=7, color=INK2)
    ax.set_xticks(x, src, fontsize=8)
    ax.set_ylim(0, 100)
    ax.set_ylabel("khung đúng, % (golden số nguyên)")
    ax.grid(axis="x", visible=False)
    ax.legend(frameon=False, fontsize=8)
    save(fig, "hd_nguon_d3_d5.png")


def main():
    plt = plt_setup()
    for f in (fig_b04_menh_gia, fig_nguong, fig_tai_nguyen, fig_chu_ky, fig_nguon):
        f(plt)


if __name__ == "__main__":
    main()
