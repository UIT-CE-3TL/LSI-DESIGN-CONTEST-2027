"""Lấy ảnh có xe từ COCO 2017 và chuyển sang định dạng trung gian của Class 2 (góc chủ yếu ngang tầm mắt).

COCO có sẵn 4 lớp trùng với đề tài: car, motorcycle, bus, truck. Không cần tải cả bộ ảnh (~19 GB):
chỉ cần file nhãn, script tự tải đúng những ảnh có xe qua đường dẫn coco_url ghi trong file nhãn.

Chuẩn bị (xem docs/HUONG_DAN_MAY_BAN.md):
    tải annotations_trainval2017.zip (khoảng 240 MB) từ cocodataset.org, giải nén vào data/class2/coco/

Chạy:
    python model/prepare_coco.py --split val2017 --download                    # ~5 nghìn ảnh gốc, chạy thử nhanh
    python model/prepare_coco.py --split train2017 --download --max-images 6000 --name coco_train

Ảnh tải về nằm ở data/class2/coco/<split>/ (không commit). Kết quả: data/class2/<name>.npz.
Ảnh nào có vùng "đám đông" (iscrowd) của lớp xe thì bỏ, vì không biết chính xác bao nhiêu xe.
"""

import argparse
import concurrent.futures as cf
import socket
import urllib.request
from pathlib import Path

import config
import prepare_boxes

COCO_DIR = config.DATA_DIR / "coco"
socket.setdefaulttimeout(30)    # kết nối treo quá 30 giây (ví dụ sau khi máy ngủ dậy) thì bỏ, thử lại


def download(items, out_dir, workers=8):
    """Tải song song các ảnh chưa có. items: list (url, đường dẫn đích)."""
    todo = [(u, p) for u, p in items if not p.exists()]
    if not todo:
        return
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"Tải {len(todo)} ảnh vào {out_dir} ...")

    def get(item):
        url, path = item
        for _ in range(3):
            try:
                tmp = path.with_suffix(".part")
                urllib.request.urlretrieve(url, tmp)
                tmp.rename(path)
                return True
            except OSError:
                continue
        return False

    done = 0
    with cf.ThreadPoolExecutor(workers) as ex:
        for ok in ex.map(get, todo):
            done += 1
            if done % 200 == 0:
                print(f"  ... {done}/{len(todo)}")
    missing = sum(not p.exists() for _, p in todo)
    if missing:
        print(f"  {missing} ảnh tải lỗi (bỏ qua). Chạy lại lệnh để tải tiếp.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="val2017", choices=["val2017", "train2017"])
    ap.add_argument("--ann", default=None, help="file nhãn (mặc định data/class2/coco/annotations/instances_<split>.json)")
    ap.add_argument("--images", default=None, help="thư mục ảnh (mặc định data/class2/coco/<split>/)")
    ap.add_argument("--download", action="store_true", help="tự tải ảnh còn thiếu qua coco_url")
    ap.add_argument("--max-images", type=int, default=None, help="giới hạn số ảnh gốc (ảnh có xe)")
    ap.add_argument("--name", default=None, help="tên nguồn (mặc định coco_val hoặc coco_train)")
    ap.add_argument("--store-size", type=int, default=config.STORE_SIZE)
    a = ap.parse_args()

    ann = Path(a.ann) if a.ann else COCO_DIR / "annotations" / f"instances_{a.split}.json"
    img_dir = Path(a.images) if a.images else COCO_DIR / a.split
    if not ann.exists():
        raise SystemExit(f"Chưa có {ann}. Tải annotations_trainval2017.zip và giải nén vào {COCO_DIR}/")
    print(f"Đọc {ann} ...")
    picked = list(prepare_boxes.read_coco(ann, img_dir))
    if a.max_images:
        picked = picked[:a.max_images]
    print(f"{len(picked)} ảnh có ô tô / xe máy / xe buýt / xe tải (đã bỏ ảnh có vùng đám đông)")
    if a.download:
        download([(info["coco_url"], path) for path, _, info in picked], img_dir)

    name = a.name or ("coco_val" if a.split == "val2017" else "coco_train")
    entries = ((path, boxes, f"img{info['id']}") for path, boxes, info in picked if path.exists())
    prepare_boxes.write_dataset(entries, name, config.VIEWS["eye"], a.store_size)


if __name__ == "__main__":
    main()
