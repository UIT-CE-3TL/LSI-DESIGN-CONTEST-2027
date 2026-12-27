# Kế hoạch – Đọc tiền Việt Nam (10/12/2026 – 05/03/2027)

Đánh dấu `[x]` khi xong. **Chế độ 1 trước, chế độ 2 sau.** Lệnh cụ thể: [`HUONG_DAN_MAY_BAN.md`](../huong_dan/HUONG_DAN_MAY_BAN.md). Cổng quyết định: [`HUAN_LUYEN_DANH_GIA.md`](../thiet_ke/HUAN_LUYEN_DANH_GIA.md) mục 6.

Vai trò (giống `class2_vehicle/`): **A** dữ liệu và mô hình · **B** RTL · **C** tích hợp Pi, âm thanh và báo cáo.

## Trạng thái thật đến 25/12/2026

Kế hoạch dưới đây viết ngày 10/12 cho mạng `M8`; từ 19/12 mô hình chốt là `M16_64c_ck5_s2_w4f8`, nhiều mục đã làm theo cách khác hoặc đã bỏ
(chi tiết và số liệu: [`NHAT_KY.md`](NHAT_KY.md), [`00_HUONG_DAN_TOAN_BO.md`](../../documentation/00_HUONG_DAN_TOAN_BO.md)).

| Phần | Trạng thái |
|---|---|
| Dữ liệu D1 → D5 (b01, b02, b04), mô hình M16 INT4/INT8 (QAT), golden số nguyên | xong |
| Ngưỡng an toàn theo mệnh giá + bỏ phiếu 4/7 (`nguong_theo_lop.json`) | xong; test b04 đọc sai 2,1 % (1/48) |
| RTL `money_core` + `money_top` (SPI), testbench | xong; 20/20 ảnh khớp golden (mô phỏng) |
| Vivado 2025.2: tổng hợp, place & route, bitstream | xong; đạt timing 20 MHz |
| Phần mềm Pi `money_reader.py` | viết xong; chưa chạy trên Pi thật |
| Nạp board, chạy Pi + FPGA, đo tốc độ và công suất | **chưa** (việc tiếp theo, tuần 5–6 bên dưới) |
| Chế độ 2 (nhiều tờ) | mới thử Python (bộ tìm tờ L8), đã dừng |

**Kế hoạch 26/12 → chiều T3 29/12/2026 (hiểu sâu Class 2 và chạy thật trên phần cứng trước buổi gặp thầy):** [`KE_HOACH_LEN_BOARD_0101.md`](KE_HOACH_LEN_BOARD_0101.md).

## Mốc chính

| Ngày | Mốc |
|---|---|
| CN 13/12 | Chốt đề tài và các điểm ở `TONG_QUAN.md` mục 8; có video đợt 1 |
| CN 27/12 | **Cổng chế độ 1:** chốt `M8`, INT8 hay INT4, ngưỡng bỏ phiếu |
| CN 10/01 | **Cổng chế độ 2** và mốc cuối để thu hẹp phạm vi; RTL `M8` mô phỏng khớp từng bit |
| CN 24/01 | Chạy trên board, đã đo tốc độ, diện tích, công suất |
| **CN 31/01** | **Nộp báo cáo cuối + báo cáo tổng hợp XC7S25** |
| T6 05/03 | Thuyết trình |

## Tuần 0 (T5 10/12 – CN 13/12): chốt đề tài, bắt đầu quay

- [x] Viết bộ tài liệu `class2_money/` (nhánh `class2-money`)
- [ ] Cả nhóm đọc `TONG_QUAN.md`, chốt bảng mục 8, ghi vào `NHAT_KY.md`
- [ ] Quyết định số phận `class2_vehicle/` (dừng hay giữ dự phòng) (cả nhóm)
- [ ] Gom tiền mẫu: ít nhất 6 tờ mỗi mệnh giá, lập `danh_sach_to.csv`, phân tờ train/val/test (A)
- [ ] Quay đợt 1 (buổi `b01`): mỗi tờ train vài video theo `DU_LIEU.md` mục 3, cùng video nền (cả nhóm)
- [ ] Sửa Email 2 trong `class2_vehicle/docs/EMAIL_MAU.md` cho đề tài mới, gửi BTC hỏi đề tài có hợp Class 2, cách demo hybrid, jumper JP9/JP11 (C)
- [ ] Gửi mail mượn ZERO7, Pi 5, camera, cáp JTAG nếu chưa gửi (C)
- [ ] Tìm và đọc 3–5 công trình liên quan (nhận dạng tiền Việt bằng CNN, thiết bị đọc tiền cho người khiếm thị); ghi nguồn đã kiểm chứng (C)
- [x] Sau khi nhóm đồng ý: Claude viết code Python chế độ 1 (`config`, `preprocess`, `xem_khung`, `prepare_single`, `data`, `net`, `train`, `evaluate`, `bo_phieu`, cùng `qat`, `quantize`, `golden_int`, `export`, `chon_nguong`, `thi_nghiem`, `predict_image`) – 10/12
- [x] Dữ liệu giả `make_synthetic.py` và tài liệu học `documentation/` (11 chương, hướng dẫn A–Z) – 10/12
- [x] Chạy thử phần chỉ cần NumPy (golden, xuất `.mem`, chọn ngưỡng, Pi `fake`/`golden`) – 10/12
- [ ] Chạy phần cần PyTorch trên dữ liệu giả (huấn luyện, QAT, `quantize.py` khớp từng bit): Claude chạy trước, nhóm chạy lại trên laptop để so (`documentation/08` Phần A)

## Tuần 1 (14/12 – 20/12): chế độ 1 bản float

- [ ] Trích khung đợt 1, đánh dấu khung, tạo `single.npz`, xem thống kê (A)
- [ ] Quay đợt 2 và 3 ở **địa điểm, ánh sáng khác** cho val và test (cả nhóm)
- [ ] Huấn luyện `M8_64c` float; ma trận nhầm lẫn trên val (A)
- [ ] `thi_nghiem.py`: `M8_64c`, `M8_64g`, `M8_48c`, `M16_64c` (A)
- [x] Viết và kiểm tra `doc_so.py`, viết `am_thanh.py` (Claude, 10/12; `doc_so.py` tự kiểm tra đúng hết)
- [x] Giọng đọc chế độ 1: dùng giọng AI `pi/giong_doc/` thay ghi âm (Claude, 27/12)
- [ ] Nghe thử giọng đọc bằng loa thật (laptop hoặc Pi) (C)
- [x] `bo_phieu.py` + mô phỏng bỏ phiếu theo video trong `evaluate.py` (code, 10/12)
- [ ] Chạy mô phỏng bỏ phiếu trên video val thật (A, C)
- [ ] RTL khối tổng quát: `line_buffer` (độ rộng hàng chọn lúc chạy), `requant`, `maxpool_fused` + testbench (B)

## Tuần 2 (21/12 – 27/12): lượng tử hóa, INT4, cổng chế độ 1

- [ ] QAT INT8 và INT4; bảng float / PTQ / QAT INT8 / QAT INT4 (A)
- [ ] `chon_nguong.py`: chọn T, K/N trên val, đường risk–coverage (A)
- [ ] `quantize.py`, `golden_int.py`, `export.py` khớp từng bit; commit `model/exports/export_<run>/` (A)
- [ ] Thí nghiệm diện tích: `mac_lane` INT8-DSP, INT8-LUT, INT4-LUT, tổng hợp từng biến thể, ghi bảng LUT/DSP (B)
- [ ] `argmax_margin` + testbench (B)
- [ ] Nếu đã có board: SPI vòng lặp, đo tốc độ SPI thật (B, C)
- [ ] **27/12 – Cổng chế độ 1**: chốt `M8`, INT8 hay INT4, (T, K, N). Chạy tập test **một lần**, ghi `results.md` và `NHAT_KY.md`

## Tuần 3 (28/12 – 03/01): RTL `M8`, Pi, bắt đầu chế độ 2

- [ ] `mac_array` (P làn, chế độ trọng số đã chốt), `layer_ctrl` đọc bảng mô tả tầng (B)
- [ ] Ghép `M8`, so từng tầng với `testvec` (B)
- [x] `money_reader.py`: máy trạng thái, phát hiện chuyển động, backend `fake` và `golden`, phát âm thanh (code xong 10/12, đã chạy trên laptop với ảnh giả)
- [ ] Thử `money_reader.py` trên Pi thật: camera, loa USB, đo thời gian (C)
- [ ] Chế độ 2, phương án B (xử lý ảnh cổ điển trên Pi + `M8`) làm mốc so sánh (A)
- [ ] Chụp tờ phẳng trên nền trơn, `tach_to.py`, `make_composite.py` (A)
- [ ] Chụp ảnh nhiều tờ thật bằng tờ test, gán nhãn bằng `label_notes.py` (cả nhóm)

## Tuần 4 (04/01 – 10/01): `L8`, tổng hợp, cổng chế độ 2

- [ ] Huấn luyện `L8_96g` (thử `L8_96c`), tinh chỉnh `M8` với ảnh cắt quanh tâm tờ (A)
- [ ] So B và C trên cùng ảnh thật (A)
- [ ] `spi_slave` theo `PHAN_CUNG.md` mục 3, `cycle_counter`, `money_top` cho `M8` (B)
- [ ] Mô phỏng cả mạng `M8` khớp từng bit trên vài trăm ảnh; lint sạch; tổng hợp Vivado (B)
- [ ] **10/01 – Cổng chế độ 2**: đưa `L8` lên RTL, hay demo chế độ 2 bằng B/`golden`

## Tuần 5 (11/01 – 17/01): lên board

- [ ] Nạp bitstream, kiểm tra `.xdc`, LED (B)
- [ ] Pi gửi ảnh đã biết qua SPI, so `(lớp, margin)` với golden (B, C)
- [ ] Chế độ 1 chạy thật: camera → FPGA → loa (C)
- [ ] Thêm bảng mô tả tầng và trọng số `L8` nếu cổng 10/01 đạt (B)
- [ ] Chốt cách đeo camera (C)

## Tuần 6 (18/01 – 24/01): chế độ 2 trên board, đo đạc

- [ ] Chế độ 2 trên board (hoặc dự phòng đã chốt) (B, C)
- [ ] Đo: thời gian từng khâu, số chu kỳ FPGA, tỉ lệ đọc sai/đọc được trên phần cứng, công suất Pi ở Chờ/Đọc, `report_power` Vivado (C)
- [ ] Thử `0x12` RUN_M8_MULTI nếu còn thời gian (B)
- [ ] Quay video demo (cả nhóm)
- [ ] Viết báo cáo cuối (cả nhóm)

## Tuần 7 (25/01 – 31/01): nộp

- [ ] Hoàn thiện báo cáo cuối và báo cáo tổng hợp XC7S25CSGA225-1
- [ ] **CN 31/01 – Nộp**

## Tháng 2 – 05/03: thuyết trình

- [ ] Slide theo dàn ý `DEMO.md` mục 5, chốt trước Tết Nguyên đán
- [ ] Tập nói 10 phút, luyện câu hỏi ở `TONG_QUAN.md` mục 9
- [ ] **05/03/2027 – Thuyết trình**
