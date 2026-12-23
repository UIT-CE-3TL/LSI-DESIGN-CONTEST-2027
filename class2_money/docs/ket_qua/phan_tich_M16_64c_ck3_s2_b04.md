# Phân tích lỗi `M16_64c_ck3_s2` theo nguồn và điều kiện quay (b04)

> Tự sinh bởi `python model/danh_gia/phan_tich.py --run M16_64c_ck3_s2 --nguon single_b04 --hau-to b04` (mô hình float, mỗi khung một lần nhìn, chưa ngưỡng). Nguồn tự sinh nhận đủ mọi file .npz trong data/class2_money/ (gồm cả nguồn mô hình chưa học).

| Tập | Nguồn | Điều kiện | Số khung | Đúng % | Đọc ra mệnh giá khác % (khung có tiền) | Đoán nền % (khung có tiền) | Nền đoán đúng % |
|---|---|---|---|---|---|---|---|
| val | pub_anh10010 | webcam | 748 | **98.1** | 1.5 | 0.4 | – |
| val | pub_blindtrix | cam_tay2 | 1658 | **87.7** | 11.5 | 0.8 | – |
| val | pub_blindtrix | cam_tay2_nhieu_to | 1753 | **86.6** | 12.8 | 0.6 | – |
| val | pub_blindtrix | nen | 394 | **96.7** | – | – | 96.7 |
| val | pub_monhauvd | ban | 117 | **87.2** | 12.0 | 0.9 | – |
| val | pub_monhauvd | ban_nhieu_to | 720 | **97.2** | 2.6 | 0.1 | – |
| val | pub_monhauvd | nen | 174 | **98.3** | – | – | 98.3 |
| val | pub_trongdat102 | nen | 144 | **100.0** | – | – | 100.0 |
| val | pub_trongdat102 | webcam | 461 | **82.9** | 9.1 | 8.0 | – |
| val | single | ghe | 3858 | **70.5** | 29.3 | 3.4 | 100.0 |
| val | single | toi | 425 | **86.6** | 12.4 | 1.2 | 100.0 |
| val | single | tuong | 3341 | **61.2** | 38.7 | 0.1 | 100.0 |
| test | pub_hoang1910 | cam_tay | 3080 | **85.5** | 13.5 | 1.0 | – |
| test | pub_hoang1910 | cam_tay_nhieu_to | 12 | **100.0** | 0.0 | 0.0 | – |
| test | pub_hoang1910 | nen | 847 | **90.1** | – | – | 90.1 |
| test | single | bancong | 13407 | **32.9** | 53.5 | 12.6 | 2.7 |
| test | single | bep | 6733 | **48.5** | 45.0 | 7.1 | 59.0 |
| test | single_b04 | codinh | 2119 | **78.1** | 20.6 | 1.3 | – |
| test | single_b04 | trongtay | 126 | **98.4** | – | – | 98.4 |

## Theo mệnh giá, chỉ nguồn `single_b04`

| Mệnh giá | Đúng % val | Đúng % test |
|---|---|---|
| nền | – | 98.4 |
| 1.000 | – | 77.1 |
| 2.000 | – | 67.8 |
| 5.000 | – | 92.5 |
| 10.000 | – | 85.4 |
| 20.000 | – | 83.5 |
| 50.000 | – | 76.0 |
| 100.000 | – | 80.1 |
| 200.000 | – | 92.7 |
| 500.000 | – | 47.0 |

## Màu và độ sáng trung bình của nguồn `single_b04` (ảnh lưu 96×96, giá trị 0–255)

| Tập | Điều kiện | Số khung | R | G | B | Sáng (trung bình RGB) | R − B (ám đỏ +, ám xanh −) |
|---|---|---|---|---|---|---|---|
| train | codinh | 1984 | 230 | 217 | 206 | 218 | +25 |
| train | trong | 196 | 245 | 235 | 221 | 234 | +25 |
| test | codinh | 2119 | 229 | 217 | 205 | 217 | +24 |
| test | trongtay | 126 | 244 | 232 | 219 | 232 | +25 |

Ma trận nhầm lẫn: `figures/nham_lan/nham_M16_64c_ck3_s2_single_b04_val.png`, `figures/nham_lan/nham_M16_64c_ck3_s2_single_b04_test.png` (chỉ có khi nguồn có tập đó).
