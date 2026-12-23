# Phân tích lỗi `M16_64c_ck5_s2` theo nguồn và điều kiện quay (b04)

> Tự sinh bởi `python model/danh_gia/phan_tich.py --run M16_64c_ck5_s2 --nguon single_b04 --hau-to b04` (mô hình float, mỗi khung một lần nhìn, chưa ngưỡng). Nguồn tự sinh nhận đủ mọi file .npz trong data/class2_money/ (gồm cả nguồn mô hình chưa học).

| Tập | Nguồn | Điều kiện | Số khung | Đúng % | Đọc ra mệnh giá khác % (khung có tiền) | Đoán nền % (khung có tiền) | Nền đoán đúng % |
|---|---|---|---|---|---|---|---|
| val | pub_anh10010 | webcam | 748 | **96.5** | 1.9 | 1.6 | – |
| val | pub_blindtrix | cam_tay2 | 1658 | **87.6** | 10.6 | 1.8 | – |
| val | pub_blindtrix | cam_tay2_nhieu_to | 1753 | **87.1** | 12.2 | 0.7 | – |
| val | pub_blindtrix | nen | 394 | **98.2** | – | – | 98.2 |
| val | pub_monhauvd | ban | 117 | **90.6** | 6.0 | 3.4 | – |
| val | pub_monhauvd | ban_nhieu_to | 720 | **97.5** | 2.4 | 0.1 | – |
| val | pub_monhauvd | nen | 174 | **100.0** | – | – | 100.0 |
| val | pub_trongdat102 | nen | 144 | **100.0** | – | – | 100.0 |
| val | pub_trongdat102 | webcam | 461 | **84.4** | 9.1 | 6.5 | – |
| val | single | ghe | 3858 | **68.8** | 34.2 | 0.4 | 100.0 |
| val | single | toi | 425 | **92.5** | 7.6 | 0.0 | 100.0 |
| val | single | tuong | 3341 | **66.3** | 33.6 | 0.1 | 100.0 |
| test | pub_hoang1910 | cam_tay | 3080 | **84.8** | 13.6 | 1.6 | – |
| test | pub_hoang1910 | cam_tay_nhieu_to | 12 | **75.0** | 0.0 | 25.0 | – |
| test | pub_hoang1910 | nen | 847 | **93.9** | – | – | 93.9 |
| test | single | bancong | 13407 | **30.3** | 62.1 | 6.6 | 0.7 |
| test | single | bep | 6733 | **51.0** | 37.5 | 11.3 | 47.9 |
| test | single_b04 | codinh | 2119 | **84.0** | 15.6 | 0.4 | – |
| test | single_b04 | trongtay | 126 | **97.6** | – | – | 97.6 |

## Theo mệnh giá, chỉ nguồn `single_b04`

| Mệnh giá | Đúng % val | Đúng % test |
|---|---|---|
| nền | – | 97.6 |
| 1.000 | – | 89.9 |
| 2.000 | – | 70.7 |
| 5.000 | – | 93.9 |
| 10.000 | – | 90.8 |
| 20.000 | – | 84.3 |
| 50.000 | – | 70.3 |
| 100.000 | – | 93.6 |
| 200.000 | – | 97.1 |
| 500.000 | – | 64.2 |

## Màu và độ sáng trung bình của nguồn `single_b04` (ảnh lưu 96×96, giá trị 0–255)

| Tập | Điều kiện | Số khung | R | G | B | Sáng (trung bình RGB) | R − B (ám đỏ +, ám xanh −) |
|---|---|---|---|---|---|---|---|
| train | codinh | 1984 | 230 | 217 | 206 | 218 | +25 |
| train | trong | 196 | 245 | 235 | 221 | 234 | +25 |
| test | codinh | 2119 | 229 | 217 | 205 | 217 | +24 |
| test | trongtay | 126 | 244 | 232 | 219 | 232 | +25 |

Ma trận nhầm lẫn: `figures/nham_lan/nham_M16_64c_ck5_s2_single_b04_val.png`, `figures/nham_lan/nham_M16_64c_ck5_s2_single_b04_test.png` (chỉ có khi nguồn có tập đó).
