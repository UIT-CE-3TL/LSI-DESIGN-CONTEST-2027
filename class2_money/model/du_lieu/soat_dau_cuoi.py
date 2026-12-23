"""Mục 2.6b (làm lại): soát tay đoạn ĐẦU và CUỐI mỗi video không có tiền, thay cho đánh dấu tự động.

Vì sao (NHAT_KY 13/12, 17:40): mạng M16_64c_ck chỉ học dữ liệu công khai đọc đúng khoảng 40% khung của camera nhóm, nên
danh_dau_nen.py vừa BỎ SÓT khung trống ở cuối video (vẫn mang nhãn tiền -> dạy mạng đọc ra tiền khi không có tiền, lỗi nguy hiểm
nhất) vừa đánh dấu NHẦM khung có tờ thành nền. Cách làm ở đây: vẽ dải ảnh đầu/cuối của từng video, NGƯỜI xem rồi ghi vào một
bảng CSV vị trí khung đầu tiên và khung cuối cùng còn thấy tờ; script đổi nhãn theo bảng đó.

Chạy (trong class2_money/):
    python model/du_lieu/soat_dau_cuoi.py --ve                  # vẽ model/out/soat_XX.jpg (10 video mỗi ảnh) + mẫu model/out/cat_dau_cuoi_mau.csv
    python model/du_lieu/soat_dau_cuoi.py --ghi cat_dau_cuoi.csv  # ghi khong_co_to.txt + bo_khung.txt cho từng video (GHI ĐÈ bản cũ)

Mỗi hàng của ảnh soát: tên video, rồi 12 ô ĐẦU (vị trí 0, 5, 10, …, 55 trong danh sách khung của video) | 12 ô CUỐI (…, n-6, n-1).
Số in trên ô = vị trí khung trong danh sách (sắp theo thời gian).
Bảng CSV (cột video,dau,cuoi):
    dau  = vị trí ô ĐẦU TIÊN thấy tờ ở dải đầu. Khung trước ô trống liền trước (vị trí ≤ dau-5) -> NỀN; khung giữa hai ô -> BỎ
           (không chắc, không dùng để học). dau = 0: đầu video đã có tờ, không đổi gì.
    cuoi = vị trí ô CUỐI CÙNG thấy tờ ở dải cuối. Khung từ ô trống liền sau (≥ cuoi+5) -> NỀN; khung giữa -> BỎ.
           cuoi = n-1: cuối video vẫn còn tờ.
    Để trống một ô của bảng = không đổi phần đó.
prepare_single.py đọc khong_co_to.txt (đổi thành lớp nền) và bo_khung.txt (bỏ khung).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse
import csv
from pathlib import Path

import cv2
import numpy as np

import config
import prepare_single

STEP, H, TH = 5, 12, 60          # khoảng cách giữa hai ô, số ô mỗi đầu, cạnh ô (pixel)
ROWS = 10                        # số video mỗi ảnh soát (ít hàng để ảnh đủ rõ khi xem)


def money_videos(root):
    out = []
    for vdir in sorted(p for p in root.iterdir() if p.is_dir()):
        files = sorted(vdir.glob("*.jpg"))
        if files and prepare_single.parse_video(vdir.name)[0] != config.BG:
            out.append((vdir, files))
    return out


def tile(path, pos):
    im = cv2.resize(cv2.imread(str(path)), (TH, TH), interpolation=cv2.INTER_AREA)
    txt = str(pos)
    cv2.putText(im, txt, (2, 11), cv2.FONT_HERSHEY_SIMPLEX, 0.36, (0, 0, 0), 3)
    cv2.putText(im, txt, (2, 11), cv2.FONT_HERSHEY_SIMPLEX, 0.36, (255, 255, 255), 1)
    return np.pad(im, ((1, 1), (1, 1), (0, 0)), constant_values=255)


def draw(root):
    vids = money_videos(root)
    config.OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    for vdir, files in vids:
        n = len(files)
        head = [p for p in range(0, H * STEP, STEP) if p < n]
        tail = sorted({max(0, n - 1 - k * STEP) for k in range(H)})
        cells = [tile(files[p], p) for p in head]
        gap = np.full((TH + 2, 12, 3), 40, np.uint8)
        cells += [gap] + [tile(files[p], p) for p in tail]
        row = np.concatenate(cells, 1)
        title = np.full((14, row.shape[1], 3), 255, np.uint8)
        cv2.putText(title, f"{vdir.name}  (n = {n})", (2, 11), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 0, 0), 1)
        rows.append(np.concatenate([title, row], 0))
    width = max(r.shape[1] for r in rows)
    rows = [np.pad(r, ((0, 0), (0, width - r.shape[1]), (0, 0)), constant_values=255) for r in rows]
    for p in range(0, len(rows), ROWS):
        out = config.OUT_DIR / f"soat_{p // ROWS + 1:02d}.jpg"
        cv2.imwrite(str(out), np.concatenate(rows[p:p + ROWS], 0), [cv2.IMWRITE_JPEG_QUALITY, 88])
        print(f"Ảnh soát: {out.relative_to(config.CLASS_ROOT)}")
    tmpl = config.OUT_DIR / "cat_dau_cuoi_mau.csv"
    tmpl.write_text("video,dau,cuoi,n\n" + "".join(f"{v.name},,,{len(f)}\n" for v, f in vids), encoding="utf-8")
    print(f"✓ {len(vids)} video có tiền; mẫu bảng cắt: {tmpl.relative_to(config.CLASS_ROOT)}")


def apply(root, table):
    rows = {r["video"].strip(): r for r in csv.DictReader(open(table, encoding="utf-8"))}
    n_bg = n_drop = n_vid = 0
    for vdir, files in money_videos(root):
        n = len(files)
        bg, drop = set(), set()
        r = rows.get(vdir.name, {})
        d, c = (r.get("dau") or "").strip(), (r.get("cuoi") or "").strip()
        if d:
            d = int(d)
            if d > 0:
                bg |= set(range(0, max(0, d - STEP) + 1))
                drop |= set(range(max(0, d - STEP) + 1, d))
        if c:
            c = int(c)
            if c < n - 1:
                bg |= set(range(min(n - 1, c + STEP), n))
                drop |= set(range(c + 1, min(n - 1, c + STEP)))
        auto = vdir / "khong_co_to.txt"                          # bản đánh dấu tự động cũ: đổi tên để giữ lại, không xóa
        if auto.exists() and not (vdir / "khong_co_to_tu_dong.txt").exists():
            auto.rename(vdir / "khong_co_to_tu_dong.txt")
        for name, sel in (("khong_co_to.txt", bg), ("bo_khung.txt", drop)):
            f = vdir / name
            if sel:
                f.write_text("\n".join(files[i].name for i in sorted(sel)) + "\n", encoding="utf-8")
            elif f.exists():
                f.rename(vdir / (f.stem + "_cu.txt"))            # bảng mới không đánh dấu gì: cất bản cũ, không xóa
        n_bg, n_drop, n_vid = n_bg + len(bg), n_drop + len(drop), n_vid + 1
    print(f"✓ {n_vid} video: {n_bg} khung đổi thành nền, {n_drop} khung bỏ (không chắc). "
          "Tiếp theo: python model/du_lieu/prepare_single.py")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", default=str(config.DATA_DIR / "frames"))
    ap.add_argument("--ve", action="store_true", help="vẽ ảnh soát + mẫu bảng cắt")
    ap.add_argument("--ghi", help="bảng cắt CSV (video,dau,cuoi) -> khong_co_to.txt, bo_khung.txt")
    a = ap.parse_args()
    root = Path(a.frames).expanduser()
    if a.ve:
        draw(root)
    if a.ghi:
        apply(root, a.ghi)
    if not (a.ve or a.ghi):
        ap.print_help()


if __name__ == "__main__":
    main()
