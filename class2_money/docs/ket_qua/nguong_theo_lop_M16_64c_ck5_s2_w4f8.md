# Ngưỡng theo mệnh giá `M16_64c_ck5_s2_w4f8` (chọn trên val)

> Tự sinh bởi `python model/danh_gia/kiem_tra_an_toan.py --run M16_64c_ck5_s2_w4f8 --theo-lop`. Golden số nguyên, 13793 khung val của mọi nguồn D5. Ngưỡng chung T = 2, K/N = 4/7 (nguong_an_toan.json). Mục tiêu: trong số khung "chắc" của mỗi mệnh giá, tỉ lệ sai ≤ 2%.

| Mệnh giá đọc ra | Khung val đoán ra | Khung chắc ở T chung | Sai % ở T chung | **T riêng** | Khung chắc ở T riêng | Sai % ở T riêng | Đạt |
|---|---|---|---|---|---|---|---|
| 1.000 | 1601 | 699 | 3.0 | **2.75** | 612 | 1.1 | ✓ |
| 2.000 | 1215 | 425 | 1.2 | **2** | 425 | 1.2 | ✓ |
| 5.000 | 1535 | 811 | 5.3 | **3.25** | 610 | 1.1 | ✓ |
| 10.000 | 1540 | 667 | 2.7 | **2.5** | 578 | 1.7 | ✓ |
| 20.000 | 1229 | 647 | 1.7 | **2** | 647 | 1.7 | ✓ |
| 50.000 | 1240 | 604 | 0.5 | **2** | 604 | 0.5 | ✓ |
| 100.000 | 1183 | 911 | 0.5 | **2** | 911 | 0.5 | ✓ |
| 200.000 | 1195 | 760 | 1.8 | **2** | 760 | 1.8 | ✓ |
| 500.000 | 1767 | 1097 | 1.3 | **2** | 1097 | 1.3 | ✓ |
