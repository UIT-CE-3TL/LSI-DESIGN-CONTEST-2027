"""Chạy loạt thí nghiệm so sánh của Giai đoạn 1 và ghi một bảng tổng hợp vào model/results.md.

Bốn câu hỏi của lộ trình:
  1. Ảnh xám hay RGB?            F8_96g  so với F8_96c
  2. Ảnh 96 hay 128?             F8_96g  so với F8_128g
  3. Mạng rộng hơn có đáng không? F8_96g  so với F16_96g
  4. (Vùng quan sát: làm ở bước chuẩn bị dữ liệu và predict_image.py --roi, không nằm trong script này.)

Chạy:
    python model/thi_nghiem.py                       # cả 4 lượt, số epoch mặc định
    python model/thi_nghiem.py --epochs 30 --only F8_96g,F8_128g
    python model/thi_nghiem.py --skip-train          # chỉ chấm lại và ghi bảng từ checkpoint đã có
    python model/thi_nghiem.py --only F8_96g --oversample 3 --tag os3   # thử bốc lại xe hiếm, lưu F8_96g_os3
    python model/thi_nghiem.py --skip-train --only F8_96g --eval-sources visdrone_val,uvh26_val --tag uvh
                                                     # chấm nhiều lượt trên CÙNG một tập test để so sánh công bằng

Mỗi lượt gọi train.py rồi đánh giá trên tập test. Thời gian: vài chục phút đến vài giờ tùy lượng dữ liệu (CPU).
"""

import argparse
import subprocess
import sys

import config
import data
import evaluate
import net
import report

VARIANTS = {                     # tên lượt -> (arch, img, gray)
    "F8_96g": ("F8", 96, True),
    "F8_96c": ("F8", 96, False),
    "F8_128g": ("F8", 128, True),
    "F16_96g": ("F16", 96, True),
}
SPI_MHZ = 5.0                    # giả định tốc độ SPI để ước lượng thời gian truyền (đo lại trên board)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=config.EPOCHS)
    ap.add_argument("--sources", default=None)
    ap.add_argument("--only", default=None, help="chỉ chạy các lượt này, cách nhau dấu phẩy")
    ap.add_argument("--skip-train", action="store_true")
    ap.add_argument("--obj-weight", type=float, default=None, help="chuyển tiếp cho train.py")
    ap.add_argument("--balance", action="store_true", help="chuyển tiếp cho train.py")
    ap.add_argument("--oversample", type=float, default=None, help="chuyển tiếp cho train.py")
    ap.add_argument("--tag", default="", help="chuyển tiếp cho train.py; bảng dùng checkpoint <lượt>_<tag>")
    ap.add_argument("--eval-sources", default=None,
                    help="chấm trên tập test của các nguồn này (mặc định: các nguồn lúc huấn luyện của từng lượt)")
    a = ap.parse_args()
    runs = a.only.split(",") if a.only else list(VARIANTS)

    for run in runs:
        arch, img, gray = VARIANTS[run]
        if a.skip_train:
            continue
        # "-u": train.py in tiến độ từng epoch ngay, kể cả khi log được ghi ra file (nohup ... > x.log).
        cmd = [sys.executable, "-u", str(config.CLASS_ROOT / "model" / "train.py"), "--arch", arch,
               "--img", str(img), "--epochs", str(a.epochs)] + ([] if gray else ["--rgb"]) \
            + (["--sources", a.sources] if a.sources else []) \
            + (["--obj-weight", str(a.obj_weight)] if a.obj_weight else []) + (["--balance"] if a.balance else []) \
            + (["--oversample", str(a.oversample)] if a.oversample else []) + (["--tag", a.tag] if a.tag else [])
        print("\n$ " + " ".join(cmd[2:]), flush=True)
        subprocess.run(cmd, check=True)

    rows = []
    for name in runs:
        arch, img, gray = VARIANTS[name]
        run = f"{name}_{a.tag}" if a.tag else name
        if not (config.CKPT_DIR / f"{run}.pt").exists():
            print(f"(bỏ qua {run}: chưa có checkpoint)")
            continue
        model, ck = evaluate.load_model(run)
        ds = data.load_sources(a.eval_sources.split(",") if a.eval_sources else ck["sources"])
        res = evaluate.evaluate(ds, data.split(ds)["test"], evaluate.float_predictor(model), img, gray)
        f1 = evaluate.prf(*res["agg"]["all"][:, 1:].sum(1))[2]
        f1_view = {v: evaluate.prf(*res["agg"][v][:, 1:].sum(1))[2] for v in config.VIEW_VI}
        macs = sum(v for _, v in net.mac_per_layer(arch, img, gray))
        n_bytes = img * img * (1 if gray else 3)
        rows.append(f"| {run} | {img}×{img} {'xám' if gray else 'RGB'} | {net.deploy_params(arch, gray):,} | "
                    f"{macs / 1e6:.1f} | {macs / 32 / 20e6 * 1e3:.1f} | {n_bytes * 8 / SPI_MHZ / 1e3:.1f} | "
                    f"**{f1:.3f}** | {f1_view[0]:.3f} | {f1_view[1]:.3f} | {res['mae']:.2f} | "
                    f"{res['mae_total']:.2f} ({res['gt_mean']:.2f}) |")
        print(f"{run}: F1 test {f1:.3f}")
    if rows:
        body = ("> Ghi bởi `python model/thi_nghiem.py`. F1 trên tập test, mô hình float. Thời gian tính là cận "
                f"dưới lý thuyết (32 DSP, 20 MHz); thời gian SPI giả định {SPI_MHZ:g} MHz.\n\n"
                "| Lượt | Ảnh vào | Tham số | Triệu MAC | Tính (ms) | SPI (ms) | F1 | F1 trên cao | "
                "F1 ngang tầm mắt | MAE theo lớp | MAE tổng (TB xe/ảnh) |\n|" + "---|" * 11 + "\n"
                + "\n".join(rows))
        if a.eval_sources:
            body = f"> Chấm trên tập test của: {a.eval_sources}.\n" + body
        title = ("So sánh thí nghiệm Giai đoạn 1" + (f" ({a.tag})" if a.tag else "")
                 + (f" [test: {a.eval_sources}]" if a.eval_sources else ""))
        report.update_section(title, body)
        print(f"✓ Đã ghi bảng vào {config.RESULTS_FILE.relative_to(config.REPO_ROOT)}")


if __name__ == "__main__":
    main()
