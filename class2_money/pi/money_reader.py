"""Chương trình chạy trên Raspberry Pi 5: thiết bị đọc tiền Việt Nam cho người khiếm thị (chế độ 1: một tờ).

Đường đi: khung hình -> (trạng thái CHỜ: chỉ phát hiện chuyển động)
-> (trạng thái ĐỌC: tiền xử lý -> suy luận -> bỏ phiếu) -> đọc to mệnh giá bằng âm thanh ghi sẵn.

Máy trạng thái (docs/thiet_ke/TONG_QUAN.md mục 4):
    TẮT  --(chạy chương trình)-->        CHỜ     camera chậm, so sánh khung liên tiếp, CNN KHÔNG chạy
    CHỜ  --(chuyển động lớn)-->          ĐỌC     CNN chạy mỗi khung, bỏ phiếu K/N (model/chung/bo_phieu.py)
    ĐỌC  --(chỉ thấy nền --ve-cho giây)--> CHỜ
    CHỜ  --(không có tiền --ngu phút)-->  CHỜ chậm (camera 1 khung/giây)
Không đọc lặp lại cùng một tờ (bo_phieu.py); không chắc thì nói "chưa rõ, đưa lại gần".

Ba chế độ suy luận (--backend), để làm phần mềm Pi TRƯỚC khi có RTL:
    fake    kết quả giả xoay vòng các mệnh giá: thử camera, máy trạng thái, âm thanh
    golden  golden_int.py trên CPU của Pi: kết quả giống hệt FPGA sẽ cho, nhưng chậm hơn
    spi     gửi ảnh sang FPGA qua SPI (spi_link.py) – dùng khi đã nạp bitstream

Nguồn khung hình (--source): camera | đường dẫn video | thư mục ảnh (đọc theo tên file; giả lập thời gian bằng --fps)

Ví dụ (trong class2_money/):
    python3 pi/money_reader.py --source camera --backend fake
    python3 pi/money_reader.py --source ../data/class2_money/synthetic_png --backend golden --run M8_64c --no-sound
    python3 pi/money_reader.py --source camera --backend spi --run M16_64c_ck5_s2_w4f8 --spi-mhz 4 --log pi/log.csv
"""

import argparse
import csv
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "model" / "chung"))   # config, preprocess, bo_phieu, golden_int
import bo_phieu  # noqa: E402
import config  # noqa: E402
import preprocess  # noqa: E402
from am_thanh import Loa  # noqa: E402
from chuyen_dong import PhatHienChuyenDong  # noqa: E402
import doc_so  # noqa: E402


# ---- Nguồn khung hình (trả về ảnh RGB uint8) ---------------------------------------------------
def mo_camera(size=(640, 480), phoi_sang=None, gain=1.0):
    """Mở camera Pi. phoi_sang (micro giây): khóa thời gian phơi sáng và gain để ảnh không cháy; None = tự động."""
    from picamera2 import Picamera2                     # sudo apt install python3-picamera2
    cam = Picamera2()
    cam.configure(cam.create_preview_configuration(main={"format": "RGB888", "size": size}))
    if phoi_sang:
        cam.set_controls({"AeEnable": False, "ExposureTime": int(phoi_sang), "AnalogueGain": float(gain)})
    cam.start()
    return cam


def frames(source, size=(640, 480), phoi_sang=None, gain=1.0):
    if source == "camera":
        cam = mo_camera(size, phoi_sang, gain)
        try:
            while True:
                yield cam.capture_array()[..., ::-1]    # "RGB888" của picamera2 xếp byte theo B,G,R
        finally:
            cam.stop()
    p = Path(source).expanduser()
    if p.is_dir():
        from PIL import Image
        for f in sorted(f for f in p.rglob("*") if f.suffix.lower() in {".jpg", ".jpeg", ".png", ".bmp"}):
            yield np.asarray(Image.open(f).convert("RGB"))
        return
    import cv2
    cap = cv2.VideoCapture(str(p))
    while True:
        ok, bgr = cap.read()
        if not ok:
            break
        yield bgr[..., ::-1]


# ---- Ba chế độ suy luận: hàm nhận ảnh vào mạng, trả (lớp, margin số thực, số chu kỳ FPGA hoặc None) ----
def make_backend(name, run, spi_mhz):
    if name == "fake":
        state = {"n": 0}

        def fake(_):
            state["n"] += 1
            k = (state["n"] // 20) % (config.NUM_CLASSES + 1)     # đổi "tờ" mỗi 20 khung, có cả đoạn nền
            return (k if k < config.NUM_CLASSES else 0), 5.0, None
        return fake, config.IMG_SIZE, config.GRAYSCALE
    import golden_int
    qfile = config.export_dir_for(run) / "qparams.npz"
    if not qfile.exists():
        raise SystemExit(f"Chưa có {qfile}: chạy model/luong_tu/quantize.py --run {run} trên laptop rồi chép sang Pi")
    meta, layers = golden_int.load_meta(qfile), golden_int.load_qparams(qfile)
    scale = 2.0 ** meta["f_logit"]
    if name == "golden":
        def golden(x):
            cls, margin, _ = golden_int.predict(x[None], layers, meta["gray"])
            return int(cls[0]), float(margin[0]) / scale, None
        return golden, meta["img"], meta["gray"]
    from spi_link import SpiLink
    link = SpiLink(speed_hz=int(spi_mhz * 1e6))

    def spi(x):
        c, m, cycles = link.infer(x)
        return c, m / scale, cycles
    spi.close = link.close
    return spi, meta["img"], meta["gray"]


def load_thresholds(run, a):
    import json
    thr = {"T": config.MARGIN_T, "K": config.VOTE_K, "N": config.VOTE_N}
    f = config.export_dir_for(run) / a.nguong_file
    if f.exists():
        d = json.loads(f.read_text(encoding="utf-8"))
        thr.update(T=d["T"], K=d["K"], N=d["N"])
        if "T_lop" in d:                    # ngưỡng theo lớp (kiem_tra_an_toan.py --theo-lop): {0: chung, lớp: riêng}
            thr["T"] = {0: d["T"], **{int(k): v for k, v in d["T_lop"].items()}}
    for k in ("T", "K", "N"):
        if getattr(a, k) is not None:
            thr[k] = getattr(a, k)
    return thr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="camera")
    ap.add_argument("--backend", default="fake", choices=["fake", "golden", "spi"])
    ap.add_argument("--run", default="M16_64c_ck5_s2_w4f8",  # mô hình chốt 20/12
                    help="lượt chạy có export_<run>/qparams.npz và nguong.json")
    ap.add_argument("--nguong-file", default="nguong_theo_lop.json",  # bộ ngưỡng chốt 20/12
                    help="file ngưỡng trong export_<run>/: nguong.json, nguong_an_toan.json hoặc nguong_theo_lop.json")
    ap.add_argument("--fps", type=float, default=config.FRAME_FPS,
                    help="nguồn là thư mục/video: số khung mỗi giây để giả lập thời gian")
    ap.add_argument("--cho-fps", type=float, default=5.0, help="camera: tốc độ xét chuyển động ở trạng thái CHỜ")
    ap.add_argument("--ve-cho", type=float, default=3.0, help="số giây chỉ thấy nền thì về CHỜ")
    ap.add_argument("--ngu", type=float, default=3.0, help="số phút CHỜ không có tiền thì chuyển CHỜ chậm (1 khung/giây)")
    ap.add_argument("--no-sound", action="store_true", help="chỉ in câu đọc, không phát âm thanh")
    ap.add_argument("--audio-device", default=None)
    ap.add_argument("--T", type=float, default=None)
    ap.add_argument("--K", type=int, default=None)
    ap.add_argument("--N", type=int, default=None)
    ap.add_argument("--spi-mhz", type=float, default=4.0)
    ap.add_argument("--frames", type=int, default=0, help="dừng sau N khung (0 = không giới hạn)")
    ap.add_argument("--log", default=None, help="ghi từng khung vào file CSV")
    ap.add_argument("--label", type=int, choices=config.DENOMS, help="đồng, 0 = nền, một nhãn cho cả lượt thử")
    ap.add_argument("--phoi-sang", type=int, default=None, help="camera: khóa phơi sáng (micro giây), xem pi/thu_camera.py")
    ap.add_argument("--gain", type=float, default=1.0, help="camera: gain đi kèm --phoi-sang")
    a = ap.parse_args()

    infer, img_size, gray = make_backend(a.backend, a.run, a.spi_mhz)
    thr = load_thresholds(a.run, a)
    vote = bo_phieu.BoPhieu(T=thr["T"], K=thr["K"], N=thr["N"])
    loa = Loa(device=a.audio_device, enabled=not a.no_sound)
    motion = PhatHienChuyenDong()
    live = a.source == "camera"
    T = thr["T"]                            # một số, hoặc dict {0: chung, lớp: riêng} khi dùng nguong_theo_lop.json
    t_txt = (f"{T[0]:.2f} (riêng: " + ", ".join(f"{config.CLASS_VI[k]} {v:.2f}" for k, v in sorted(T.items()) if k) + ")"
             if isinstance(T, dict) else f"{T:.2f}")
    print(f"Backend {a.backend}, ảnh {img_size}x{img_size} {'xám' if gray else 'màu'}, ngưỡng T={t_txt} "
          f"K/N={thr['K']}/{thr['N']}")
    loa.noi(["thiết bị đã bật"])

    log_file = open(a.log, "w", newline="", encoding="utf-8") if a.log else None
    log = csv.writer(log_file) if log_file else None
    if log:
        log.writerow(["khung", "giay", "trang_thai", "lop", "margin", "su_kien",
                      "backend", "label_vnd", "prep_ms", "infer_ms", "cycles", "core_ms",
                      "decision_ms", "audio_ms", "audio_status", "spoken_vnd", "elapsed_ms"])
    state, t_last_money, t_last_check, bg_since = "CHO", 0.0, -1e9, None
    times = {"tien_xu_ly": [], "suy_luan": [], "fpga": []}
    n, n_infer, events, t_start = 0, 0, [], time.perf_counter()
    try:
        for frame in frames(a.source, phoi_sang=a.phoi_sang, gain=a.gain):
            now = (time.perf_counter() - t_start) if live else n / a.fps
            n += 1
            lop, margin, ev = "", "", ""
            prep = latency = cycles = core = decision = audio = status = spoken = ""
            if state in ("CHO", "CHO_CHAM"):
                period = 1.0 if state == "CHO_CHAM" else 1.0 / a.cho_fps
                if live and now - t_last_check < period:
                    if a.frames and n >= a.frames:
                        break
                    continue                                   # camera thật: bỏ bớt khung ở trạng thái chờ
                t_last_check = now
                moved, _ = motion.cap_nhat(frame)
                if moved:
                    state, bg_since = "DOC", None
                    vote.reset()
                elif state == "CHO" and now - t_last_money > a.ngu * 60:
                    state = "CHO_CHAM"
            if state == "DOC":
                t0 = time.perf_counter()
                x, _ = preprocess.prepare_input(frame, img_size, gray)
                t1 = time.perf_counter()
                lop, margin, cycles = infer(x)
                t2 = time.perf_counter()
                prep, latency = (t1-t0)*1000, (t2-t1)*1000
                if cycles is not None:
                    core = cycles / 20000
                times["tien_xu_ly"].append((t1 - t0) * 1e3)
                times["suy_luan"].append((t2 - t1) * 1e3)
                if cycles:
                    times["fpga"].append(cycles / 20e3)        # số chu kỳ / 20 MHz, ra ms
                n_infer += 1
                e = vote.cap_nhat(lop, margin)
                if e:
                    before_audio = time.perf_counter()
                    decision = (before_audio - t_start)*1000
                if e and e[0] == "doc":
                    spoken = config.DENOMS[e[1]]
                    ev = f"doc {config.CLASS_VI[e[1]]}"
                    loa.noi(doc_so.cau_mot_to(config.DENOMS[e[1]]))
                elif e:
                    ev = "chua ro"
                    loa.noi(["chưa rõ, đưa lại gần"])
                if ev:
                    audio = (time.perf_counter()-before_audio)*1000
                    status = loa.last_status
                    events.append((round(now, 2), ev))
                if lop != config.BG:
                    t_last_money, bg_since = now, None
                else:
                    bg_since = now if bg_since is None else bg_since
                    if now - bg_since >= a.ve_cho:
                        state = "CHO"
                        motion.prev = None
            if log:
                log.writerow([n, f"{now:.2f}", state, lop, f"{margin:.3f}" if margin != "" else "", ev,
                              a.backend, a.label, prep, latency, cycles, core, decision, audio, status,
                              spoken, (time.perf_counter() - t_start)*1000])
            if a.frames and n >= a.frames:
                break
    except KeyboardInterrupt:                               # Ctrl+C: dừng và vẫn in thống kê bên dưới
        pass
    finally:
        if log_file:
            log_file.close()
        if hasattr(infer, "close"):
            infer.close()
    total = time.perf_counter() - t_start
    print(f"\n{n} khung, CNN chạy {n_infer} lần ({n_infer / max(n, 1):.0%} số khung); {len(events)} sự kiện; {total:.1f} s thực")
    for k, v in times.items():
        if v:
            print(f"  {k:10s} trung bình {np.mean(v):7.2f} ms")
    loa.noi(["thiết bị tắt"])


if __name__ == "__main__":
    main()
