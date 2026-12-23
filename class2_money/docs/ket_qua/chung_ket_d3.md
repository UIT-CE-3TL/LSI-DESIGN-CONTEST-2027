# Vòng chung kết – bộ phân loại tờ tiền

> File này **tự sinh** bởi `python model/huan_luyen/chung_ket.py` – không sửa tay. Cách đọc: [`../../documentation/12_SO_SANH_KIEN_TRUC.md`](../../documentation/12_SO_SANH_KIEN_TRUC.md) mục 5.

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
