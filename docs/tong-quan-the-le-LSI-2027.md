# Tổng quan thể lệ – 30th LSI Design Contest in Hokkaido 2027
(Cập nhật 20/11/2026 theo trang chủ và Design Specification do nhóm gửi: https://lsi-contest.com/index_e.html, https://www.lsi-contest.com/shiyou_1e.html)

## Thông tin chính
- Chủ đề: "CNN implementation (any number of layers)"
- Đội 1–3 sinh viên đại học/cao đẳng
- Hồ sơ (bắt buộc): final report + synthesis report cho AMD Spartan-7 XC7S25CSGA225-1 (chip trên ZERO7)
- Hạn nộp: Chủ nhật 31/01/2027 – support@LSI-contest.com
- Thuyết trình: Thứ Sáu 05/03/2027, hybrid (Zoom + trực tiếp), Hokkaido Gas Bunka Hall, Chitose, Hokkaido; 10 phút/tối đa 10 slide + 5 phút Q&A
- Giám khảo: tốc độ, diện tích, ý tưởng, tính độc đáo; có xét "school grade"; thích ý tưởng vui, khác biệt
- Giải: IEICE Technical Committee on Smart Info-Media System; áo thun cho mọi người tham gia

## Design Specification
- Mục đích: hiện thực CNN bằng phần cứng. Điều kiện: dữ liệu ảnh validation chỉ định; camera input thời gian thực
- **Nhiệm vụ (cập nhật 19/11/2026): phân loại 4 lớp – cat, dog, deer, horse** (cả 4 lớp đều có trong CIFAR-10)
- Ảnh validation do BTC phát ngày thi; hệ thống đọc ảnh từ camera, SD card, v.v.; khi trình bày phải cho thấy tốc độ ra kết quả; thi đua về độ chính xác và tốc độ
- CNN nhận ảnh 32×32; dataset huấn luyện tự chọn; cấu trúc tham khảo design overview kỳ 23, lớp ẩn tự do
- Công cụ: Synplify, Design Compiler, MATLAB/Simulink, Vivado (khuyến nghị 2025.2, part XC7S25CSGA225-1), VHDL/Verilog, công cụ khác
- ZERO7 (Gigafirm): HAT gắn Raspberry Pi 5 qua GPIO 40 chân; Pi ↔ FPGA nối qua GPIO, SPI, UART, I2C; FPGA có LED1–4, PMOD1/2, 2 cổng I/F 1.8V, ROM; có cổng Logic Waveform Monitor. RPi lo camera, HDMI, USB, LAN, Wi-Fi/BLE → không cần viết driver
- Tài liệu ZERO7 (10/11/2026): "Raspberry Pi and ZERO7: From Setup to Design and Operation", "ZERO7 FPGA Connection Table"; file mẫu (constraints, Verilog, Python) đăng 01/12/2026

## Hai hạng mục
- Class 1 – Image Classification:
  - Level 1 (Beginner): CNN đơn giản (vd ảnh 3×3), synthesize + implement trên XC7S25
  - Level 2 (Intermediate): CNN cho ảnh 32×32, có huấn luyện và validation, synthesize + implement trên XC7S25
  - Level 3 (Unlimited): trước hết có bộ phân loại vừa XC7S25 + synthesis report; ngoài ra board/kiến trúc tùy ý miễn là phân loại ảnh
- Class 2 – ZERO7: chỉ Level 3; bắt buộc dùng ZERO7; bài toán tự do
- Bắt buộc mọi hạng mục: synthesis report cho XC7S25CSGA225-1

## Mượn board ZERO7 (Việt Nam)
- PGS. Lâm Đức Khải – khaild@uit.edu.vn, tiêu đề: "Zero7 board Univ. name Your name"

## Chưa rõ / cần hỏi BTC
- Mỗi đội chọn 1 hạng mục hay được thi cả 2
- Điều kiện "camera input thời gian thực" có áp dụng cho ZERO7 Class với bài toán không phải ảnh không
- Ảnh ngày thi dạng gì (ảnh in, ảnh trên màn hình, độ phân giải)

## Kết quả các năm trước (tra 09/12/2026 từ lsi-contest.com/<năm>/result_<năm>.html)
| Năm – chủ đề | Giải cao | Ghi chú |
|---|---|---|
| 2020 – CNN | Vô địch: "Haru Crara" (Chiba Univ.); Á quân: "Lambda Go" (Chiba Univ.) | UIT (team UTICE202X) đạt 敢闘賞 (khuyến khích) |
| 2025 – VAE | Vô địch: mạch nội suy góc dùng VAE (Chiba); Á quân: mạch sinh point cloud bằng VAE (Chiba); Gigafirm Award: VAE nén ảnh + phát hiện bất thường (Kyutech) | Nhiều giải khuyến khích cho ứng dụng đời thường: chấm bài viết tay, chẩn đoán mòn giày, đánh giá độ rang |
| 2026 – GAN | Vô địch: Team IMCA (Chiba) – "Matrix Accelerator" đa dụng áp dụng cho GAN; Á quân: Mantap GAN (ITB) – voice conversion; Kyushu Keisokki Award: SpikeGAN (Univ. of Aizu); Gigafirm Award: Kyutech – HW/SW co-design khôi phục chữ số biển số xe bị khuyết | VNU (FETEL22), HUST (EDABK_ADAM) đạt 敢闘賞 |

Proceedings 2026: http://www.lsi-contest.com/LSI_Contest_2026_Proceeding.pdf (chưa đọc được – nhóm nên tự tải để lấy số liệu tài nguyên/tốc độ của đội thắng).

## Nhận định (dựa trên tên đề tài và danh sách giải, chưa đọc report chi tiết)
- Ý tưởng của đội đoạt giải không quá cao siêu; điểm mạnh là ứng dụng cụ thể + demo hoàn chỉnh + số đo tốc độ/diện tích.
- Đội Việt Nam thường dừng ở giải khuyến khích với đề tài nặng kỹ thuật nhưng cách đặt vấn đề chung chung (suy đoán, cần kiểm chứng).
- Chiba thắng gần như liên tục (đội cao học, truyền thống lab) – biến số khó so sánh trực tiếp; BTC có xét "school grade".

## Thách thức chính khi thi Class 2 (ZERO7)
- Tài nguyên XC7S25 (theo datasheet AMD DS180, cần đối chiếu): ~14.6K LUT, 80 DSP, 45 BRAM 36Kb (~200 KB) → lượng tử hóa ≤ 8 bit, mô hình nhỏ.
- Pi ↔ FPGA chỉ qua GPIO/SPI/UART/I2C → gửi crop nhỏ/feature, không gửi khung hình lớn.
- Phải trả lời "tại sao không chạy trên Pi 5?" bằng số đo latency/throughput/năng lượng FPGA so với CPU Pi.
- Bài toán tự do → điểm nằm ở ý tưởng, độ độc đáo, demo trực quan.

## Ứng viên đề tài: nhận diện nhiều loại xe trên một ảnh
- Bản chất là object detection, khó hơn classification; detector đầy đủ khó vừa ~200 KB BRAM và nghẽn SPI.
- Hướng khả thi: pipeline 2 tầng – Pi 5 tìm vùng có xe (background subtraction/motion), FPGA phân loại hàng loạt crop 32×32/64×64 bằng CNN; đo crop/s và độ trễ/khung hình.
- Tạo khác biệt: giao thông Việt Nam đông xe máy (xe máy/ô tô/buýt/tải); ứng dụng đếm lưu lượng theo loại xe hoặc cảnh báo xe tải giờ cấm. Dataset: cần kiểm chứng nguồn – từ khóa "Vietnamese traffic dataset motorbike", "motorcycle detection dataset Vietnam", "UIT traffic dataset".
- Hạn chế: tầng 1 nhạy với ánh sáng, che khuất; crop 32×32 mất chi tiết xe ở xa.

## Tài liệu nhóm
- Chuẩn bị gặp thầy: https://claude.ai/artifact/C1SEFA5mPVUKm1Rc6eYyoD
- Tự học từ số 0 – CNN trên FPGA: https://claude.ai/artifact/4KBJWg8wKNAWSBk4dFKWmM
