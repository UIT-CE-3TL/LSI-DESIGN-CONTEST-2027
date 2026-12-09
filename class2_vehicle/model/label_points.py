"""Công cụ gán nhãn TÂM XE: mở từng ảnh, bấm chuột vào giữa mỗi xe, chọn loại xe bằng phím số.

Mạng FOMO chỉ cần biết tâm xe nằm ở đâu, nên mỗi xe chỉ cần MỘT cú bấm (nhanh hơn nhiều so với vẽ hộp bao).
Kết quả là file CSV "image,x,y,class,w,h" (w, h để trống nếu bấm tay) đọc thẳng được bằng:
    python model/prepare_boxes.py --format csv --images <thư mục ảnh> --csv <file csv> --view top --name <tên>

Chạy (trong class2_vehicle/, cần cửa sổ đồ họa: WSL trên Windows 11 có sẵn WSLg):
    python model/label_points.py ../data/class2/video_frames/cau01
    python model/label_points.py <thư mục ảnh> --csv <file csv> --zoom 1.5

Phím:
    1 ô tô   2 xe máy   3 xe buýt   4 xe tải        (chọn loại cho các cú bấm tiếp theo)
    chuột trái   thêm một xe tại vị trí bấm
    chuột phải   xóa xe gần vị trí bấm nhất
    Shift + chuột trái (hoặc chuột giữa)   đổi xe gần nhất sang loại đang chọn (sửa nhãn sơ bộ sai loại)
    x            xóa chấm gần CON TRỎ CHUỘT nhất (dùng khi chuột phải không xóa được)
    c            đổi chấm gần con trỏ chuột nhất sang loại đang chọn (dùng khi Shift + chuột trái không được)
    z            hoàn tác cú bấm cuối của ảnh này
    n / Space    xong ảnh này (đánh dấu ĐÃ XEM), sang ảnh tiếp theo
    p            ảnh trước              s   lưu ngay               q / Esc   lưu và thoát
File CSV được lưu mỗi khi chuyển ảnh. Danh sách ảnh đã xem lưu riêng trong <tên csv>_da_xem.txt; mở lại công cụ thì
tiếp tục từ ảnh đầu tiên CHƯA XEM. prepare_boxes.py chỉ dùng ảnh đã xem, nên nhãn sơ bộ của prelabel.py chưa sửa
sẽ không lọt vào dữ liệu.
Ảnh không có xe nào: cứ bấm n để qua (ảnh đó không có dòng nào trong CSV và không được dùng).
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
    """{tên ảnh: [(x, y, mã lớp 1..4, w, h), ...]}; w, h là None khi điểm được bấm tay."""
    pts = {}
    if path.exists():
        with open(path, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                k = next(k for k, v in CLASSES.items() if v == r["class"])
                w, h = r.get("w") or None, r.get("h") or None
                pts.setdefault(r["image"], []).append((float(r["x"]), float(r["y"]), k,
                                                       float(w) if w else None, float(h) if h else None))
    return pts


def save_csv(path, pts):
    with open(path, "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["image", "x", "y", "class", "w", "h"])
        for name in sorted(pts):
            for x, y, k, w, h in pts[name]:
                wr.writerow([name, f"{x:.1f}", f"{y:.1f}", CLASSES[k],
                             f"{w:.1f}" if w else "", f"{h:.1f}" if h else ""])


def reviewed_path(csv_path):
    """File ghi danh sách ảnh người đã xem xong, nằm cạnh file CSV: tam_xe.csv -> tam_xe_da_xem.txt."""
    csv_path = Path(csv_path)
    return csv_path.with_name(csv_path.stem + "_da_xem.txt")


def load_reviewed(csv_path):
    p = reviewed_path(csv_path)
    return set(p.read_text(encoding="utf-8").split()) if p.exists() else set()


def save_reviewed(csv_path, names):
    reviewed_path(csv_path).write_text("".join(f"{n}\n" for n in sorted(names)), encoding="utf-8")


def nearest(points, ox, oy):
    d = [(px - ox) ** 2 + (py - oy) ** 2 for px, py, *_ in points]
    return d.index(min(d))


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
    seen = load_reviewed(out)
    i = next((j for j, p in enumerate(files) if p.name not in seen), len(files) - 1)
    state = {"cls": 1}
    win = "Gan nhan tam xe"
    try:
        # WINDOW_GUI_NORMAL: bỏ thanh công cụ và menu chuột phải của bản OpenCV dùng Qt, để chuột phải xóa được chấm
        cv2.namedWindow(win, cv2.WINDOW_NORMAL | getattr(cv2, "WINDOW_GUI_NORMAL", 0))
    except cv2.error:
        raise SystemExit("OpenCV đang là bản không có cửa sổ (opencv-python-headless). Cài bản có cửa sổ:\n"
                         "  pip uninstall -y opencv-python-headless\n"
                         "  pip install --force-reinstall --no-deps opencv-python")

    def on_mouse(event, x, y, flags, param):
        name = files[i].name
        ox, oy = x / a.zoom, y / a.zoom                     # đổi về tọa độ ảnh gốc
        state["mouse"] = (ox, oy)                          # nhớ vị trí con trỏ cho phím x, c
        change = event == cv2.EVENT_MBUTTONDOWN or (event == cv2.EVENT_LBUTTONDOWN and flags & cv2.EVENT_FLAG_SHIFTKEY)
        if change and pts.get(name):
            j = nearest(pts[name], ox, oy)
            px, py, _, w, h = pts[name][j]
            pts[name][j] = (px, py, state["cls"], w, h)
        elif event == cv2.EVENT_LBUTTONDOWN:
            pts.setdefault(name, []).append((ox, oy, state["cls"], None, None))
        elif event == cv2.EVENT_RBUTTONDOWN and pts.get(name):
            pts[name].pop(nearest(pts[name], ox, oy))

    cv2.setMouseCallback(win, on_mouse)
    while True:
        img = cv2.imread(str(files[i]))
        if a.zoom != 1.0:
            img = cv2.resize(img, None, fx=a.zoom, fy=a.zoom, interpolation=cv2.INTER_LINEAR)
        for x, y, k, *_ in pts.get(files[i].name, []):
            cv2.circle(img, (int(x * a.zoom), int(y * a.zoom)), 5, COLORS[k], -1)
            cv2.circle(img, (int(x * a.zoom), int(y * a.zoom)), 6, (0, 0, 0), 1)
        n = len(pts.get(files[i].name, []))
        tt = "DA XEM" if files[i].name in seen else "CHUA XEM"
        info = (f"[{i + 1}/{len(files)}] {files[i].name} {tt}  xe: {n}  dang chon: {state['cls']} "
                f"{NAMES_VI[state['cls']]}   1-4 loai, x xoa, c doi loai (cham gan chuot), n xong, p lui, z hoan tac, q thoat")
        cv2.rectangle(img, (0, 0), (img.shape[1], 22), (0, 0, 0), -1)
        cv2.putText(img, info, (5, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, COLORS[state["cls"]], 1)
        cv2.imshow(win, img)
        key = cv2.waitKey(30) & 0xFF
        if key in (ord("1"), ord("2"), ord("3"), ord("4")):
            state["cls"] = key - ord("0")
        elif key in (ord("x"), ord("c")) and pts.get(files[i].name) and "mouse" in state:
            j = nearest(pts[files[i].name], *state["mouse"])
            if key == ord("x"):
                pts[files[i].name].pop(j)
            else:
                px, py, _, w, h = pts[files[i].name][j]
                pts[files[i].name][j] = (px, py, state["cls"], w, h)
        elif key == ord("z") and pts.get(files[i].name):
            pts[files[i].name].pop()
        elif key in (ord("n"), ord(" ")):
            seen.add(files[i].name)
            save_csv(out, pts)
            save_reviewed(out, seen)
            i = min(i + 1, len(files) - 1)
        elif key == ord("p"):
            save_csv(out, pts)
            i = max(i - 1, 0)
        elif key == ord("s"):
            save_csv(out, pts)
            save_reviewed(out, seen)
        elif key in (ord("q"), 27):
            break
        try:                                    # bấm nút X đóng cửa sổ: OpenCV bản Qt báo lỗi thay vì trả về 0
            closed = cv2.getWindowProperty(win, cv2.WND_PROP_VISIBLE) < 1
        except cv2.error:
            closed = True
        if closed:
            break
    save_csv(out, pts)
    save_reviewed(out, seen)
    cv2.destroyAllWindows()
    done = [n for n in pts if n in seen]
    total = sum(len(pts[n]) for n in done)
    print(f"✓ Đã lưu {out}: đã xem {len(seen)}/{len(files)} ảnh; {len(done)} ảnh đã xem có xe, tổng {total} xe")


if __name__ == "__main__":
    main()
