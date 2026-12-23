# Kiểm tra an toàn `M16_64c_ck5_s2_w4f8` (golden số nguyên + bỏ phiếu)

> Tự sinh bởi `python model/danh_gia/kiem_tra_an_toan.py --run M16_64c_ck5_s2_w4f8 --nguon single_b04,single --doan 5 --nguong an_toan`. Ngưỡng T = 2.00, K/N = 4/7 (từ model/exports/export_M16_64c_ck5_s2_w4f8/nguong_an_toan.json). Mỗi video cắt thành đoạn 5 giây = một lần giơ tờ; 10 lần nhìn/giây. Chỉ tập test.

## Theo nguồn

| Nguồn | Lần giơ tờ có tiền | **Đọc sai %** | Cận trên 95% đọc sai % | Đọc được (đúng) % | Chưa rõ % | Im lặng % | Thời gian TB đến khi đọc (s) | Đoạn nền | Lần đọc nhầm trên nền |
|---|---|---|---|---|---|---|---|---|---|
| single_b04 | 48 | **4.2** | 14.0 | 89.6 | 4.2 | 2.1 | 1.30 | 3 | 0 |
| single | 402 | **43.0** | 47.9 | 32.6 | 19.2 | 5.2 | 1.35 | 18 | 7 |

## Theo mệnh giá

| Nguồn | Mệnh giá | Lần giơ tờ | Đọc sai % | Đọc được % |
|---|---|---|---|---|
| single_b04 | 1.000 | 6 | 0.0 | 100.0 |
| single_b04 | 2.000 | 5 | 0.0 | 80.0 |
| single_b04 | 5.000 | 5 | 0.0 | 80.0 |
| single_b04 | 10.000 | 6 | 0.0 | 100.0 |
| single_b04 | 20.000 | 5 | 20.0 | 80.0 |
| single_b04 | 50.000 | 5 | 0.0 | 100.0 |
| single_b04 | 100.000 | 6 | 0.0 | 83.3 |
| single_b04 | 200.000 | 5 | 0.0 | 100.0 |
| single_b04 | 500.000 | 5 | 20.0 | 80.0 |
| single | 1.000 | 46 | 30.4 | 37.0 |
| single | 2.000 | 43 | 58.1 | 0.0 |
| single | 5.000 | 44 | 43.2 | 43.2 |
| single | 10.000 | 46 | 37.0 | 23.9 |
| single | 20.000 | 37 | 45.9 | 35.1 |
| single | 50.000 | 45 | 55.6 | 11.1 |
| single | 100.000 | 46 | 0.0 | 93.5 |
| single | 200.000 | 48 | 60.4 | 27.1 |
| single | 500.000 | 47 | 57.4 | 21.3 |

## Các lần đọc sai (thật → thiết bị đọc ra)

| Nguồn | Thật | Đọc ra | Số lần | Chênh lệch tiền (đồng) |
|---|---|---|---|---|
| single | 200.000 | 100.000 | 32 | -100.000 |
| single | 500.000 | 100.000 | 27 | -400.000 |
| single | 2.000 | 100.000 | 25 | +98.000 |
| single | 50.000 | 100.000 | 20 | +50.000 |
| single | 20.000 | 100.000 | 18 | +80.000 |
| single | 10.000 | 100.000 | 16 | +90.000 |
| single | 1.000 | 100.000 | 16 | +99.000 |
| single | 5.000 | 100.000 | 15 | +95.000 |
| single | nền | 100.000 | 6 | +100.000 |
| single | 2.000 | 1.000 | 5 | -1.000 |
| single | 50.000 | 10.000 | 5 | -40.000 |
| single | 2.000 | 50.000 | 3 | +48.000 |
| single | 10.000 | 50.000 | 2 | +40.000 |
| single | 200.000 | 50.000 | 2 | -150.000 |
| single | 5.000 | 500.000 | 2 | +495.000 |
| single_b04 | 20.000 | 5.000 | 1 | -15.000 |
| single_b04 | 500.000 | 20.000 | 1 | -480.000 |
| single | nền | 50.000 | 1 | +50.000 |
| single | 10.000 | 1.000 | 1 | -9.000 |
| single | 500.000 | 1.000 | 1 | -499.000 |
| single | 5.000 | 200.000 | 1 | +195.000 |
| single | 5.000 | 10.000 | 1 | +5.000 |

Ghi chú: "đọc sai" = trong một lần giơ tờ, thiết bị đọc ra ít nhất một mệnh giá khác mệnh giá thật. "Lần đọc nhầm trên nền" = số lần thiết bị đọc một mệnh giá khi trước camera không có tiền.
