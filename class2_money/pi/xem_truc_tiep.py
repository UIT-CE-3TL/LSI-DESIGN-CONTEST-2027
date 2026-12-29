"""Demo trên trình duyệt (29/12): laptop thấy hình camera của Pi, ảnh 64x64 gửi sang FPGA và kết quả đọc tiền.

Dùng đúng tiền xử lý, backend SPI, ngưỡng và thuật toán bỏ phiếu của money_reader.py. Khác một điểm: không có trạng thái
CHỜ, mọi khung mới nhất đều được suy luận, để người xem thấy kết quả thay đổi liên tục.

Chạy (trên Pi, trong class2_money/):   python3 pi/xem_truc_tiep.py          (dừng: Ctrl+C)
Rồi trên laptop cùng mạng Wi-Fi, mở trình duyệt:   http://money.local:8000
Nút "Lưu 40 khung" ghi khung camera gốc kèm nhãn vào ~/anh_pi/ (dữ liệu quay bằng chính camera demo, để huấn luyện thêm).
Trang chỉ mở trong mạng nội bộ, không có mật khẩu: xem xong thì tắt chương trình.
"""

import argparse
import io
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import numpy as np
from PIL import Image

import money_reader as mr
from money_reader import bo_phieu, config, doc_so, preprocess

PAGE = """<!doctype html><html lang="vi"><meta charset="utf-8"><title>Đọc tiền trên FPGA</title><style>
body{margin:0;background:#0f1720;color:#e8eef4;font:18px system-ui,sans-serif}
main{display:grid;grid-template-columns:minmax(0,3fr) minmax(300px,2fr);gap:24px;padding:20px;max-width:1400px;margin:auto}
#khung{position:relative}#khung img{width:100%;display:block;border-radius:10px}
#o{position:absolute;top:0;left:12.5%;width:75%;height:100%;box-sizing:border-box;border:4px solid #2dd4a7;border-radius:10px}
#doc{font-size:54px;font-weight:700;line-height:1.15;min-height:125px;color:#2dd4a7}#doc.mo{color:#f5b942}
table{border-collapse:collapse;width:100%}td{padding:7px 0;border-bottom:1px solid #2a3744}td+td{text-align:right;font-weight:600}
#mang{width:192px;image-rendering:pixelated;border-radius:8px}h1{font-size:20px;margin:0 0 8px;color:#9fb1c1;font-weight:600}
select,button{font:inherit;padding:8px 12px;border-radius:8px;border:0}button{background:#2dd4a7;font-weight:600}
</style><main><div><h1>Camera (mạng chỉ nhìn phần trong khung xanh)</h1><div id="khung"><img src="/video"><div id="o"></div></div>
<p>Tờ đang giơ thật: <select id="nhan">LUA_CHON</select> <button onclick="fetch('/luu?nhan='+$('nhan').value)">Lưu 40 khung</button> <span id="luu"></span></p></div>
<div><h1>Thiết bị đọc</h1><div id="doc">...</div><table>
<tr><td>Khung này ra lớp</td><td id="lop"></td></tr><tr><td>Margin / ngưỡng</td><td id="mg"></td></tr>
<tr><td>Phiếu cùng mệnh giá</td><td id="ph"></td></tr><tr><td>FPGA tính</td><td id="fp"></td></tr>
<tr><td>Gửi + tính + đọc kết quả</td><td id="tg"></td></tr></table>
<h1 style="margin-top:18px">Ảnh 64×64 gửi sang mạng</h1><img id="mang"></div></main><script>
const $=i=>document.getElementById(i);async function f(){try{const s=await(await fetch('/state')).json();
$('doc').textContent=s.doc;$('doc').className=s.ro?'':'mo';$('lop').textContent=s.lop;$('mg').textContent=s.margin+' / '+s.nguong;
$('ph').textContent=s.phieu;$('fp').textContent=s.fpga;$('tg').textContent=s.tong;$('luu').textContent=s.luu;$('mang').src='/mang?'+Date.now()}
catch(e){$('doc').textContent='mất kết nối với Pi';$('doc').className='mo'}setTimeout(f,200)}f()</script></html>"""


PAGE = PAGE.replace("LUA_CHON", "".join(f'<option value="{i}">{t}</option>' for i, t in enumerate(config.CLASS_VI)))
ANH_DIR, SO_LUU = Path.home() / "anh_pi", 40


def nen_anh(rgb, fmt="JPEG"):
    buf = io.BytesIO()
    Image.fromarray(rgb).save(buf, fmt, **({"quality": 80} if fmt == "JPEG" else {}))
    return buf.getvalue()


class Chung:
    """Dữ liệu mới nhất, chia sẻ giữa luồng camera, luồng suy luận và máy chủ web."""

    def __init__(self):
        self.cond = threading.Condition()
        self.frame, self.so_khung, self.mang, self.dung = None, 0, None, False
        self.state = {"doc": "đưa tiền vào khung xanh", "ro": False, "lop": "", "margin": "", "nguong": "", "phieu": "",
                      "fpga": "", "tong": "", "luu": ""}
        self.luu_vao, self.con_luu = None, 0                # thư mục đang lưu khung và số khung còn phải lưu

    def bat_dau_luu(self, nhan):
        """Bắt đầu lưu SO_LUU khung kế tiếp với nhãn thật `nhan` (0 = nền)."""
        ten = config.CLASS_VI[nhan].replace(".", "") if nhan else "nen"
        thu_muc = ANH_DIR / f"{ten}_{time.strftime('%H%M%S')}"
        thu_muc.mkdir(parents=True, exist_ok=True)
        self.luu_vao, self.con_luu = thu_muc, SO_LUU

    def dat_khung(self, rgb):
        with self.cond:
            self.frame, self.so_khung = rgb, self.so_khung + 1
            self.cond.notify_all()

    def khung_moi(self, cu):
        with self.cond:
            self.cond.wait_for(lambda: self.so_khung != cu or self.dung, timeout=5)
            return self.frame, self.so_khung


def luong_camera(c, a):
    while not c.dung:
        for rgb in mr.frames(a.source, phoi_sang=a.phoi_sang, gain=a.gain):
            c.dat_khung(np.ascontiguousarray(rgb))
            if c.dung:
                return
            if a.source != "camera":                        # thư mục ảnh (để thử không cần camera): 5 khung/giây, lặp lại
                time.sleep(0.2)


def luong_suy_luan(c, a, infer, img_size, gray, vote, loa):
    cu = 0
    while not c.dung:
        rgb, so = c.khung_moi(cu)
        if rgb is None or so == cu:
            continue
        cu = so
        x, _ = preprocess.prepare_input(rgb, img_size, gray)
        t0 = time.perf_counter()
        lop, margin, cycles = infer(x)
        dt = (time.perf_counter() - t0) * 1e3
        e = vote.cap_nhat(lop, margin)
        s = dict(c.state)
        s.update(lop=config.CLASS_VI[lop], margin=f"{margin:.2f}", nguong=f"{vote.nguong(lop):.2f}" if lop else "-",
                 phieu=f"{max((vote.window.count(v) for v in set(vote.window) if v > 0), default=0)} / cần {vote.K}",
                 fpga=f"{cycles / 20e3:.1f} ms" if cycles else "không dùng FPGA", tong=f"{dt:.0f} ms")
        if c.con_luu:
            k = SO_LUU - c.con_luu
            Image.fromarray(rgb).save(c.luu_vao / f"{k:02d}_doan{lop}_m{margin:.2f}.jpg", quality=95)
            c.con_luu -= 1
            s.update(luu=f"đang lưu {k + 1}/{SO_LUU}" if c.con_luu else f"đã lưu {c.luu_vao.name}")
        if e:
            cau = doc_so.cau_mot_to(config.DENOMS[e[1]]) if e[0] == "doc" else ["chưa rõ, đưa lại gần"]
        # Chỉ hiện mệnh giá khi NGAY LÚC NÀY vẫn còn đủ K phiếu. (vote.spoken giữ lâu hơn: nó chỉ xóa khi thấy nền 3 lần liền,
        # mà nền phòng thật đôi khi bị nhận thành một mệnh giá với margin thấp nên số cũ bị treo trên màn hình.)
        if vote.spoken is not None and vote.window.count(vote.spoken) >= vote.K:
            s.update(doc=doc_so.thanh_chu(doc_so.cau_mot_to(config.DENOMS[vote.spoken])), ro=True)
        elif vote.said_unsure and vote.money_run:
            s.update(doc="chưa rõ, đưa lại gần", ro=False)
        else:
            s.update(doc="đưa tiền vào khung xanh", ro=False)
        c.state, c.mang = s, x
        if e:
            loa.noi(cau)


def tao_handler(c):
    class Handler(BaseHTTPRequestHandler):
        def gui(self, loai, du_lieu):
            self.send_response(200)
            self.send_header("Content-Type", loai)
            self.send_header("Content-Length", str(len(du_lieu)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(du_lieu)

        def do_GET(self):
            duong = self.path.split("?")[0]
            try:
                if duong == "/":
                    self.gui("text/html; charset=utf-8", PAGE.encode())
                elif duong == "/state":
                    self.gui("application/json", json.dumps(c.state).encode())
                elif duong == "/luu":
                    nhan = int(parse_qs(urlparse(self.path).query).get("nhan", ["-1"])[0])
                    if 0 <= nhan < len(config.CLASS_VI) and not c.con_luu:
                        c.bat_dau_luu(nhan)
                    self.gui("text/plain", b"ok")
                elif duong == "/mang" and c.mang is not None:
                    self.gui("image/png", nen_anh(c.mang, "PNG"))
                elif duong == "/video":
                    self.send_response(200)
                    self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=khung")
                    self.end_headers()
                    cu = 0
                    while not c.dung:
                        rgb, cu = c.khung_moi(cu)
                        if rgb is not None:
                            jpg = nen_anh(rgb)
                            self.wfile.write(b"--khung\r\nContent-Type: image/jpeg\r\nContent-Length: "
                                             + str(len(jpg)).encode() + b"\r\n\r\n" + jpg + b"\r\n")
                        time.sleep(0.07)                    # khoảng 10 khung/giây là đủ xem, đỡ tốn Wi-Fi
                else:
                    self.send_error(404)
            except (BrokenPipeError, ConnectionResetError):  # người xem đóng trang
                pass

        def log_message(self, *args):
            pass
    return Handler


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="camera", help="camera, hoặc thư mục ảnh để thử")
    ap.add_argument("--backend", default="spi", choices=["fake", "golden", "spi"])
    ap.add_argument("--run", default="M16_64c_ck5_s2_w4f8")
    ap.add_argument("--nguong-file", default="nguong_theo_lop.json")
    ap.add_argument("--spi-mhz", type=float, default=4.0)
    ap.add_argument("--phoi-sang", type=int, default=None)
    ap.add_argument("--gain", type=float, default=1.0)
    ap.add_argument("--no-sound", action="store_true")
    ap.add_argument("--port", type=int, default=8000)
    a = ap.parse_args()
    a.T = a.K = a.N = None                                  # load_thresholds: lấy hết từ file ngưỡng

    infer, img_size, gray = mr.make_backend(a.backend, a.run, a.spi_mhz)
    thr = mr.load_thresholds(a.run, a)
    vote = bo_phieu.BoPhieu(T=thr["T"], K=thr["K"], N=thr["N"])
    c, loa = Chung(), mr.Loa(enabled=not a.no_sound)
    web = ThreadingHTTPServer(("0.0.0.0", a.port), tao_handler(c))
    web.daemon_threads = True
    luong = [threading.Thread(target=luong_camera, args=(c, a), daemon=True),
             threading.Thread(target=luong_suy_luan, args=(c, a, infer, img_size, gray, vote, loa), daemon=True)]
    for t in luong:
        t.start()
    print(f"Mở trên laptop: http://money.local:{a.port}   (dừng: Ctrl+C)", flush=True)
    try:
        web.serve_forever()
    except KeyboardInterrupt:
        pass
    c.dung = True
    with c.cond:
        c.cond.notify_all()
    for t in luong:
        t.join(timeout=2)


if __name__ == "__main__":
    main()
