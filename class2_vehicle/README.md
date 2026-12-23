# Class 2 – Đếm và định vị xe trên ZERO7

> **ĐÃ DỪNG 20/12/2026.** Nhóm bỏ hẳn hướng đếm xe để dồn sức cho [đọc tiền Việt Nam](../class2_money/README.md). Thư mục này giữ lại để tham khảo: `class2_money/` dùng lại quy trình lượng tử hóa lũy thừa của 2, golden bit-exact, xuất `.mem`, giao thức SPI và chương trình Pi. Dữ liệu xe (`data/class2/`: UVH-26, VisDrone, COCO, video) đã xóa khỏi máy; muốn chạy lại phải tải lại theo `docs/`.

Hướng chính của nhóm từ 12/2026, thi **Class 2 (ZERO7, Level 3)** của LSI Design Contest 2027:

- Ảnh từ camera đi vào một mạng CNN nhỏ chạy trên FPGA XC7S25. Mạng trả về một **lưới 12×12 ô**.
- Ô nào chứa tâm một chiếc xe thì "sáng" theo loại xe: **ô tô, xe máy, xe buýt, xe tải**.
- Raspberry Pi đổi các ô sáng thành xe (mặc định mỗi ô sáng là một xe; `--merge` gộp các ô kề nhau), rồi đếm và vẽ vị trí lên màn hình.
- Cách làm theo kiểu FOMO (phát hiện tâm vật thể), không dùng YOLO. Lý do: vừa chip không có DDR, mỗi ảnh chỉ khoảng 7,3 triệu MAC.

> **Trạng thái:** đã có code Python đầy đủ cho Giai đoạn 1–2 (đã chạy thử trên dữ liệu giả) và phần mềm Pi với 3 chế độ suy luận. Chưa huấn luyện trên dữ liệu thật; RTL làm sau cổng quyết định 21/12/2026.

## Bắt đầu nhanh (5 phút, dữ liệu giả)

```bash
cd ~/projects/lsi-design-contest-2027/class2_vehicle
python model/make_synthetic.py            # tạo 2.000 ảnh đường + xe vẽ bằng hình chữ nhật
python model/train.py --sources synthetic --epochs 10
python model/evaluate.py --run F8_96g
python model/quantize.py --run F8_96g
python model/export.py --run F8_96g
```

Dữ liệu giả chỉ để chứng minh code chạy đúng từ đầu đến cuối; điểm số trên nó không nói gì về dữ liệu thật. Làm với dữ liệu thật: xem [`docs/HUONG_DAN_MAY_BAN.md`](docs/HUONG_DAN_MAY_BAN.md).

## Quy trình đầy đủ

```
extract_frames.py + label_points.py  ->  ảnh + tam_xe.csv  (video tự quay / video trên mạng)
prepare_coco.py / prepare_boxes.py / make_synthetic.py  ->  data/class2/<nguồn>.npz   (nguồn test_... chỉ để chấm)
data.py                      thống kê dữ liệu, tỉ lệ xe trùng ô
train.py                     ->  model/checkpoints/<run>.pt          (float)
evaluate.py                  F1 theo lớp, theo góc camera, sai số đếm
thi_nghiem.py                so sánh xám/màu, 96/128, mạng hẹp/rộng
quantize.py                  ->  model/export_<run>/qparams.npz     (số nguyên)
golden_int.py                chuẩn bit-exact cho RTL
export.py                    ->  model/export_<run>/weights/*.mem, testvec/*.mem
predict_image.py             vẽ kết quả lên ảnh thật
pi/vehicle_counter.py        chạy trên Raspberry Pi (fake / golden / spi)
```

`<run>` là tên lượt chạy, ghép từ kiến trúc, cạnh ảnh và loại ảnh, ví dụ `F8_96g` = mạng F8, ảnh 96×96, ảnh xám (`g`); `F16_128c` = mạng F16, ảnh 128×128, ảnh màu (`c`).

## Nội dung thư mục

| Đường dẫn | Nội dung |
|---|---|
| `model/` | Code Python: chuẩn bị dữ liệu, huấn luyện, đánh giá, lượng tử hóa, golden model, xuất `.mem` |
| `pi/` | Chương trình trên Raspberry Pi và giao thức SPI |
| `rtl/`, `tb/` | RTL và testbench (chưa viết; xem README trong từng thư mục) |
| `docs/` | Lộ trình, kế hoạch từng ngày, đặc tả mô hình, dữ liệu, hướng dẫn trên máy, giải thích code |

Dữ liệu nằm ở `data/class2/` của gốc repo (không commit). Lệnh của Class 2 chạy trong thư mục `class2_vehicle/` này.

## Tài liệu

| Tài liệu | Đọc khi |
|---|---|
| [`docs/HUONG_DAN_MAY_BAN.md`](docs/HUONG_DAN_MAY_BAN.md) | **Đọc đầu tiên**: từng bước trên WSL, Windows và Pi |
| [`docs/LO_TRINH.md`](docs/LO_TRINH.md) | Lộ trình 8 tuần, cổng quyết định 21/12, rủi ro, phương án dự phòng |
| [`docs/NHAT_KY.md`](docs/NHAT_KY.md) | Nhật ký quyết định, kết quả và sự cố theo ngày |
| [`docs/VIDEO_VA_GAN_NHAN.md`](docs/VIDEO_VA_GAN_NHAN.md) | Cảnh demo, nguồn video, tự quay, chia train/test/demo, trích khung, gán nhãn tâm xe |
| [`docs/DEMO.md`](docs/DEMO.md) | Kế hoạch demo: bố trí, 3 chế độ chạy, rủi ro, danh sách kiểm tra |
| [`docs/EMAIL_MAU.md`](docs/EMAIL_MAU.md) | Email mẫu xin dữ liệu và hỏi BTC |
| [`docs/PLAN.md`](docs/PLAN.md) | Danh sách việc từng tuần để đánh dấu `[x]` |
| [`docs/model_spec.md`](docs/model_spec.md) | Đặc tả mô hình: kiến trúc, lượng tử hóa, tiêu chí đánh giá |
| [`docs/DU_LIEU.md`](docs/DU_LIEU.md) | Nguồn dữ liệu, giấy phép, cách tự gán nhãn |
| [`docs/GIAI_THICH_CODE.md`](docs/GIAI_THICH_CODE.md) | Giải thích toàn bộ code Python của Class 2 từ A đến Z |
| [`model/results.md`](model/results.md) | Kết quả thí nghiệm (tự sinh bởi các script) |
