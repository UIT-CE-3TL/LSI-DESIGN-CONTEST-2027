"""Gán nhãn SƠ BỘ tâm xe bằng mạng YOLO có sẵn (huấn luyện trên COCO), để người chỉ cần SỬA LẠI bằng label_points.py.

Cảnh đông có 50–100 xe mỗi khung; bấm tay từng xe từ đầu rất lâu. Ở đây YOLO đánh dấu trước, người chỉ thêm xe bị
sót, xóa chỗ sai và đổi loại xe. Cách bán tự động này cũng là cách nhiều bộ dữ liệu giao thông được làm.

Cài một lần (trong venv):
    pip install ultralytics
Chạy (trong class2_vehicle/):
    python model/prelabel.py ../data/class2/video_frames/pexels
    python model/prelabel.py <thư mục ảnh> --model yolo11s.pt --conf 0.3 --imgsz 1280

Kết quả: <thư mục ảnh>/tam_xe.csv, cùng định dạng với label_points.py (thêm cột w, h là kích thước hộp YOLO thấy).
- Chỉ gán cho ảnh CHƯA có dòng nào trong CSV, nên không ghi đè nhãn đã sửa tay (trừ khi --overwrite).
- Trọng số YOLO tự tải ở lần chạy đầu, lưu trong model/checkpoints/ (thư mục này không commit).
- Nhãn sơ bộ CHƯA được tính là "đã xem": script tạo file <tên csv>_da_xem.txt rỗng, và prepare_boxes.py chỉ dùng
  ảnh đã được người xem lại (bấm n) trong label_points.py.
"""

import argparse
from pathlib import Path

import config
from label_points import CLASSES, EXTS, load_csv, reviewed_path, save_csv, save_reviewed

COCO_TO_OURS = {2: "car", 3: "motorbike", 5: "bus", 7: "truck"}   # chỉ số lớp COCO trong YOLO -> lớp của mình
OURS_TO_KEY = {v: k for k, v in CLASSES.items()}                  # "car" -> 1 (mã dùng trong label_points.py)


def detect(model, paths, imgsz, conf, batch):
    """Chạy YOLO trên danh sách ảnh; trả về {tên ảnh: [(x, y, mã lớp, w, h), ...]} theo điểm ảnh gốc."""
    out = {}
    for s in range(0, len(paths), batch):
        chunk = paths[s:s + batch]
        results = model.predict([str(p) for p in chunk], imgsz=imgsz, conf=conf, classes=list(COCO_TO_OURS),
                                device="cpu", verbose=False)
        for p, r in zip(chunk, results):
            boxes = r.boxes
            xywh = boxes.xywh.cpu().numpy() if len(boxes) else []
            cls = boxes.cls.cpu().numpy().astype(int) if len(boxes) else []
            out[p.name] = [(float(x), float(y), OURS_TO_KEY[COCO_TO_OURS[c]], float(w), float(h))
                           for (x, y, w, h), c in zip(xywh, cls)]
        print(f"  {min(s + batch, len(paths))}/{len(paths)} ảnh", flush=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("images", help="thư mục ảnh (khung trích từ video)")
    ap.add_argument("--csv", default=None, help="file nhãn (mặc định <thư mục ảnh>/tam_xe.csv)")
    ap.add_argument("--model", default="yolo11m.pt", help="trọng số YOLO: yolo11s.pt nhanh hơn, yolo11m.pt bắt xe nhỏ tốt hơn")
    ap.add_argument("--imgsz", type=int, default=1280, help="cạnh ảnh đưa vào YOLO; lớn hơn thì bắt xe nhỏ tốt hơn nhưng chậm")
    ap.add_argument("--conf", type=float, default=0.25, help="ngưỡng tin cậy; thấp hơn thì ít sót nhưng nhiều chỗ sai")
    ap.add_argument("--batch", type=int, default=4)
    ap.add_argument("--overwrite", action="store_true", help="gán lại cả ảnh đã có nhãn (mất phần đã sửa tay)")
    a = ap.parse_args()

    try:
        from ultralytics import YOLO
    except ImportError:
        raise SystemExit("Chưa cài ultralytics. Chạy: pip install ultralytics")

    folder = Path(a.images).expanduser()
    files = sorted(p for p in folder.iterdir() if p.suffix.lower() in EXTS)
    if not files:
        raise SystemExit(f"Không có ảnh trong {folder}")
    out = Path(a.csv).expanduser() if a.csv else folder / "tam_xe.csv"
    pts = load_csv(out)
    todo = files if a.overwrite else [p for p in files if p.name not in pts]
    print(f"{len(files)} ảnh, {len(files) - len(todo)} ảnh đã có nhãn (giữ nguyên), gán sơ bộ {len(todo)} ảnh")
    if not todo:
        return

    weights = Path(a.model)
    if weights.parent == Path("."):                # tên trơn -> tải/lưu trong model/checkpoints/ (không commit)
        config.CKPT_DIR.mkdir(parents=True, exist_ok=True)
        weights = config.CKPT_DIR / weights.name
    model = YOLO(str(weights))
    found = detect(model, todo, a.imgsz, a.conf, a.batch)
    pts.update({k: v for k, v in found.items() if v})
    save_csv(out, pts)
    if not reviewed_path(out).exists():           # file rỗng: chưa ảnh nào được xem, prepare_boxes.py bỏ hết nhãn sơ bộ
        save_reviewed(out, set())

    counts = {CLASSES[k]: 0 for k in CLASSES}
    for name in found:
        for p in found[name]:
            counts[CLASSES[p[2]]] += 1
    n_xe = sum(counts.values())
    print(f"✓ {out}: thêm {n_xe} xe sơ bộ trên {sum(1 for v in found.values() if v)} ảnh "
          f"({', '.join(f'{k} {v}' for k, v in counts.items())})")
    print(f"  Bước tiếp: python model/label_points.py {folder}   (sửa lại từng ảnh, bấm n khi xong ảnh đó)")


if __name__ == "__main__":
    main()
