"""Chương trình chạy trên Raspberry Pi 5: lấy khung hình -> tiền xử lý -> suy luận -> đổi ô ra xe, đếm -> hiển thị.

Ba chế độ suy luận (--backend), để phần mềm Pi làm được TRƯỚC khi có RTL:
    fake    lưới ngẫu nhiên vài xe: chỉ để thử camera, hiển thị, đo thời gian
    golden  chạy golden_int.py trên CPU của Pi: kết quả giống hệt FPGA sẽ cho, nhưng chậm hơn
    spi     gửi ảnh sang FPGA qua SPI (spi_link.py) – dùng khi đã nạp bitstream

Nguồn khung hình (--source):
    camera              Camera Module của Pi (thư viện picamera2)
    duong/dan/video.mp4 file video
    duong/dan/thu_muc   thư mục ảnh (đọc lần lượt; dùng làm phương án dự phòng khi demo)

Ví dụ (chạy trong thư mục class2_vehicle/):
    python pi/vehicle_counter.py --source camera --backend fake --show
    python pi/vehicle_counter.py --source ~/anh_test --backend golden --run F8_96g --save pi/captures
    python pi/vehicle_counter.py --source camera --backend spi --run F8_96g --show --spi-mhz 8

Trên máy tính cũng chạy được với --source thư mục ảnh/video và --backend fake/golden để thử trước.
"""

import argparse
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "model"))
import config  # noqa: E402
import postprocess  # noqa: E402
import preprocess  # noqa: E402

COLORS_BGR = {1: (64, 64, 255), 2: (0, 210, 255), 3: (255, 160, 0), 4: (90, 220, 60)}


# ---- Nguồn khung hình (trả về ảnh RGB uint8) ---------------------------------------------------
def frames(source, size=(640, 480)):
    if source == "camera":
        from picamera2 import Picamera2                 # sudo apt install python3-picamera2
        cam = Picamera2()
        cam.configure(cam.create_preview_configuration(main={"format": "RGB888", "size": size}))
        cam.start()
        try:
            while True:
                yield cam.capture_array()[..., ::-1]    # "RGB888" của picamera2 xếp byte theo B,G,R
        finally:
            cam.stop()
    p = Path(source).expanduser()
    if p.is_dir():
        from PIL import Image
        files = sorted(f for f in p.rglob("*") if f.suffix.lower() in {".jpg", ".jpeg", ".png", ".bmp"})
        for f in files:
            yield np.asarray(Image.open(f).convert("RGB"))
        return
    import cv2
    cap = cv2.VideoCapture(str(p))
    while True:
        ok, bgr = cap.read()
        if not ok:
            break
        yield bgr[..., ::-1]


# ---- Ba chế độ suy luận: hàm nhận ảnh vào mạng, trả (lưới mã lớp, số chu kỳ FPGA hoặc None) ----
def make_backend(name, run, grid, spi_mhz):
    if name == "fake":
        rng = np.random.default_rng(0)

        def fake(_):
            cmap = np.zeros((grid, grid), dtype=np.int64)
            for _ in range(rng.integers(2, 8)):
                cmap[rng.integers(grid), rng.integers(grid)] = rng.integers(1, config.NUM_CLASSES)
            return cmap, None
        return fake
    if name == "golden":
        import golden_int
        qfile = config.export_dir_for(run) / "qparams.npz"
        layers, gray = golden_int.load_qparams(qfile), golden_int.load_meta(qfile)["gray"]
        return lambda x: (golden_int.class_maps(x[None], layers, gray)[0], None)
    from spi_link import SpiLink
    link = SpiLink(grid, speed_hz=int(spi_mhz * 1e6))
    return link.infer


def draw(frame_rgb, roi, dets, counts, img_size, info):
    """Vẽ bằng OpenCV lên khung (BGR) để hiển thị/ghi file."""
    import cv2
    img = np.ascontiguousarray(frame_rgb[..., ::-1])
    x0, y0, s = roi
    k = s / img_size * config.STRIDE
    cv2.rectangle(img, (x0, y0), (x0 + s - 1, y0 + s - 1), (255, 255, 255), 2)
    for c, cx, cy in dets:
        cv2.circle(img, (int(x0 + cx * k), int(y0 + cy * k)), max(4, int(k * 0.35)), COLORS_BGR[int(c)], -1)
    text = "  ".join(f"{config.CLASSES[c]} {counts[c]}" for c in range(1, config.NUM_CLASSES))
    cv2.rectangle(img, (0, 0), (img.shape[1], 40), (0, 0, 0), -1)
    cv2.putText(img, text, (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    cv2.putText(img, info, (6, 34), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="camera")
    ap.add_argument("--backend", default="fake", choices=["fake", "golden", "spi"])
    ap.add_argument("--run", default="F8_96g", help="lượt chạy có qparams (golden) và kích thước ảnh")
    ap.add_argument("--img", type=int, default=None, help="cạnh ảnh vào mạng (mặc định lấy từ qparams, không có thì 96)")
    ap.add_argument("--roi", default=None, help="vùng quan sát vuông 'x0,y0,cạnh' (mặc định ô vuông giữa khung)")
    ap.add_argument("--show", action="store_true", help="mở cửa sổ hiển thị (cần màn hình)")
    ap.add_argument("--save", default=None, help="thư mục ghi ảnh kết quả")
    ap.add_argument("--frames", type=int, default=0, help="dừng sau N khung (0 = không giới hạn)")
    ap.add_argument("--spi-mhz", type=float, default=5.0)
    ap.add_argument("--merge", action="store_true", help="gộp các ô cùng lớp kề nhau thành một xe")
    a = ap.parse_args()

    size, gray = a.img, True
    qfile = config.export_dir_for(a.run) / "qparams.npz"
    if qfile.exists():
        import golden_int
        meta = golden_int.load_meta(qfile)
        size, gray = size or meta["img"], meta["gray"]
    size = size or config.IMG_SIZE
    if a.backend == "spi" and not gray:
        raise SystemExit("Giao thức SPI hiện chỉ gửi ảnh xám: dùng lượt chạy ảnh xám (tên kết thúc bằng g).")
    grid = size // config.STRIDE
    infer = make_backend(a.backend, a.run, grid, a.spi_mhz)
    roi = tuple(int(v) for v in a.roi.split(",")) if a.roi else None
    save_dir = Path(a.save) if a.save else None
    if save_dir:
        save_dir.mkdir(parents=True, exist_ok=True)

    times, n = {"pre": [], "infer": [], "post": [], "draw": []}, 0
    t_start = time.perf_counter()
    for frame in frames(a.source):
        t0 = time.perf_counter()
        x, used_roi = preprocess.prepare_input(frame, size, gray, roi)
        t1 = time.perf_counter()
        cmap, cycles = infer(x)
        t2 = time.perf_counter()
        dets = postprocess.detect(cmap, a.merge)
        counts = postprocess.count(dets, config.NUM_CLASSES)
        t3 = time.perf_counter()
        fpga = f", FPGA {cycles / 20e3:.1f} ms" if cycles else ""
        info = f"{a.backend}: suy luan {1e3 * (t2 - t1):.1f} ms{fpga}"
        if a.show or save_dir:
            out = draw(frame, used_roi, dets, counts, size, info)
            if save_dir:
                import cv2
                cv2.imwrite(str(save_dir / f"frame{n:05d}.png"), out)
            if a.show:
                import cv2
                cv2.imshow("Dem xe - ZERO7", out)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
        t4 = time.perf_counter()
        for key, dt in zip(times, (t1 - t0, t2 - t1, t3 - t2, t4 - t3)):
            times[key].append(dt * 1e3)
        n += 1
        if n % 30 == 0 or a.frames:
            print(f"khung {n}: " + ", ".join(f"{config.CLASS_VI[c]} {counts[c]}" for c in range(1, 5)))
        if a.frames and n >= a.frames:
            break
    total = time.perf_counter() - t_start
    if n:
        print(f"\n{n} khung trong {total:.1f} s -> {n / total:.1f} khung/giây")
        for key, v in times.items():
            print(f"  {key:5s} trung bình {np.mean(v):6.1f} ms")


if __name__ == "__main__":
    main()
