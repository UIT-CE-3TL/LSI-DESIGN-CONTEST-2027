"""Biến khung trích từ video tự quay (mỗi video MỘT tờ hoặc nền) thành data/class2_money/<tên>.npz.

Chạy (trong class2_money/), sau khi đã trích khung bằng model/du_lieu/xu_ly_video.py:
    python model/du_lieu/prepare_single.py                              # mọi thư mục trong data/class2_money/frames/
    python model/du_lieu/prepare_single.py --frames ../data/class2_money/frames --name single

Nhãn lấy từ TÊN VIDEO (docs/thiet_ke/DU_LIEU.md mục 3), không phải gán nhãn từng ảnh:
    <menh_gia>_<ma_to>_<buoi>_<nguoi>[_<ghi_chu>].mp4     ví dụ 20000_t03_b02_thinh_toi_nhau.mp4
    nen_x_<buoi>_<nguoi>[_<ghi_chu>].mp4                   video không có tiền (lớp 0)
extract_frames.py đặt tên khung là <tên video>_<số khung 6 chữ số>.jpg, nên tên video đọc lại được từ tên khung.

Chia tập (train/val/test) THEO TỜ VÀ THEO BUỔI:
  - Nếu có data/class2_money/split.csv (cột video,split) thì dùng đúng file đó.
  - Nếu chưa có, script tự tạo split.csv từ:
        danh_sach_to.csv    cột menh_gia,ma_to,tap        (tờ nào thuộc tập nào – phân trước khi quay)
        danh_sach_buoi.csv  cột ma_buoi,tap                (buổi nào dành cho tập nào – dùng cho video nền; dòng
                                                            "<buổi>_<vị trí>", ví dụ b01_ghe,val, ưu tiên hơn dòng "<buổi>")
    rồi in ra để nhóm kiểm tra. Video có tiền lấy tập của TỜ; video nền lấy tập của BUỔI.
  - Khung bị đánh dấu "không thấy tờ" bằng xem_khung.py hoặc soat_dau_cuoi.py (file khong_co_to.txt trong thư mục khung)
    được đổi thành lớp nền, vẫn ở cùng tập với video của nó.
  - Khung ghi trong bo_khung.txt (soat_dau_cuoi.py: khung chuyển tiếp không chắc có tờ hay không) bị BỎ, không dùng để học.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse
import csv
import re
from pathlib import Path

import numpy as np
from PIL import Image

import config
import preprocess

NAME_RE = re.compile(r"^(?P<denom>nen|\d+)_(?P<note>t\d+|x)_(?P<session>b\d+)_(?P<who>[^_]+)(?:_(?P<cond>.+))?$")
FRAME_RE = re.compile(r"^(?P<video>.+)_(?P<idx>\d{6})$")


def parse_video(stem):
    m = NAME_RE.match(stem)
    if not m:
        raise ValueError(f"tên video sai quy ước: {stem} (xem docs/thiet_ke/DU_LIEU.md mục 3)")
    d = m.groupdict()
    if d["denom"] != "nen" and d["denom"] not in config.CLASSES:
        raise ValueError(f"mệnh giá lạ trong tên video: {stem}")
    label = config.class_of(d["denom"])
    note = "nen_x" if label == config.BG else f"{d['denom']}_{d['note']}"
    return label, note, d["session"], (d["cond"] or "phang")


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def build_split(videos, data_dir, out_name="split.csv"):
    """Tạo <out_name> (mặc định split.csv) từ danh_sach_to.csv và danh_sach_buoi.csv. Trả về dict video -> tập."""
    to_file, buoi_file = data_dir / "danh_sach_to.csv", data_dir / "danh_sach_buoi.csv"
    if not to_file.exists():
        raise SystemExit(f"Chưa có {data_dir / 'split.csv'} lẫn {to_file}. Tạo danh_sach_to.csv (menh_gia,ma_to,tap) "
                         "theo docs/thiet_ke/DU_LIEU.md mục 2.")
    note_split = {f"{r['menh_gia'].strip()}_{r['ma_to'].strip()}": r["tap"].strip() for r in read_csv(to_file)}
    sess_split = {r["ma_buoi"].strip(): r["tap"].strip() for r in read_csv(buoi_file)} if buoi_file.exists() else {}
    out, problems = {}, []
    for v in sorted(videos):
        label, note, session, cond = parse_video(v)
        if label == config.BG:
            # Video nền: tập theo buổi; dòng "<buổi>_<vị trí>" (ví dụ b01_ghe,val) trong danh_sach_buoi.csv ưu tiên hơn
            # dòng "<buổi>" – để đưa riêng một video nền sang val khi cả nhà chỉ quay một buổi (NHAT_KY 13/12).
            s = sess_split.get(f"{session}_{cond}", sess_split.get(session))
            if s is None:
                problems.append(f"video nền {v}: buổi {session} chưa có trong danh_sach_buoi.csv")
                continue
        else:
            s = note_split.get(note)
            if s is None:
                problems.append(f"{v}: tờ {note} chưa có trong danh_sach_to.csv")
                continue
            ss = sess_split.get(session)
            # Chỉ cảnh báo khi lẫn test với train/val (buổi test mà tờ không phải test, hoặc ngược lại). Tờ val quay
            # trong buổi train là đúng kế hoạch quay một buổi (DU_LIEU.md 2b): tờ đã khác nhau nên không rò rỉ.
            if ss and ss != s and "test" in (ss, s):
                problems.append(f"lưu ý {v}: tờ thuộc '{s}' nhưng buổi {session} ghi '{sess_split[session]}'")
        out[v] = s
    with open(data_dir / out_name, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["video", "split"])
        w.writerows(sorted(out.items()))
    for p in problems:
        print("  !", p)
    print(f"Đã tạo {data_dir / out_name} cho {len(out)} video. Mở file kiểm tra lại trước khi huấn luyện.")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", default=str(config.DATA_DIR / "frames"), help="thư mục chứa khung (tìm đệ quy)")
    ap.add_argument("--name", default="single", help="tên nguồn -> data/class2_money/<tên>.npz")
    ap.add_argument("--split-file", default="split.csv",
                    help="bảng video -> tập trong data/class2_money/; chưa có thì tạo mới từ danh_sach_*.csv "
                         "(buổi quay mới dùng tên riêng, ví dụ split_b03.csv, để không lẫn bảng cũ)")
    a = ap.parse_args()
    root = Path(a.frames).expanduser()
    files = sorted(f for f in root.rglob("*") if f.suffix.lower() in {".jpg", ".jpeg", ".png"})
    if not files:
        raise SystemExit(f"Không có ảnh nào trong {root}")
    blank, dropped = set(), set()
    for k in root.rglob("khong_co_to.txt"):
        blank |= {line.strip() for line in k.read_text(encoding="utf-8").splitlines() if line.strip()}
    for k in root.rglob("bo_khung.txt"):
        dropped |= {line.strip() for line in k.read_text(encoding="utf-8").splitlines() if line.strip()}
    by_video = {}
    for f in files:
        m = FRAME_RE.match(f.stem)
        if m:
            by_video.setdefault(m["video"], []).append((int(m["idx"]), f))
    split_file = config.DATA_DIR / a.split_file
    splits = ({r["video"].strip(): r["split"].strip() for r in read_csv(split_file)} if split_file.exists()
              else build_split(by_video, config.DATA_DIR, a.split_file))

    rows, skipped = [], []
    for video, items in sorted(by_video.items()):
        if video not in splits:
            skipped.append(video)
            continue
        label, note, session, cond = parse_video(video)
        for order, (idx, f) in enumerate(sorted(items)):
            if f.name in dropped:
                continue
            lab, nt = (config.BG, "nen_x") if f.name in blank else (label, note)
            img = preprocess.to_store(np.asarray(Image.open(f).convert("RGB")))
            rows.append((img, lab, nt, session, video, order, cond, splits[video]))
    if skipped:
        print(f"  ! {len(skipped)} video không có trong split.csv, bỏ qua: {skipped[:5]}{' ...' if len(skipped) > 5 else ''}")
    if not rows:
        raise SystemExit("Không còn khung nào sau khi lọc.")
    cols = list(zip(*rows))
    out = config.DATA_DIR / f"{a.name}.npz"
    np.savez_compressed(out, images=np.stack(cols[0]), label=np.array(cols[1], np.int64), note=np.array(cols[2]),
                        session=np.array(cols[3]), video=np.array(cols[4]), frame=np.array(cols[5], np.int64),
                        cond=np.array(cols[6]), split=np.array(cols[7]))
    print(f"✓ {out}: {len(rows)} khung từ {len(by_video) - len(skipped)} video; {len(blank)} khung đánh dấu không thấy tờ (thành nền), "
          f"{len(dropped)} khung bỏ. "
          "Xem thống kê: python model/chung/data.py")


if __name__ == "__main__":
    main()
