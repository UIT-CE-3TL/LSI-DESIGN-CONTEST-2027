# Nhật ký Class 2 – quyết định và kết quả

Ghi theo ngày các quyết định quan trọng, kết quả thí nghiệm và sự cố, để không phải tìm lại trong các đoạn chat. Kết quả chi tiết do script tự ghi nằm ở [`../model/results.md`](../model/results.md).

## 08/12/2026

### Quyết định

- **Chuyển hướng chính sang Class 2:** đếm và định vị xe kiểu FOMO (lưới tâm vật thể) trên ZERO7. B3c (Class 1 Level 2) giữ làm phương án dự phòng.
  - Nhóm **chưa đăng ký hay nộp gì** với BTC. Trang cuộc thi không có mẫu đăng ký riêng: đội dự thi bằng cách nộp báo cáo cuối và báo cáo tổng hợp trước 31/01/2027. Vì vậy chọn class nào chỉ là quyết định trong nhóm; email hỏi BTC xác nhận lại điều này (Email 2, song ngữ, trong `EMAIL_MAU.md`).
  - 4 lớp: ô tô, xe máy, xe buýt, xe tải.
  - Góc camera: trên cao (chính) và ngang tầm mắt (phụ).
- **Tách repo:**
  - `class1_level2/`: B3c.
  - `class2_vehicle/`: hướng mới.
  - Ở gốc repo: tài liệu chung, `vivado/`, `reports/`, `data/`.
  - Lệnh của mỗi class chạy trong thư mục class đó.
- **Không dùng YOLO.** XC7S25 không có DDR, và YOLO chạy được trên board VC707 (repo hthanhha0212) cần DDR cùng CPU cho phần đầu ra. Dùng mạng F8 (15.301 tham số, 7.322.112 MAC), ảnh xám 96×96, lưới 12×12.
- **Cổng quyết định 21/12:** F1 của ô tô + xe máy, góc trên cao, đạt từ 0,7 trở lên thì đi tiếp. Phải đo trên **tập test giống cảnh demo**, không đo trên ảnh drone.
- **Đổi ô ra xe:** mặc định mỗi ô sáng là một xe; gộp ô kề nhau chuyển thành tùy chọn `--merge` (số liệu ở mục Kết quả).
- **Kế hoạch dữ liệu:**
  - Nguồn chính: video Việt Nam từ trên cao (tự quay, video trên mạng có giấy phép).
  - Camera cố định đặt cao, công khai: **UVH-26** (Ấn Độ, CC BY 4.0), tải phần val tối 08/12.
  - Xin thêm (không chờ): bộ CCTV Đà Nẵng.
  - Nguồn bổ sung: VisDrone, COCO, có thể thêm Dhaka-AI.
  - Video tự quay chia ba phần: huấn luyện, tập test (một địa điểm riêng), đoạn chiếu demo.
  - Chi tiết: [`VIDEO_VA_GAN_NHAN.md`](VIDEO_VA_GAN_NHAN.md).
- **Bỏ dữ liệu UIT (UIT-VinaDeveS22, UIT-Drone21).** Mọi link tải trên trang UIT-Together trỏ vào kho GitHub `nguyenvd-uit/uit-together-dataset`, nay báo 404; trang web cập nhật lần cuối 19/09/2024.
- **Chỉ xin bộ CCTV Đà Nẵng** (bài báo ghi cấp cho nghiên cứu phi thương mại khi gửi yêu cầu; email thvu@ute.udn.vn). Nếu không xin được thì ảnh hưởng không lớn: tập test là video tự quay, và UVH-26 công khai cũng là camera cố định đặt cao, nhiều xe hai bánh.
- **Đã gửi email xin bộ Đà Nẵng** lúc 20:32 ngày 08/12 (từ email trường, tới thvu@ute.udn.vn). Chưa có hồi âm sau 7–10 ngày thì trả lời một câu nhắc trong cùng chuỗi email.
- **Chọn 21 video Pexels quay từ trên cao** (khoảng 8 phút 24 giây), danh sách trong `VIDEO_VA_GAN_NHAN.md` mục 7. Đề xuất 3 video của tác giả "Media" làm tập test tạm thời `test_pexels_media` cho tới khi có video tự quay.
- **Thêm UVH-26** (Hugging Face `iisc-aim/UVH-26`): 14 lớp ánh xạ về 4 lớp trong `config.CLASS_MAP`. BMD-45 (cùng nhóm tác giả, 153 GB) để sau. Chi tiết: `DU_LIEU.md` mục 1.1.
- **Bỏ `--balance`:** không giúp xe buýt, xe tải (vẫn F1 = 0) mà F1 chung giảm (số liệu ở mục Kết quả).
- **Ảnh vào 96, chưa chốt F8 hay F16:** ảnh 128 chỉ hơn 96 khoảng 0,01 F1 nhưng tốn gấp 1,8 lần MAC. F16 hơn F8 khoảng 0,04 F1 nhưng tốn gấp 3,8 lần MAC. Chờ kết quả chạy qua đêm với dữ liệu train đầy đủ.
- **Demo:** chiếu video tự quay lên màn hình, camera Pi quay màn hình, FPGA tính, Pi vẽ kết quả; có dự phòng đọc thẳng file video và ảnh trên thẻ SD. Chi tiết: [`DEMO.md`](DEMO.md).

### Kết quả

**Dữ liệu (ảnh vào 96):**

| Nguồn | Số ô ảnh | Xe | Xe quá nhỏ (< 4 px) | Trùng ô |
|---|---|---|---|---|
| COCO val2017 (776 ảnh gốc) | 1.548 | ≈ 3.900 | 11–12% (ảnh 128: 7%) | 4–8% |
| VisDrone val (548 ảnh, `--tile 320`) | 7.302 | ≈ 32.300 | 10,5% | 7,4% |

Trên VisDrone val, kích thước ô cắt ảnh hưởng mạnh đến số xe dùng được: với `--tile 640` có 33,1% xe quá nhỏ và 14,5% trùng ô; với `--tile 400`, 19,9% và 10,1%; với `--tile 320`, 10,5% và 7,4%. Chọn `--tile 320`.

**Lượt huấn luyện đầu tiên trên dữ liệu thật:** F8_96g, nguồn COCO val + VisDrone val, 30 epoch.

| Đánh giá (tập test) | P | R | F1 tất cả | F1 trên cao | Ô tô | Xe máy | Buýt | Tải |
|---|---|---|---|---|---|---|---|---|
| Gộp ô kề nhau | 0,405 | 0,327 | 0,362 | 0,374 | 0,437 | 0,253 | 0 | 0 |
| Mỗi ô sáng là một xe | 0,310 | 0,557 | **0,398** | 0,410 | 0,458 | 0,270 | 0 | 0 |

- F1 val không tăng nữa sau khoảng epoch 13.
- Xe buýt và xe tải F1 = 0 vì quá ít mẫu: thử `--balance`.
- Ngang tầm mắt chỉ F1 0,17–0,19, vì COCO val quá ít ảnh.
- Gộp ô làm mất gần nửa số xe ở cảnh drone đông xe; bỏ gộp tăng Recall từ 0,33 lên 0,56.

**Dữ liệu train đã chuẩn bị (tối 08/12):**

| Nguồn | Ảnh gốc | Số ô ảnh | Xe |
|---|---|---|---|
| COCO train2017 (`coco_train`) | 2.997 | 5.939 | 15.443 |
| VisDrone train (`visdrone_train`, `--tile 320 --every 4`) | 1.618 | 32.685 | 76.750 |

VisDrone train theo lớp: ô tô 59.217, xe máy 10.610, xe buýt 2.237 (2,9%), xe tải 4.686 (6,1%).

**Thí nghiệm 1 (`thi_nghiem.py`, `--balance`, nguồn COCO val + VisDrone val):**

| Lượt | Ảnh vào | Triệu MAC | F1 test | F1 trên cao | F1 ngang tầm mắt | MAE số xe |
|---|---|---|---|---|---|---|
| F8_96g | 96 xám | 7,3 | 0,372 | 0,385 | 0,133 | 2,73 |
| F8_128g | 128 xám | 13,0 | 0,380 | 0,394 | 0,138 | 3,68 |
| F16_96g | 96 xám | 27,9 | **0,413** | 0,427 | 0,187 | 4,15 |

- F8_96g theo lớp: ô tô 0,449, xe máy 0,211, xe buýt 0, xe tải 0.
- F8_96g có `--balance` (0,372) thấp hơn lượt đầu không có `--balance` (0,398).
- Xe buýt và xe tải vẫn F1 = 0: mạng **không bao giờ dự đoán** hai lớp này. Nguyên nhân khả dĩ: quá ít mẫu, và nhìn từ trên cao thì giống ô tô. Hướng xử lý: thêm dữ liệu, bốc lại ảnh có xe hiếm (`--oversample`), hoặc gộp hai lớp thành "xe lớn".
- MAE số xe tăng dù F1 tăng (F16: 4,15 so với F8: 2,73). Cần xem lại khi có kết quả qua đêm.

**Đang chạy qua đêm (bắt đầu 19:48):**

```bash
nohup python -u model/thi_nghiem.py --only F8_96g,F16_96g \
    --sources coco_val,coco_train,visdrone_val,visdrone_train --epochs 30 > ~/thinghiem2.log 2>&1 &
```

Cùng lúc tải nền: UVH-26 phần val (5.297 ảnh, khoảng 18 GB, dự kiến xong khoảng 22:30) và 21 video Pexels (đã xong 20:59). Ổ D còn trống 101 GB.

Không dùng `--balance`. Lượt này ghi đè bảng "So sánh thí nghiệm Giai đoạn 1" trong `results.md`; số liệu Thí nghiệm 1 được giữ ở bảng trên.

### Sự cố và cách xử lý

| Sự cố | Nguyên nhân | Cách xử lý |
|---|---|---|
| `git am` lỗi "could not open" | Dán nguyên `<tên_user_windows>` trong lệnh mẫu | Từ đó, patch được chép sẵn vào `D:\LSI DESIGN\reference\`, đường dẫn trong lệnh viết đầy đủ |
| `unzip: command not found` | Ubuntu chưa cài unzip | `sudo apt install -y unzip` |
| Log chạy nền trống rất lâu | Python gom chữ lại khi ghi ra file | Luôn chạy `python -u` khi dùng `nohup` |
| Tải ảnh COCO rất chậm | Máy chủ COCO ở xa | Để chạy nền; dùng ảnh đã tải bằng cách chạy `prepare_coco.py` không có `--download` |
| `Input/output error` với cả `git` và `tail` | Ổ C: đầy, ổ ảo của WSL không ghi thêm được | `wsl --shutdown`, **chuyển WSL sang ổ D:** (còn 105 GB). Hướng dẫn trong `HUONG_DAN_MAY_BAN.md`, mục Lỗi thường gặp |
| Tải bị đứt sau khi máy ngủ | Sleep làm treo kết nối mạng | `wget -c` tự nối lại; `prepare_coco.py` nay có giới hạn chờ 30 giây. Khi chạy dài, tắt sleep lúc cắm sạc |
| `wget` báo `618 jwt:expired` khi tải VisDrone train | Link tải có hạn dùng, hết hạn khi tải dở | Chạy lại `wget -c` với đúng link gốc, tải tiếp phần còn thiếu |
| Log của `thi_nghiem.py` không hiện tiến độ từng epoch | `thi_nghiem.py` gọi `train.py` không có `-u`, nên tiến trình con vẫn gom chữ khi ghi ra file | Đã sửa trong bản cập nhật `--oversample` (áp dụng sau khi lượt chạy qua đêm xong). Trong lúc chờ: `ps aux \| grep train.py` để biết đang chạy lượt nào |
| Ước lượng sai dung lượng phần val của UVH-26 (báo 4,4 GB, thực tế khoảng 18 GB) | API liệt kê file của Hugging Face chỉ trả 1.000 file mỗi trang; thư mục `data/000` có 5.000 ảnh | Kiểm tra chỗ trống bằng `df -h /mnt/d` trước khi tải bộ lớn |
| Repo GitHub đổi địa chỉ | Repo được chuyển sang tổ chức `UIT-CE-3TL` | `git remote set-url origin https://github.com/UIT-CE-3TL/LSI-DESIGN-CONTEST-2027.git` |

### Việc tiếp theo

Xem [`PLAN.md`](PLAN.md), tuần 1–2.

## 09/12/2026

### Kết quả lượt chạy qua đêm (bắt đầu 19:48 ngày 08/12, xong trước 05:32)

Nguồn: `coco_val, coco_train, visdrone_val, visdrone_train`; 30 epoch; không `--balance`. F1 trên tập test của chính các nguồn này, mô hình float.

| Lượt | Tham số | Triệu MAC | Tính (ms, cận dưới) | SPI (ms) | F1 | F1 trên cao | F1 ngang tầm mắt | MAE theo lớp |
|---|---|---|---|---|---|---|---|---|
| F8_96g | 15.301 | 7,3 | 11,4 | 14,7 | 0,409 | 0,436 | 0,214 | 2,67 |
| F16_96g | 60.549 | 27,9 | 43,6 | 14,7 | **0,437** | 0,462 | 0,238 | 2,84 |

Theo lớp (mọi góc camera; 19.457 xe có nhãn trên 7.647 ảnh test):

| Lượt | F1 ô tô | F1 xe máy | F1 xe buýt | F1 xe tải | P | R | F1 chỉ xét vị trí (P / R) |
|---|---|---|---|---|---|---|---|
| F8_96g | 0,466 | 0,192 | 0,000 | 0,000 | 0,369 | 0,459 | 0,467 (0,421 / 0,525) |
| F16_96g | 0,497 | 0,265 | 0,028 | 0,003 | 0,372 | 0,531 | 0,495 (0,420 / 0,603) |

Nhận xét:
- So với Thí nghiệm 1, F8 tăng 0,372 → 0,409 và F16 tăng 0,413 → 0,437. Hai lần chấm dùng hai tập test khác nhau (tập mới có thêm phần test của `coco_train`, `visdrone_train`), nên mức tăng chỉ để tham khảo.
- F16 hơn F8: F1 +0,028, xe máy +0,073, recall vị trí +0,08; đổi lại tốn 3,8 lần MAC. Cột "Tính" là cận dưới lý thuyết (32 DSP chạy kín ở 20 MHz); mạch thật sẽ chậm hơn.
- Phân loại làm mất khoảng 0,06 F1 (F1 chỉ xét vị trí 0,467–0,495, so với 0,409–0,437). Xe máy (0,19–0,27) và xe buýt, xe tải (gần 0) là điểm yếu chính. Xe máy lại là lớp quan trọng nhất của cảnh Việt Nam.
- Precision thấp (0,37): nhiều ô sáng thừa.
- MAE theo lớp (2,67–2,84) còn lớn hơn số xe có nhãn trung bình mỗi ảnh (19.457 / 7.647 ≈ 2,54). Chỉ số này cộng sai số của từng lớp (nhầm loại bị tính 2 lần) và đếm cả dự đoán trên xe quá nhỏ không có nhãn, nên chưa phản ánh đúng khả năng đếm. Từ 09/12, `evaluate.py` báo thêm "MAE tổng số xe" (không xét loại) cùng số xe trung bình mỗi ảnh để so sánh.

**UVH-26 đã chuyển xong** (`--tile 720 --every 2 --group-by image`): 2.636 ảnh gốc → 15.816 ô vuông, 39.620 xe (ô tô 10.141, xe máy 23.322, xe buýt 1.738, xe tải 4.419). So với VisDrone train: xe máy gấp 2,2 lần, xe buýt nhiều hơn 78%, xe tải gần gấp đôi.

### Quyết định

- **Chưa chốt F8 hay F16.** Kết quả trên đều chấm bằng dữ liệu nước ngoài. Chốt bằng tập test Việt Nam `test_pexels_media` sau khi sửa nhãn xong. Trong lúc đó, thí nghiệm về dữ liệu chạy bằng F8 (ít phép tính hơn khoảng 4 lần).
- **Thí nghiệm tiếp theo** (F8_96g, 30 epoch, thêm `uvh26_val`): (1) `--tag uvh`; (2) `--oversample 3 --tag uvh_os3`. So với F8_96g qua đêm trên **cùng một tập test** bằng `thi_nghiem.py --skip-train --eval-sources ...`.
- Báo cả MAE theo lớp và MAE tổng số xe.

### Tập test Việt Nam `test_pexels_media` (sửa nhãn xong 09:21)

- 38 khung từ 3 video Pexels của tác giả "Media" (tòa nhà cao nhìn chếch xuống đường phố TP.HCM, ban ngày). YOLO gán sơ bộ 1.320 xe; người sửa lại trong khoảng 1 giờ.
- Chuyển với `--tile 720 --point-size 60`: 228 ô vuông, 3.437 xe (ô tô 1.763, xe máy 1.566, xe buýt 32, xe tải 76); 3.033 xe đủ lớn để chấm, trung bình 13,3 xe mỗi ô.
- Khi sửa nhãn: YOLO hay gọi nhầm SUV, xe 7 chỗ là xe tải; quy ước loại xe ghi trong `VIDEO_VA_GAN_NHAN.md` mục 4.

| Lượt (huấn luyện qua đêm 08/12) | F1 ô tô | F1 xe máy | F1 xe buýt | F1 xe tải | P | R | F1 | F1 chỉ xét vị trí (P / R) | MAE tổng (TB 13,3 xe/ô) |
|---|---|---|---|---|---|---|---|---|---|
| F8_96g | 0,638 | 0,066 | 0,000 | 0,000 | 0,567 | 0,377 | 0,453 | 0,595 (0,723 / 0,506) | 5,52 |
| F16_96g | 0,656 | 0,234 | 0,061 | 0,000 | 0,600 | 0,437 | **0,506** | 0,661 (0,763 / 0,583) | 4,81 |

Nhận xét:
- Trên ảnh Việt Nam, F16 hơn F8 rõ hơn so với trên dữ liệu nước ngoài: F1 +0,053 (so với +0,028), F1 chỉ xét vị trí +0,066, MAE tổng thấp hơn 0,71.
- Khác biệt lớn nhất là **xe máy: F8 gần như không nhận ra (0,066), F16 đạt 0,234**. Đây là lớp đông nhất trên đường phố Việt Nam.
- Ô tô khá tốt ở cả hai (0,64–0,66). Recall còn thấp (0,38–0,44): mô hình bỏ sót nhiều xe, chủ yếu xe máy.
- Hạn chế của tập test: chỉ 1 địa điểm, 1 tác giả; xe buýt (32) và xe tải (76) quá ít nên F1 của hai lớp này chưa tin cậy được. Cần thêm tập test từ video tự quay ở địa điểm khác.

Quyết định tạm thời: **nghiêng về F16**. Chốt sau khi chấm `F8_96g_uvh` và `F8_96g_uvh_os3` trên `test_pexels_media`: nếu thêm UVH-26 (23.322 xe máy) vẫn không kéo F1 xe máy của F8 lên gần F16, thì chọn F16 và huấn luyện F16 với UVH-26 qua đêm.

