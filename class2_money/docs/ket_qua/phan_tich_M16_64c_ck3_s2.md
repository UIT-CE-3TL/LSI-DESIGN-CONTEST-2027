# Phân tích lỗi `M16_64c_ck3_s2` theo nguồn và điều kiện quay

> Tự sinh bởi `python model/danh_gia/phan_tich.py --run M16_64c_ck3_s2` (mô hình float, mỗi khung một lần nhìn, chưa ngưỡng).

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

## Theo mệnh giá, chỉ video tự quay

| Mệnh giá | Đúng % val (t04, b01) | Đúng % test (t05–t06, b02) |
|---|---|---|
| nền | 100.0 | 28.3 |
| 1.000 | 67.7 | 37.4 |
| 2.000 | 59.7 | 7.2 |
| 5.000 | 84.8 | 43.7 |
| 10.000 | 52.1 | 33.2 |
| 20.000 | 50.1 | 47.9 |
| 50.000 | 43.0 | 26.6 |
| 100.000 | 78.2 | 78.3 |
| 200.000 | 62.1 | 37.7 |
| 500.000 | 82.5 | 34.3 |

## Màu và độ sáng trung bình của ảnh tự quay (ảnh lưu 96×96, giá trị 0–255)

| Tập | Điều kiện | Số khung | R | G | B | Sáng (trung bình RGB) | R − B (ám đỏ +, ám xanh −) |
|---|---|---|---|---|---|---|---|
| train | ghe | 10757 | 186 | 155 | 138 | 160 | +47 |
| train | toi | 4019 | 118 | 96 | 86 | 100 | +32 |
| train | tuong | 11078 | 191 | 177 | 166 | 178 | +25 |
| val | ghe | 3858 | 189 | 161 | 146 | 165 | +42 |
| val | toi | 425 | 123 | 99 | 88 | 104 | +34 |
| val | tuong | 3341 | 191 | 171 | 161 | 174 | +31 |
| test | bancong | 13407 | 182 | 168 | 148 | 166 | +34 |
| test | bep | 6733 | 174 | 157 | 145 | 159 | +29 |

Ma trận nhầm lẫn: `figures/nham_lan/nham_M16_64c_ck3_s2_single_val.png`, `figures/nham_lan/nham_M16_64c_ck3_s2_single_test.png`.
