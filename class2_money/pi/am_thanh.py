"""Phát câu đọc bằng các file .wav ghi sẵn, hoặc in ra màn hình nếu chưa có âm thanh.

Hai kiểu file, ưu tiên theo thứ tự:
  1. Cả câu (CAU_NGUYEN): "hai mươi nghìn đồng" -> tien_20000.wav. Giọng AI có sẵn trong pi/giong_doc/ (commit), đủ cho chế độ 1.
  2. Từng từ (TEN_FILE), ghép lại: dùng cho chế độ 2 hoặc khi nhóm tự ghi âm.
Thư mục mặc định: data/class2_money/am_thanh/ (giọng tự ghi, không commit) nếu có file .wav, không thì pi/giong_doc/. Tên file = từ viết không dấu, ví dụ
"mươi" -> muoi.wav, "mười" -> muoi_huyen.wav (xem bảng TEN_FILE). Dấu phẩy "," là khoảng lặng ngắn.
Các câu cố định: "chưa rõ, đưa lại gần" -> chua_ro.wav; "thiết bị đã bật" -> da_bat.wav; "thiết bị tắt" -> tat.wav.

Cách phát: ghép dữ liệu WAV trong bộ nhớ và chuyển qua stdin cho aplay.
Pi 5 không có cổng âm thanh 3,5 mm: cắm loa/tai nghe USB, xem thiết bị bằng `aplay -l`, chọn bằng --audio-device.

Chạy thử:  python3 pi/am_thanh.py 110000          # in/đọc "một trăm mười nghìn đồng"
           python3 pi/am_thanh.py --kiem-tra       # liệt kê file âm thanh còn thiếu
"""

import argparse
import subprocess
import sys
from io import BytesIO
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "model" / "chung"))   # config, preprocess, bo_phieu, golden_int
import config  # noqa: E402
import doc_so  # noqa: E402

TU_GHI_DIR = config.DATA_DIR / "am_thanh"                       # giọng nhóm tự ghi (không commit)
GIONG_AI_DIR = Path(__file__).resolve().parent / "giong_doc"    # giọng AI (commit), tạo bằng tao_giong_doc.py
DEFAULT_DIR = TU_GHI_DIR if any(TU_GHI_DIR.glob("*.wav")) else GIONG_AI_DIR
TEN_FILE = {
    "không": "khong", "một": "mot", "hai": "hai", "ba": "ba", "bốn": "bon", "năm": "nam", "sáu": "sau",
    "bảy": "bay", "tám": "tam", "chín": "chin", "mười": "muoi_huyen", "mươi": "muoi", "mốt": "mot_sac",
    "lăm": "lam", "tư": "tu", "lẻ": "le", "trăm": "tram", "nghìn": "nghin", "triệu": "trieu", "tỷ": "ty",
    "tờ": "to", "tổng": "tong", "đồng": "dong", ",": "_lang",
    "chưa rõ, đưa lại gần": "chua_ro", "chưa rõ, trải các tờ ra": "chua_ro_trai", "thiết bị đã bật": "da_bat",
    "thiết bị tắt": "tat",
}
# Câu đọc nguyên một file: 9 mệnh giá + 3 câu cố định = đủ cho chế độ 1
CAU_NGUYEN = {doc_so.thanh_chu(doc_so.cau_mot_to(d)): f"tien_{d}" for d in config.DENOMS[1:]}
CAU_NGUYEN |= {c: TEN_FILE[c] for c in ("chưa rõ, đưa lại gần", "thiết bị đã bật", "thiết bị tắt")}


class Loa:
    def __init__(self, folder=None, device=None, enabled=True):
        self.folder = Path(folder) if folder is not None else DEFAULT_DIR
        self.device, self.enabled = device, enabled
        self.fallback = folder is None and self.folder != GIONG_AI_DIR
        self.last_status = "idle"

    def file_cua(self, w):
        name = f"{CAU_NGUYEN.get(w) or TEN_FILE.get(w, w)}.wav"
        path = self.folder / name
        if self.fallback and not path.is_file() and w in CAU_NGUYEN:
            return GIONG_AI_DIR / name
        return path

    def can(self, words):
        """Có file đọc cả câu thì chỉ cần file đó, không thì cần từng từ."""
        text = doc_so.thanh_chu(words)
        if text in CAU_NGUYEN:
            sentence = self.file_cua(text)
            if sentence.is_file() and (sentence.parent == self.folder or self.thieu(words)):
                return [text]
        return words

    def thieu(self, words):
        return [w for w in words if w != "," and not self.file_cua(w).exists()]

    def wav_bytes(self, words):
        """Kiểm tra từng đoạn trước khi ghép, không tạo file tạm."""
        frames, params = [], None
        for w in words:
            if w == ",":
                if params:
                    zero = b"\x80" if params.sampwidth == 1 else b"\x00"
                    frames.append(zero * int(params.framerate * 0.15) * params.sampwidth * params.nchannels)
                continue
            with wave.open(str(self.file_cua(w)), "rb") as f:
                params = params or f.getparams()
                data = f.readframes(f.getnframes())
                if params[:3] != f.getparams()[:3] or not data or len(data) != f.getnframes()*params.sampwidth*params.nchannels:
                    raise ValueError(f"WAV không đồng nhất hoặc thiếu dữ liệu: {w}")
                frames.append(data)
        if params is None:
            raise ValueError("Câu rỗng")
        buf = BytesIO()
        with wave.open(buf, "wb") as out:
            out.setparams(params)
            out.writeframes(b"".join(frames))
        return buf.getvalue()

    def noi(self, words):
        text = doc_so.thanh_chu(words)
        print(f"[LOA] {text}", flush=True)
        self.last_status = "disabled"
        if self.enabled:
            cmd = ["aplay", "-q"] + (["-D", self.device] if self.device else [])
            try:
                subprocess.run(cmd, input=self.wav_bytes(self.can(words)), check=True, timeout=30)
                self.last_status = "played"
            except (OSError, EOFError, ValueError, wave.Error, subprocess.SubprocessError) as exc:
                self.last_status = "error"
                print(f"[LOA] Không phát được: {exc}", file=sys.stderr)
        return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("so", nargs="*", type=int, help="một số (chế độ 1) hoặc nhiều mệnh giá (chế độ 2)")
    ap.add_argument("--folder")
    ap.add_argument("--audio-device", default=None)
    ap.add_argument("--kiem-tra", action="store_true")
    a = ap.parse_args()
    loa = Loa(a.folder, a.audio_device)
    if a.kiem_tra:
        print("Thư mục:", loa.folder)
        phrases = [doc_so.cau_mot_to(d) for d in config.DENOMS[1:]]
        phrases += [[s] for s in ("chưa rõ, đưa lại gần", "thiết bị đã bật", "thiết bị tắt")]
        bad = 0
        for words in phrases:
            try:
                loa.wav_bytes(loa.can(words))
            except (OSError, EOFError, ValueError, wave.Error) as exc:
                bad += 1
                print(doc_so.thanh_chu(words), repr(exc))
        print(f"Chế độ 1: {len(phrases)-bad}/{len(phrases)} câu WAV hợp lệ")
        print("Chế độ 2 còn thiếu:", ", ".join(loa.thieu(TEN_FILE)) or "không")
        if bad:
            raise SystemExit(1)
        return
    if len(a.so) == 1:
        loa.noi(doc_so.cau_mot_to(a.so[0]))
    elif a.so:
        loa.noi(doc_so.cau_nhieu_to(a.so))
    if loa.last_status == "error":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
