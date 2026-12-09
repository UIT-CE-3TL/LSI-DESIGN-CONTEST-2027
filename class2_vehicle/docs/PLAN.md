# Kế hoạch Class 2 – đếm và định vị xe (07/12/2026 – 05/03/2027)

Đánh dấu `[x]` khi xong. Chi tiết từng giai đoạn và lý do: [`LO_TRINH.md`](LO_TRINH.md). Lệnh cụ thể: [`HUONG_DAN_MAY_BAN.md`](HUONG_DAN_MAY_BAN.md).
Vai trò: **A** dữ liệu và mô hình · **B** RTL · **C** tích hợp Pi và báo cáo.

## Tuần 1 (07/12 – 13/12): dữ liệu và mạng đầu tiên

- [x] Tách repo: `class1_level2/` (B3c, dự phòng) và `class2_vehicle/`
- [x] Code Python Giai đoạn 1–2 và phần mềm Pi (chạy thử trên dữ liệu giả)
- [x] Áp dụng bản cập nhật trên máy, dời checkpoint Class 1, chạy thử dữ liệu giả (bước 0–2 của hướng dẫn)
- [x] COCO val, VisDrone val; lượt huấn luyện đầu tiên trên dữ liệu thật (F1 test 0,398) – xem `NHAT_KY.md`
- [x] Chuyển WSL sang ổ D: (ổ C: đầy gây lỗi I/O)
- [ ] **Chốt mô tả cảnh demo** (cả nhóm) – `VIDEO_VA_GAN_NHAN.md` mục 1
- [x] Chọn video Pexels quay từ trên cao: 21 video, danh sách trong `VIDEO_VA_GAN_NHAN.md` mục 7 và `video_pexels.txt` (A)
- [ ] Quay video ở 2–3 cầu vượt/tầng cao (cả nhóm)
- [x] Tải 21 video Pexels (`VIDEO_VA_GAN_NHAN.md` mục 7) về `data/class2/videos_web/` (A)
- [x] Công cụ gán nhãn sơ bộ `prelabel.py`: YOLO có sẵn tự đánh dấu tâm xe, người sửa lại bằng `label_points.py` (thêm đổi loại xe, đánh dấu ảnh đã xem) (A)
- [x] Trích khung 21 video Pexels (38 khung test, 207 khung huấn luyện), gán sơ bộ, sửa xong tập test `test_pexels_media` (09/12)
- [ ] Sửa nhãn 207 khung huấn luyện Pexels (`$F/pexels`), chia cho cả nhóm, rồi chuyển `--name pexels_web --view top --tile 720 --point-size 60`
- [ ] Trích khung + gán nhãn tâm xe bằng `label_points.py`: phần huấn luyện + tập test `test_...` khoảng 150 khung (cả nhóm)
- [ ] Trình bày lộ trình với thầy Khải
- [ ] Hỏi BTC: cách dự thi (chỉ nộp báo cáo trước 31/01?), đề tài có hợp lệ cho Class 2 không, Class 2 chấm thế nào, cách demo khi thi hybrid, ý nghĩa jumper JP9/JP11 (C) – Email 2 song ngữ trong `EMAIL_MAU.md`
- [ ] Gửi mail mượn ZERO7, Pi 5, camera, cáp JTAG (C)
- [x] Gửi email xin bộ CCTV Đà Nẵng, thvu@ute.udn.vn (đã gửi 20:32 ngày 08/12; chưa hồi âm sau 7–10 ngày thì nhắc lại trong cùng chuỗi email) (A)
- [x] Tải UVH-26 phần val (khoảng 18 GB), chuyển bằng `prepare_boxes.py --format coco --tile 720 --every 2 --group-by image`: 15.816 ô vuông, 39.620 xe (A)
- [x] Tải nhãn COCO, chạy `prepare_coco.py` cho val2017 và train2017 (A)
- [x] Tải VisDrone val + train (góc trên cao), chạy `prepare_boxes.py --format visdrone --tile 320` (A)
- [ ] Quay video từ trên cao ở 2–3 địa điểm, trích khung, gán nhãn tâm xe (A, C)
- [x] Huấn luyện bản đầu tiên `F8_96g` trên dữ liệu thật (A)
- [ ] Bắt đầu các khối RTL tổng quát: `line_buffer`, `requant`, `maxpool_fused` + testbench (B)

## Tuần 2 (14/12 – 20/12): thí nghiệm và cổng quyết định

- [x] Chạy `thi_nghiem.py`: 96/128, F8/F16, `--balance` (A) – xong tối 08/12, kết quả trong `NHAT_KY.md`
- [x] Huấn luyện lại với VisDrone train + COCO train (qua đêm 08/12): F8_96g F1 0,409, F16_96g F1 0,437, kết quả trong `NHAT_KY.md` (A)
- [ ] Thêm UVH-26: F8_96g `--tag uvh` và `--oversample 3 --tag uvh_os3`, so trên cùng tập test (A)
- [ ] Chốt F8 hay F16 trên tập test Việt Nam `test_pexels_media` (A) – 09/12: F16 0,506 so với F8 0,453 (xe máy 0,234 so với 0,066); chờ kết quả F8_uvh
- [ ] Chấm trên tập test giống cảnh demo: `evaluate.py --sources test_...` (A)
- [ ] Dò `--obj-weight`; thử `--oversample` cho xe buýt/xe tải (`--balance` đã thử, không giúp) (A)
- [ ] Thử vùng quan sát (`--roi`) trên ảnh camera giao thông (A)
- [ ] Viết `mac_array` + testbench (B)
- [ ] Phần mềm Pi chạy `--backend fake` với camera, nếu đã có thiết bị (C)
- [ ] Thử camera Pi quay màn hình chiếu video: so số đếm với khi đọc thẳng file video (C) – `DEMO.md` mục 4
- [ ] **21/12 – Cổng quyết định:** F1 ô tô + xe máy trên **tập test giống cảnh demo** (`test_...`), ghi vào `model/results.md` và `NHAT_KY.md`; chốt kiến trúc hoặc chuyển dự phòng

## Tuần 3 (21/12 – 27/12): lượng tử hóa và golden

- [ ] `quantize.py` cho kiến trúc đã chốt; F1 số nguyên tụt không quá ~2 điểm (A)
- [ ] `golden_int.py`, `export.py`: trọng số `.mem` + vector kiểm thử (A)
- [ ] Commit `model/export_<run>/` (A)
- [ ] `head_argmax`, `cycle_counter` + testbench (B)
- [ ] Chạy thử SPI vòng lặp trên board, đo tốc độ SPI thật (B, C)

## Tuần 4 (28/12 – 03/01): RTL các tầng

- [ ] `layer_ctrl`, ghép conv1 + pool, so khớp đầu ra conv1 với testvec (B)
- [ ] `spi_slave` theo giao thức `pi/spi_link.py` (B, C)
- [ ] Chạy `--backend golden` trên Pi với ảnh thật (C)

## Tuần 5 (04/01 – 10/01): cả mạng và tổng hợp

- [ ] Ghép `vehicle_top`, mô phỏng cả mạng khớp từng bit trên các ảnh testvec (B)
- [ ] Lint `verilator -Wall` sạch; tổng hợp Vivado cho `xc7s25csga225-1` (B)
- [ ] **10/01 – Mốc cuối để đổi hướng** (xem `LO_TRINH.md`, mục Rủi ro)

## Tuần 6 (11/01 – 17/01): lên board

- [ ] Nạp bitstream, LED nháy, kiểm tra `.xdc` (GPIO6, GPIO12) (B)
- [ ] Chạy ảnh đã biết qua SPI, so 144 byte với golden (B, C)
- [ ] Nối camera, `--backend spi` (C)

## Tuần 7 (18/01 – 24/01): đo đạc và báo cáo

- [ ] Đo thời gian từng khâu, số khung/giây, F1 trên phần cứng (C)
- [ ] Chuẩn bị demo: video tự quay + ảnh trên thẻ SD (C)
- [ ] Viết báo cáo cuối (cả nhóm)

## Tuần 8 (25/01 – 31/01): nộp

- [ ] Hoàn thiện báo cáo cuối và báo cáo tổng hợp XC7S25
- [ ] **31/01 – Nộp**

## Tháng 2 – 05/03: thuyết trình

- [ ] Slide (tối đa 10), chốt trước Tết Nguyên đán
- [ ] Tập nói 10 phút, chuẩn bị câu hỏi
- [ ] **05/03/2027 – Thuyết trình** (hybrid, Chitose)
