# Tài liệu tham khảo và mốc so sánh (tìm ngày 01/01/2027)

Cột "Đã đọc" ghi trung thực mức độ đọc: **toàn văn / tóm tắt / trang giới thiệu**. Chưa đọc toàn văn thì chỉ trích ý có trong tóm tắt.

## 1. Tiền Việt Nam

| # | Tài liệu | Kết quả | Đã đọc | Dùng để |
|---|---|---|---|---|
| V1 | Nguyễn Phương Huy, Dương Thị Mai Thương, [*A Solution for Developing a Deep Learning Architecture to Recognize Vietnamese Currency in Smart Embedded Systems for the Blind*](https://link.springer.com/chapter/10.1007/978-3-032-03859-3_3), ICERA 2024, LNNS 1611, tr. 24–34, Springer 2025 | Accuracy 0,99 trên 1.211 ảnh test; **91,25 %** (1.095/1.200 lần) bằng webcam thật trên Raspberry Pi 4 | 10/11 trang (bản xem trước Google Books, thiếu tr. 33) | Mốc gần nhất: cùng tiền Việt, cùng người khiếm thị, cùng hệ nhúng. Phân tích ở mục 1.1 |
| V2 | Lê Quốc Việt, Trịnh Đức Cường, Nguyễn Trường Thịnh, [*Thiết kế hệ thống nhận dạng và trả tiền giấy Việt Nam sử dụng trong máy bán hàng tự động*](https://text.123docz.net/document/3017904-proceedings-vcm-2012-86-thiet-ke-he-thong-nhan-dang-va-tra-tien-giay-viet-nam-su-dung.htm), VCM 2012, tr. 628–635 | 180/200 lần đúng, 0 lần sai mệnh giá, chỉ thử tờ 5.000 và 20.000; khoảng 3,2 giây | Bản trích | Cách làm bằng cảm biến, không dùng ảnh |
| V3 | Nhóm TS. Đinh Thị Thu Hương, ĐH Quốc tế Sài Gòn, ứng dụng SgBE, [bài trên Tạp chí KH&CN Việt Nam 07/2026](https://vjst.vn/tri-tue-nhan-tao-mo-them-doi-mat-so-cho-nguoi-khiem-thi-87164.html) | 505 ảnh: đúng **92,67 %**, nhầm **3,76 %** | Bài báo chí | Mốc "đọc đúng / đọc nhầm" trên điện thoại. Chưa tìm thấy bài khoa học gốc |
| V4 | [*Kính thông minh dành cho người khiếm thị*](https://vjst.vn/kinh-thong-minh-danh-cho-nguoi-khiem-thi-74378.html), Tạp chí KH&CN Việt Nam | Đọc được mọi tờ nếu không gấp; không có số đo | Bài giới thiệu | Sản phẩm cùng mục đích |
| V5 | bao-vu, [*Vietnamese Banknote*](https://universe.roboflow.com/bao-vu/vietnamese-banknote), Roboflow 2026, CC BY 4.0 | 12.022 ảnh; mAP@50 99,5 % trên tập của chính họ | Trang giới thiệu | **Bộ dữ liệu có giấy phép, có thể thay hai bộ chưa có phép.** Phải lọc trùng với `hoang1910` trước |

### 1.1. Phân tích bài V1 (đọc 01/01/2027)

Nguồn: [bản xem trước trên Google Books](https://books.google.com.vn/books?id=TfqTEQAAQBAJ&pg=PA24) (trang 33 bị ẩn: hết phần kết luận và tài liệu tham khảo 1–7; đoạn trích tìm được có nhắc tới CNN trên FPGA thử với 10.000 ảnh MNIST) và
[mã nguồn của tác giả](https://github.com/nguyenphuonghuy/VND_Recognition) (có mô hình `.h5`, `.tflite`; **không có bộ ảnh, không có file giấy phép**).

| | Bài V1 (mạng trò) | Nhóm, version 1 |
|---|---|---|
| Lớp | 12 (11 mệnh giá 200 → 500.000 và "không có tiền") | 10 (9 mệnh giá 1.000 → 500.000 và nền) |
| Ảnh vào | 128×128 màu | 64×64 màu |
| Mạng | conv 32-64-128, GAP, fc 256, fc 12 | conv 16-32-64-64, fc 10 |
| Tham số | 131.276 | 70.762 |
| Phép nhân cộng một ảnh | 165.186.560 (nhóm tính từ bảng kiến trúc) | 13.576.192 |
| Bộ nhớ tham số | 512,8 KB (float 32 bit) | khoảng 39,7 KB trọng số (4 và 8 bit) |
| Dữ liệu | 9.683 ảnh, tự chụp và lấy trên Internet; chia 75 : 12,5 : 12,5 sau khi trộn ngẫu nhiên | 94.055 ảnh, 7 nguồn; test tách theo buổi quay |
| Test trên ảnh có sẵn | accuracy 0,99; precision, recall, F1 trung bình 0,98 (1.211 ảnh) | b04: 83,3 %; 85,0 / 84,0 / 84,0 % |
| Thử thật | 91,25 % (100 lần mỗi lớp) | Chưa đếm |
| Phần cứng | Raspberry Pi 4, webcam 1080p | FPGA XC7S25 |
| Độ trễ, FPS, công suất | Không thấy ở các trang đọc được | 154,1 ms (SPI 4 MHz), 0,108 W (ước tính) |
| An toàn | Đọc khi độ tin cậy trên 80 %, xét từng khung | Ngưỡng margin và bỏ phiếu nhiều khung |

**Phương pháp:** chưng cất tri thức, mạng thầy 73,5 triệu tham số, nhiệt độ T = 3.

**Hạn chế và biến gây nhiễu:**

- Tập test có thể bị rò rỉ. `make_data.py` lưu khoảng 1.000 khung webcam **liên tiếp** cho mỗi lớp, rồi dữ liệu được trộn ngẫu nhiên trước khi chia. Các khung gần giống nhau có thể rơi vào cả train và test.
  Đây là suy luận từ mã nguồn, tác giả không nêu. Nó phù hợp với việc 0,99 trên test giảm còn 91,25 % khi thử thật.
- Hình 2 cho thấy nhiều lớp được chụp với cùng vài người và cùng một phông nền, nên chưa rõ mô hình đọc được ở nơi khác tới đâu.
- Lớp nhỏ ít mẫu: 1.000 đồng có 25 ảnh test, 5.000 đồng có 21 ảnh.
- Không tách "đọc nhầm" với "không đọc", trong khi với người khiếm thị đọc nhầm nguy hiểm hơn.
- Không mô tả ánh sáng, nền, số tờ tiền khác nhau khi thử thật. Khoảng tin cậy 95 % của 1.095/1.200 là 89,5–92,7 % (Wilson, nhóm tính).

**Rút ra cho version 2:**

Đối chiếu từng hình, bảng của bài với những gì nhóm đã có: [`BO_KET_QUA_THEO_BAI_BAO.md`](BO_KET_QUA_THEO_BAI_BAO.md).

1. Thử thật theo đúng cách của bài (100 lần mỗi lớp) để có con số đặt cạnh 91,25 %; ghi thêm số lần đọc nhầm và không đọc.
2. Chưng cất đã được dùng cho đúng bài toán này, có cơ sở để làm ý 7 trong kế hoạch. Bài không có kết quả mạng trò huấn luyện **không** chưng cất, nên chưa biết nó giúp bao nhiêu; nhóm cần đo cả hai.
3. Nếu tác giả đồng ý, chạy `student_model.tflite` trên tập test b04 để so trên cùng ảnh.

## 2. Tiền Yên

Xem bảng ở [`TIEN_YEN.md`](TIEN_YEN.md) mục 4. Thêm: Tanaka, Takeda và cộng sự, [*Recognition of Paper Currencies by Hybrid Neural Network*](https://core.ac.uk/download/12525167.pdf), 1998 (toàn văn mở);
Takeda, Nishikage, [紙幣用ニューロテンプレートマッチング識別手法の開発](https://www.jstage.jst.go.jp/article/ieejeiss1987/121/1/121_1_196/_pdf), IEEJ (toàn văn mở, tiếng Nhật).

## 3. Nhiều loại tiền, cho người khiếm thị

| # | Tài liệu | Kết quả | Đã đọc |
|---|---|---|---|
| M1 | Oviedo và cộng sự (Microsoft), [*BankNote-Net*](https://arxiv.org/abs/2204.03738), 2022 | 17 loại tiền, 112 mệnh giá, khoảng 24,8 nghìn ảnh; MobileNetV2 | Tóm tắt |
| M2 | Park, Park, [*MBDM: Multinational Banknote Detecting Model*](https://doi.org/10.3390/math11061392), Mathematics 2023 (truy cập mở) | Won, USD, Euro, dinar: accuracy 0,8396, recall 0,9334, F1 0,8840 | Tóm tắt |
| M3 | Pham và cộng sự, [*Deep Learning-Based Fake-Banknote Detection for the Visually Impaired*](https://doi.org/10.1109/ACCESS.2020.2984019), IEEE Access 2020 | USD, Euro, won, dinar. **Không có tiền Việt** (có bài tổng quan 2023 ghi nhầm) | Tóm tắt |
| M4 | Nguyễn Phương Huy, Dương Thị Mai Thương, [*An Approach to Deploying Convolutional Neural Networks Based on FPGA Technology for Image Recognition*](https://link.springer.com/chapter/10.1007/978-3-031-80943-9_35), Springer 2025 | Cùng tác giả bài V1, đưa CNN lên FPGA. Cần toàn văn để biết có dùng ảnh tiền không | Trang giới thiệu |

### 3.1. Bài gần đây 2025–2026 (tìm thêm 02/01/2027)

| # | Tài liệu | Dữ liệu và kết quả | Hạn chế, điểm cần để ý | Đã đọc | Nhóm dùng để |
|---|---|---|---|---|---|
| R1 | Caytuiro-Silva và cộng sự, [*A Low-cost Ergonomic Device for Banknote Recognition Using Computer Vision and IoT*](https://www.jait.us/articles/2026/JAIT-V17N8-1544.pdf), J. Adv. Inf. Technol. 17(8), 2026 | Tiền Peru, 9.054 ảnh, 16 lớp; Xception 99,8 %; Raspberry Pi 4; **3,82 giây** mỗi lần đọc, riêng mạng 2,45 giây; **44 người khiếm thị** dùng thử | Chậm, pin khoảng 3,2 giờ, không đọc tờ hỏng nặng | Trích đoạn toàn văn | **Mốc thiết bị cầm tay gần nhất**: cùng người dùng, cùng Pi. So độ trễ |
| R2 | Mai Quốc Thái và cộng sự, [*Polymer Banknote Recognition and Tear Detection under Adverse Illumination*](https://www.researchsquare.com/article/rs-11662897/v1), bản thảo đang phản biện, 11/2026 | **Tiền Việt**, 1.812 ảnh, 6 mệnh giá; IR-YOLOv8n 3,02 triệu tham số, mAP@50 98,76 % | Mỗi mô hình chỉ huấn luyện một lần; không nêu cách chia tập | Trang giới thiệu | Cơ sở để nói lóa đèn là vấn đề thật của tiền polymer |
| R3 | Subreena và cộng sự, [*Robust and Real-Time Bangladeshi Currency Recognition*](https://arxiv.org/abs/2602.07015), arXiv 2026 | 8.100 ảnh, 9 lớp; nền trơn 97,95 %, **nền phức tạp 92,84 %** | Hai mạng ghép, nặng hơn mạng của nhóm nhiều | Một phần toàn văn | Cho thấy nền rối làm giảm điểm, giống b02 |
| R4 | Lamichhane và cộng sự, [*Nepali Currency Denomination Classification*](https://arxiv.org/abs/2611.33713), arXiv 11/2026 | 16.249 ảnh, 7 lớp, 128×128; bản tinh chỉnh 95 % trên val nhưng **84 % trên test** | Nhầm mệnh giá giống nhau, lớp không đều | Một phần toàn văn | Cơ sở cho việc không tin điểm val, và điểm 83–90 % là bình thường khi test tách riêng |
| R5 | Shreya và cộng sự, [*Real-Time Currency Detection and Voice Feedback*](https://arxiv.org/abs/2510.20267), arXiv 10/2025 | USD, Euro, taka, **cả tờ và xu**, 30 lớp; YOLOv8n sửa, mAP50 97,21 %, 3,1 ms/ảnh | Bài ghi 3,1 ms là trên điện thoại nhưng ở các trang đã đọc không thấy nêu máy nào. Cần kiểm chứng | Một phần toàn văn | Cơ sở cho việc gộp tờ và xu, nhiều nước vào một mạng |
| R6 | Fanzury, Hwang, [*Real-Time Identification of Mixed and Partly Covered Foreign Currency Using YOLOv11*](https://www.mdpi.com/2673-2688/6/10/241), AI 6(10), 241, 2025 | 4 nước (không có Yên, VND), 46 lớp; mAP@0.5 0,965; thử thật **93,7 %** trên 400 lần; **640 ms** trên điện thoại | Giảm khi lóa, gấp nhiều | Gần hết toàn văn | Mốc "thử thật" và tốc độ trên thiết bị |
| R7 | Ovi, Hossain, Biswas, [*Quantitative Currency Evaluation in Low-Resource Settings*](https://arxiv.org/abs/2509.06331), arXiv 2025 | Hơn 82.000 ảnh; CNN tự xây **287 nghìn tham số** | Chia ngẫu nhiên 80:10:10 | Một phần toàn văn | So số tham số: mạng của nhóm 70.762 |

### 3.2. Bài về phần cứng: lượng tử hóa và FPGA

| # | Tài liệu | Ý chính | Đã đọc | Nhóm dùng để |
|---|---|---|---|---|
| F1 | Schroeder, [*Why Sub-4-Bit Vision CNNs Collapse—and Where Mixed-Precision Recovery Stops*](https://arxiv.org/abs/2611.23445), arXiv 11/2026 | EfficientNet-B0: 8 bit gần như không mất điểm; 4 bit đều hết thì tụt còn 23 %; giữ 8 bit cho 0,34 % trọng số ở vài lớp đầu thì lên lại 66 % | 4 trang đầu | **Cơ sở cho 4/8 bit, conv1 giữ 8 bit.** Khác biệt: bài dùng conv tách kênh, lượng tử hóa sau huấn luyện |
| F2 | Borntraeger và cộng sự (FAU, AMD), [*Arithmetic Packing on Wide Integer Datapaths in DSP Primitives*](https://arxiv.org/abs/2606.11065), arXiv 06/2026 | Ghép nhiều phép nhân ít bit vào một DSP; giảm 21 % LUT, tăng 36 % FPS/DSP trên UltraNet so với FINN | 2 trang đầu | **Cơ sở cho ý 11** |
| F3 | Habermann và cộng sự, [*Data-Rate-Aware High-Speed CNN Inference on FPGAs*](https://arxiv.org/abs/2603.08726), arXiv 2026 | Chia phần cứng theo đúng tốc độ dữ liệu tới từng tầng, tránh bộ nhân ngồi chơi | Một phần toàn văn | Cùng vấn đề với ý 1 (bộ nhân chỉ dùng 7 % công suất) |

**Khoảng trống (theo tìm hiểu của nhóm tới 02/01/2027):** các bài nhận dạng tiền ở trên chạy trên điện thoại, GPU hoặc Raspberry Pi. Chưa thấy bài nào làm tiền Việt hoặc Yên bằng CNN trên FPGA cỡ nhỏ.

## 4. Bảng so sánh để đưa vào báo cáo

| | Bài toán | Phần cứng | Chỉ số công bố | So trực tiếp được không |
|---|---|---|---|---|
| **Nhóm, version 1** | Phân loại 10 lớp VND | FPGA XC7S25, 0,108 W (ước tính) | Accuracy 83,3 % (b04), đọc nhầm 2,1 % sau bỏ phiếu | |
| ICERA 2024 (V1) | Phân loại 12 lớp VND | Raspberry Pi 4 | Accuracy 0,99 (test), 91,25 % (thử thật) | Gần nhất, nhưng khác tập ảnh và cách chia tập |
| SgBE (V3) | Đọc tiền VND | Điện thoại | Đúng 92,67 %, nhầm 3,76 % | Khác tập ảnh |
| Hosei (Bui 2022) | Phát hiện 9 lớp xu + tờ JPY | GPU | mAP 74,1 % (IoU 0,25) | Không, khác bài toán |
| Peru (R1, 2026) | Phân loại 16 lớp | Raspberry Pi 4 | 99,8 % (test), 3,82 s mỗi lần đọc | Không, khác tiền. So được độ trễ |
| Fanzury (R6, 2025) | Phát hiện 46 lớp tờ và xu | Điện thoại | Thử thật 93,7 % (400 lần), 640 ms/ảnh | Không, khác tiền. So được tốc độ |
| MBDM (M2) | Phát hiện nhiều loại tiền | GPU | F1 0,884 | Không, khác tiền |

Hai kết quả trên hai tập ảnh khác nhau thì không nói được bên nào tốt hơn. Muốn so công bằng phải chạy trên cùng tập test.

## 5. Khoảng trống của đề tài

Trong lần tìm này **chưa thấy** công trình nào nhận dạng tiền Việt hoặc tiền Yên bằng CNN **trên FPGA**. Khi trình bày chỉ nói "theo tìm hiểu của nhóm, chưa thấy", không nói "chưa ai làm".
Từ khóa tìm tiếp: `Vietnamese banknote recognition`, `banknote recognition FPGA`, `紙幣 識別 視覚障害者`, `Japanese banknote recognition CNN`.
