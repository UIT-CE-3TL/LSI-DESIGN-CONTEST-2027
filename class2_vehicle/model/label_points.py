"""Công cụ gán nhãn TÂM XE: mở từng ảnh, bấm chuột vào giữa mỗi xe, chọn loại xe bằng phím số.

Mạng FOMO chỉ cần biết tâm xe nằm ở đâu, nên mỗi xe chỉ cần MỘT cú bấm (nhanh hơn nhiều so với vẽ hộp bao).
Kết quả là file CSV "image,x,y,class" đọc thẳng được bằng:
    python model/prepare_boxes.py --format csv --images <thư mục ảnh> --csv <file csv> --view top --name <tên>

Chạy (trong class2_vehicle/, cần cửa sổ đồ họa: WSL trên Windows 11 có sẵn WSLg):
    python model/label_points.py ../data/class2/video_frames/cau01
    python model/label_points.py <thư mục ảnh> --csv <file csv> --zoom 1.5

Phím:
    1 ô tô   2 xe máy   3 xe buýt   4 xe tải        (chọn loại cho các cú bấm tiếp theo)
    chuột trái   thêm một xe tại vị trí bấm
    chuột phải   xóa xe gần vị trí bấm nhất
    z            hoàn tác cú bấm cuối của ảnh này
    n / Space    ảnh tiếp theo          p   ảnh trước
    s            lưu ngay               q / Esc   lưu và thoát
File CSV được lưu mỗi khi chuyển ảnh; mở lại công cụ thì tiếp tục từ ảnh đầu tiên chưa có nhãn.
Ảnh không có xe nào: cứ bấm n để qua (ảnh đó sẽ không có dòng nào trong CSV và không được dùng).
"""

import argparse
import csv
from pathlib import Path

import cv2

CLASSES = {1: "car", 2: "motorbike", 3: "bus", 4: "truck"}
NAMES_VI = {1: "o to", 2: "xe may", 3: "xe buyt", 4: "xe tai"}       # OpenCV không vẽ được dấu tiếng Việt
COLORS = {1: (64, 64, 255), 2: (0, 210, 255), 3: (255, 160, 0), 4: (90, 220, 60)}   # BGR
EXTS = {".jpg", ".jpeg", ".png", ".bmp"}


def load_csv(path):
    pts = {}
    if path.exists():
        with open(path, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                k = next(k for k, v in CLASSES.items() if v == r["class"])
                pts.setdefault(r["image"], []).append((float(r["x"]), float(r["y"]), k))
    return pts


def save_csv(path, pts):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["image", "x", "y", "class"])
        for name in sorted(pts):
            for x, y, k in pts[name]:
                w.writerow([name, f"{x:.1f}", f"{y:.1f}", CLASSES[k]])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("images", help="thư mục ảnh")
    ap.add_argument("--csv", default=None, help="file nhãn (mặc định <thư mục ảnh>/tam_xe.csv)")
    ap.add_argument("--zoom", type=float, default=1.0, help="phóng to ảnh khi hiển thị")
    a = ap.parse_args()

    folder = Path(a.images).expanduser()
    files = sorted(p for p in folder.iterdir() if p.suffix.lower() in EXTS)
    if not files:
        raise SystemExit(f"Không có ảnh trong {folder}")
    out = Path(a.csv).expanduser() if a.csv else folder / "tam_xe.csv"
    pts = load_csv(out)
    i = next((j for j, p in enumerate(files) if p.name not in pts), 0)
    state = {"cls": 1}
    win = "Gan nhan tam xe"
    cv2.namedWindow(win, cv2.WINDOW_NORMAL)

    def on_mouse(event, x, y, flags, param):
        name = files[i].name
        ox, oy = x / a.zoom, y / a.zoom                     # đổi về tọa độ ảnh gốc
        if event == cv2.EVENT_LBUTTONDOWN:
            pts.setdefault(name, []).append((ox, oy, state["cls"]))
        elif event == cv2.EVENT_RBUTTONDOWN and pts.get(name):
            d = [(px - ox) ** 2 + (py - oy) ** 2 for px, py, _ in pts[name]]
            pts[name].pop(d.index(min(d)))

    cv2.setMouseCallback(win, on_mouse)
    while True:
        img = cv2.imread(str(files[i]))
        if a.zoom != 1.0:
            img = cv2.resize(img, None, fx=a.zoom, fy=a.zoom, interpolation=cv2.INTER_LINEAR)
        for x, y, k in pts.get(files[i].name, []):
            cv2.circle(img, (int(x * a.zoom), int(y * a.zoom)), 5, COLORS[k], -1)
            cv2.circle(img, (int(x * a.zoom), int(y * a.zoom)), 6, (0, 0, 0), 1)
        n = len(pts.get(files[i].name, []))
        info = (f"[{i + 1}/{len(files)}] {files[i].name}  xe: {n}  dang chon: {state['cls']} "
                f"{NAMES_VI[state['cls']]}   1-4 loai, n/p anh, z hoan tac, q thoat")
        cv2.rectangle(img, (0, 0), (img.shape[1], 22), (0, 0, 0), -1)
        cv2.putText(img, info, (5, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, COLORS[state["cls"]], 1)
        cv2.imshow(win, img)
        key = cv2.waitKey(30) & 0xFF
        if key in (ord("1"), ord("2"), ord("3"), ord("4")):
            state["cls"] = key - ord("0")
        elif key == ord("z") and pts.get(files[i].name):
            pts[files[i].name].pop()
        elif key in (ord("n"), ord(" ")):
            save_csv(out, pts)
            i = min(i + 1, len(files) - 1)
        elif key == ord("p"):
            save_csv(out, pts)
            i = max(i - 1, 0)
        elif key == ord("s"):
            save_csv(out, pts)
        elif key in (ord("q"), 27):
            break
        if cv2.getWindowProperty(win, cv2.WND_PROP_VISIBLE) < 1:
            break
    save_csv(out, pts)
    cv2.destroyAllWindows()
    total = sum(len(v) for v in pts.values())
    print(f"✓ Đã lưu {out}: {len(pts)} ảnh có nhãn, {total} xe")


if __name__ == "__main__":
    main()
