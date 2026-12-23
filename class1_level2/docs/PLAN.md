# Kế hoạch: mô hình Python (2 tuần, 23/11 – 07/12/2026)

**Code của cả 14 ngày đã hoàn chỉnh và chạy thử** (kết quả trong `model/results.md`). Checklist dưới đây dùng để theo dõi tiến độ *học*: mỗi ngày chạy lại, đọc hiểu code theo file hướng dẫn `docs/HuongDan_MoHinh_CNN_Python.docx`, trả lời câu hỏi tự kiểm tra rồi đánh dấu `[x]`. Chi tiết yêu cầu mô hình xem [`model_spec.md`](model_spec.md).

## Tuần 1: mô hình số thực (float)

- [x] **Chốt yêu cầu.** `docs/model_spec.md`.
- [x] **Ngày 1 – Python cơ bản.** `git pull`; đọc Phần P.1–P.6 của file hướng dẫn, gõ lại mọi ví dụ trong `python`.
- [x] **Ngày 2 – NumPy, PyTorch + lý thuyết nền.** Phần P.7–P.10, Phần I.1–I.3, Phần II.
- [x] **Ngày 3 – Dữ liệu.** `python model/data.py` – đọc hiểu `model/data.py` (Phần III.2).
  *Xong khi:* in được kích thước batch, xem `model/figures/samples.png`.
- [x] **Ngày 4 – CNN và huấn luyện.** `python model/net.py`, `python model/train.py` (Phần I.4–I.7, III.3).
  *Xong khi:* có accuracy test ~79–80% cho B_16_32_64.
- [x] **Ngày 5 – So sánh kiến trúc.** `python model/train.py --arch all` (Phần I.9, III.4); đọc bảng trong `model/results.md`.
- [x] **Ngày 6 – Đánh giá.** Confusion matrix, accuracy từng lớp (`model/evaluate.py`).
- [x] **Ngày 7 – Dự phòng + báo cáo giữa kỳ** cho thầy (1 trang).

## Tuần 2: chuẩn bị cho phần cứng

- [x] **Ngày 8 – BN folding.** (Phần IV.1) Gộp BatchNorm vào Conv; output trước/sau gần như trùng.
- [x] **Ngày 9–10 – Lượng tử hóa int8** (`model/quantize.py`). PTQ trước; sụt quá ~2 điểm % thì làm QAT. Ưu tiên scale là lũy thừa của 2.
- [x] **Ngày 11 – Golden model số nguyên** (`model/golden_int.py`, NumPy): nhân int8, cộng int32, dịch bit, bão hòa.
  *Xong khi:* accuracy khớp với mô hình lượng tử hóa trong PyTorch.
- [x] **Ngày 12 – Xuất file** (`model/export.py`): trọng số `.mem` (hex) vào `model/exports/export/`, ~20 ảnh test kèm output từng tầng.
- [x] **Ngày 13 – Ảnh thật.** Ảnh chụp/ảnh web resize 32×32 trong `model/real_images/<lớp>/`, đo accuracy.
- [x] **Ngày 14 – Báo cáo cho thầy.** Báo cáo giai đoạn 1 (LaTeX + PDF, 38 trang): `docs/bao_cao/BaoCao_GiaiDoan1_MoHinhPython.zip`.

## Ghi chú

- Mỗi ngày: `cd ~/projects/lsi-design-contest-2027 && claude`, giao đúng một việc; cuối ngày `git add -A && git commit -m "..." && git push`.
