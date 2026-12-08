# Lộ trình Class 2 – tóm tắt

Bản đầy đủ có sơ đồ lịch và giải thích từng giai đoạn nằm trong Claude Doc "Lộ trình đề xuất: Đếm và định vị xe trên ZERO7 (Class 2)". File này tóm tắt những điểm cần nhớ.

## Mục tiêu

- Đếm và định vị 4 loại xe (ô tô, xe máy, xe buýt, xe tải) theo thời gian thực trên ZERO7. Kịch bản chính là camera từ trên cao, kịch bản phụ là camera ngang tầm mắt.
- Mạng chạy hoàn toàn trên FPGA XC7S25. Pi lo camera, đổi ô ra xe, đếm và hiển thị.

| Tiêu chí (đề xuất, chốt sau Giai đoạn 1) | Mục tiêu |
|---|---|
| F1 ô tô và xe máy, góc trên cao | ≥ 0,7 |
| Truyền ảnh + tính trên board | ≤ 33 ms mỗi khung (kịp 30 khung/giây) |
| Tài nguyên | Vừa XC7S25, có báo cáo tổng hợp Vivado |
| RTL | Khớp từng bit với `golden_int.py` |

## Năm giai đoạn

| Giai đoạn | Thời gian | Kết quả |
|---|---|---|
| 1. Thử nhanh Python | 07/12 – 21/12 | Dữ liệu thật, các thí nghiệm so sánh, kiến trúc chốt |
| 2. Lượng tử hóa, golden | 22/12 – 27/12 | `qparams.npz`, F1 số nguyên, `.mem` + testvec |
| 3. RTL và mô phỏng | 28/12 – 10/01 | RTL khớp từng bit, báo cáo tổng hợp |
| 4. Board + Pi | 11/01 – 24/01 | Chạy trên ZERO7, bảng thời gian từng khâu, demo |
| 5. Báo cáo, thuyết trình | 18/01 – 05/03 | Nộp 31/01; thuyết trình 05/03/2027 |

## Cổng quyết định ngày 21/12

Tính trên bản float, cho ô tô và xe máy, đo trên **tập test giống cảnh demo** (video Việt Nam nhìn từ trên cao, nguồn `test_...`, xem `VIDEO_VA_GAN_NHAN.md`). Không dùng F1 đo trên ảnh drone VisDrone để quyết định:

| F1 | Quyết định |
|---|---|
| ≥ 0,7 | Đi tiếp Giai đoạn 2 với kiến trúc đã chọn |
| 0,5 – dưới 0,7 | Đi tiếp nhưng thu hẹp: bỏ góc ngang tầm mắt, hoặc gộp xe buýt + xe tải thành "xe lớn" |
| < 0,5 | Chuyển sang dự phòng: B3c thi Class 1 Level 2 (`../../class1_level2/`) |

**Mốc cuối để đổi hướng: 10/01.** Sau mốc này chỉ còn 3 tuần cho board và báo cáo.

## Ngân sách thời gian mỗi khung (ước lượng, cần đo)

| Cấu hình | Tính (20 MHz) | Truyền SPI ảnh xám (~5 MHz) | Cộng nối tiếp |
|---|---|---|---|
| 16 DSP | 22,9 ms | 14,7 ms | 37,6 ms |
| 32 DSP (đề xuất) | 11,4 ms | 14,7 ms | 26,2 ms |

Nếu vẫn thiếu thời gian, còn hai cách:
- nâng clock bằng MMCM trên chip;
- dùng bộ đệm đôi để nhận khung sau trong lúc tính khung trước.

## Rủi ro chính

| Rủi ro | Cách giảm |
|---|---|
| Xe máy sát nhau bị gộp, đếm thiếu | Lưới mịn hơn (ảnh 128); ưu tiên góc cao; nêu rõ là hạn chế của FOMO |
| Góc ngang tầm mắt: xe gần to, xe xa nhỏ | Chỉ đếm trong vùng quan sát; báo riêng từng góc; bỏ góc này nếu cần |
| Ít dữ liệu xe tải, xe buýt | `--balance`; tự chụp thêm; gộp thành "xe lớn" |
| Bản số nguyên tụt độ chính xác | conv1 int16; QAT bằng Brevitas |
| SPI chậm hoặc vướng jumper | Truyền song song qua GPIO; bộ đệm đôi |
| BTC không nhận đề tài cho Class 2 | Hỏi ngay tuần đầu; chuyển dự phòng |

## Phân công

| Vai trò | Phụ trách |
|---|---|
| A. Dữ liệu và mô hình | Đổi nhãn, huấn luyện, thí nghiệm, lượng tử hóa, golden |
| B. RTL | Các khối tính toán, điều khiển, testbench, tổng hợp |
| C. Tích hợp và báo cáo | Phần mềm Pi, `spi_slave`, đưa lên board, đo đạc, báo cáo và slide |

Danh sách việc từng tuần: [`PLAN.md`](PLAN.md).
