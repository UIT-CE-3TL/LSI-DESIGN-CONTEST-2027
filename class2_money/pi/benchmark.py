"""Đo từng ảnh testvec trên CPU và/hoặc ZERO7. Không cần camera hay loa."""
import argparse
import csv
import platform
import sys
import time
from pathlib import Path

import numpy as np

from kiem_tra_fpga import read_mem
from spi_link import SpiLink

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "model" / "chung"))
import golden_int  # noqa: E402

RUN = "M16_64c_ck5_s2_w4f8"
EXPORT = ROOT / "model" / "exports" / ("export_" + RUN)
FIELDS = ("backend", "repeat", "img", "label", "cls", "margin", "match", "correct",
          "total_ms", "cycles", "core_ms", "tx_ms", "wait_ms", "rx_ms")


def vectors(n):
    tv = EXPORT / "testvec"
    with (tv / "labels.csv").open(encoding="utf-8", newline="") as f:
        labels = list(csv.DictReader(f))
    if not 1 <= n <= len(labels):
        raise ValueError(f"Cần từ 1 đến {len(labels)} ảnh")
    for i, row in enumerate(labels[:n]):
        if int(row["img"]) != i:
            raise ValueError("Sai thứ tự labels.csv")
        raw = read_mem(tv / f"img{i:02d}_input.mem", 0)
        img = raw.astype(np.uint8).reshape(3, 64, 64).transpose(1, 2, 0).copy()
        yield i, img, int(row["label"]), int(row["golden_class"]), int(row["golden_margin"])


def cpu_runner():
    layers = golden_int.load_qparams(EXPORT / "qparams.npz")

    def infer(img):
        cls, margin, _ = golden_int.predict(img[None], layers, False)
        return int(cls[0]), int(margin[0]), None

    return infer


def measure(backend, infer, sample, rep, link=None):
    idx, img, label, cls_ref, margin_ref = sample
    t0 = time.perf_counter_ns()
    cls, margin, cycles = infer(img)
    elapsed = (time.perf_counter_ns() - t0) / 1e6
    row = dict(backend=backend, repeat=rep, img=idx, label=label, cls=cls, margin=margin,
               match=int((cls, margin) == (cls_ref, margin_ref)), correct=int(cls == label),
               total_ms=elapsed)
    if link is not None:
        row.update(cycles=cycles, core_ms=cycles / 20000, **link.last_ms)
    return row


def report(rows, mhz):
    lines = ["# Đo suy luận M16 trên testvec", "",
             f"{RUN} · {platform.system()} {platform.machine()} · Python {platform.python_version()} · NumPy {np.__version__}",
             "", "Thời gian mỗi ảnh tính từ lúc gọi hàm đến khi nhận kết quả. Bỏ lượt khởi động.",
             "FPS chỉ tính suy luận. Dữ liệu đầu vào đã xử lý, không có camera, bỏ phiếu hay loa.",
             "", "| Backend | Lượt | TB ms | P50 ms | P95 ms | FPS | Khớp lớp và margin | Đúng nhãn |",
             "|---|---:|---:|---:|---:|---:|---:|---:|"]
    means = {}
    for backend in ("cpu", "spi"):
        part = [r for r in rows if r["backend"] == backend]
        if not part:
            continue
        ms = [r["total_ms"] for r in part]
        mean = means[backend] = np.mean(ms)
        n = len(ms)
        lines.append(f"| {backend} | {n} | {mean:.3f} | {np.median(ms):.3f} | {np.percentile(ms,95):.3f} "
                     f"| {1000/mean:.2f} | {sum(r['match'] for r in part)}/{n} "
                     f"| {sum(r['correct'] for r in part)}/{n} |")
    spi = [r for r in rows if r["backend"] == "spi"]
    if spi:
        lines += ["", f"SPI đặt {mhz:g} MHz, clock FPGA giả định 20 MHz. Trung bình mỗi ảnh", ""]
        for k, name in [("tx_ms","Gửi"), ("wait_ms","Chờ và hỏi STATUS"), ("rx_ms","Đọc RESULT"),
                        ("core_ms","Lõi theo bộ đếm, nằm trong khoảng chờ")]:
            lines.append(f"- {name} {np.mean([r[k] for r in spi]):.3f} ms")
    if any(not r["match"] for r in rows):
        lines += ["", "**Có sai khác golden. Kiểm tra CSV trước khi dùng số đo.**"]
    elif len(means) == 2:
        lines += ["", f"Tỷ số thời gian CPU / SPI (gồm truyền) = {means['cpu']/means['spi']:.3f}×."]
    lines += ["", "Đúng nhãn tính theo lượt trên tập nhỏ cố định. Lặp lại ảnh chỉ giúp đo thời gian.",
              "Đây không phải tỷ lệ đọc đúng mỗi lần giơ tờ tiền."]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--backend", choices=["cpu", "spi", "both"], default="cpu")
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--spi-mhz", type=float, choices=[1, 2, 4], default=4)
    ap.add_argument("--out", type=Path, required=True, help="Thư mục mới cho mỗi lần đo")
    ap.add_argument("--plot", action="store_true", help="Vẽ PNG bằng matplotlib")
    a = ap.parse_args()
    if a.repeat < 1:
        ap.error("--repeat phải dương")
    samples = list(vectors(a.n))
    a.out.mkdir(parents=True, exist_ok=False)
    rows = []
    with (a.out / "frames.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for name in (["cpu", "spi"] if a.backend == "both" else [a.backend]):
            link = SpiLink(speed_hz=int(a.spi_mhz * 1e6)) if name == "spi" else None
            try:
                infer = link.infer if link else cpu_runner()
                if not measure(name, infer, samples[0], 0, link)["match"]:
                    raise RuntimeError(f"{name} sai golden ở bước khởi động")
                for rep in range(1, a.repeat + 1):
                    for sample in samples:
                        row = measure(name, infer, sample, rep, link)
                        rows.append(row)
                        writer.writerow(row)
                        f.flush()
            finally:
                if link:
                    link.close()
    summary = report(rows, a.spi_mhz)
    (a.out / "summary.md").write_text(summary, encoding="utf-8")
    print(summary)
    if a.plot:
        from matplotlib.figure import Figure
        fig = Figure(figsize=(9, 4), layout="constrained")
        ax = fig.subplots()
        for name in sorted({r["backend"] for r in rows}):
            times = [r["total_ms"] for r in rows if r["backend"] == name]
            ax.plot(range(1, len(times)+1), times, ".-", label=name.upper())
        ax.set(xlabel="Lượt suy luận", ylabel="Thời gian (ms)", title="M16 · Thời gian trả kết quả mỗi ảnh")
        ax.set_ylim(bottom=0)
        ax.legend()
        fig.savefig(a.out / "latency.png", dpi=160)
    if any(not r["match"] for r in rows):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
