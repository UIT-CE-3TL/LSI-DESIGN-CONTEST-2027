# Vòng chung kết – bộ phân loại tờ tiền

> File này **tự sinh** bởi `python model/huan_luyen/chung_ket.py` – không sửa tay. Cách đọc: [`../../documentation/12_SO_SANH_KIEN_TRUC.md`](../../documentation/12_SO_SANH_KIEN_TRUC.md) mục 5.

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
