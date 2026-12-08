# Nhật ký Class 2 – quyết định và kết quả

Ghi theo ngày các quyết định quan trọng, kết quả thí nghiệm và sự cố, để không phải tìm lại trong các đoạn chat. Kết quả chi tiết do script tự ghi nằm ở [`../model/results.md`](../model/results.md).

## 08/12/2026

### Quyết định

- **Chuyển hướng chính sang Class 2:** đếm và định vị xe kiểu FOMO (lưới tâm vật thể) trên ZERO7. B3c (Class 1 Level 2) giữ làm phương án dự phòng.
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
  - Nguồn chính: video Việt Nam từ trên cao (tự quay, video trên mạng có giấy phép, UIT-VinaDeveS22, bộ CCTV Đà Nẵng nếu xin được).
  - Nguồn bổ sung: VisDrone, COCO, có thể thêm Dhaka-AI.
  - Video tự quay chia ba phần: huấn luyện, tập test (một địa điểm riêng), đoạn chiếu demo.
  - Chi tiết: [`VIDEO_VA_GAN_NHAN.md`](VIDEO_VA_GAN_NHAN.md).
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

**Đang chạy (tối 08/12):** `thi_nghiem.py` với 3 lượt F8_96g, F8_128g, F16_96g (`--balance`, nguồn COCO val + VisDrone val); tải COCO train (3.000 ảnh) và VisDrone train.

### Sự cố và cách xử lý

| Sự cố | Nguyên nhân | Cách xử lý |
|---|---|---|
| `git am` lỗi "could not open" | Dán nguyên `<tên_user_windows>` trong lệnh mẫu | Từ đó, patch được chép sẵn vào `D:\LSI DESIGN\reference\`, đường dẫn trong lệnh viết đầy đủ |
| `unzip: command not found` | Ubuntu chưa cài unzip | `sudo apt install -y unzip` |
| Log chạy nền trống rất lâu | Python gom chữ lại khi ghi ra file | Luôn chạy `python -u` khi dùng `nohup` |
| Tải ảnh COCO rất chậm | Máy chủ COCO ở xa | Để chạy nền; dùng ảnh đã tải bằng cách chạy `prepare_coco.py` không có `--download` |
| `Input/output error` với cả `git` và `tail` | Ổ C: đầy, ổ ảo của WSL không ghi thêm được | `wsl --shutdown`, **chuyển WSL sang ổ D:** (còn 105 GB). Hướng dẫn trong `HUONG_DAN_MAY_BAN.md`, mục Lỗi thường gặp |
| Tải bị đứt sau khi máy ngủ | Sleep làm treo kết nối mạng | `wget -c` tự nối lại; `prepare_coco.py` nay có giới hạn chờ 30 giây. Khi chạy dài, tắt sleep lúc cắm sạc |
| Repo GitHub đổi địa chỉ | Repo được chuyển sang tổ chức `UIT-CE-3TL` | `git remote set-url origin https://github.com/UIT-CE-3TL/LSI-DESIGN-CONTEST-2027.git` |

### Việc tiếp theo

Xem [`PLAN.md`](PLAN.md), tuần 1–2.
