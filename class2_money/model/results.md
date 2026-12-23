# Kết quả thí nghiệm – Đọc tiền Việt Nam

## Huấn luyện B3c_32c

> Ghi bởi `python model/huan_luyen/train.py --arch B3c --img 32` – nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 2.6 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 32×32 màu |
| Tham số (sau gộp BN) | 117,930 |
| MAC mỗi lần nhìn | 4,001,792 |
| Đúng val tốt nhất | **0.831** ở epoch 19 |

Đồ thị: `figures/huan_luyen/train_B3c_32c.png`. Tiếp theo: `python model/luong_tu/quantize.py --run B3c_32c`.

## So sánh kiến trúc – sang_loc_b

> Ghi bởi `python model/huan_luyen/thi_nghiem.py --gop sang_loc_b --name sang_loc_b` (20 epoch mỗi biến thể) lúc 2026-12-13 00:44. Mô hình float; nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102. Ngưỡng "chắc" T = 2.0 (margin logit), bỏ phiếu K/N = 5/7. Xếp theo độ chính xác test.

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

> Ghi bởi `python model/huan_luyen/train.py --arch E8 --img 64` – nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 6.1 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 44,026 |
| MAC mỗi lần nhìn | 5,023,744 |
| Đúng val tốt nhất | **0.835** ở epoch 20 |

Đồ thị: `figures/huan_luyen/train_E8_64c.png`. Tiếp theo: `python model/luong_tu/quantize.py --run E8_64c`.

## Huấn luyện M12_64c

> Ghi bởi `python model/huan_luyen/train.py --arch M12 --img 64` – nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 6.3 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 41,842 |
| MAC mỗi lần nhìn | 7,970,304 |
| Đúng val tốt nhất | **0.850** ở epoch 19 |

Đồ thị: `figures/huan_luyen/train_M12_64c.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M12_64c`.

## Huấn luyện M16_64c

> Ghi bởi `python model/huan_luyen/train.py --arch M16 --img 64` – nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 7.4 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 70,762 |
| MAC mỗi lần nhìn | 13,576,192 |
| Đúng val tốt nhất | **0.883** ở epoch 15 |

Đồ thị: `figures/huan_luyen/train_M16_64c.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M16_64c`.

## Huấn luyện T4_64c

> Ghi bởi `python model/huan_luyen/train.py --arch T4 --img 64` – nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 4.8 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 6,466 |
| MAC mỗi lần nhìn | 1,182,208 |
| Đúng val tốt nhất | **0.602** ở epoch 14 |

Đồ thị: `figures/huan_luyen/train_T4_64c.png`. Tiếp theo: `python model/luong_tu/quantize.py --run T4_64c`.

## So sánh kiến trúc – sang_loc_a

> Ghi bởi `python model/huan_luyen/thi_nghiem.py --gop sang_loc_a --name sang_loc_a` (20 epoch mỗi biến thể) lúc 2026-12-13 00:44. Mô hình float; nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102. Ngưỡng "chắc" T = 2.0 (margin logit), bỏ phiếu K/N = 5/7. Xếp theo độ chính xác test.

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

> Ghi bởi `python model/huan_luyen/train.py --arch M8 --img 32` – nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 2.2 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 32×32 màu |
| Tham số (sau gộp BN) | 16,570 |
| MAC mỗi lần nhìn | 959,744 |
| Đúng val tốt nhất | **0.680** ở epoch 19 |

Đồ thị: `figures/huan_luyen/train_M8_32c.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M8_32c`.

## Huấn luyện M8_48c

> Ghi bởi `python model/huan_luyen/train.py --arch M8 --img 48` – nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 3.5 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 48×48 màu |
| Tham số (sau gộp BN) | 18,170 |
| MAC mỗi lần nhìn | 2,159,424 |
| Đúng val tốt nhất | **0.727** ở epoch 16 |

Đồ thị: `figures/huan_luyen/train_M8_48c.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M8_48c`.

## Huấn luyện D8_48c

> Ghi bởi `python model/huan_luyen/train.py --arch D8 --img 48` – nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 3.5 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 48×48 màu |
| Tham số (sau gộp BN) | 39,546 |
| MAC mỗi lần nhìn | 2,328,192 |
| Đúng val tốt nhất | **0.736** ở epoch 17 |

Đồ thị: `figures/huan_luyen/train_D8_48c.png`. Tiếp theo: `python model/luong_tu/quantize.py --run D8_48c`.

## Huấn luyện M8_64c

> Ghi bởi `python model/huan_luyen/train.py --arch M8 --img 64` – nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 5.2 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 20,410 |
| MAC mỗi lần nhìn | 3,838,976 |
| Đúng val tốt nhất | **0.770** ở epoch 19 |

Đồ thị: `figures/huan_luyen/train_M8_64c.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M8_64c`.

## Huấn luyện M8_64g

> Ghi bởi `python model/huan_luyen/train.py --arch M8 --img 64 --gray` – nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 5.3 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 xám |
| Tham số (sau gộp BN) | 20,266 |
| MAC mỗi lần nhìn | 3,249,152 |
| Đúng val tốt nhất | **0.523** ở epoch 20 |

Đồ thị: `figures/huan_luyen/train_M8_64g.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M8_64g`.

## Huấn luyện D8_64c

> Ghi bởi `python model/huan_luyen/train.py --arch D8 --img 64` – nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 5.2 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 44,026 |
| MAC mỗi lần nhìn | 4,139,008 |
| Đúng val tốt nhất | **0.799** ở epoch 19 |

Đồ thị: `figures/huan_luyen/train_D8_64c.png`. Tiếp theo: `python model/luong_tu/quantize.py --run D8_64c`.

## Huấn luyện P5_64c

> Ghi bởi `python model/huan_luyen/train.py --arch P5 --img 64` – nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 5.2 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 36,346 |
| MAC mỗi lần nhìn | 4,131,328 |
| Đúng val tốt nhất | **0.792** ở epoch 19 |

Đồ thị: `figures/huan_luyen/train_P5_64c.png`. Tiếp theo: `python model/luong_tu/quantize.py --run P5_64c`.

## Bộ tìm tờ L8_96g

> Ghi bởi `python model/che_do_2/finder.py train` – 30 epoch, 5.4 phút, seed 2027. Dữ liệu: multi/monhauvd (train/val) + composite.

F1 tâm tờ tốt nhất trên val: **0.838**. Tiếp theo: `python model/che_do_2/finder.py eval --run L8_96g`.

## Chấm bộ tìm tờ L8_96g (tập val)

> Ghi bởi `python model/che_do_2/finder.py eval --run L8_96g --split val`.

| Chỉ số | Giá trị |
|---|---|
| Số ảnh | 324 |
| Tâm tờ P / R / F1 | 0.923 / 0.814 / **0.865** |
| Đếm đúng số tờ | 0.623 |
| Cạnh thật ÷ cạnh ước lượng (trung vị) | 1.31 |

## Chấm bộ tìm tờ L8_96g (tập test)

> Ghi bởi `python model/che_do_2/finder.py eval --run L8_96g --split test`.

| Chỉ số | Giá trị |
|---|---|
| Số ảnh | 3086 |
| Tâm tờ P / R / F1 | 0.336 / 0.382 / **0.357** |
| Đếm đúng số tờ | 0.413 |
| Cạnh thật ÷ cạnh ước lượng (trung vị) | 1.58 |

## Lượng tử hóa bộ tìm tờ L8_96g

> Ghi bởi `python model/che_do_2/finder.py quantize --run L8_96g` – PTQ int8.

F1 tâm tờ trên val: float 0.838, số nguyên 0.833. golden_int khớp từng bit với cách tính PyTorch: có. Tham số ở `model/exports/export_L8_96g/qparams.npz`.

## So sánh kiến trúc – sang_loc

> Ghi bởi `python model/huan_luyen/thi_nghiem.py --gop sang_loc_a,sang_loc_b --name sang_loc` (20 epoch mỗi biến thể) lúc 2026-12-13 00:44. Mô hình float; nguồn pub_anh10010, pub_hoang1910, pub_monhauvd, pub_trongdat102. Ngưỡng "chắc" T = 2.0 (margin logit), bỏ phiếu K/N = 5/7. Xếp theo độ chính xác test.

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

## Huấn luyện E8_64c_ck

> Ghi bởi `python model/huan_luyen/train.py --arch E8 --img 64 --tag ck` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102; 40 epoch, lr 0.002, 23.3 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 44,026 |
| MAC mỗi lần nhìn | 5,023,744 |
| Đúng val tốt nhất | **0.863** ở epoch 35 |

Đồ thị: `figures/huan_luyen/train_E8_64c_ck.png`. Tiếp theo: `python model/luong_tu/quantize.py --run E8_64c_ck`.

## Huấn luyện E8_64c_ck_s2

> Ghi bởi `python model/huan_luyen/train.py --arch E8 --img 64 --tag ck_s2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102; 40 epoch, lr 0.002, 23.0 phút; seed 2028.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 44,026 |
| MAC mỗi lần nhìn | 5,023,744 |
| Đúng val tốt nhất | **0.863** ở epoch 39 |

Đồ thị: `figures/huan_luyen/train_E8_64c_ck_s2.png`. Tiếp theo: `python model/luong_tu/quantize.py --run E8_64c_ck_s2`.

## Lượng tử hóa E8_64c_ck

> Ghi bởi `python model/luong_tu/quantize.py --run E8_64c_ck --wbits 8` – PTQ int8.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 4 | 4 | 8 | -69..102 |
| conv2 | int8 | 4 | 7 | 5 | 6 | -83..123 |
| conv3 | int8 | 5 | 8 | 5 | 8 | -127..127 |
| conv4 | int8 | 5 | 8 | 5 | 8 | -87..90 |
| conv5 | int8 | 5 | 8 | 5 | 8 | -126..91 |
| fc | int8 | 5 | 8 | – | – | -86..92 |

43,864 trọng số, khoảng 44.5 KB (kể cả bias int32). Độ chính xác từng khung tập val: float 0.8633, số nguyên 0.8554 (chênh -0.0079); 96.1% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Huấn luyện E8_64c_ck_q8

> Ghi bởi `python model/huan_luyen/train.py --qat --wbits 8 --from E8_64c_ck` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102; 12 epoch, lr 0.0002, 7.5 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 44,026 |
| MAC mỗi lần nhìn | 5,023,744 |
| Trọng số | int8 |
| Đúng val trước QAT (làm tròn thẳng) | 0.855 |
| Đúng val tốt nhất | **0.867** ở epoch 11 |

Đồ thị: `figures/huan_luyen/train_E8_64c_ck_q8.png`. Tiếp theo: `python model/luong_tu/quantize.py --run E8_64c_ck_q8`.

## Lượng tử hóa E8_64c_ck_q8

> Ghi bởi `python model/luong_tu/quantize.py --run E8_64c_ck_q8` – QAT.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 4 | 4 | 8 | -69..102 |
| conv2 | int8 | 4 | 7 | 5 | 6 | -83..124 |
| conv3 | int8 | 5 | 8 | 5 | 8 | -127..127 |
| conv4 | int8 | 5 | 8 | 5 | 8 | -88..91 |
| conv5 | int8 | 5 | 8 | 5 | 8 | -127..91 |
| fc | int8 | 5 | 8 | – | – | -89..94 |

43,864 trọng số, khoảng 44.5 KB (kể cả bias int32). Độ chính xác từng khung tập val: QAT (làm tròn giả) 0.8668, số nguyên 0.8668 (chênh +0.0000); 100.0% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Huấn luyện E8_64c_ck_w4f8

> Ghi bởi `python model/huan_luyen/train.py --qat --wbits 4 --first-last 8 --from E8_64c_ck` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102; 12 epoch, lr 0.0002, 7.6 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 44,026 |
| MAC mỗi lần nhìn | 5,023,744 |
| Trọng số | int4 (conv1, fc int8) |
| Đúng val trước QAT (làm tròn thẳng) | 0.700 |
| Đúng val tốt nhất | **0.854** ở epoch 12 |

Đồ thị: `figures/huan_luyen/train_E8_64c_ck_w4f8.png`. Tiếp theo: `python model/luong_tu/quantize.py --run E8_64c_ck_w4f8`.

## Lượng tử hóa E8_64c_ck_w4f8

> Ghi bởi `python model/luong_tu/quantize.py --run E8_64c_ck_w4f8` – QAT.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 4 | 4 | 8 | -69..102 |
| conv2 | int4 | 4 | 3 | 5 | 2 | -5..7 |
| conv3 | int4 | 5 | 4 | 5 | 4 | -7..7 |
| conv4 | int4 | 5 | 5 | 5 | 5 | -7..7 |
| conv5 | int4 | 5 | 4 | 5 | 4 | -7..6 |
| fc | int8 | 5 | 8 | – | – | -88..92 |

43,864 trọng số, khoảng 27.8 KB (kể cả bias int32). Độ chính xác từng khung tập val: QAT (làm tròn giả) 0.8539, số nguyên 0.8539 (chênh +0.0000); 100.0% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Chọn ngưỡng E8_64c_ck

> Ghi bởi `python model/danh_gia/chon_nguong.py --run E8_64c_ck --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 1.263, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.007, đọc được 0.249, chưa rõ 0.001, thời gian TB 0.87 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_E8_64c_ck.png`; ngưỡng: `model/exports/export_E8_64c_ck/nguong.json`.

## Chọn ngưỡng E8_64c_ck_q8

> Ghi bởi `python model/danh_gia/chon_nguong.py --run E8_64c_ck_q8 --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 1.000, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.007, đọc được 0.283, chưa rõ 0.001, thời gian TB 0.82 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_E8_64c_ck_q8.png`; ngưỡng: `model/exports/export_E8_64c_ck_q8/nguong.json`.

## Chọn ngưỡng E8_64c_ck_w4f8

> Ghi bởi `python model/danh_gia/chon_nguong.py --run E8_64c_ck_w4f8 --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 0.962, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.008, đọc được 0.263, chưa rõ 0.000, thời gian TB 0.87 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_E8_64c_ck_w4f8.png`; ngưỡng: `model/exports/export_E8_64c_ck_w4f8/nguong.json`.

## Chung kết

> Ghi bởi `python model/huan_luyen/chung_ket.py --only E8_64c,P5_64c,M16_64c` (40 epoch, 2 seed) lúc 2026-12-12 21:47. Mọi số là **golden số nguyên** (= kết quả FPGA). Ngưỡng chọn trên val (`chon_nguong.py`); rủi ro/độ phủ là MỘT lần nhìn trên test ở ngưỡng T đó.

| Biến thể | Dữ liệu | Tầng | Bản số nguyên | Trọng số KB | Triệu MAC | Đúng val % | **Đúng test %** | Rủi ro % | Độ phủ % | Ngưỡng T, K/N | Đọc sai sau bỏ phiếu % (val) | Đọc được % (val) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `E8_64c_ck` | D2 | 8P-16P-32P-32-64P | PTQ int8 | 44.5 | 5.02 | 85.5 | **72.6** | 18.0 | 54.5 | 1.26, 3/5 | 0.7 | 24.9 |
| `E8_64c_ck_q8` | D2 | 8P-16P-32P-32-64P | QAT int8 | 44.5 | 5.02 | 86.7 | **76.2** | 15.9 | 61.0 | 1.00, 3/5 | 0.7 | 28.3 |
| `E8_64c_ck_w4f8` | D2 | 8P-16P-32P-32-64P | QAT int4 (conv1, fc int8) | 27.8 | 5.02 | 85.4 | **74.0** | 18.7 | 57.9 | 0.96, 3/5 | 0.8 | 26.3 |
| `P5_64c_ck_s2` | D2 | 8P-16P-32P-32P-64P | PTQ int8 | 36.8 | 4.13 | 84.0 | **76.3** | 17.1 | 60.2 | 0.92, 3/5 | 1.0 | 25.3 |
| `P5_64c_ck_s2_q8` | D2 | 8P-16P-32P-32P-64P | QAT int8 | 36.8 | 4.13 | 85.4 | **75.7** | 20.9 | 62.8 | 0.71, 3/5 | 0.8 | 28.1 |
| `P5_64c_ck_s2_w4f8` | D2 | 8P-16P-32P-32P-64P | QAT int4 (conv1, fc int8) | 20.1 | 4.13 | 83.6 | **72.7** | 24.4 | 60.8 | 0.60, 3/5 | 0.9 | 27.9 |
| `M16_64c_ck` | D2 | 16P-32P-64P-64P | PTQ int8 | 71.3 | 13.58 | 92.5 | **82.7** | 14.4 | 77.4 | 0.50, 3/5 | 1.0 | 39.6 |
| `M16_64c_ck_q8` | D2 | 16P-32P-64P-64P | QAT int8 | 71.3 | 13.58 | 92.9 | **82.3** | 15.8 | 77.6 | 0.50, 3/5 | 0.8 | 40.4 |
| `M16_64c_ck_w4f8` | D2 | 16P-32P-64P-64P | QAT int4 (conv1, fc int8) | 41.4 | 13.58 | 92.6 | **82.5** | 11.8 | 74.3 | 0.90, 3/5 | 0.6 | 36.9 |

Đúng val (float) theo seed: E8_64c: E8_64c_ck 86.3%, E8_64c_ck_s2 86.3%; P5_64c: P5_64c_ck 84.4%, P5_64c_ck_s2 84.7%; M16_64c: M16_64c_ck 92.2%, M16_64c_ck_s2 92.2%.

## Huấn luyện P5_64c_ck

> Ghi bởi `python model/huan_luyen/train.py --arch P5 --img 64 --tag ck` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102; 40 epoch, lr 0.002, 23.1 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 36,346 |
| MAC mỗi lần nhìn | 4,131,328 |
| Đúng val tốt nhất | **0.844** ở epoch 35 |

Đồ thị: `figures/huan_luyen/train_P5_64c_ck.png`. Tiếp theo: `python model/luong_tu/quantize.py --run P5_64c_ck`.

## Huấn luyện P5_64c_ck_s2

> Ghi bởi `python model/huan_luyen/train.py --arch P5 --img 64 --tag ck_s2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102; 40 epoch, lr 0.002, 22.7 phút; seed 2028.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 36,346 |
| MAC mỗi lần nhìn | 4,131,328 |
| Đúng val tốt nhất | **0.847** ở epoch 39 |

Đồ thị: `figures/huan_luyen/train_P5_64c_ck_s2.png`. Tiếp theo: `python model/luong_tu/quantize.py --run P5_64c_ck_s2`.

## Lượng tử hóa P5_64c_ck_s2

> Ghi bởi `python model/luong_tu/quantize.py --run P5_64c_ck_s2 --wbits 8` – PTQ int8.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 4 | 5 | 7 | -64..72 |
| conv2 | int8 | 5 | 7 | 5 | 7 | -127..96 |
| conv3 | int8 | 5 | 7 | 5 | 7 | -68..106 |
| conv4 | int8 | 5 | 8 | 6 | 7 | -92..121 |
| conv5 | int8 | 6 | 7 | 5 | 8 | -85..79 |
| fc | int8 | 5 | 8 | – | – | -110..114 |

36,184 trọng số, khoảng 36.8 KB (kể cả bias int32). Độ chính xác từng khung tập val: float 0.8475, số nguyên 0.8395 (chênh -0.0079); 96.3% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Huấn luyện P5_64c_ck_s2_q8

> Ghi bởi `python model/huan_luyen/train.py --qat --wbits 8 --from P5_64c_ck_s2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102; 12 epoch, lr 0.0002, 7.6 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 36,346 |
| MAC mỗi lần nhìn | 4,131,328 |
| Trọng số | int8 |
| Đúng val trước QAT (làm tròn thẳng) | 0.840 |
| Đúng val tốt nhất | **0.854** ở epoch 1 |

Đồ thị: `figures/huan_luyen/train_P5_64c_ck_s2_q8.png`. Tiếp theo: `python model/luong_tu/quantize.py --run P5_64c_ck_s2_q8`.

## Lượng tử hóa P5_64c_ck_s2_q8

> Ghi bởi `python model/luong_tu/quantize.py --run P5_64c_ck_s2_q8` – QAT.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 4 | 5 | 7 | -64..72 |
| conv2 | int8 | 5 | 7 | 5 | 7 | -127..96 |
| conv3 | int8 | 5 | 7 | 5 | 7 | -68..106 |
| conv4 | int8 | 5 | 8 | 6 | 7 | -93..121 |
| conv5 | int8 | 6 | 7 | 5 | 8 | -85..79 |
| fc | int8 | 5 | 8 | – | – | -111..114 |

36,184 trọng số, khoảng 36.8 KB (kể cả bias int32). Độ chính xác từng khung tập val: QAT (làm tròn giả) 0.8539, số nguyên 0.8539 (chênh +0.0000); 100.0% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Huấn luyện P5_64c_ck_s2_w4f8

> Ghi bởi `python model/huan_luyen/train.py --qat --wbits 4 --first-last 8 --from P5_64c_ck_s2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102; 12 epoch, lr 0.0002, 7.4 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 36,346 |
| MAC mỗi lần nhìn | 4,131,328 |
| Trọng số | int4 (conv1, fc int8) |
| Đúng val trước QAT (làm tròn thẳng) | 0.661 |
| Đúng val tốt nhất | **0.836** ở epoch 8 |

Đồ thị: `figures/huan_luyen/train_P5_64c_ck_s2_w4f8.png`. Tiếp theo: `python model/luong_tu/quantize.py --run P5_64c_ck_s2_w4f8`.

## Lượng tử hóa P5_64c_ck_s2_w4f8

> Ghi bởi `python model/luong_tu/quantize.py --run P5_64c_ck_s2_w4f8` – QAT.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 4 | 5 | 7 | -64..72 |
| conv2 | int4 | 5 | 3 | 5 | 3 | -7..6 |
| conv3 | int4 | 5 | 4 | 5 | 4 | -7..7 |
| conv4 | int4 | 5 | 4 | 6 | 3 | -6..7 |
| conv5 | int4 | 6 | 4 | 5 | 5 | -7..7 |
| fc | int8 | 5 | 8 | – | – | -111..114 |

36,184 trọng số, khoảng 20.1 KB (kể cả bias int32). Độ chính xác từng khung tập val: QAT (làm tròn giả) 0.8356, số nguyên 0.8356 (chênh +0.0000); 100.0% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Chọn ngưỡng P5_64c_ck_s2

> Ghi bởi `python model/danh_gia/chon_nguong.py --run P5_64c_ck_s2 --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 0.923, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.010, đọc được 0.253, chưa rõ 0.001, thời gian TB 0.85 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_P5_64c_ck_s2.png`; ngưỡng: `model/exports/export_P5_64c_ck_s2/nguong.json`.

## Chọn ngưỡng P5_64c_ck_s2_q8

> Ghi bởi `python model/danh_gia/chon_nguong.py --run P5_64c_ck_s2_q8 --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 0.707, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.008, đọc được 0.281, chưa rõ 0.001, thời gian TB 0.81 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_P5_64c_ck_s2_q8.png`; ngưỡng: `model/exports/export_P5_64c_ck_s2_q8/nguong.json`.

## Chọn ngưỡng P5_64c_ck_s2_w4f8

> Ghi bởi `python model/danh_gia/chon_nguong.py --run P5_64c_ck_s2_w4f8 --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 0.605, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.009, đọc được 0.279, chưa rõ 0.001, thời gian TB 0.83 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_P5_64c_ck_s2_w4f8.png`; ngưỡng: `model/exports/export_P5_64c_ck_s2_w4f8/nguong.json`.

## Huấn luyện M16_64c_ck

> Ghi bởi `python model/huan_luyen/train.py --arch M16 --img 64 --tag ck` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102; 40 epoch, lr 0.002, 32.5 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 70,762 |
| MAC mỗi lần nhìn | 13,576,192 |
| Đúng val tốt nhất | **0.922** ở epoch 38 |

Đồ thị: `figures/huan_luyen/train_M16_64c_ck.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M16_64c_ck`.

## Huấn luyện M16_64c_ck_s2

> Ghi bởi `python model/huan_luyen/train.py --arch M16 --img 64 --tag ck_s2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102; 40 epoch, lr 0.002, 31.4 phút; seed 2028.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 70,762 |
| MAC mỗi lần nhìn | 13,576,192 |
| Đúng val tốt nhất | **0.922** ở epoch 37 |

Đồ thị: `figures/huan_luyen/train_M16_64c_ck_s2.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M16_64c_ck_s2`.

## Lượng tử hóa M16_64c_ck

> Ghi bởi `python model/luong_tu/quantize.py --run M16_64c_ck --wbits 8` – PTQ int8.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 4 | 4 | 8 | -79..98 |
| conv2 | int8 | 4 | 8 | 5 | 7 | -127..127 |
| conv3 | int8 | 5 | 8 | 6 | 7 | -105..89 |
| conv4 | int8 | 6 | 8 | 5 | 9 | -127..127 |
| fc | int8 | 5 | 8 | – | – | -110..104 |

70,576 trọng số, khoảng 71.3 KB (kể cả bias int32). Độ chính xác từng khung tập val: float 0.9222, số nguyên 0.9254 (chênh +0.0032); 98.4% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Huấn luyện M16_64c_ck_q8

> Ghi bởi `python model/huan_luyen/train.py --qat --wbits 8 --from M16_64c_ck` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102; 12 epoch, lr 0.0002, 12.0 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 70,762 |
| MAC mỗi lần nhìn | 13,576,192 |
| Trọng số | int8 |
| Đúng val trước QAT (làm tròn thẳng) | 0.925 |
| Đúng val tốt nhất | **0.929** ở epoch 11 |

Đồ thị: `figures/huan_luyen/train_M16_64c_ck_q8.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M16_64c_ck_q8`.

## Lượng tử hóa M16_64c_ck_q8

> Ghi bởi `python model/luong_tu/quantize.py --run M16_64c_ck_q8` – QAT.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 4 | 4 | 8 | -79..98 |
| conv2 | int8 | 4 | 8 | 5 | 7 | -127..127 |
| conv3 | int8 | 5 | 8 | 6 | 7 | -106..89 |
| conv4 | int8 | 6 | 8 | 5 | 9 | -127..127 |
| fc | int8 | 5 | 8 | – | – | -111..109 |

70,576 trọng số, khoảng 71.3 KB (kể cả bias int32). Độ chính xác từng khung tập val: QAT (làm tròn giả) 0.9287, số nguyên 0.9287 (chênh +0.0000); 100.0% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Huấn luyện M16_64c_ck_w4f8

> Ghi bởi `python model/huan_luyen/train.py --qat --wbits 4 --first-last 8 --from M16_64c_ck` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102; 12 epoch, lr 0.0002, 12.2 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 70,762 |
| MAC mỗi lần nhìn | 13,576,192 |
| Trọng số | int4 (conv1, fc int8) |
| Đúng val trước QAT (làm tròn thẳng) | 0.907 |
| Đúng val tốt nhất | **0.926** ở epoch 12 |

Đồ thị: `figures/huan_luyen/train_M16_64c_ck_w4f8.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M16_64c_ck_w4f8`.

## Lượng tử hóa M16_64c_ck_w4f8

> Ghi bởi `python model/luong_tu/quantize.py --run M16_64c_ck_w4f8` – QAT.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 4 | 4 | 8 | -79..98 |
| conv2 | int4 | 4 | 4 | 5 | 3 | -7..7 |
| conv3 | int4 | 5 | 5 | 6 | 4 | -7..7 |
| conv4 | int4 | 6 | 4 | 5 | 5 | -7..7 |
| fc | int8 | 5 | 8 | – | – | -111..109 |

70,576 trọng số, khoảng 41.4 KB (kể cả bias int32). Độ chính xác từng khung tập val: QAT (làm tròn giả) 0.9262, số nguyên 0.9262 (chênh +0.0000); 100.0% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Chọn ngưỡng M16_64c_ck

> Ghi bởi `python model/danh_gia/chon_nguong.py --run M16_64c_ck --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 0.500, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.010, đọc được 0.396, chưa rõ 0.000, thời gian TB 0.77 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_M16_64c_ck.png`; ngưỡng: `model/exports/export_M16_64c_ck/nguong.json`.

## Chọn ngưỡng M16_64c_ck_q8

> Ghi bởi `python model/danh_gia/chon_nguong.py --run M16_64c_ck_q8 --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 0.500, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.008, đọc được 0.404, chưa rõ 0.000, thời gian TB 0.77 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_M16_64c_ck_q8.png`; ngưỡng: `model/exports/export_M16_64c_ck_q8/nguong.json`.

## Chọn ngưỡng M16_64c_ck_w4f8

> Ghi bởi `python model/danh_gia/chon_nguong.py --run M16_64c_ck_w4f8 --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 0.896, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.006, đọc được 0.369, chưa rõ 0.000, thời gian TB 0.77 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_M16_64c_ck_w4f8.png`; ngưỡng: `model/exports/export_M16_64c_ck_w4f8/nguong.json`.

## Huấn luyện T4_64c_d2

> Ghi bởi `python model/huan_luyen/train.py --arch T4 --img 64 --tag d2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 10.0 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 6,466 |
| MAC mỗi lần nhìn | 1,182,208 |
| Đúng val tốt nhất | **0.634** ở epoch 18 |

Đồ thị: `figures/huan_luyen/train_T4_64c_d2.png`. Tiếp theo: `python model/luong_tu/quantize.py --run T4_64c_d2`.

## So sánh kiến trúc – sang_loc_d2

> Ghi bởi `python model/huan_luyen/thi_nghiem.py --round sang_loc_d2` (20 epoch mỗi biến thể) lúc 2026-12-12 23:51. Mô hình float; nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102. Ngưỡng "chắc" T = 2.0 (margin logit), bỏ phiếu K/N = 5/7. Xếp theo độ chính xác test.

| Biến thể | Dữ liệu | Tầng | Vai trò | Đúng val % | Đúng **test** % (nguồn khác) | Rủi ro 1 lần nhìn % (test) | Độ phủ % (test) | Đọc sai sau bỏ phiếu % (val) | Đọc được % (val) | Tham số | Triệu MAC | KB int8 | ms @20 MHz, 32 làn | Phút train |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `M16_64c_d2` | D2 | 16P-32P-64P-64P | rộng 2 lần | 89.4 | **77.3** | 8.1 | 50.0 | 0.0 | 6.0 | 70,762 | 13.58 | 70.8 | 21.2 | 16.2 |
| `M12_64c_d2` | D2 | 12P-24P-48P-48P | rộng 1,5 lần | 85.6 | **73.5** | 8.3 | 41.2 | 0.0 | 5.0 | 41,842 | 7.97 | 41.8 | 12.5 | 14.1 |
| `E8_64c_d2` | D2 | 8P-16P-32P-32-64P | cặp conv ở 8×8 (ý tưởng E2_lite) | 82.0 | **68.1** | 13.1 | 37.0 | 0.1 | 4.3 | 44,026 | 5.02 | 44.0 | 7.8 | 11.9 |
| `P5_64c_d2` | D2 | 8P-16P-32P-32P-64P | 5 lần pool, Linear nhỏ | 79.6 | **66.5** | 14.8 | 30.1 | 0.1 | 3.3 | 36,346 | 4.13 | 36.3 | 6.5 | 11.1 |
| `D8_64c_d2` | D2 | 8P-16P-32P-32P-64 | M8 + conv 64 ở 4×4 (ý tưởng B3c) | 79.5 | **65.8** | 16.1 | 29.6 | 0.1 | 3.9 | 44,026 | 4.14 | 44.0 | 6.5 | 11.1 |
| `M8_64c_d2` | D2 | 8P-16P-32P-32P | đề xuất ban đầu (mốc so sánh) | 80.4 | **64.7** | 14.2 | 29.8 | 0.0 | 3.8 | 20,410 | 3.84 | 20.4 | 6.0 | 11.2 |
| `B3c_32c_d2` | D2 | 16P-32P-64P-128 | đúng kiến trúc B3c của Class 1 (dùng lại RTL) | 80.7 | **59.3** | 22.8 | 25.4 | 0.0 | 4.2 | 117,930 | 4.00 | 117.9 | 6.3 | 5.2 |
| `T4_64c_d2` | D2 | 4P-8P-16P-16P | nhỏ nhất: mạng tí hon còn đủ không? | 63.4 | **58.3** | 15.1 | 10.9 | 0.0 | 0.6 | 6,466 | 1.18 | 6.5 | 1.8 | 10.1 |
| `M8_48c_d2` | D2 | 8P-16P-32P-32P | M8 với ảnh 48×48 | 73.8 | **58.2** | 17.8 | 21.7 | 0.0 | 2.3 | 18,170 | 2.16 | 18.2 | 3.4 | 7.5 |
| `D8_48c_d2` | D2 | 8P-16P-32P-32P-64 | D8 với ảnh 48×48 | 76.1 | **57.3** | 26.5 | 22.7 | 0.0 | 2.9 | 39,546 | 2.33 | 39.5 | 3.6 | 8.2 |
| `M8_64g_d2` | D2 | 8P-16P-32P-32P | M8 ảnh xám: màu có cần không? | 49.2 | **51.3** | 3.8 | 3.3 | 0.0 | 0.3 | 20,266 | 3.25 | 20.3 | 5.1 | 11.1 |
| `M8_32c_d2` | D2 | 8P-16P-32P-32P | M8 với ảnh 32×32 (rẻ nhất về SPI và MAC) | 65.4 | **50.3** | 18.9 | 13.4 | 0.0 | 1.1 | 16,570 | 0.96 | 16.6 | 1.5 | 4.7 |

Độ chính xác từng lớp trên test (%):

| Biến thể | nền | 1.000 | 2.000 | 5.000 | 10.000 | 20.000 | 50.000 | 100.000 | 200.000 | 500.000 |
|---|---|---|---|---|---|---|---|---|---|---|
| `M16_64c_d2` | 88.4 | 81.2 | 73.9 | 67.1 | 31.8 | 96.1 | 88.2 | 69.6 | 98.0 | 63.0 |
| `M12_64c_d2` | 92.4 | 64.9 | 77.2 | 58.8 | 25.1 | 94.0 | 88.8 | 54.7 | 98.5 | 54.4 |
| `E8_64c_d2` | 93.9 | 52.2 | 62.3 | 37.9 | 60.3 | 96.7 | 85.0 | 32.1 | 93.3 | 31.6 |
| `P5_64c_d2` | 91.6 | 60.8 | 59.9 | 43.5 | 31.8 | 94.6 | 85.5 | 15.2 | 93.0 | 54.4 |
| `D8_64c_d2` | 92.8 | 41.7 | 63.5 | 19.4 | 41.1 | 96.7 | 93.2 | 43.0 | 90.4 | 38.7 |
| `M8_64c_d2` | 86.3 | 47.0 | 52.6 | 33.8 | 21.3 | 96.1 | 89.7 | 47.0 | 94.8 | 49.0 |
| `B3c_32c_d2` | 92.8 | 39.8 | 50.5 | 8.8 | 30.3 | 91.1 | 82.9 | 33.0 | 89.5 | 27.4 |
| `T4_64c_d2` | 90.4 | 46.7 | 21.9 | 24.4 | 35.0 | 92.9 | 76.1 | 29.8 | 87.8 | 31.9 |
| `M8_48c_d2` | 90.7 | 42.8 | 40.7 | 14.4 | 15.7 | 92.3 | 82.3 | 33.0 | 86.3 | 38.2 |
| `D8_48c_d2` | 92.3 | 32.3 | 54.1 | 10.3 | 42.3 | 93.2 | 82.0 | 16.3 | 87.5 | 14.5 |
| `M8_64g_d2` | 97.8 | 70.7 | 6.7 | 76.5 | 53.4 | 12.5 | 66.4 | 10.9 | 11.7 | 35.6 |
| `M8_32c_d2` | 92.6 | 17.1 | 29.8 | 17.4 | 9.6 | 88.4 | 82.3 | 20.1 | 74.1 | 13.1 |

## Huấn luyện M8_32c_d2

> Ghi bởi `python model/huan_luyen/train.py --arch M8 --img 32 --tag d2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 4.6 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 32×32 màu |
| Tham số (sau gộp BN) | 16,570 |
| MAC mỗi lần nhìn | 959,744 |
| Đúng val tốt nhất | **0.654** ở epoch 18 |

Đồ thị: `figures/huan_luyen/train_M8_32c_d2.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M8_32c_d2`.

## Huấn luyện M8_48c_d2

> Ghi bởi `python model/huan_luyen/train.py --arch M8 --img 48 --tag d2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 7.4 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 48×48 màu |
| Tham số (sau gộp BN) | 18,170 |
| MAC mỗi lần nhìn | 2,159,424 |
| Đúng val tốt nhất | **0.738** ở epoch 18 |

Đồ thị: `figures/huan_luyen/train_M8_48c_d2.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M8_48c_d2`.

## Huấn luyện D8_48c_d2

> Ghi bởi `python model/huan_luyen/train.py --arch D8 --img 48 --tag d2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 8.1 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 48×48 màu |
| Tham số (sau gộp BN) | 39,546 |
| MAC mỗi lần nhìn | 2,328,192 |
| Đúng val tốt nhất | **0.761** ở epoch 18 |

Đồ thị: `figures/huan_luyen/train_D8_48c_d2.png`. Tiếp theo: `python model/luong_tu/quantize.py --run D8_48c_d2`.

## Huấn luyện M8_64c_d2

> Ghi bởi `python model/huan_luyen/train.py --arch M8 --img 64 --tag d2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 11.0 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 20,410 |
| MAC mỗi lần nhìn | 3,838,976 |
| Đúng val tốt nhất | **0.804** ở epoch 17 |

Đồ thị: `figures/huan_luyen/train_M8_64c_d2.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M8_64c_d2`.

## Huấn luyện M8_64g_d2

> Ghi bởi `python model/huan_luyen/train.py --arch M8 --img 64 --gray --tag d2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 11.0 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 xám |
| Tham số (sau gộp BN) | 20,266 |
| MAC mỗi lần nhìn | 3,249,152 |
| Đúng val tốt nhất | **0.492** ở epoch 19 |

Đồ thị: `figures/huan_luyen/train_M8_64g_d2.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M8_64g_d2`.

## Huấn luyện D8_64c_d2

> Ghi bởi `python model/huan_luyen/train.py --arch D8 --img 64 --tag d2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 11.0 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 44,026 |
| MAC mỗi lần nhìn | 4,139,008 |
| Đúng val tốt nhất | **0.795** ở epoch 20 |

Đồ thị: `figures/huan_luyen/train_D8_64c_d2.png`. Tiếp theo: `python model/luong_tu/quantize.py --run D8_64c_d2`.

## Huấn luyện P5_64c_d2

> Ghi bởi `python model/huan_luyen/train.py --arch P5 --img 64 --tag d2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 11.0 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 36,346 |
| MAC mỗi lần nhìn | 4,131,328 |
| Đúng val tốt nhất | **0.796** ở epoch 19 |

Đồ thị: `figures/huan_luyen/train_P5_64c_d2.png`. Tiếp theo: `python model/luong_tu/quantize.py --run P5_64c_d2`.

## Huấn luyện B3c_32c_d2

> Ghi bởi `python model/huan_luyen/train.py --arch B3c --img 32 --tag d2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 5.1 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 32×32 màu |
| Tham số (sau gộp BN) | 117,930 |
| MAC mỗi lần nhìn | 4,001,792 |
| Đúng val tốt nhất | **0.807** ở epoch 20 |

Đồ thị: `figures/huan_luyen/train_B3c_32c_d2.png`. Tiếp theo: `python model/luong_tu/quantize.py --run B3c_32c_d2`.

## Huấn luyện E8_64c_d2

> Ghi bởi `python model/huan_luyen/train.py --arch E8 --img 64 --tag d2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 11.7 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 44,026 |
| MAC mỗi lần nhìn | 5,023,744 |
| Đúng val tốt nhất | **0.820** ở epoch 18 |

Đồ thị: `figures/huan_luyen/train_E8_64c_d2.png`. Tiếp theo: `python model/luong_tu/quantize.py --run E8_64c_d2`.

## Huấn luyện M12_64c_d2

> Ghi bởi `python model/huan_luyen/train.py --arch M12 --img 64 --tag d2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 13.9 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 41,842 |
| MAC mỗi lần nhìn | 7,970,304 |
| Đúng val tốt nhất | **0.856** ở epoch 19 |

Đồ thị: `figures/huan_luyen/train_M12_64c_d2.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M12_64c_d2`.

## Huấn luyện M16_64c_d2

> Ghi bởi `python model/huan_luyen/train.py --arch M16 --img 64 --tag d2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102; 20 epoch, lr 0.002, 16.0 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 70,762 |
| MAC mỗi lần nhìn | 13,576,192 |
| Đúng val tốt nhất | **0.894** ở epoch 20 |

Đồ thị: `figures/huan_luyen/train_M16_64c_d2.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M16_64c_d2`.

## Đối chiếu dữ liệu D1 → D2

> Ghi bởi `python model/huan_luyen/thi_nghiem.py --doi-chieu sang_loc,sang_loc_d2`. Cùng biến thể, cùng số epoch, cùng seed, cùng tăng cường; chỉ khác dữ liệu. **D1** = 4 bộ công khai GitHub (12/12/2026); test = hoang1910; **D2** = D1 + Roboflow BlindTrix v2, bỏ ảnh train/val trùng ảnh test (13/12/2026); test = hoang1910. Val khác nhau giữa 2 phiên bản (D2 có thêm val của BlindTrix) nên so val chỉ để tham khảo; test giống hệt nhau (hoang1910) nên **cột test so trực tiếp được**.

| Biến thể | Triệu MAC | Đúng test % (D1) | Đúng test % (D2) | Thay đổi (điểm) | Rủi ro % (D1) | Rủi ro % (D2) | Đúng val % (D1) | Đúng val % (D2) | Hạng (D1 → D2) |
|---|---|---|---|---|---|---|---|---|---|
| `M16_64c` | 13.58 | 67.1 | **77.3** | +10.2 | 17.9 | 8.1 | 88.3 | 89.4 | 2 → 1 |
| `M12_64c` | 7.97 | 65.2 | **73.5** | +8.3 | 20.1 | 8.3 | 85.0 | 85.6 | 4 → 2 |
| `E8_64c` | 5.02 | 69.5 | **68.1** | -1.4 | 12.1 | 13.1 | 83.5 | 82.0 | 1 → 3 |
| `P5_64c` | 4.13 | 65.4 | **66.5** | +1.1 | 18.9 | 14.8 | 79.2 | 79.6 | 3 → 4 |
| `D8_64c` | 4.14 | 62.4 | **65.8** | +3.4 | 26.8 | 16.1 | 79.9 | 79.5 | 5 → 5 |
| `M8_64c` | 3.84 | 61.1 | **64.7** | +3.6 | 17.8 | 14.2 | 77.0 | 80.4 | 6 → 6 |
| `B3c_32c` | 4.00 | 57.4 | **59.3** | +1.9 | 22.5 | 22.8 | 83.1 | 80.7 | 8 → 7 |
| `T4_64c` | 1.18 | 52.8 | **58.3** | +5.5 | 22.7 | 15.1 | 60.2 | 63.4 | 10 → 8 |
| `M8_48c` | 2.16 | 55.0 | **58.2** | +3.2 | 37.4 | 17.8 | 72.7 | 73.8 | 9 → 9 |
| `D8_48c` | 2.33 | 58.3 | **57.3** | -1.0 | 23.4 | 26.5 | 73.6 | 76.1 | 7 → 10 |
| `M8_64g` | 3.25 | 43.2 | **51.3** | +8.1 | 7.9 | 3.8 | 52.3 | 49.2 | 12 → 11 |
| `M8_32c` | 0.96 | 52.3 | **50.3** | -2.0 | 30.6 | 18.9 | 68.0 | 65.4 | 11 → 12 |

## Huấn luyện M16_64c_ck3

> Ghi bởi `python model/huan_luyen/train.py --arch M16 --img 64 --tag ck3` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102, single; 40 epoch, lr 0.002, 483.6 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 70,762 |
| MAC mỗi lần nhìn | 13,576,192 |
| Đúng val tốt nhất | **0.767** ở epoch 38 |

Đồ thị: `figures/huan_luyen/train_M16_64c_ck3.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M16_64c_ck3`.

## Huấn luyện M16_64c_ck3_s2

> Ghi bởi `python model/huan_luyen/train.py --arch M16 --img 64 --tag ck3_s2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102, single; 40 epoch, lr 0.002, 64.7 phút; seed 2028.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 70,762 |
| MAC mỗi lần nhìn | 13,576,192 |
| Đúng val tốt nhất | **0.777** ở epoch 36 |

Đồ thị: `figures/huan_luyen/train_M16_64c_ck3_s2.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M16_64c_ck3_s2`.

## Lượng tử hóa M16_64c_ck3_s2

> Ghi bởi `python model/luong_tu/quantize.py --run M16_64c_ck3_s2 --wbits 8` – PTQ int8.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 4 | 5 | 7 | -93..106 |
| conv2 | int8 | 5 | 7 | 5 | 7 | -82..70 |
| conv3 | int8 | 5 | 8 | 6 | 7 | -127..127 |
| conv4 | int8 | 6 | 8 | 6 | 8 | -119..127 |
| fc | int8 | 6 | 7 | – | – | -72..84 |

70,576 trọng số, khoảng 71.3 KB (kể cả bias int32). Độ chính xác từng khung tập val: float 0.7771, số nguyên 0.7773 (chênh +0.0002); 95.0% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Huấn luyện M16_64c_ck3_s2_q8

> Ghi bởi `python model/huan_luyen/train.py --qat --wbits 8 --from M16_64c_ck3_s2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102, single; 12 epoch, lr 0.0002, 22.5 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 70,762 |
| MAC mỗi lần nhìn | 13,576,192 |
| Trọng số | int8 |
| Đúng val trước QAT (làm tròn thẳng) | 0.777 |
| Đúng val tốt nhất | **0.781** ở epoch 8 |

Đồ thị: `figures/huan_luyen/train_M16_64c_ck3_s2_q8.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M16_64c_ck3_s2_q8`.

## Lượng tử hóa M16_64c_ck3_s2_q8

> Ghi bởi `python model/luong_tu/quantize.py --run M16_64c_ck3_s2_q8` – QAT.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 4 | 5 | 7 | -93..106 |
| conv2 | int8 | 5 | 7 | 5 | 7 | -83..71 |
| conv3 | int8 | 5 | 8 | 6 | 7 | -127..127 |
| conv4 | int8 | 6 | 8 | 6 | 8 | -119..127 |
| fc | int8 | 6 | 7 | – | – | -73..84 |

70,576 trọng số, khoảng 71.3 KB (kể cả bias int32). Độ chính xác từng khung tập val: QAT (làm tròn giả) 0.7813, số nguyên 0.7813 (chênh +0.0000); 100.0% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Huấn luyện M16_64c_ck3_s2_w4f8

> Ghi bởi `python model/huan_luyen/train.py --qat --wbits 4 --first-last 8 --from M16_64c_ck3_s2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102, single; 12 epoch, lr 0.0002, 23.4 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 70,762 |
| MAC mỗi lần nhìn | 13,576,192 |
| Trọng số | int4 (conv1, fc int8) |
| Đúng val trước QAT (làm tròn thẳng) | 0.636 |
| Đúng val tốt nhất | **0.775** ở epoch 9 |

Đồ thị: `figures/huan_luyen/train_M16_64c_ck3_s2_w4f8.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M16_64c_ck3_s2_w4f8`.

## Lượng tử hóa M16_64c_ck3_s2_w4f8

> Ghi bởi `python model/luong_tu/quantize.py --run M16_64c_ck3_s2_w4f8` – QAT.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 4 | 5 | 7 | -93..106 |
| conv2 | int4 | 5 | 4 | 5 | 4 | -7..7 |
| conv3 | int4 | 5 | 4 | 6 | 3 | -7..7 |
| conv4 | int4 | 6 | 4 | 6 | 4 | -7..7 |
| fc | int8 | 6 | 7 | – | – | -73..84 |

70,576 trọng số, khoảng 41.4 KB (kể cả bias int32). Độ chính xác từng khung tập val: QAT (làm tròn giả) 0.7747, số nguyên 0.7747 (chênh +0.0000); 100.0% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Chọn ngưỡng M16_64c_ck3_s2

> Ghi bởi `python model/danh_gia/chon_nguong.py --run M16_64c_ck3_s2 --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 1.233, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.008, đọc được 0.327, chưa rõ 0.001, thời gian TB 0.84 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_M16_64c_ck3_s2.png`; ngưỡng: `model/exports/export_M16_64c_ck3_s2/nguong.json`.

## Chọn ngưỡng M16_64c_ck3_s2_q8

> Ghi bởi `python model/danh_gia/chon_nguong.py --run M16_64c_ck3_s2_q8 --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 1.325, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.009, đọc được 0.332, chưa rõ 0.001, thời gian TB 0.86 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_M16_64c_ck3_s2_q8.png`; ngưỡng: `model/exports/export_M16_64c_ck3_s2_q8/nguong.json`.

## Chọn ngưỡng M16_64c_ck3_s2_w4f8

> Ghi bởi `python model/danh_gia/chon_nguong.py --run M16_64c_ck3_s2_w4f8 --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 1.455, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.008, đọc được 0.311, chưa rõ 0.001, thời gian TB 0.89 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_M16_64c_ck3_s2_w4f8.png`; ngưỡng: `model/exports/export_M16_64c_ck3_s2_w4f8/nguong.json`.

## Chung kết D3

> Ghi bởi `python model/huan_luyen/chung_ket.py --only M16_64c,E8_64c` (40 epoch, 2 seed) lúc 2026-12-13 20:15. Mọi số là **golden số nguyên** (= kết quả FPGA). Ngưỡng chọn trên val (`chon_nguong.py`); rủi ro/độ phủ là MỘT lần nhìn trên test ở ngưỡng T đó.

| Biến thể | Dữ liệu | Tầng | Bản số nguyên | Trọng số KB | Triệu MAC | Đúng val % | **Đúng test %** | Rủi ro % | Độ phủ % | Ngưỡng T, K/N | Đọc sai sau bỏ phiếu % (val) | Đọc được % (val) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `M16_64c_ck3_s2` | D3 | 16P-32P-64P-64P | PTQ int8 | 71.3 | 13.58 | 77.7 | **46.7** | 33.5 | 35.1 | 1.23, 3/5 | 0.8 | 32.7 |
| `M16_64c_ck3_s2_q8` | D3 | 16P-32P-64P-64P | QAT int8 | 71.3 | 13.58 | 78.1 | **46.3** | 38.9 | 34.7 | 1.32, 3/5 | 0.9 | 33.2 |
| `M16_64c_ck3_s2_w4f8` | D3 | 16P-32P-64P-64P | QAT int4 (conv1, fc int8) | 41.4 | 13.58 | 77.5 | **46.0** | 36.1 | 32.1 | 1.46, 3/5 | 0.8 | 31.1 |
| `E8_64c_ck3` | D3 | 8P-16P-32P-32-64P | PTQ int8 | 44.5 | 5.02 | 70.4 | **40.4** | 26.1 | 23.7 | 1.40, 3/5 | 0.8 | 25.2 |
| `E8_64c_ck3_q8` | D3 | 8P-16P-32P-32-64P | QAT int8 | 44.5 | 5.02 | 70.8 | **39.6** | 23.9 | 23.4 | 1.45, 3/5 | 0.9 | 25.1 |
| `E8_64c_ck3_w4f8` | D3 | 8P-16P-32P-32-64P | QAT int4 (conv1, fc int8) | 27.8 | 5.02 | 69.7 | **35.4** | 23.1 | 18.9 | 1.61, 3/5 | 0.7 | 22.6 |

Đúng val (float) theo seed: M16_64c: M16_64c_ck3 76.7%, M16_64c_ck3_s2 77.7%; E8_64c: E8_64c_ck3 70.2%, E8_64c_ck3_s2 69.4%.

**Theo từng nguồn test** (cùng ngưỡng T; số khung: pub_hoang1910 3939, single 20140):

| Biến thể | Bản số nguyên | pub_hoang1910: đúng % | pub_hoang1910: rủi ro % | pub_hoang1910: độ phủ % | single: đúng % | single: rủi ro % | single: độ phủ % |
|---|---|---|---|---|---|---|---|
| `M16_64c_ck3_s2` | PTQ int8 | **86.5** | 6.1 | 77.3 | **38.9** | 41.0 | 28.3 |
| `M16_64c_ck3_s2_q8` | QAT int8 | **85.6** | 6.5 | 75.9 | **38.6** | 46.9 | 28.1 |
| `M16_64c_ck3_s2_w4f8` | QAT int4 (conv1, fc int8) | **85.3** | 5.7 | 73.4 | **38.3** | 44.4 | 25.5 |
| `E8_64c_ck3` | PTQ int8 | **81.4** | 9.9 | 63.6 | **32.4** | 33.2 | 17.3 |
| `E8_64c_ck3_q8` | QAT int8 | **81.3** | 8.7 | 64.6 | **31.4** | 30.9 | 16.9 |
| `E8_64c_ck3_w4f8` | QAT int4 (conv1, fc int8) | **75.5** | 14.2 | 54.2 | **27.6** | 28.0 | 13.3 |

## Huấn luyện E8_64c_ck3

> Ghi bởi `python model/huan_luyen/train.py --arch E8 --img 64 --tag ck3` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102, single; 40 epoch, lr 0.002, 43.8 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 44,026 |
| MAC mỗi lần nhìn | 5,023,744 |
| Đúng val tốt nhất | **0.702** ở epoch 39 |

Đồ thị: `figures/huan_luyen/train_E8_64c_ck3.png`. Tiếp theo: `python model/luong_tu/quantize.py --run E8_64c_ck3`.

## Huấn luyện E8_64c_ck3_s2

> Ghi bởi `python model/huan_luyen/train.py --arch E8 --img 64 --tag ck3_s2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102, single; 40 epoch, lr 0.002, 44.7 phút; seed 2028.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 44,026 |
| MAC mỗi lần nhìn | 5,023,744 |
| Đúng val tốt nhất | **0.694** ở epoch 24 |

Đồ thị: `figures/huan_luyen/train_E8_64c_ck3_s2.png`. Tiếp theo: `python model/luong_tu/quantize.py --run E8_64c_ck3_s2`.

## Lượng tử hóa E8_64c_ck3

> Ghi bởi `python model/luong_tu/quantize.py --run E8_64c_ck3 --wbits 8` – PTQ int8.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 4 | 4 | 8 | -69..65 |
| conv2 | int8 | 4 | 7 | 5 | 6 | -91..67 |
| conv3 | int8 | 5 | 7 | 5 | 7 | -107..92 |
| conv4 | int8 | 5 | 8 | 5 | 8 | -127..127 |
| conv5 | int8 | 5 | 8 | 6 | 7 | -118..96 |
| fc | int8 | 6 | 8 | – | – | -127..127 |

43,864 trọng số, khoảng 44.5 KB (kể cả bias int32). Độ chính xác từng khung tập val: float 0.7020, số nguyên 0.7038 (chênh +0.0018); 92.2% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Huấn luyện E8_64c_ck3_q8

> Ghi bởi `python model/huan_luyen/train.py --qat --wbits 8 --from E8_64c_ck3` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102, single; 12 epoch, lr 0.0002, 14.6 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 44,026 |
| MAC mỗi lần nhìn | 5,023,744 |
| Trọng số | int8 |
| Đúng val trước QAT (làm tròn thẳng) | 0.704 |
| Đúng val tốt nhất | **0.708** ở epoch 8 |

Đồ thị: `figures/huan_luyen/train_E8_64c_ck3_q8.png`. Tiếp theo: `python model/luong_tu/quantize.py --run E8_64c_ck3_q8`.

## Lượng tử hóa E8_64c_ck3_q8

> Ghi bởi `python model/luong_tu/quantize.py --run E8_64c_ck3_q8` – QAT.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 4 | 4 | 8 | -69..65 |
| conv2 | int8 | 4 | 7 | 5 | 6 | -91..67 |
| conv3 | int8 | 5 | 7 | 5 | 7 | -107..92 |
| conv4 | int8 | 5 | 8 | 5 | 8 | -127..127 |
| conv5 | int8 | 5 | 8 | 6 | 7 | -118..97 |
| fc | int8 | 6 | 8 | – | – | -127..127 |

43,864 trọng số, khoảng 44.5 KB (kể cả bias int32). Độ chính xác từng khung tập val: QAT (làm tròn giả) 0.7081, số nguyên 0.7081 (chênh +0.0000); 100.0% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Huấn luyện E8_64c_ck3_w4f8

> Ghi bởi `python model/huan_luyen/train.py --qat --wbits 4 --first-last 8 --from E8_64c_ck3` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102, single; 12 epoch, lr 0.0002, 14.8 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 44,026 |
| MAC mỗi lần nhìn | 5,023,744 |
| Trọng số | int4 (conv1, fc int8) |
| Đúng val trước QAT (làm tròn thẳng) | 0.662 |
| Đúng val tốt nhất | **0.697** ở epoch 10 |

Đồ thị: `figures/huan_luyen/train_E8_64c_ck3_w4f8.png`. Tiếp theo: `python model/luong_tu/quantize.py --run E8_64c_ck3_w4f8`.

## Lượng tử hóa E8_64c_ck3_w4f8

> Ghi bởi `python model/luong_tu/quantize.py --run E8_64c_ck3_w4f8` – QAT.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 4 | 4 | 8 | -69..65 |
| conv2 | int4 | 4 | 4 | 5 | 3 | -7..7 |
| conv3 | int4 | 5 | 4 | 5 | 4 | -7..7 |
| conv4 | int4 | 5 | 4 | 5 | 4 | -7..7 |
| conv5 | int4 | 5 | 4 | 6 | 3 | -7..6 |
| fc | int8 | 6 | 8 | – | – | -127..127 |

43,864 trọng số, khoảng 27.8 KB (kể cả bias int32). Độ chính xác từng khung tập val: QAT (làm tròn giả) 0.6973, số nguyên 0.6973 (chênh +0.0000); 100.0% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Chọn ngưỡng E8_64c_ck3

> Ghi bởi `python model/danh_gia/chon_nguong.py --run E8_64c_ck3 --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 1.402, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.008, đọc được 0.252, chưa rõ 0.003, thời gian TB 1.08 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_E8_64c_ck3.png`; ngưỡng: `model/exports/export_E8_64c_ck3/nguong.json`.

## Chọn ngưỡng E8_64c_ck3_q8

> Ghi bởi `python model/danh_gia/chon_nguong.py --run E8_64c_ck3_q8 --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 1.451, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.009, đọc được 0.251, chưa rõ 0.003, thời gian TB 1.10 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_E8_64c_ck3_q8.png`; ngưỡng: `model/exports/export_E8_64c_ck3_q8/nguong.json`.

## Chọn ngưỡng E8_64c_ck3_w4f8

> Ghi bởi `python model/danh_gia/chon_nguong.py --run E8_64c_ck3_w4f8 --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 1.615, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.007, đọc được 0.226, chưa rõ 0.003, thời gian TB 1.25 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_E8_64c_ck3_w4f8.png`; ngưỡng: `model/exports/export_E8_64c_ck3_w4f8/nguong.json`.

## Bộ tìm tờ L8_96g_tq

> Ghi bởi `python model/che_do_2/finder.py train` – 30 epoch, 22.3 phút, seed 2027. Dữ liệu: multi/monhauvd (train/val) + composite.

F1 tâm tờ tốt nhất trên val: **0.663**. Tiếp theo: `python model/che_do_2/finder.py eval --run L8_96g_tq`.

## Huấn luyện M16_64c_cat

> Ghi bởi `python model/huan_luyen/train.py --arch M16 --img 64 --tag cat` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102, cat/single; 40 epoch, lr 0.002, 218.5 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 70,762 |
| MAC mỗi lần nhìn | 13,576,192 |
| Đúng val tốt nhất | **0.882** ở epoch 37 |

Đồ thị: `figures/huan_luyen/train_M16_64c_cat.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M16_64c_cat`.

## Huấn luyện M16_64c_cat_s2

> Ghi bởi `python model/huan_luyen/train.py --arch M16 --img 64 --tag cat_s2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102, cat/single; 40 epoch, lr 0.002, 63.2 phút; seed 2028.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 70,762 |
| MAC mỗi lần nhìn | 13,576,192 |
| Đúng val tốt nhất | **0.876** ở epoch 36 |

Đồ thị: `figures/huan_luyen/train_M16_64c_cat_s2.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M16_64c_cat_s2`.

## Lượng tử hóa M16_64c_cat

> Ghi bởi `python model/luong_tu/quantize.py --run M16_64c_cat --wbits 8` – PTQ int8.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 4 | 4 | 8 | -80..106 |
| conv2 | int8 | 4 | 8 | 5 | 7 | -127..127 |
| conv3 | int8 | 5 | 8 | 6 | 7 | -127..111 |
| conv4 | int8 | 6 | 8 | 5 | 9 | -127..127 |
| fc | int8 | 5 | 7 | – | – | -64..99 |

70,576 trọng số, khoảng 71.3 KB (kể cả bias int32). Độ chính xác từng khung tập val: float 0.8822, số nguyên 0.8775 (chênh -0.0047); 96.3% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Huấn luyện M16_64c_cat_q8

> Ghi bởi `python model/huan_luyen/train.py --qat --wbits 8 --from M16_64c_cat` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102, cat/single; 12 epoch, lr 0.0002, 20.1 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 70,762 |
| MAC mỗi lần nhìn | 13,576,192 |
| Trọng số | int8 |
| Đúng val trước QAT (làm tròn thẳng) | 0.877 |
| Đúng val tốt nhất | **0.882** ở epoch 8 |

Đồ thị: `figures/huan_luyen/train_M16_64c_cat_q8.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M16_64c_cat_q8`.

## Lượng tử hóa M16_64c_cat_q8

> Ghi bởi `python model/luong_tu/quantize.py --run M16_64c_cat_q8` – QAT.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 4 | 4 | 8 | -80..106 |
| conv2 | int8 | 4 | 8 | 5 | 7 | -127..127 |
| conv3 | int8 | 5 | 8 | 6 | 7 | -127..111 |
| conv4 | int8 | 6 | 8 | 5 | 9 | -127..127 |
| fc | int8 | 5 | 7 | – | – | -64..100 |

70,576 trọng số, khoảng 71.3 KB (kể cả bias int32). Độ chính xác từng khung tập val: QAT (làm tròn giả) 0.8817, số nguyên 0.8817 (chênh +0.0000); 100.0% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Huấn luyện M16_64c_cat_w4f8

> Ghi bởi `python model/huan_luyen/train.py --qat --wbits 4 --first-last 8 --from M16_64c_cat` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102, cat/single; 12 epoch, lr 0.0002, 20.7 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 70,762 |
| MAC mỗi lần nhìn | 13,576,192 |
| Trọng số | int4 (conv1, fc int8) |
| Đúng val trước QAT (làm tròn thẳng) | 0.841 |
| Đúng val tốt nhất | **0.874** ở epoch 12 |

Đồ thị: `figures/huan_luyen/train_M16_64c_cat_w4f8.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M16_64c_cat_w4f8`.

## Lượng tử hóa M16_64c_cat_w4f8

> Ghi bởi `python model/luong_tu/quantize.py --run M16_64c_cat_w4f8` – QAT.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 4 | 4 | 8 | -80..106 |
| conv2 | int4 | 4 | 4 | 5 | 3 | -7..7 |
| conv3 | int4 | 5 | 4 | 6 | 3 | -7..7 |
| conv4 | int4 | 6 | 4 | 5 | 5 | -7..7 |
| fc | int8 | 5 | 7 | – | – | -64..100 |

70,576 trọng số, khoảng 41.4 KB (kể cả bias int32). Độ chính xác từng khung tập val: QAT (làm tròn giả) 0.8739, số nguyên 0.8739 (chênh +0.0000); 100.0% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Chọn ngưỡng M16_64c_cat

> Ghi bởi `python model/danh_gia/chon_nguong.py --run M16_64c_cat --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 1.228, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.008, đọc được 0.362, chưa rõ 0.001, thời gian TB 0.80 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_M16_64c_cat.png`; ngưỡng: `model/exports/export_M16_64c_cat/nguong.json`.

## Chọn ngưỡng M16_64c_cat_q8

> Ghi bởi `python model/danh_gia/chon_nguong.py --run M16_64c_cat_q8 --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 0.916, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.010, đọc được 0.383, chưa rõ 0.000, thời gian TB 0.79 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_M16_64c_cat_q8.png`; ngưỡng: `model/exports/export_M16_64c_cat_q8/nguong.json`.

## Chọn ngưỡng M16_64c_cat_w4f8

> Ghi bởi `python model/danh_gia/chon_nguong.py --run M16_64c_cat_w4f8 --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 1.000, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.009, đọc được 0.373, chưa rõ 0.000, thời gian TB 0.80 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_M16_64c_cat_w4f8.png`; ngưỡng: `model/exports/export_M16_64c_cat_w4f8/nguong.json`.

## Chung kết D4

> Ghi bởi `python model/huan_luyen/chung_ket.py --only M16_64c,E8_64c` (40 epoch, 2 seed) lúc 2026-12-14 20:19. Mọi số là **golden số nguyên** (= kết quả FPGA). Ngưỡng chọn trên val (`chon_nguong.py`); rủi ro/độ phủ là MỘT lần nhìn trên test ở ngưỡng T đó.

| Biến thể | Dữ liệu | Tầng | Bản số nguyên | Trọng số KB | Triệu MAC | Đúng val % | **Đúng test %** | Rủi ro % | Độ phủ % | Ngưỡng T, K/N | Đọc sai sau bỏ phiếu % (val) | Đọc được % (val) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `M16_64c_cat` | D4 | 16P-32P-64P-64P | PTQ int8 | 71.3 | 13.58 | 87.7 | **51.8** | 31.3 | 40.4 | 1.23, 3/5 | 0.8 | 36.2 |
| `M16_64c_cat_q8` | D4 | 16P-32P-64P-64P | QAT int8 | 71.3 | 13.58 | 88.2 | **51.9** | 31.1 | 42.5 | 0.92, 3/5 | 1.0 | 38.3 |
| `M16_64c_cat_w4f8` | D4 | 16P-32P-64P-64P | QAT int4 (conv1, fc int8) | 41.4 | 13.58 | 87.4 | **50.3** | 33.1 | 41.8 | 1.00, 3/5 | 0.9 | 37.3 |
| `E8_64c_cat_s2` | D4 | 8P-16P-32P-32-64P | PTQ int8 | 44.5 | 5.02 | 83.0 | **48.8** | 24.2 | 34.0 | 1.14, 3/5 | 0.9 | 27.4 |
| `E8_64c_cat_s2_q8` | D4 | 8P-16P-32P-32-64P | QAT int8 | 44.5 | 5.02 | 82.4 | **49.0** | 26.1 | 35.0 | 1.20, 3/5 | 0.9 | 27.9 |
| `E8_64c_cat_s2_w4f8` | D4 | 8P-16P-32P-32-64P | QAT int4 (conv1, fc int8) | 27.8 | 5.02 | 80.4 | **48.3** | 24.0 | 33.2 | 1.29, 3/5 | 0.8 | 24.2 |

Đúng val (float) theo seed: M16_64c: M16_64c_cat 88.2%, M16_64c_cat_s2 87.6%; E8_64c: E8_64c_cat 81.1%, E8_64c_cat_s2 81.8%.

**Theo từng nguồn test** (cùng ngưỡng T; số khung: cat/single 11728, pub_hoang1910 3939):

| Biến thể | Bản số nguyên | cat/single: đúng % | cat/single: rủi ro % | cat/single: độ phủ % | pub_hoang1910: đúng % | pub_hoang1910: rủi ro % | pub_hoang1910: độ phủ % |
|---|---|---|---|---|---|---|---|
| `M16_64c_cat` | PTQ int8 | **39.9** | 42.5 | 30.0 | **87.4** | 6.1 | 77.0 |
| `M16_64c_cat_q8` | QAT int8 | **39.9** | 41.9 | 31.6 | **87.9** | 7.1 | 80.7 |
| `M16_64c_cat_w4f8` | QAT int4 (conv1, fc int8) | **37.8** | 44.5 | 31.0 | **87.5** | 6.9 | 79.9 |
| `E8_64c_cat_s2` | PTQ int8 | **37.2** | 33.7 | 24.0 | **83.4** | 8.3 | 69.4 |
| `E8_64c_cat_s2_q8` | QAT int8 | **37.2** | 36.3 | 24.7 | **83.9** | 8.0 | 71.0 |
| `E8_64c_cat_s2_w4f8` | QAT int4 (conv1, fc int8) | **36.2** | 35.1 | 22.8 | **84.3** | 5.4 | 70.0 |

## Huấn luyện E8_64c_cat

> Ghi bởi `python model/huan_luyen/train.py --arch E8 --img 64 --tag cat` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102, cat/single; 40 epoch, lr 0.002, 39.0 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 44,026 |
| MAC mỗi lần nhìn | 5,023,744 |
| Đúng val tốt nhất | **0.811** ở epoch 39 |

Đồ thị: `figures/huan_luyen/train_E8_64c_cat.png`. Tiếp theo: `python model/luong_tu/quantize.py --run E8_64c_cat`.

## Huấn luyện E8_64c_cat_s2

> Ghi bởi `python model/huan_luyen/train.py --arch E8 --img 64 --tag cat_s2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102, cat/single; 40 epoch, lr 0.002, 38.9 phút; seed 2028.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 44,026 |
| MAC mỗi lần nhìn | 5,023,744 |
| Đúng val tốt nhất | **0.818** ở epoch 36 |

Đồ thị: `figures/huan_luyen/train_E8_64c_cat_s2.png`. Tiếp theo: `python model/luong_tu/quantize.py --run E8_64c_cat_s2`.

## Lượng tử hóa E8_64c_cat_s2

> Ghi bởi `python model/luong_tu/quantize.py --run E8_64c_cat_s2 --wbits 8` – PTQ int8.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 4 | 5 | 7 | -74..87 |
| conv2 | int8 | 5 | 7 | 5 | 7 | -105..113 |
| conv3 | int8 | 5 | 8 | 5 | 8 | -112..127 |
| conv4 | int8 | 5 | 8 | 5 | 8 | -125..108 |
| conv5 | int8 | 5 | 8 | 6 | 7 | -127..115 |
| fc | int8 | 6 | 8 | – | – | -127..120 |

43,864 trọng số, khoảng 44.5 KB (kể cả bias int32). Độ chính xác từng khung tập val: float 0.8180, số nguyên 0.8298 (chênh +0.0118); 93.3% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Huấn luyện E8_64c_cat_s2_q8

> Ghi bởi `python model/huan_luyen/train.py --qat --wbits 8 --from E8_64c_cat_s2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102, cat/single; 12 epoch, lr 0.0002, 13.6 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 44,026 |
| MAC mỗi lần nhìn | 5,023,744 |
| Trọng số | int8 |
| Đúng val trước QAT (làm tròn thẳng) | 0.830 |
| Đúng val tốt nhất | **0.824** ở epoch 9 |

Đồ thị: `figures/huan_luyen/train_E8_64c_cat_s2_q8.png`. Tiếp theo: `python model/luong_tu/quantize.py --run E8_64c_cat_s2_q8`.

## Lượng tử hóa E8_64c_cat_s2_q8

> Ghi bởi `python model/luong_tu/quantize.py --run E8_64c_cat_s2_q8` – QAT.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 4 | 5 | 7 | -74..87 |
| conv2 | int8 | 5 | 7 | 5 | 7 | -105..113 |
| conv3 | int8 | 5 | 8 | 5 | 8 | -112..127 |
| conv4 | int8 | 5 | 8 | 5 | 8 | -126..111 |
| conv5 | int8 | 5 | 8 | 6 | 7 | -127..115 |
| fc | int8 | 6 | 8 | – | – | -127..120 |

43,864 trọng số, khoảng 44.5 KB (kể cả bias int32). Độ chính xác từng khung tập val: QAT (làm tròn giả) 0.8243, số nguyên 0.8243 (chênh +0.0000); 100.0% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Huấn luyện E8_64c_cat_s2_w4f8

> Ghi bởi `python model/huan_luyen/train.py --qat --wbits 4 --first-last 8 --from E8_64c_cat_s2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102, cat/single; 12 epoch, lr 0.0002, 13.3 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 44,026 |
| MAC mỗi lần nhìn | 5,023,744 |
| Trọng số | int4 (conv1, fc int8) |
| Đúng val trước QAT (làm tròn thẳng) | 0.558 |
| Đúng val tốt nhất | **0.804** ở epoch 9 |

Đồ thị: `figures/huan_luyen/train_E8_64c_cat_s2_w4f8.png`. Tiếp theo: `python model/luong_tu/quantize.py --run E8_64c_cat_s2_w4f8`.

## Lượng tử hóa E8_64c_cat_s2_w4f8

> Ghi bởi `python model/luong_tu/quantize.py --run E8_64c_cat_s2_w4f8` – QAT.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 4 | 5 | 7 | -74..87 |
| conv2 | int4 | 5 | 3 | 5 | 3 | -7..7 |
| conv3 | int4 | 5 | 4 | 5 | 4 | -7..7 |
| conv4 | int4 | 5 | 4 | 5 | 4 | -7..7 |
| conv5 | int4 | 5 | 4 | 6 | 3 | -7..7 |
| fc | int8 | 6 | 8 | – | – | -127..121 |

43,864 trọng số, khoảng 27.8 KB (kể cả bias int32). Độ chính xác từng khung tập val: QAT (làm tròn giả) 0.8042, số nguyên 0.8042 (chênh +0.0000); 100.0% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Chọn ngưỡng E8_64c_cat_s2

> Ghi bởi `python model/danh_gia/chon_nguong.py --run E8_64c_cat_s2 --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 1.140, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.009, đọc được 0.274, chưa rõ 0.001, thời gian TB 0.86 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_E8_64c_cat_s2.png`; ngưỡng: `model/exports/export_E8_64c_cat_s2/nguong.json`.

## Chọn ngưỡng E8_64c_cat_s2_q8

> Ghi bởi `python model/danh_gia/chon_nguong.py --run E8_64c_cat_s2_q8 --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 1.200, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.009, đọc được 0.279, chưa rõ 0.001, thời gian TB 0.89 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_E8_64c_cat_s2_q8.png`; ngưỡng: `model/exports/export_E8_64c_cat_s2_q8/nguong.json`.

## Chọn ngưỡng E8_64c_cat_s2_w4f8

> Ghi bởi `python model/danh_gia/chon_nguong.py --run E8_64c_cat_s2_w4f8 --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 1.287, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.008, đọc được 0.242, chưa rõ 0.001, thời gian TB 0.91 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_E8_64c_cat_s2_w4f8.png`; ngưỡng: `model/exports/export_E8_64c_cat_s2_w4f8/nguong.json`.

## Huấn luyện M16_64c_ck5

> Ghi bởi `python model/huan_luyen/train.py --arch M16 --img 64 --tag ck5` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102, single, single_b04; 40 epoch, lr 0.002, 68.4 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 70,762 |
| MAC mỗi lần nhìn | 13,576,192 |
| Đúng val tốt nhất | **0.780** ở epoch 40 |

Đồ thị: `figures/huan_luyen/train_M16_64c_ck5.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M16_64c_ck5`.

## Huấn luyện M16_64c_ck5_s2

> Ghi bởi `python model/huan_luyen/train.py --arch M16 --img 64 --tag ck5_s2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102, single, single_b04; 40 epoch, lr 0.002, 73.8 phút; seed 2028.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 70,762 |
| MAC mỗi lần nhìn | 13,576,192 |
| Đúng val tốt nhất | **0.788** ở epoch 38 |

Đồ thị: `figures/huan_luyen/train_M16_64c_ck5_s2.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M16_64c_ck5_s2`.

## Lượng tử hóa M16_64c_ck5_s2

> Ghi bởi `python model/luong_tu/quantize.py --run M16_64c_ck5_s2 --wbits 8` – PTQ int8.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 4 | 5 | 7 | -92..97 |
| conv2 | int8 | 5 | 7 | 5 | 7 | -78..75 |
| conv3 | int8 | 5 | 8 | 6 | 7 | -118..106 |
| conv4 | int8 | 6 | 8 | 6 | 8 | -127..127 |
| fc | int8 | 6 | 7 | – | – | -76..107 |

70,576 trọng số, khoảng 71.3 KB (kể cả bias int32). Độ chính xác từng khung tập val: float 0.7878, số nguyên 0.7696 (chênh -0.0182); 94.4% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Huấn luyện M16_64c_ck5_s2_q8

> Ghi bởi `python model/huan_luyen/train.py --qat --wbits 8 --from M16_64c_ck5_s2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102, single, single_b04; 12 epoch, lr 0.0002, 25.1 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 70,762 |
| MAC mỗi lần nhìn | 13,576,192 |
| Trọng số | int8 |
| Đúng val trước QAT (làm tròn thẳng) | 0.770 |
| Đúng val tốt nhất | **0.793** ở epoch 1 |

Đồ thị: `figures/huan_luyen/train_M16_64c_ck5_s2_q8.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M16_64c_ck5_s2_q8`.

## Lượng tử hóa M16_64c_ck5_s2_q8

> Ghi bởi `python model/luong_tu/quantize.py --run M16_64c_ck5_s2_q8` – QAT.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 4 | 5 | 7 | -92..97 |
| conv2 | int8 | 5 | 7 | 5 | 7 | -78..76 |
| conv3 | int8 | 5 | 8 | 6 | 7 | -118..106 |
| conv4 | int8 | 6 | 8 | 6 | 8 | -127..127 |
| fc | int8 | 6 | 7 | – | – | -76..107 |

70,576 trọng số, khoảng 71.3 KB (kể cả bias int32). Độ chính xác từng khung tập val: QAT (làm tròn giả) 0.7926, số nguyên 0.7926 (chênh +0.0000); 100.0% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Huấn luyện M16_64c_ck5_s2_w4f8

> Ghi bởi `python model/huan_luyen/train.py --qat --wbits 4 --first-last 8 --from M16_64c_ck5_s2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102, single, single_b04; 12 epoch, lr 0.0002, 25.4 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 70,762 |
| MAC mỗi lần nhìn | 13,576,192 |
| Trọng số | int4 (conv1, fc int8) |
| Đúng val trước QAT (làm tròn thẳng) | 0.727 |
| Đúng val tốt nhất | **0.781** ở epoch 10 |

Đồ thị: `figures/huan_luyen/train_M16_64c_ck5_s2_w4f8.png`. Tiếp theo: `python model/luong_tu/quantize.py --run M16_64c_ck5_s2_w4f8`.

## Lượng tử hóa M16_64c_ck5_s2_w4f8

> Ghi bởi `python model/luong_tu/quantize.py --run M16_64c_ck5_s2_w4f8` – QAT.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 4 | 5 | 7 | -92..97 |
| conv2 | int4 | 5 | 4 | 5 | 4 | -7..7 |
| conv3 | int4 | 5 | 4 | 6 | 3 | -7..7 |
| conv4 | int4 | 6 | 4 | 6 | 4 | -7..7 |
| fc | int8 | 6 | 7 | – | – | -76..111 |

70,576 trọng số, khoảng 41.4 KB (kể cả bias int32). Độ chính xác từng khung tập val: QAT (làm tròn giả) 0.7810, số nguyên 0.7810 (chênh +0.0000); 100.0% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Chọn ngưỡng M16_64c_ck5_s2

> Ghi bởi `python model/danh_gia/chon_nguong.py --run M16_64c_ck5_s2 --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 1.497, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.009, đọc được 0.319, chưa rõ 0.001, thời gian TB 0.86 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_M16_64c_ck5_s2.png`; ngưỡng: `model/exports/export_M16_64c_ck5_s2/nguong.json`.

## Chọn ngưỡng M16_64c_ck5_s2_q8

> Ghi bởi `python model/danh_gia/chon_nguong.py --run M16_64c_ck5_s2_q8 --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 1.272, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.009, đọc được 0.342, chưa rõ 0.001, thời gian TB 0.82 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_M16_64c_ck5_s2_q8.png`; ngưỡng: `model/exports/export_M16_64c_ck5_s2_q8/nguong.json`.

## Chọn ngưỡng M16_64c_ck5_s2_w4f8

> Ghi bởi `python model/danh_gia/chon_nguong.py --run M16_64c_ck5_s2_w4f8 --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 1.485, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.007, đọc được 0.321, chưa rõ 0.001, thời gian TB 0.85 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_M16_64c_ck5_s2_w4f8.png`; ngưỡng: `model/exports/export_M16_64c_ck5_s2_w4f8/nguong.json`.

## Chung kết D5

> Ghi bởi `python model/huan_luyen/chung_ket.py --only M16_64c,E8_64c` (40 epoch, 2 seed) lúc 2026-12-19 20:33. Mọi số là **golden số nguyên** (= kết quả FPGA). Ngưỡng chọn trên val (`chon_nguong.py`); rủi ro/độ phủ là MỘT lần nhìn trên test ở ngưỡng T đó.

| Biến thể | Dữ liệu | Tầng | Bản số nguyên | Trọng số KB | Triệu MAC | Đúng val % | **Đúng test %** | Rủi ro % | Độ phủ % | Ngưỡng T, K/N | Đọc sai sau bỏ phiếu % (val) | Đọc được % (val) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `M16_64c_ck5_s2` | D5 | 16P-32P-64P-64P | PTQ int8 | 71.3 | 13.58 | 77.0 | **48.2** | 38.8 | 34.4 | 1.50, 3/5 | 0.9 | 31.9 |
| `M16_64c_ck5_s2_q8` | D5 | 16P-32P-64P-64P | QAT int8 | 71.3 | 13.58 | 79.3 | **48.3** | 40.1 | 37.1 | 1.27, 3/5 | 0.9 | 34.2 |
| `M16_64c_ck5_s2_w4f8` | D5 | 16P-32P-64P-64P | QAT int4 (conv1, fc int8) | 41.4 | 13.58 | 78.1 | **48.3** | 37.8 | 34.1 | 1.49, 3/5 | 0.7 | 32.1 |
| `E8_64c_ck5` | D5 | 8P-16P-32P-32-64P | PTQ int8 | 44.5 | 5.02 | 71.0 | **43.2** | 27.5 | 25.7 | 1.41, 3/5 | 0.7 | 24.0 |
| `E8_64c_ck5_q8` | D5 | 8P-16P-32P-32-64P | QAT int8 | 44.5 | 5.02 | 72.8 | **44.0** | 29.9 | 27.3 | 1.44, 3/5 | 0.8 | 24.3 |
| `E8_64c_ck5_w4f8` | D5 | 8P-16P-32P-32-64P | QAT int4 (conv1, fc int8) | 27.8 | 5.02 | 70.6 | **43.8** | 29.5 | 24.5 | 1.54, 3/5 | 0.8 | 22.4 |

Đúng val (float) theo seed: M16_64c: M16_64c_ck5 78.0%, M16_64c_ck5_s2 78.8%; E8_64c: E8_64c_ck5 72.6%, E8_64c_ck5_s2 69.9%.

**Theo từng nguồn test** (cùng ngưỡng T; số khung: pub_hoang1910 3939, single 20140, single_b04 2245):

| Biến thể | Bản số nguyên | pub_hoang1910: đúng % | pub_hoang1910: rủi ro % | pub_hoang1910: độ phủ % | single: đúng % | single: rủi ro % | single: độ phủ % | single_b04: đúng % | single_b04: rủi ro % | single_b04: độ phủ % |
|---|---|---|---|---|---|---|---|---|---|---|
| `M16_64c_ck5_s2` | PTQ int8 | **85.9** | 6.7 | 73.9 | **36.9** | 51.3 | 25.2 | **83.3** | 4.2 | 60.8 |
| `M16_64c_ck5_s2_q8` | QAT int8 | **85.7** | 7.2 | 75.6 | **36.8** | 52.3 | 27.6 | **85.4** | 4.3 | 67.3 |
| `M16_64c_ck5_s2_w4f8` | QAT int4 (conv1, fc int8) | **86.7** | 5.4 | 73.8 | **36.8** | 50.6 | 24.8 | **83.3** | 3.4 | 60.6 |
| `E8_64c_ck5` | PTQ int8 | **80.4** | 9.6 | 61.9 | **31.9** | 39.0 | 17.3 | **79.3** | 5.3 | 49.2 |
| `E8_64c_ck5_q8` | QAT int8 | **82.1** | 8.2 | 63.8 | **32.4** | 42.3 | 18.6 | **81.1** | 4.1 | 53.0 |
| `E8_64c_ck5_w4f8` | QAT int4 (conv1, fc int8) | **80.0** | 8.7 | 60.0 | **32.9** | 42.0 | 16.4 | **78.2** | 5.4 | 46.9 |

## Huấn luyện E8_64c_ck5

> Ghi bởi `python model/huan_luyen/train.py --arch E8 --img 64 --tag ck5` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102, single, single_b04; 40 epoch, lr 0.002, 45.6 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 44,026 |
| MAC mỗi lần nhìn | 5,023,744 |
| Đúng val tốt nhất | **0.726** ở epoch 36 |

Đồ thị: `figures/huan_luyen/train_E8_64c_ck5.png`. Tiếp theo: `python model/luong_tu/quantize.py --run E8_64c_ck5`.

## Huấn luyện E8_64c_ck5_s2

> Ghi bởi `python model/huan_luyen/train.py --arch E8 --img 64 --tag ck5_s2` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102, single, single_b04; 40 epoch, lr 0.002, 46.9 phút; seed 2028.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 44,026 |
| MAC mỗi lần nhìn | 5,023,744 |
| Đúng val tốt nhất | **0.699** ở epoch 40 |

Đồ thị: `figures/huan_luyen/train_E8_64c_ck5_s2.png`. Tiếp theo: `python model/luong_tu/quantize.py --run E8_64c_ck5_s2`.

## Lượng tử hóa E8_64c_ck5

> Ghi bởi `python model/luong_tu/quantize.py --run E8_64c_ck5 --wbits 8` – PTQ int8.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 5 | 4 | 9 | -127..111 |
| conv2 | int8 | 4 | 7 | 5 | 6 | -73..89 |
| conv3 | int8 | 5 | 7 | 5 | 7 | -127..103 |
| conv4 | int8 | 5 | 8 | 5 | 8 | -127..125 |
| conv5 | int8 | 5 | 8 | 6 | 7 | -90..107 |
| fc | int8 | 6 | 7 | – | – | -76..88 |

43,864 trọng số, khoảng 44.5 KB (kể cả bias int32). Độ chính xác từng khung tập val: float 0.7255, số nguyên 0.7102 (chênh -0.0153); 92.9% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Huấn luyện E8_64c_ck5_q8

> Ghi bởi `python model/huan_luyen/train.py --qat --wbits 8 --from E8_64c_ck5` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102, single, single_b04; 12 epoch, lr 0.0002, 15.6 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 44,026 |
| MAC mỗi lần nhìn | 5,023,744 |
| Trọng số | int8 |
| Đúng val trước QAT (làm tròn thẳng) | 0.710 |
| Đúng val tốt nhất | **0.728** ở epoch 10 |

Đồ thị: `figures/huan_luyen/train_E8_64c_ck5_q8.png`. Tiếp theo: `python model/luong_tu/quantize.py --run E8_64c_ck5_q8`.

## Lượng tử hóa E8_64c_ck5_q8

> Ghi bởi `python model/luong_tu/quantize.py --run E8_64c_ck5_q8` – QAT.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 5 | 4 | 9 | -127..111 |
| conv2 | int8 | 4 | 7 | 5 | 6 | -73..89 |
| conv3 | int8 | 5 | 7 | 5 | 7 | -127..103 |
| conv4 | int8 | 5 | 8 | 5 | 8 | -127..126 |
| conv5 | int8 | 5 | 8 | 6 | 7 | -91..107 |
| fc | int8 | 6 | 7 | – | – | -77..88 |

43,864 trọng số, khoảng 44.5 KB (kể cả bias int32). Độ chính xác từng khung tập val: QAT (làm tròn giả) 0.7275, số nguyên 0.7275 (chênh +0.0000); 100.0% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Huấn luyện E8_64c_ck5_w4f8

> Ghi bởi `python model/huan_luyen/train.py --qat --wbits 4 --first-last 8 --from E8_64c_ck5` – nguồn pub_anh10010, pub_blindtrix, pub_hoang1910, pub_monhauvd, pub_trongdat102, single, single_b04; 12 epoch, lr 0.0002, 15.3 phút; seed 2027.

| Mục | Giá trị |
|---|---|
| Ảnh vào | 64×64 màu |
| Tham số (sau gộp BN) | 44,026 |
| MAC mỗi lần nhìn | 5,023,744 |
| Trọng số | int4 (conv1, fc int8) |
| Đúng val trước QAT (làm tròn thẳng) | 0.440 |
| Đúng val tốt nhất | **0.706** ở epoch 11 |

Đồ thị: `figures/huan_luyen/train_E8_64c_ck5_w4f8.png`. Tiếp theo: `python model/luong_tu/quantize.py --run E8_64c_ck5_w4f8`.

## Lượng tử hóa E8_64c_ck5_w4f8

> Ghi bởi `python model/luong_tu/quantize.py --run E8_64c_ck5_w4f8` – QAT.

| Tầng | Trọng số | f_in | fw | f_out | shift | Khoảng trọng số |
|---|---|---|---|---|---|---|
| conv1 | int8 | 8 | 5 | 4 | 9 | -127..110 |
| conv2 | int4 | 4 | 4 | 5 | 3 | -7..7 |
| conv3 | int4 | 5 | 3 | 5 | 3 | -7..7 |
| conv4 | int4 | 5 | 4 | 5 | 4 | -7..7 |
| conv5 | int4 | 5 | 5 | 6 | 4 | -7..7 |
| fc | int8 | 6 | 7 | – | – | -76..88 |

43,864 trọng số, khoảng 27.8 KB (kể cả bias int32). Độ chính xác từng khung tập val: QAT (làm tròn giả) 0.7064, số nguyên 0.7064 (chênh +0.0000); 100.0% khung cùng lớp. golden_int khớp từng bit với cách tính PyTorch: có.

## Chọn ngưỡng E8_64c_ck5

> Ghi bởi `python model/danh_gia/chon_nguong.py --run E8_64c_ck5 --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 1.410, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.007, đọc được 0.240, chưa rõ 0.001, thời gian TB 0.96 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_E8_64c_ck5.png`; ngưỡng: `model/exports/export_E8_64c_ck5/nguong.json`.

## Chọn ngưỡng E8_64c_ck5_q8

> Ghi bởi `python model/danh_gia/chon_nguong.py --run E8_64c_ck5_q8 --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 1.440, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.008, đọc được 0.243, chưa rõ 0.001, thời gian TB 0.96 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_E8_64c_ck5_q8.png`; ngưỡng: `model/exports/export_E8_64c_ck5_q8/nguong.json`.

## Chọn ngưỡng E8_64c_ck5_w4f8

> Ghi bởi `python model/danh_gia/chon_nguong.py --run E8_64c_ck5_w4f8 --target 0.01` – mô hình golden số nguyên, tập val.

Chọn **T = 1.544, K/N = 3/5** (đạt mục tiêu đọc sai <= 0.01 và không đọc nhầm trên nền). Trên val: đọc sai 0.008, đọc được 0.224, chưa rõ 0.004, thời gian TB 1.12 s, đọc nhầm trên nền 0.

Đường risk–coverage: `figures/rui_ro/risk_coverage_E8_64c_ck5_w4f8.png`; ngưỡng: `model/exports/export_E8_64c_ck5_w4f8/nguong.json`.
