"""Chuyển một bộ dữ liệu có nhãn hộp bao (hoặc nhãn điểm) sang định dạng trung gian của Class 2.

Dùng cho UVH-26 (camera giao thông Ấn Độ), bộ CCTV Đà Nẵng, ảnh nhóm tự chụp rồi gán nhãn bằng CVAT / Label Studio...
Hỗ trợ 5 kiểu nhãn:

  --format yolo   mỗi ảnh một file .txt cùng tên: "lớp cx cy w h" (chuẩn hóa 0..1); tên lớp lấy từ --names
  --format voc    mỗi ảnh một file .xml (Pascal VOC): <object><name>..</name><bndbox>xmin ymin xmax ymax
  --format coco   một file .json kiểu COCO (images, annotations, categories)
  --format csv    một file .csv nhãn ĐIỂM: image,x,y,class  (thêm cột w,h nếu có; không có thì lấy --point-size)
  --format visdrone  bộ VisDrone2019-DET (ảnh drone nhìn từ trên cao): mỗi ảnh một .txt
                  "trái,trên,rộng,cao,điểm,lớp,bị_cắt,bị_che"; lớp 4 car, 5 van, 6 truck, 9 bus, 10 motor

Ví dụ:
  python model/prepare_boxes.py --format coco --images ../data/class2/uvh26/UVH-26-Val/data \\
      --ann ../data/class2/uvh26/UVH-26-Val/UVH-26-MV-Val.json --view top --tile 720 --every 2 \\
      --group-by image --name uvh26_val
  python model/prepare_boxes.py --format yolo --images ~/datasets/xyz/images --labels ~/datasets/xyz/labels \\
      --names bicycle,motorcycle,car,van,truck,bus --view top --name xyz
  python model/prepare_boxes.py --format csv --images ~/anh_tu_chup --csv ~/anh_tu_chup/tam_xe.csv \\
      --view top --name tu_chup
  python model/prepare_boxes.py --format visdrone --images ~/datasets/VisDrone2019-DET-val/images \\
      --labels ~/datasets/VisDrone2019-DET-val/annotations --view top --tile 400 --name visdrone_val

Ảnh chụp rất cao (drone) có xe chỉ vài chục điểm ảnh: dùng --tile N để cắt lưới ô vuông cạnh N điểm ảnh
gốc trước khi thu về 128, nếu không xe sẽ nhỏ hơn 4 điểm ảnh và bị bỏ qua hết.

Tên lớp nguồn đổi sang 4 lớp của mình theo config.CLASS_MAP (bicycle không có trong bảng nên bị bỏ).
Thêm/sửa ánh xạ bằng --map "ten_nguon=car,ten_khac=truck".
Kết quả: data/class2/<name>.npz (định dạng mô tả trong labels.py).
"""

import argparse
import csv
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from PIL import Image

import config
import labels

EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def default_group(path):
    """Nhóm ảnh mặc định: tên file bỏ số khung ở cuối, ví dụ 'cam03_000123.jpg' -> 'cam03'.
    Các khung của cùng một video vì vậy rơi vào cùng train hoặc cùng test."""
    stem = re.sub(r"[_\-\s]*\d+$", "", path.stem)
    return stem or path.parent.name


def write_dataset(entries, name, view, store_size=config.STORE_SIZE, max_images=None, tile=None):
    """entries: lặp qua (đường dẫn ảnh, list (cx, cy, w, h, tên lớp nguồn), nhóm).
    Đổi tên lớp, cắt ảnh thành ô vuông, thu nhỏ, rồi ghi data/class2/<name>.npz."""
    images, objects, views, groups = [], [], [], []
    n_src = n_skip_cls = 0
    skipped = {}
    for path, boxes, group in entries:
        if max_images and n_src >= max_images:
            break
        try:
            img = np.asarray(Image.open(path).convert("RGB"))
        except (OSError, FileNotFoundError) as e:
            print(f"  bỏ qua {path}: {e}")
            continue
        n_src += 1
        mapped = []
        for cx, cy, w, h, src_cls in boxes:
            c = labels.class_index(src_cls)
            if c is None:
                n_skip_cls += 1
                skipped[str(src_cls)] = skipped.get(str(src_cls), 0) + 1
                continue
            mapped.append((cx, cy, w, h, c))
        for sq, objs in labels.tile_and_resize(img, mapped, store_size, tile):
            i = len(images)
            images.append(sq)
            objects += [(i, *o) for o in objs]
            views.append(view)
            groups.append(group)
        if n_src % 500 == 0:
            print(f"  ... {n_src} ảnh gốc")
    if not images:
        raise SystemExit("Không đọc được ảnh nào – kiểm tra lại đường dẫn và định dạng nhãn.")
    out = config.DATA_DIR / f"{name}.npz"
    labels.save_source(out, name, images, objects, views, groups)
    cls = np.bincount(np.asarray(objects, dtype=np.float32).reshape(-1, 6)[:, 5].astype(int),
                      minlength=config.NUM_CLASSES)
    print(f"✓ {out}: {n_src} ảnh gốc -> {len(images)} ô vuông {store_size}x{store_size}, "
          f"{len(objects)} xe ({', '.join(f'{config.CLASS_VI[c]} {cls[c]}' for c in range(1, config.NUM_CLASSES))}), "
          f"{len(set(groups))} nhóm")
    if skipped:
        print(f"  bỏ {n_skip_cls} đối tượng không thuộc 4 lớp: {skipped}")
    return out


# ---- Đọc từng định dạng ------------------------------------------------------------------------
def list_images(folder):
    return sorted(p for p in Path(folder).expanduser().rglob("*") if p.suffix.lower() in EXTS)


def read_yolo(images_dir, labels_dir, names):
    labels_dir = Path(labels_dir).expanduser()
    for p in list_images(images_dir):
        txt = labels_dir / (p.stem + ".txt")
        if not txt.exists():
            continue
        w, h = Image.open(p).size
        boxes = []
        for line in txt.read_text().split("\n"):
            parts = line.split()
            if len(parts) >= 5:
                k, cx, cy, bw, bh = int(parts[0]), *map(float, parts[1:5])
                boxes.append((cx * w, cy * h, bw * w, bh * h, names[k] if k < len(names) else str(k)))
        yield p, boxes


def read_voc(images_dir, labels_dir):
    labels_dir = Path(labels_dir).expanduser()
    for p in list_images(images_dir):
        xml = labels_dir / (p.stem + ".xml")
        if not xml.exists():
            continue
        boxes = []
        for obj in ET.parse(xml).getroot().iter("object"):
            bb = obj.find("bndbox")
            x0, y0, x1, y1 = (float(bb.find(t).text) for t in ("xmin", "ymin", "xmax", "ymax"))
            boxes.append(((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, obj.find("name").text))
        yield p, boxes


def read_coco(ann_file, images_dir, skip_crowd=True):
    """Trả về (đường dẫn ảnh, hộp) cho mọi ảnh có ít nhất một đối tượng thuộc 4 lớp.
    Ảnh có vùng 'đám đông' (iscrowd) của lớp xe bị bỏ, vì không biết chính xác có bao nhiêu xe."""
    d = json.loads(Path(ann_file).expanduser().read_text())
    cat = {c["id"]: c["name"] for c in d["categories"]}
    per, crowd = {}, set()
    for a in d["annotations"]:
        name = cat[a["category_id"]]
        if labels.class_index(name) is None:
            continue
        if a.get("iscrowd", 0):
            crowd.add(a["image_id"])
            continue
        x, y, w, h = a["bbox"]
        per.setdefault(a["image_id"], []).append((x + w / 2, y + h / 2, w, h, name))
    info = {im["id"]: im for im in d["images"]}
    root = Path(images_dir).expanduser()
    by_name = None          # ảnh có thể nằm trong thư mục con (UVH-26: data/000/, data/001/): tìm theo tên file
    for iid in sorted(per):
        if skip_crowd and iid in crowd:
            continue
        path = root / info[iid]["file_name"]
        if not path.exists():
            if by_name is None:
                by_name = {q.name: q for q in list_images(root)}
            path = by_name.get(Path(info[iid]["file_name"]).name)
            if path is None:
                continue    # ảnh chưa tải về: bỏ qua
        yield path, per[iid], info[iid]


VISDRONE_NAMES = {4: "car", 5: "van", 6: "truck", 9: "bus", 10: "motorcycle"}   # các lớp khác bị bỏ


def read_visdrone(images_dir, labels_dir):
    """VisDrone2019-DET: mỗi dòng "trái,trên,rộng,cao,điểm,lớp,bị_cắt,bị_che". Lớp 0 là "vùng bỏ qua"
    (đám đông vật thể không gán nhãn) – không dùng được làm nhãn nên bỏ; tricycle (7, 8) và others (11) bỏ."""
    labels_dir = Path(labels_dir).expanduser()
    for p in list_images(images_dir):
        txt = labels_dir / (p.stem + ".txt")
        if not txt.exists():
            continue
        boxes = []
        for line in txt.read_text().split("\n"):
            parts = line.strip().strip(",").split(",")
            if len(parts) < 6:
                continue
            x, y, w, h, _, k = (int(v) for v in parts[:6])
            if k in VISDRONE_NAMES and w > 0 and h > 0:
                boxes.append((x + w / 2, y + h / 2, w, h, VISDRONE_NAMES[k]))
        yield p, boxes


def read_csv(csv_file, images_dir, point_size, include_unreviewed=False):
    csv_file = Path(csv_file).expanduser()
    rows = {}
    with open(csv_file, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            w = float(r.get("w") or point_size)
            h = float(r.get("h") or point_size)
            rows.setdefault(r["image"], []).append((float(r["x"]), float(r["y"]), w, h, r["class"]))
    # label_points.py ghi danh sách ảnh người đã xem vào <csv>_da_xem.txt. Nếu có file này, chỉ dùng ảnh đã xem,
    # để nhãn sơ bộ của prelabel.py chưa được sửa không lọt vào dữ liệu.
    seen_file = csv_file.with_name(csv_file.stem + "_da_xem.txt")
    if seen_file.exists() and not include_unreviewed:
        seen = set(seen_file.read_text(encoding="utf-8").split())
        skipped = [n for n in rows if n not in seen]
        if skipped:
            print(f"Bỏ {len(skipped)} ảnh chưa xem trong label_points.py (thêm --include-unreviewed để vẫn dùng)")
        rows = {n: b for n, b in rows.items() if n in seen}
    for name, boxes in rows.items():
        yield Path(images_dir).expanduser() / name, boxes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--format", required=True, choices=["yolo", "voc", "coco", "csv", "visdrone"])
    ap.add_argument("--images", required=True, help="thư mục ảnh")
    ap.add_argument("--labels", help="thư mục nhãn (yolo/voc/visdrone)")
    ap.add_argument("--ann", help="file .json (coco)")
    ap.add_argument("--csv", help="file .csv nhãn điểm (csv)")
    ap.add_argument("--names", help="tên lớp theo chỉ số (yolo), cách nhau dấu phẩy, hoặc đường dẫn classes.txt")
    ap.add_argument("--point-size", type=float, default=24, help="cạnh xe giả định khi nhãn chỉ có điểm (px gốc)")
    ap.add_argument("--include-unreviewed", action="store_true",
                    help="csv: dùng cả ảnh chưa xem lại trong label_points.py (nhãn sơ bộ); không dùng cho tập test_")
    ap.add_argument("--view", required=True, choices=list(config.VIEWS), help="top: trên cao, eye: ngang tầm mắt")
    ap.add_argument("--name", required=True, help="tên nguồn -> data/class2/<name>.npz")
    ap.add_argument("--group-by", default=None, choices=["name", "prefix", "folder", "image"],
                    help="cách gom nhóm khi chia train/test: tên file bỏ số khung (mặc định), phần tên trước "
                         "dấu _ đầu tiên (mặc định của visdrone: mã video), thư mục cha, hoặc mỗi ảnh một nhóm")
    ap.add_argument("--map", default="", help="thêm ánh xạ lớp, ví dụ 'tricycle=truck,sedan=car'")
    ap.add_argument("--max-images", type=int, default=None)
    ap.add_argument("--every", type=int, default=1,
                    help="chỉ lấy 1 trong mỗi K ảnh (lấy rải đều mọi video, giảm RAM khi bộ dữ liệu lớn)")
    ap.add_argument("--store-size", type=int, default=config.STORE_SIZE)
    ap.add_argument("--tile", type=int, default=None,
                    help="cắt lưới ô vuông cạnh N điểm ảnh gốc (ảnh drone/chụp rất cao), mặc định: ô cạnh ngắn")
    a = ap.parse_args()

    for pair in filter(None, a.map.split(",")):
        src, dst = pair.split("=")
        config.CLASS_MAP[src.strip().lower().replace("_", " ")] = dst.strip()

    if a.format == "yolo":
        if not a.names:
            raise SystemExit("--format yolo cần --names")
        p = Path(a.names).expanduser()
        names = p.read_text().split() if p.exists() else [s.strip() for s in a.names.split(",")]
        pairs = read_yolo(a.images, a.labels, names)
    elif a.format == "voc":
        pairs = read_voc(a.images, a.labels)
    elif a.format == "coco":
        pairs = ((pth, b) for pth, b, _ in read_coco(a.ann, a.images))
    elif a.format == "visdrone":
        pairs = read_visdrone(a.images, a.labels)
    else:
        pairs = read_csv(a.csv, a.images, a.point_size, a.include_unreviewed)

    if a.include_unreviewed and a.name.startswith("test_"):
        raise SystemExit("Tập test_ phải được người xem lại hết: bỏ --include-unreviewed")
    group_by = a.group_by or ("prefix" if a.format == "visdrone" else "name")
    grouper = {"name": default_group, "prefix": lambda q: q.stem.split("_")[0],
               "folder": lambda q: q.parent.name, "image": lambda q: q.stem}[group_by]
    entries = ((pth, b, grouper(pth)) for i, (pth, b) in enumerate(pairs) if i % a.every == 0)
    write_dataset(entries, a.name, config.VIEWS[a.view], a.store_size, a.max_images, a.tile)


if __name__ == "__main__":
    main()
