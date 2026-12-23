"""Mục 2.6, bước 2: tự đánh dấu đoạn ĐẦU/CUỐI video không có tiền (chưa đưa tờ vào, đã cất tờ mà chưa tắt quay).

Chạy (trong class2_money/, sau xu_ly_video.py):
    python model/du_lieu/danh_dau_nen.py                                  # dùng mạng M16_64c_ck (tốt nhất vòng chung kết D2, float)
    python model/du_lieu/danh_dau_nen.py --run P5_64c_ck_s2 --min-run 3
    python model/du_lieu/danh_dau_nen.py --ghi-de                         # ghi đè cả khong_co_to.txt đã sửa tay

Vì sao: khung không có tiền mà mang nhãn mệnh giá dạy mạng ĐỌC RA TIỀN KHI KHÔNG CÓ TIỀN – lỗi nguy hiểm nhất. Các khung này
được đổi thành nhãn NỀN (prepare_single.py đọc khong_co_to.txt), thành thêm ảnh nền có ích.

Cách làm: với mỗi video CÓ TIỀN, mạng đã huấn luyện (trên dữ liệu công khai) chấm từng khung theo thứ tự thời gian. Đoạn liên tiếp
ở ĐẦU video và ở CUỐI video mà mạng đoán "nền" (lớp 0) dài ≥ --min-run khung thì được đánh dấu. Khung "nền" ở GIỮA video không
đánh dấu tự động (thường là tờ bị che/nghiêng – dữ liệu khó, cần người xem).
Ghi: data/class2_money/frames/<video>/khong_co_to.txt (không ghi đè file đã có, trừ khi --ghi-de);
     model/out/danh_dau_nen.csv: mỗi video một dòng – số khung, số khung đánh dấu nền, và (trên các khung CÒN nhãn tiền) tỉ lệ
     mạng đọc ĐÚNG / đọc ra MỆNH GIÁ KHÁC / đoán nền. Đây là phép đo "mạng chỉ học dữ liệu công khai đọc video camera của nhóm
     được bao nhiêu" TRƯỚC khi học dữ liệu tự quay (khoảng cách miền dữ liệu, ghi vào báo cáo);
     model/out/danh_dau_nen_<trang>.jpg: mỗi hàng một video, viền ĐỎ = khung bị đánh dấu nền, viền XANH = khung đầu tiên/cuối cùng
     còn giữ nhãn tiền. Nhóm xem nhanh; đánh dấu sai thì sửa bằng python model/du_lieu/xem_khung.py <thư mục video>.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

import config
import evaluate
import golden_int
import prepare_single
import preprocess

THUMB = 72


def runs_at_ends(is_bg, min_run):
    """Chỉ số các khung thuộc đoạn nền liên tiếp ở đầu và ở cuối (mỗi đoạn phải dài ≥ min_run)."""
    n, out = len(is_bg), set()
    k = 0
    while k < n and is_bg[k]:
        k += 1
    if k >= min_run:
        out |= set(range(k))
    k = n
    while k > 0 and is_bg[k - 1]:
        k -= 1
    if n - k >= min_run:
        out |= set(range(k, n))
    return sorted(out)


def thumb(img, color):
    t = cv2.resize(img, (THUMB, THUMB))
    return cv2.copyMakeBorder(t[3:-3, 3:-3], 3, 3, 3, 3, cv2.BORDER_CONSTANT, value=color)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="M16_64c_ck", help="mạng phân loại đã huấn luyện (checkpoint float; mặc định mạng tốt nhất vòng chung kết D2)")
    ap.add_argument("--frames", default=str(config.DATA_DIR / "frames"))
    ap.add_argument("--min-run", type=int, default=3)
    ap.add_argument("--ghi-de", action="store_true")
    a = ap.parse_args()
    model, ck = evaluate.load_model(a.run)
    pred = evaluate.float_predictor(model, ck["img"], ck["gray"])
    root = Path(a.frames).expanduser()
    rows_img, summary, n_mark, n_all = [], [], 0, 0
    for vdir in sorted(p for p in root.iterdir() if p.is_dir()):
        files = sorted(vdir.glob("*.jpg"))
        if not files:
            continue
        label, _, _, _ = prepare_single.parse_video(vdir.name)
        if label == config.BG:
            continue
        imgs = np.stack([preprocess.to_store(np.asarray(Image.open(f).convert("RGB"))) for f in files])
        cls, _ = golden_int.top2(pred({"images": imgs}, np.arange(len(imgs))))
        marks = runs_at_ends(cls == config.BG, a.min_run)
        n_mark, n_all = n_mark + len(marks), n_all + len(files)
        kept = np.ones(len(files), bool)
        kept[list(marks)] = False
        ck_ = cls[kept] if kept.any() else cls
        dung = float((ck_ == label).mean())                              # đọc đúng mệnh giá
        wrong = float(((ck_ != label) & (ck_ != config.BG)).mean())     # đọc ra MỆNH GIÁ KHÁC (lỗi nguy hiểm)
        summary.append((vdir.name, len(files), len(marks), wrong, dung, label))
        target = vdir / "khong_co_to.txt"
        if marks and (a.ghi_de or not target.exists()):
            target.write_text("\n".join(files[i].name for i in marks) + "\n", encoding="utf-8")
        if marks:                                                    # một hàng ảnh xem nhanh cho video này
            show = [i for i in marks[:4]] + [i for i in marks[-4:] if i not in marks[:4]]
            keep = [i for i in range(len(files)) if i not in set(marks)]
            tiles = [thumb(imgs[i], (220, 30, 30)) for i in show]
            if keep:
                tiles += [thumb(imgs[keep[0]], (30, 180, 30)), thumb(imgs[keep[-1]], (30, 180, 30))]
            row = np.concatenate(tiles, 1)
            row = np.pad(row, ((14, 0), (0, max(0, 10 * THUMB - row.shape[1])), (0, 0)), constant_values=255)
            cv2.putText(row, f"{vdir.name}: {len(marks)}/{len(files)}", (2, 11), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 0, 0), 1)
            rows_img.append(row[:, :10 * THUMB])
    config.OUT_DIR.mkdir(parents=True, exist_ok=True)
    for p in range(0, len(rows_img), 25):
        out = config.OUT_DIR / f"danh_dau_nen_{p // 25 + 1:02d}.jpg"
        cv2.imwrite(str(out), cv2.cvtColor(np.concatenate(rows_img[p:p + 25], 0), cv2.COLOR_RGB2BGR))
        print(f"Ảnh kiểm tra: {out.relative_to(config.CLASS_ROOT)}")
    print(f"✓ {len(summary)} video có tiền, {n_all} khung; đánh dấu nền {n_mark} khung ({100 * n_mark / max(n_all, 1):.1f}%).")
    lots = [s for s in summary if s[2] > 0.4 * s[1]]
    if lots:
        print("  ! Video bị đánh dấu > 40% khung (nên xem tay bằng xem_khung.py):")
        for name, n, m, *_ in lots:
            print(f"     {name}: {m}/{n}")
    write_report(summary, a.run)
    print("Tiếp theo: python model/du_lieu/prepare_single.py && python model/chung/data.py")


def write_report(summary, run):
    """CSV từng video + in tóm tắt theo nhóm tờ (t01–t03 train, t04 val, t05–t06 test) và theo mệnh giá."""
    out = config.OUT_DIR / "danh_dau_nen.csv"
    lines = ["video,khung,danh_dau_nen,dung,doc_menh_gia_khac,doan_nen"]
    for name, n, m, wrong, dung, _ in summary:
        lines.append(f"{name},{n},{m},{dung:.4f},{wrong:.4f},{max(0.0, 1 - dung - wrong):.4f}")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Bảng từng video: {out.relative_to(config.CLASS_ROOT)}")
    print(f"Mạng {run} (chưa học video tự quay) trên các khung còn nhãn tiền, trung bình theo video:")
    groups = {"t01–t03 (train)": ("t01", "t02", "t03"), "t04 (val)": ("t04",), "t05–t06 (test)": ("t05", "t06")}
    for g, tags in groups.items():
        sel = [x for x in summary if x[0].split("_")[1] in tags]
        if sel:
            print(f"  {g:16s}: đúng {100 * np.mean([x[4] for x in sel]):5.1f}%, đọc ra mệnh giá khác "
                  f"{100 * np.mean([x[3] for x in sel]):5.1f}%  ({len(sel)} video)")
    print("  Theo mệnh giá (mọi tờ): " + ", ".join(
        f"{config.CLASS_VI[c]} {100 * np.mean([x[4] for x in summary if x[5] == c]):.0f}%"
        for c in sorted({x[5] for x in summary})))


if __name__ == "__main__":
    main()
