"""Tạo giọng đọc AI (cả câu) cho thiết bị đọc tiền, và tự nghe lại để chọn bản rõ nhất. Chạy trên laptop, KHÔNG chạy trên Pi.

Mỗi câu làm 3 bước:
  1. Piper (giọng vi_VN-vais1000-medium) đọc câu nhiều lần, mỗi lần hơi khác nhau.
  2. Mô hình nhận dạng tiếng nói (Zipformer tiếng Việt) nghe từng bản ở 4 điều kiện: sạch, nhỏ tiếng, có nhiễu, loa nhỏ mất tiếng trầm.
  3. Giữ bản được nghe đúng nhiều nhất. Không bản nào đúng ở điều kiện sạch thì báo lỗi, không ghi file.
Vì sao đọc cả câu: ghép từng từ AI (mỗi từ khoảng 0,25 giây) nghe không ra câu, xem giong_doc/README.md.

Cài và tải mô hình: xem giong_doc/README.md.
Chạy:  python pi/tao_giong_doc.py --giong <file .onnx của Piper> --asr <thư mục Zipformer>
"""

import argparse
import wave
from pathlib import Path

import numpy as np
import onnxruntime
import sherpa_onnx
from piper import PiperVoice, SynthesisConfig

import am_thanh

SEED = 0
DINH = 0.89             # biên độ đỉnh sau chuẩn hóa (-1 dBFS)
# Câu AI đọc khác chữ trong code: "tắt" đứng ngay sau "thiết bị" bị nghe nhầm thành "tác", "thoát"
DOC_KHAC = {"thiết bị tắt": "thiết bị đã tắt"}
LANG = 0.05             # giây lặng chừa ở hai đầu file


def cat_lang(x, sr):
    """Cắt khoảng lặng hai đầu, chừa LANG giây, chuẩn hóa biên độ."""
    x = x / np.abs(x).max()
    i = np.flatnonzero(np.abs(x) > 0.01)
    x = x[i[0]:i[-1] + 1] * DINH
    pad = np.zeros(int(LANG * sr), np.float32)
    return np.concatenate([pad, x, pad]).astype(np.float32)


def cac_dieu_kien(x, sr, rng):
    """4 phiên bản của cùng một câu để thử độ rõ."""
    nhieu = rng.normal(0, np.sqrt(np.mean(x ** 2)) * 10 ** (-10 / 20), len(x))        # nhiễu trắng, SNR 10 dB
    pho = np.fft.rfft(x)
    pho[np.fft.rfftfreq(len(x), 1 / sr) < 400] = 0                                     # loa nhỏ: mất dưới 400 Hz
    return {"sạch": x, "nhỏ tiếng": x * 0.1, "nhiễu": x + nhieu, "loa nhỏ": np.fft.irfft(pho, len(x))}


def tao_asr(folder):
    def f(mau):
        return str(next(Path(folder).glob(mau)))
    return sherpa_onnx.OfflineRecognizer.from_transducer(
        encoder=f("encoder*.onnx"), decoder=f("decoder*.onnx"), joiner=f("joiner*.onnx"), tokens=f("tokens.txt"))


def nghe(asr, x, sr):
    lang = np.zeros(sr // 2)
    s = asr.create_stream()
    s.accept_waveform(sr, np.concatenate([lang, x, lang]).astype(np.float32))
    asr.decode_stream(s)
    return s.result.text.lower().strip()


def ghi_wav(path, x, sr):
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sr)
        f.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--giong", required=True, help="file .onnx của giọng Piper (kèm .onnx.json cùng chỗ)")
    ap.add_argument("--asr", required=True, help="thư mục mô hình nhận dạng Zipformer tiếng Việt")
    ap.add_argument("--so-ban", type=int, default=16, help="số bản đọc thử mỗi câu")
    ap.add_argument("--cham", type=float, default=1.6, help="hệ số kéo dài (lớn hơn = đọc chậm hơn)")
    ap.add_argument("--out", default=str(am_thanh.GIONG_AI_DIR))
    a = ap.parse_args()

    onnxruntime.set_seed(SEED)
    rng = np.random.default_rng(SEED)
    giong, asr = PiperVoice.load(a.giong), tao_asr(a.asr)
    sr = giong.config.sample_rate
    cfg = SynthesisConfig(length_scale=a.cham, noise_scale=0.5, noise_w_scale=0.8)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    loi = 0
    for cau, ten in am_thanh.CAU_NGUYEN.items():
        cau = DOC_KHAC.get(cau, cau)
        dich = cau.replace(",", "")
        tot = None
        for _ in range(a.so_ban):
            x = cat_lang(np.concatenate([c.audio_float_array for c in giong.synthesize(cau + ".", cfg)]), sr)
            dung = {k: nghe(asr, v, sr) == dich for k, v in cac_dieu_kien(x, sr, rng).items()}
            if dung["sạch"] and (tot is None or sum(dung.values()) > sum(tot[1].values())):
                tot = (x, dung)
        if tot is None:
            loi += 1
            print(f"✗ {ten}.wav: không bản nào nghe đúng \"{cau}\"")
            continue
        ghi_wav(out / f"{ten}.wav", tot[0], sr)
        hong = [k for k, v in tot[1].items() if not v]
        print(f"✓ {ten}.wav  {len(tot[0]) / sr:.2f} s  {sum(tot[1].values())}/4" + (f"  (sai khi: {', '.join(hong)})" if hong else ""))
    raise SystemExit(1 if loi else 0)


if __name__ == "__main__":
    main()
