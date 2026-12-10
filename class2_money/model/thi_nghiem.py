"""Chạy loạt thí nghiệm so sánh biến thể của bộ phân loại, ghi bảng vào results.md.

Chạy (trong class2_money/):
    python model/thi_nghiem.py                                     # 5 lượt mặc định
    python model/thi_nghiem.py --only M8_64c,M8_64g --epochs 20
    python model/thi_nghiem.py --skip-train                        # chỉ chấm lại các checkpoint đã có
    nohup python -u model/thi_nghiem.py > ~/money_tn.log 2>&1 &    # chạy nền

Mỗi lượt gọi train.py (như gõ tay), rồi chấm trên tập VAL bằng mô hình float: độ chính xác từng khung và các chỉ số
sau bỏ phiếu với ngưỡng mặc định. Chọn mô hình theo thứ tự: tỉ lệ đọc sai, độ chính xác, số MAC (model_spec.md mục 2).
"""

import argparse
import subprocess
import sys

import config
import data
import evaluate
import net
import report

VARIANTS = {                                                   # tên lượt -> tham số cho train.py
    "M8_64c": ["--arch", "M8", "--img", "64"],
    "M8_64g": ["--arch", "M8", "--img", "64", "--gray"],
    "M8_48c": ["--arch", "M8", "--img", "48"],
    "M8_96c": ["--arch", "M8", "--img", "96"],
    "M16_64c": ["--arch", "M16", "--img", "64"],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default=None, help="danh sách lượt, cách nhau dấu phẩy")
    ap.add_argument("--sources", default=None)
    ap.add_argument("--epochs", type=int, default=None)
    ap.add_argument("--skip-train", action="store_true")
    a = ap.parse_args()
    runs = a.only.split(",") if a.only else list(VARIANTS)
    for r in runs:
        if r not in VARIANTS:
            raise SystemExit(f"Không biết lượt {r}; có: {', '.join(VARIANTS)}")
        if not a.skip_train:
            cmd = [sys.executable, "-u", str(config.CLASS_ROOT / "model" / "train.py"), *VARIANTS[r]]
            cmd += ["--sources", a.sources] if a.sources else []
            cmd += ["--epochs", str(a.epochs)] if a.epochs else []
            print(">>", " ".join(cmd[1:]), flush=True)
            subprocess.run(cmd, check=True)

    lines = ["| Lượt | Ảnh vào | Tham số | Triệu MAC | Đúng từng khung (val) | Đọc sai | Đọc được | Chưa rõ | Nhầm trên nền |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in runs:
        model, ck = evaluate.load_model(r)
        ds = data.load_sources(ck["sources"])
        res = evaluate.evaluate_frames(ds, data.split(ds)["val"], evaluate.float_predictor(model, ck["img"], ck["gray"]))
        v = evaluate.simulate_videos(ds, res, config.MARGIN_T, config.VOTE_K, config.VOTE_N)
        lines.append(f"| {r} | {ck['img']} {'xám' if ck['gray'] else 'màu'} | {net.deploy_params(ck['arch'], ck['img'], ck['gray']):,} | "
                     f"{net.total_macs(ck['arch'], ck['img'], ck['gray']) / 1e6:.2f} | {res['acc']:.3f} | {v['doc_sai']:.3f} | "
                     f"{v['doc_duoc']:.3f} | {v['chua_ro']:.3f} | {v['nham_nen']} |")
    table = "\n".join(lines)
    print(table)
    report.update_section("So sánh biến thể (thi_nghiem.py)",
                          f"> Ghi bởi `python model/thi_nghiem.py{f' --only {a.only}' if a.only else ''}` – mô hình float, "
                          f"tập val, ngưỡng mặc định T = {config.MARGIN_T}, K/N = {config.VOTE_K}/{config.VOTE_N}.\n\n{table}")


if __name__ == "__main__":
    main()
