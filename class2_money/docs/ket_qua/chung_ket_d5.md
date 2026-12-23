# Vòng chung kết – bộ phân loại tờ tiền

> File này **tự sinh** bởi `python model/huan_luyen/chung_ket.py` – không sửa tay. Cách đọc: [`../../documentation/12_SO_SANH_KIEN_TRUC.md`](../../documentation/12_SO_SANH_KIEN_TRUC.md) mục 5.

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
