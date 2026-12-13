# Kết quả thí nghiệm – Đọc tiền Việt Nam

## Huấn luyện B3c_32c

> Ghi bởi `python model/train.py --arch B3c --img 32` – nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 2.6 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 32×32 màu |
| Tham số (sau gộp BN) | 117,930 |
| MAC mỗi lần nhìn | 4,001,792 |
| Đúng val tốt nhất | **0.831** ở epoch 19 |

Đồ thị: `model/figures/train_B3c_32c.png`. Tiếp theo: `python model/quantize.py --run B3c_32c`.

## So sánh kiến trúc – sang_loc_b

> Ghi bởi `python model/thi_nghiem.py --gop sang_loc_b --name sang_loc_b` (20 epoch mỗi biến thể) lúc 2026-12-13 00:44. Mô hình float; nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102. Ngưỡng "chắc" T = 2.0 (margin logit), bỏ phiếu K/N = 5/7. Xếp theo độ chính xác test.

| Biến thể | Dữ liệu | Tầng | Vai trò | Đúng val % | Đúng **test** % (nguồn khác) | Rủi ro 1 lần nhìn % (test) | Độ phủ % (test) | Đọc sai sau bỏ phiếu % (val) | Đọc được % (val) | Tham số | Triệu MAC | KB int8 | ms @20 MHz, 32 làn | Phút train |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `E8_64c` | D1 | 8P-16P-32P-32-64P | cặp conv ở 8×8 (ý tưởng E2_lite) | 83.5 | **69.5** | 12.1 | 29.9 | 0.0 | 5.3 | 44,026 | 5.02 | 44.0 | 7.8 | 6.3 |
| `M16_64c` | D1 | 16P-32P-64P-64P | rộng 2 lần | 88.3 | **67.1** | 17.9 | 34.2 | 0.2 | 6.0 | 70,762 | 13.58 | 70.8 | 21.2 | 7.5 |
| `M12_64c` | D1 | 12P-24P-48P-48P | rộng 1,5 lần | 85.0 | **65.2** | 20.1 | 26.3 | 0.6 | 5.6 | 41,842 | 7.97 | 41.8 | 12.5 | 6.4 |
| `B3c_32c` | D1 | 16P-32P-64P-128 | đúng kiến trúc B3c của Class 1 (dùng lại RTL) | 83.1 | **57.4** | 22.5 | 19.9 | 0.2 | 5.3 | 117,930 | 4.00 | 117.9 | 6.3 | 2.7 |

Độ chính xác từng lớp trên test (%):

| Biến thể | nền | 1.000 | 2.000 | 5.000 | 10.000 | 20.000 | 50.000 | 100.000 | 200.000 | 500.000 |
|---|---|---|---|---|---|---|---|---|---|---|
| `E8_64c` | 93.7 | 57.5 | 68.4 | 42.6 | 48.7 | 97.0 | 70.8 | 41.8 | 82.8 | 57.8 |
| `M16_64c` | 94.5 | 57.5 | 65.3 | 14.7 | 29.7 | 95.5 | 88.5 | 64.2 | 85.1 | 37.0 |
| `M12_64c` | 95.6 | 46.7 | 62.9 | 15.3 | 23.6 | 94.9 | 81.1 | 40.7 | 94.8 | 53.8 |
| `B3c_32c` | 95.4 | 37.6 | 52.0 | 18.2 | 35.0 | 89.9 | 59.0 | 32.4 | 78.4 | 22.8 |

## Huấn luyện E8_64c

> Ghi bởi `python model/train.py --arch E8 --img 64` – nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 6.1 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 44,026 |
| MAC mỗi lần nhìn | 5,023,744 |
| Đúng val tốt nhất | **0.835** ở epoch 20 |

Đồ thị: `model/figures/train_E8_64c.png`. Tiếp theo: `python model/quantize.py --run E8_64c`.

## Huấn luyện M12_64c

> Ghi bởi `python model/train.py --arch M12 --img 64` – nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 6.3 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 41,842 |
| MAC mỗi lần nhìn | 7,970,304 |
| Đúng val tốt nhất | **0.850** ở epoch 19 |

Đồ thị: `model/figures/train_M12_64c.png`. Tiếp theo: `python model/quantize.py --run M12_64c`.

## Huấn luyện M16_64c

> Ghi bởi `python model/train.py --arch M16 --img 64` – nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 7.4 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 70,762 |
| MAC mỗi lần nhìn | 13,576,192 |
| Đúng val tốt nhất | **0.883** ở epoch 15 |

Đồ thị: `model/figures/train_M16_64c.png`. Tiếp theo: `python model/quantize.py --run M16_64c`.

## Huấn luyện T4_64c

> Ghi bởi `python model/train.py --arch T4 --img 64` – nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 4.8 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 6,466 |
| MAC mỗi lần nhìn | 1,182,208 |
| Đúng val tốt nhất | **0.602** ở epoch 14 |

Đồ thị: `model/figures/train_T4_64c.png`. Tiếp theo: `python model/quantize.py --run T4_64c`.

## So sánh kiến trúc – sang_loc_a

> Ghi bởi `python model/thi_nghiem.py --gop sang_loc_a --name sang_loc_a` (20 epoch mỗi biến thể) lúc 2026-12-13 00:44. Mô hình float; nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102. Ngưỡng "chắc" T = 2.0 (margin logit), bỏ phiếu K/N = 5/7. Xếp theo độ chính xác test.

| Biến thể | Dữ liệu | Tầng | Vai trò | Đúng val % | Đúng **test** % (nguồn khác) | Rủi ro 1 lần nhìn % (test) | Độ phủ % (test) | Đọc sai sau bỏ phiếu % (val) | Đọc được % (val) | Tham số | Triệu MAC | KB int8 | ms @20 MHz, 32 làn | Phút train |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `P5_64c` | D1 | 8P-16P-32P-32P-64P | 5 lần pool, Linear nhỏ | 79.2 | **65.4** | 18.9 | 23.0 | 0.2 | 4.5 | 36,346 | 4.13 | 36.3 | 6.5 | 5.3 |
| `D8_64c` | D1 | 8P-16P-32P-32P-64 | M8 + conv 64 ở 4×4 (ý tưởng B3c) | 79.9 | **62.4** | 26.8 | 24.3 | 0.0 | 4.3 | 44,026 | 4.14 | 44.0 | 6.5 | 5.3 |
| `M8_64c` | D1 | 8P-16P-32P-32P | đề xuất ban đầu (mốc so sánh) | 77.0 | **61.1** | 17.8 | 20.0 | 0.0 | 3.2 | 20,410 | 3.84 | 20.4 | 6.0 | 5.3 |
| `D8_48c` | D1 | 8P-16P-32P-32P-64 | D8 với ảnh 48×48 | 73.6 | **58.3** | 23.4 | 18.7 | 0.2 | 3.2 | 39,546 | 2.33 | 39.5 | 3.6 | 3.5 |
| `M8_48c` | D1 | 8P-16P-32P-32P | M8 với ảnh 48×48 | 72.7 | **55.0** | 37.4 | 13.9 | 0.0 | 2.6 | 18,170 | 2.16 | 18.2 | 3.4 | 3.6 |
| `T4_64c` | D1 | 4P-8P-16P-16P | nhỏ nhất: mạng tí hon còn đủ không? | 60.2 | **52.8** | 22.7 | 6.3 | 0.0 | 1.3 | 6,466 | 1.18 | 6.5 | 1.8 | 4.9 |
| `M8_32c` | D1 | 8P-16P-32P-32P | M8 với ảnh 32×32 (rẻ nhất về SPI và MAC) | 68.0 | **52.3** | 30.6 | 8.6 | 0.0 | 2.1 | 16,570 | 0.96 | 16.6 | 1.5 | 2.2 |
| `M8_64g` | D1 | 8P-16P-32P-32P | M8 ảnh xám: màu có cần không? | 52.3 | **43.2** | 7.9 | 1.1 | 0.2 | 0.8 | 20,266 | 3.25 | 20.3 | 5.1 | 5.4 |

Độ chính xác từng lớp trên test (%):

| Biến thể | nền | 1.000 | 2.000 | 5.000 | 10.000 | 20.000 | 50.000 | 100.000 | 200.000 | 500.000 |
|---|---|---|---|---|---|---|---|---|---|---|
| `P5_64c` | 95.9 | 35.9 | 62.9 | 22.6 | 46.9 | 92.6 | 74.9 | 44.1 | 84.0 | 51.9 |
| `D8_64c` | 96.5 | 50.6 | 61.1 | 10.6 | 45.2 | 93.5 | 74.3 | 31.8 | 86.3 | 26.2 |
| `M8_64c` | 96.3 | 55.2 | 48.6 | 9.4 | 31.8 | 92.3 | 70.8 | 22.3 | 83.1 | 50.1 |
| `D8_48c` | 97.2 | 41.7 | 53.2 | 28.2 | 24.2 | 91.1 | 66.4 | 37.5 | 74.1 | 15.4 |
| `M8_48c` | 96.8 | 34.8 | 52.0 | 6.8 | 46.1 | 91.1 | 69.3 | 12.9 | 69.4 | 12.5 |
| `T4_64c` | 95.2 | 36.7 | 16.7 | 2.4 | 5.8 | 86.0 | 83.2 | 37.0 | 60.6 | 42.2 |
| `M8_32c` | 97.2 | 44.8 | 24.6 | 12.1 | 17.5 | 85.1 | 65.5 | 31.8 | 58.0 | 21.1 |
| `M8_64g` | 97.4 | 50.3 | 10.3 | 45.0 | 20.1 | 4.2 | 66.1 | 10.9 | 8.5 | 37.9 |

## Huấn luyện M8_32c

> Ghi bởi `python model/train.py --arch M8 --img 32` – nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 2.2 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 32×32 màu |
| Tham số (sau gộp BN) | 16,570 |
| MAC mỗi lần nhìn | 959,744 |
| Đúng val tốt nhất | **0.680** ở epoch 19 |

Đồ thị: `model/figures/train_M8_32c.png`. Tiếp theo: `python model/quantize.py --run M8_32c`.

## Huấn luyện M8_48c

> Ghi bởi `python model/train.py --arch M8 --img 48` – nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 3.5 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 48×48 màu |
| Tham số (sau gộp BN) | 18,170 |
| MAC mỗi lần nhìn | 2,159,424 |
| Đúng val tốt nhất | **0.727** ở epoch 16 |

Đồ thị: `model/figures/train_M8_48c.png`. Tiếp theo: `python model/quantize.py --run M8_48c`.

## Huấn luyện D8_48c

> Ghi bởi `python model/train.py --arch D8 --img 48` – nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 3.5 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 48×48 màu |
| Tham số (sau gộp BN) | 39,546 |
| MAC mỗi lần nhìn | 2,328,192 |
| Đúng val tốt nhất | **0.736** ở epoch 17 |

Đồ thị: `model/figures/train_D8_48c.png`. Tiếp theo: `python model/quantize.py --run D8_48c`.

## Huấn luyện M8_64c

> Ghi bởi `python model/train.py --arch M8 --img 64` – nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 5.2 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 20,410 |
| MAC mỗi lần nhìn | 3,838,976 |
| Đúng val tốt nhất | **0.770** ở epoch 19 |

Đồ thị: `model/figures/train_M8_64c.png`. Tiếp theo: `python model/quantize.py --run M8_64c`.

## Huấn luyện M8_64g

> Ghi bởi `python model/train.py --arch M8 --img 64 --gray` – nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 5.3 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 xám |
| Tham số (sau gộp BN) | 20,266 |
| MAC mỗi lần nhìn | 3,249,152 |
| Đúng val tốt nhất | **0.523** ở epoch 20 |

Đồ thị: `model/figures/train_M8_64g.png`. Tiếp theo: `python model/quantize.py --run M8_64g`.

## Huấn luyện D8_64c

> Ghi bởi `python model/train.py --arch D8 --img 64` – nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 5.2 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 44,026 |
| MAC mỗi lần nhìn | 4,139,008 |
| Đúng val tốt nhất | **0.799** ở epoch 19 |

Đồ thị: `model/figures/train_D8_64c.png`. Tiếp theo: `python model/quantize.py --run D8_64c`.

## Huấn luyện P5_64c

> Ghi bởi `python model/train.py --arch P5 --img 64` – nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 5.2 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 36,346 |
| MAC mỗi lần nhìn | 4,131,328 |
| Đúng val tốt nhất | **0.792** ở epoch 19 |

Đồ thị: `model/figures/train_P5_64c.png`. Tiếp theo: `python model/quantize.py --run P5_64c`.

## Bộ tìm tờ L8_96g

> Ghi bởi `python model/finder.py train` – 30 epoch, 5.4 phút, seed 2027. Dữ liệu: multi/monhauvd (train/val) + composite.

F1 tâm tờ tốt nhất trên val: **0.838**. Tiếp theo: `python model/finder.py eval --run L8_96g`.

## Chấm bộ tìm tờ L8_96g (tập val)

> Ghi bởi `python model/finder.py eval --run L8_96g --split val`.

| Chỉ số | Giá trị |
|---|---|
| Số ảnh | 324 |
| Tâm tờ P / R / F1 | 0.923 / 0.814 / **0.865** |
| Đếm đúng số tờ | 0.623 |
| Cạnh thật ÷ cạnh ước lượng (trung vị) | 1.31 |

## Chấm bộ tìm tờ L8_96g (tập test)

> Ghi bởi `python model/finder.py eval --run L8_96g --split test`.

| Chỉ số | Giá trị |
|---|---|
| Số ảnh | 3086 |
| Tâm tờ P / R / F1 | 0.336 / 0.382 / **0.357** |
| Đếm đúng số tờ | 0.413 |
| Cạnh thật ÷ cạnh ước lượng (trung vị) | 1.58 |

## Lượng tử hóa bộ tìm tờ L8_96g

> Ghi bởi `python model/finder.py quantize --run L8_96g` – PTQ int8.

F1 tâm tờ trên val: float 0.838, số nguyên 0.833. golden_int khớp từng bit với cách tính PyTorch: có. Tham số ở `model/export_L8_96g/qparams.npz`.

## So sánh kiến trúc – sang_loc

> Ghi bởi `python model/thi_nghiem.py --gop sang_loc_a,sang_loc_b --name sang_loc` (20 epoch mỗi biến thể) lúc 2026-12-13 00:44. Mô hình float; nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102. Ngưỡng "chắc" T = 2.0 (margin logit), bỏ phiếu K/N = 5/7. Xếp theo độ chính xác test.

| Biến thể | Dữ liệu | Tầng | Vai trò | Đúng val % | Đúng **test** % (nguồn khác) | Rủi ro 1 lần nhìn % (test) | Độ phủ % (test) | Đọc sai sau bỏ phiếu % (val) | Đọc được % (val) | Tham số | Triệu MAC | KB int8 | ms @20 MHz, 32 làn | Phút train |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `E8_64c` | D1 | 8P-16P-32P-32-64P | cặp conv ở 8×8 (ý tưởng E2_lite) | 83.5 | **69.5** | 12.1 | 29.9 | 0.0 | 5.3 | 44,026 | 5.02 | 44.0 | 7.8 | 6.3 |
| `M16_64c` | D1 | 16P-32P-64P-64P | rộng 2 lần | 88.3 | **67.1** | 17.9 | 34.2 | 0.2 | 6.0 | 70,762 | 13.58 | 70.8 | 21.2 | 7.5 |
| `P5_64c` | D1 | 8P-16P-32P-32P-64P | 5 lần pool, Linear nhỏ | 79.2 | **65.4** | 18.9 | 23.0 | 0.2 | 4.5 | 36,346 | 4.13 | 36.3 | 6.5 | 5.3 |
| `M12_64c` | D1 | 12P-24P-48P-48P | rộng 1,5 lần | 85.0 | **65.2** | 20.1 | 26.3 | 0.6 | 5.6 | 41,842 | 7.97 | 41.8 | 12.5 | 6.4 |
| `D8_64c` | D1 | 8P-16P-32P-32P-64 | M8 + conv 64 ở 4×4 (ý tưởng B3c) | 79.9 | **62.4** | 26.8 | 24.3 | 0.0 | 4.3 | 44,026 | 4.14 | 44.0 | 6.5 | 5.3 |
| `M8_64c` | D1 | 8P-16P-32P-32P | đề xuất ban đầu (mốc so sánh) | 77.0 | **61.1** | 17.8 | 20.0 | 0.0 | 3.2 | 20,410 | 3.84 | 20.4 | 6.0 | 5.3 |
| `D8_48c` | D1 | 8P-16P-32P-32P-64 | D8 với ảnh 48×48 | 73.6 | **58.3** | 23.4 | 18.7 | 0.2 | 3.2 | 39,546 | 2.33 | 39.5 | 3.6 | 3.5 |
| `B3c_32c` | D1 | 16P-32P-64P-128 | đúng kiến trúc B3c của Class 1 (dùng lại RTL) | 83.1 | **57.4** | 22.5 | 19.9 | 0.2 | 5.3 | 117,930 | 4.00 | 117.9 | 6.3 | 2.7 |
| `M8_48c` | D1 | 8P-16P-32P-32P | M8 với ảnh 48×48 | 72.7 | **55.0** | 37.4 | 13.9 | 0.0 | 2.6 | 18,170 | 2.16 | 18.2 | 3.4 | 3.6 |
| `T4_64c` | D1 | 4P-8P-16P-16P | nhỏ nhất: mạng tí hon còn đủ không? | 60.2 | **52.8** | 22.7 | 6.3 | 0.0 | 1.3 | 6,466 | 1.18 | 6.5 | 1.8 | 4.9 |
| `M8_32c` | D1 | 8P-16P-32P-32P | M8 với ảnh 32×32 (rẻ nhất về SPI và MAC) | 68.0 | **52.3** | 30.6 | 8.6 | 0.0 | 2.1 | 16,570 | 0.96 | 16.6 | 1.5 | 2.2 |
| `M8_64g` | D1 | 8P-16P-32P-32P | M8 ảnh xám: màu có cần không? | 52.3 | **43.2** | 7.9 | 1.1 | 0.2 | 0.8 | 20,266 | 3.25 | 20.3 | 5.1 | 5.4 |

Độ chính xác từng lớp trên test (%):

| Biến thể | nền | 1.000 | 2.000 | 5.000 | 10.000 | 20.000 | 50.000 | 100.000 | 200.000 | 500.000 |
|---|---|---|---|---|---|---|---|---|---|---|
| `E8_64c` | 93.7 | 57.5 | 68.4 | 42.6 | 48.7 | 97.0 | 70.8 | 41.8 | 82.8 | 57.8 |
| `M16_64c` | 94.5 | 57.5 | 65.3 | 14.7 | 29.7 | 95.5 | 88.5 | 64.2 | 85.1 | 37.0 |
| `P5_64c` | 95.9 | 35.9 | 62.9 | 22.6 | 46.9 | 92.6 | 74.9 | 44.1 | 84.0 | 51.9 |
| `M12_64c` | 95.6 | 46.7 | 62.9 | 15.3 | 23.6 | 94.9 | 81.1 | 40.7 | 94.8 | 53.8 |
| `D8_64c` | 96.5 | 50.6 | 61.1 | 10.6 | 45.2 | 93.5 | 74.3 | 31.8 | 86.3 | 26.2 |
| `M8_64c` | 96.3 | 55.2 | 48.6 | 9.4 | 31.8 | 92.3 | 70.8 | 22.3 | 83.1 | 50.1 |
| `D8_48c` | 97.2 | 41.7 | 53.2 | 28.2 | 24.2 | 91.1 | 66.4 | 37.5 | 74.1 | 15.4 |
| `B3c_32c` | 95.4 | 37.6 | 52.0 | 18.2 | 35.0 | 89.9 | 59.0 | 32.4 | 78.4 | 22.8 |
| `M8_48c` | 96.8 | 34.8 | 52.0 | 6.8 | 46.1 | 91.1 | 69.3 | 12.9 | 69.4 | 12.5 |
| `T4_64c` | 95.2 | 36.7 | 16.7 | 2.4 | 5.8 | 86.0 | 83.2 | 37.0 | 60.6 | 42.2 |
| `M8_32c` | 97.2 | 44.8 | 24.6 | 12.1 | 17.5 | 85.1 | 65.5 | 31.8 | 58.0 | 21.1 |
| `M8_64g` | 97.4 | 50.3 | 10.3 | 45.0 | 20.1 | 4.2 | 66.1 | 10.9 | 8.5 | 37.9 |
