# Giọng đọc AI cho chế độ 1

12 file `.wav`, mono, 16 bit, 22.050 Hz. `am_thanh.py` tự tìm thấy thư mục này sau khi `git pull`, không cần chép đi đâu.

| File | Câu đọc | Zipformer (4 điều kiện) | Whisper small nghe thành |
|---|---|---|---|
| `tien_1000.wav` | một nghìn đồng | 4/4 | 1.000 đồng |
| `tien_2000.wav` | hai nghìn đồng | 4/4 | 2.000 đồng |
| `tien_5000.wav` | năm nghìn đồng | 4/4 | 5.000 đồng |
| `tien_10000.wav` | mười nghìn đồng | 4/4 | *Môi nghìn đồng* |
| `tien_20000.wav` | hai mươi nghìn đồng | 4/4 | 20.000 đồng |
| `tien_50000.wav` | năm mươi nghìn đồng | 4/4 | *Năm mưa nhìn đồng* |
| `tien_100000.wav` | một trăm nghìn đồng | 4/4 | 100.000 đồng |
| `tien_200000.wav` | hai trăm nghìn đồng | 4/4 | 200.000 đồng |
| `tien_500000.wav` | năm trăm nghìn đồng | 4/4 | 500.000 đồng |
| `chua_ro.wav` | chưa rõ, đưa lại gần | 4/4 | *Chư xó đưa lại gần* |
| `da_bat.wav` | thiết bị đã bật | 4/4 | *Chết bị đã bật* |
| `tat.wav` | thiết bị đã tắt | 4/4 | *Tiếp bị ra tắt* |

- Zipformer dùng để **chọn** bản rõ nhất trong 16 bản, nên 4/4 không phải phép thử độc lập. 4 điều kiện: sạch, nhỏ tiếng, nhiễu trắng SNR 10 dB,
  mất dưới 400 Hz (giả lập loa nhỏ). Whisper không tham gia chọn: đúng 7/9 mệnh giá, 2 câu còn lại sai chữ nhưng không thành mệnh giá khác.
- Đây là máy nghe. **Cần người nghe lại bằng loa thật**, chú ý `tien_1000` và `tien_10000`.

## Vì sao đọc cả câu

Đã thử tạo từng từ ("hai", "mươi", "nghìn", "đồng") rồi ghép: mỗi từ AI chỉ dài khoảng 0,25 giây, Zipformer nghe sai cả 9/9 câu ghép, trong khi câu đọc liền
nghe đúng. Chế độ 1 chỉ có 9 mệnh giá nên đọc cả câu là đủ. Chế độ 2 (nhiều tờ) vẫn cần file từng từ, chưa có.

## Tạo lại

```bash
pip install piper-tts sherpa-onnx numpy
# Hai mô hình lấy ở mục Releases của github.com/k2-fsa/sherpa-onnx (không commit):
#   tts-models/vits-piper-vi_VN-vais1000-medium.tar.bz2
#   asr-models/sherpa-onnx-zipformer-vi-int8-2025-04-20.tar.bz2
python pi/tao_giong_doc.py --giong <...>/vi_VN-vais1000-medium.onnx --asr <...>/sherpa-onnx-zipformer-vi-int8-2025-04-20
```

Đọc nhanh hay chậm: `--cham` (mặc định 1,6; lớn hơn = chậm hơn).

## Nguồn (ghi vào báo cáo)

- Công cụ: Piper (`piper-tts` 1.9.2). Giọng `vi_VN-vais1000-medium`.
- Dữ liệu huấn luyện giọng: VAIS-1000 Vietnamese Speech Synthesis Corpus, <https://ieee-dataport.org/documents/vais-1000-vietnamese-speech-synthesis-corpus>,
  giấy phép CC BY 4.0 (theo MODEL_CARD của giọng): dùng được nhưng **phải ghi nguồn**.
