"""Phát câu đọc bằng các file .wav ghi sẵn (mỗi từ một file), hoặc in ra màn hình nếu chưa có âm thanh.

Thư mục âm thanh mặc định: data/class2_money/am_thanh/ (không commit). Tên file = từ viết không dấu, ví dụ
"mươi" -> muoi.wav, "mười" -> muoi_huyen.wav (xem bảng TEN_FILE). Dấu phẩy "," là khoảng lặng ngắn.
Các câu cố định: "chưa rõ, đưa lại gần" -> chua_ro.wav; "thiết bị đã bật" -> da_bat.wav; "thiết bị tắt" -> tat.wav.

Cách phát: ghép các file thành MỘT file .wav tạm (thư viện wave có sẵn), rồi gọi `aplay` (có sẵn trên Raspberry Pi OS).
Pi 5 không có cổng âm thanh 3,5 mm: cắm loa/tai nghe USB, xem thiết bị bằng `aplay -l`, chọn bằng --audio-device.

Chạy thử:  python3 pi/am_thanh.py 110000          # in/đọc "một trăm mười nghìn đồng"
           python3 pi/am_thanh.py --kiem-tra       # liệt kê file âm thanh còn thiếu
"""

import argparse
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "model" / "chung"))   # config, preprocess, bo_phieu, golden_int
import config  # noqa: E402
import doc_so  # noqa: E402

DEFAULT_DIR = config.DATA_DIR / "am_thanh"
TEN_FILE = {
    "không": "khong", "một": "mot", "hai": "hai", "ba": "ba", "bốn": "bon", "năm": "nam", "sáu": "sau",
    "bảy": "bay", "tám": "tam", "chín": "chin", "mười": "muoi_huyen", "mươi": "muoi", "mốt": "mot_sac",
    "lăm": "lam", "tư": "tu", "lẻ": "le", "trăm": "tram", "nghìn": "nghin", "triệu": "trieu", "tỷ": "ty",
    "tờ": "to", "tổng": "tong", "đồng": "dong", ",": "_lang",
    "chưa rõ, đưa lại gần": "chua_ro", "chưa rõ, trải các tờ ra": "chua_ro_trai", "thiết bị đã bật": "da_bat",
    "thiết bị tắt": "tat",
}


class Loa:
    def __init__(self, folder=DEFAULT_DIR, device=None, enabled=True):
        self.folder, self.device, self.enabled = Path(folder), device, enabled

    def thieu(self, words):
        return [w for w in words if w != "," and not (self.folder / f"{TEN_FILE.get(w, w)}.wav").exists()]

    def noi(self, words):
        """Phát một câu (list từ). Thiếu file âm thanh hoặc tắt loa thì chỉ in chữ."""
        text = doc_so.thanh_chu(words)
        print(f"[LOA] {text}", flush=True)
        if not self.enabled or self.thieu(words):
            return text
        frames, params = [], None
        for w in words:
            if w == ",":
                if params:
                    frames.append(b"\x00" * int(params.framerate * 0.15) * params.sampwidth * params.nchannels)
                continue
            with wave.open(str(self.folder / f"{TEN_FILE.get(w, w)}.wav"), "rb") as f:
                params = params or f.getparams()
                frames.append(f.readframes(f.getnframes()))
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            with wave.open(tmp.name, "wb") as out:
                out.setparams(params)
                out.writeframes(b"".join(frames))
            cmd = ["aplay", "-q"] + (["-D", self.device] if self.device else []) + [tmp.name]
            subprocess.run(cmd, check=False)
        return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("so", nargs="*", type=int, help="một số (chế độ 1) hoặc nhiều mệnh giá (chế độ 2)")
    ap.add_argument("--folder", default=str(DEFAULT_DIR))
    ap.add_argument("--audio-device", default=None)
    ap.add_argument("--kiem-tra", action="store_true")
    a = ap.parse_args()
    loa = Loa(a.folder, a.audio_device)
    if a.kiem_tra:
        missing = sorted(set(TEN_FILE.values()) - {"_lang"} - {p.stem for p in Path(a.folder).glob("*.wav")})
        print("Thiếu:", ", ".join(f"{m}.wav" for m in missing) if missing else "không thiếu file nào")
        return
    if len(a.so) == 1:
        loa.noi(doc_so.cau_mot_to(a.so[0]))
    elif a.so:
        loa.noi(doc_so.cau_nhieu_to(a.so))


if __name__ == "__main__":
    main()
