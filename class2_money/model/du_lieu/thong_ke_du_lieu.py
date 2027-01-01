"""Bảng dữ liệu đầy đủ: mỗi nguồn bao nhiêu ảnh, chia train/val/test ra sao, mỗi mệnh giá, mỗi video bao nhiêu khung.

Chạy (trong class2_money/, máy có dữ liệu):
    python model/du_lieu/thong_ke_du_lieu.py
    python model/du_lieu/thong_ke_du_lieu.py --sources pub_hoang1910,single,single_b04 --ten v2
Ra: docs/ket_qua/thong_ke_du_lieu[_<ten>].md và model/ket_qua/thong_ke_video[_<ten>].csv (mỗi dòng một video tự quay).
Chỉ đọc nhãn và tên trong .npz, không nạp ảnh, nên chạy vài giây.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse
import csv

import numpy as np

import config

COT = ("label", "note", "session", "video", "cond", "split")
TAP = ("train", "val", "test")


def doc(nguon):
    with np.load(config.DATA_DIR / f"{nguon}.npz") as d:          # .npz nạp từng mảng khi cần: không đụng tới "images"
        return {k: d[k] for k in COT}


def bang_nguon(ds):
    dong = ["| Nguồn | Train | Val | Test | Tổng |", "|---|---|---|---|---|"]
    tong = np.zeros(3, int)
    for s, d in ds.items():
        n = np.array([(d["split"] == t).sum() for t in TAP])
        tong += n
        dong.append(f"| `{s}` | " + " | ".join(f"{x:,}" for x in [*n, n.sum()]) + " |")
    dong.append("| **Cộng** | " + " | ".join(f"**{x:,}**" for x in [*tong, tong.sum()]) + " |")
    return dong


def bang_lop(ds):
    dong = ["| Nguồn | Tập | " + " | ".join(config.CLASS_VI) + " | Tổng |", "|---" * (config.NUM_CLASSES + 3) + "|"]
    for s, d in ds.items():
        for t in TAP:
            m = d["split"] == t
            if m.any():
                n = np.bincount(d["label"][m], minlength=config.NUM_CLASSES)
                dong.append(f"| `{s}` | {t} | " + " | ".join(str(x) for x in n) + f" | {m.sum():,} |")
    return dong


def video_tu_quay(ds):
    """Một dòng mỗi video của các nguồn single*: tập, buổi, tờ, cảnh, số khung có tiền, số khung nền."""
    ra = []
    for s, d in ds.items():
        if not s.startswith("single"):
            continue
        for v in np.unique(d["video"]):
            m = d["video"] == v
            i = np.nonzero(m)[0][0]
            ra.append({"nguon": s, "video": str(v), "tap": str(d["split"][i]), "buoi": str(d["session"][i]),
                       "to": str(d["note"][i]), "canh": str(d["cond"][i]), "khung_dung": int(m.sum()),
                       "khung_co_tien": int((d["label"][m] > 0).sum()), "khung_nen": int((d["label"][m] == 0).sum())})
    return ra


def bang_buoi(vd):
    dong = ["| Nguồn | Buổi | Cảnh | Tập | Số video | Khung có tiền | Khung nền | Tổng khung |", "|---|---|---|---|---|---|---|---|"]
    for k in sorted({(r["nguon"], r["buoi"], r["canh"], r["tap"]) for r in vd}):
        rs = [r for r in vd if (r["nguon"], r["buoi"], r["canh"], r["tap"]) == k]
        a, b = sum(r["khung_co_tien"] for r in rs), sum(r["khung_nen"] for r in rs)
        dong.append(f"| `{k[0]}` | {k[1]} | {k[2]} | {k[3]} | {len(rs)} | {a:,} | {b:,} | {a + b:,} |")
    return dong


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sources", default=None, help="mặc định: mọi .npz trừ synthetic")
    ap.add_argument("--ten", default="", help="hậu tố tên file ra")
    a = ap.parse_args()
    ten = a.sources.split(",") if a.sources else sorted(p.stem for p in config.DATA_DIR.glob("*.npz") if p.stem != "synthetic")
    if not ten:
        raise SystemExit(f"Không có file .npz nào trong {config.DATA_DIR}")
    ds = {s: doc(s) for s in ten}
    vd, hau_to = video_tu_quay(ds), f"_{a.ten}" if a.ten else ""
    dong = ["# Thống kê dữ liệu (tự sinh)", "", f"> `python model/du_lieu/thong_ke_du_lieu.py --sources {','.join(ten)}`. Đếm trực tiếp từ file `.npz`, "
            "không sửa tay. Nguồn gốc và giấy phép từng bộ: `docs/version1/DU_LIEU_V1.md`.", "", "## 1. Theo nguồn", "", *bang_nguon(ds),
            "", "## 2. Theo nguồn, tập và lớp", "", *bang_lop(ds)]
    if vd:
        dong += ["", "## 3. Video tự quay theo buổi và cảnh", "", *bang_buoi(vd), "", "## 4. Từng video tự quay", "",
                 "| Video | Tập | Khung có tiền | Khung nền |", "|---|---|---|---|",
                 *(f"| `{r['video']}` | {r['tap']} | {r['khung_co_tien']} | {r['khung_nen']} |" for r in vd)]
        with open(config.KQ_DIR / f"thong_ke_video{hau_to}.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(vd[0]))
            w.writeheader()
            w.writerows(vd)
    ra = config.DOC_KQ / f"thong_ke_du_lieu{hau_to}.md"
    ra.write_text("\n".join(dong) + "\n", encoding="utf-8")
    print("\n".join(bang_nguon(ds)) + f"\nGhi {ra}")


if __name__ == "__main__":
    main()
