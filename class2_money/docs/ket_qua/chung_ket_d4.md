# Vòng chung kết – bộ phân loại tờ tiền

> File này **tự sinh** bởi `python model/huan_luyen/chung_ket.py` – không sửa tay. Cách đọc: [`../../documentation/12_SO_SANH_KIEN_TRUC.md`](../../documentation/12_SO_SANH_KIEN_TRUC.md) mục 5.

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
