# Kiểm tra an toàn `M16_64c_ck5_s2_w4f8` (golden số nguyên + bỏ phiếu)

> Tự sinh bởi `python model/danh_gia/kiem_tra_an_toan.py --run M16_64c_ck5_s2_w4f8 --nguon single_b04,single --doan 5`. Ngưỡng T = 1.49, K/N = 3/5 (từ model/exports/export_M16_64c_ck5_s2_w4f8/nguong.json). Mỗi video cắt thành đoạn 5 giây = một lần giơ tờ; 10 lần nhìn/giây. Chỉ tập test.

## Theo nguồn

| Nguồn | Lần giơ tờ có tiền | **Đọc sai %** | Cận trên 95% đọc sai % | Đọc được (đúng) % | Chưa rõ % | Im lặng % | Thời gian TB đến khi đọc (s) | Đoạn nền | Lần đọc nhầm trên nền |
|---|---|---|---|---|---|---|---|---|---|
| single_b04 | 48 | **6.2** | 16.8 | 89.6 | 2.1 | 2.1 | 0.72 | 3 | 0 |
| single | 402 | **54.0** | 58.8 | 32.3 | 10.0 | 3.7 | 1.34 | 18 | 11 |

## Theo mệnh giá

| Nguồn | Mệnh giá | Lần giơ tờ | Đọc sai % | Đọc được % |
|---|---|---|---|---|
| single_b04 | 1.000 | 6 | 0.0 | 100.0 |
| single_b04 | 2.000 | 5 | 0.0 | 80.0 |
| single_b04 | 5.000 | 5 | 0.0 | 100.0 |
| single_b04 | 10.000 | 6 | 0.0 | 100.0 |
| single_b04 | 20.000 | 5 | 20.0 | 80.0 |
| single_b04 | 50.000 | 5 | 0.0 | 100.0 |
| single_b04 | 100.000 | 6 | 0.0 | 83.3 |
| single_b04 | 200.000 | 5 | 0.0 | 100.0 |
| single_b04 | 500.000 | 5 | 40.0 | 60.0 |
| single | 1.000 | 46 | 54.3 | 28.3 |
| single | 2.000 | 43 | 67.4 | 2.3 |
| single | 5.000 | 44 | 59.1 | 36.4 |
| single | 10.000 | 46 | 52.2 | 21.7 |
| single | 20.000 | 37 | 67.6 | 29.7 |
| single | 50.000 | 45 | 62.2 | 15.6 |
| single | 100.000 | 46 | 2.2 | 97.8 |
| single | 200.000 | 48 | 62.5 | 35.4 |
| single | 500.000 | 47 | 61.7 | 21.3 |

## Các lần đọc sai (thật → thiết bị đọc ra)

| Nguồn | Thật | Đọc ra | Số lần | Chênh lệch tiền (đồng) |
|---|---|---|---|---|
| single | 200.000 | 100.000 | 36 | -100.000 |
| single | 500.000 | 100.000 | 34 | -400.000 |
| single | 1.000 | 100.000 | 32 | +99.000 |
| single | 2.000 | 100.000 | 30 | +98.000 |
| single | 50.000 | 100.000 | 28 | +50.000 |
| single | 20.000 | 100.000 | 26 | +80.000 |
| single | 10.000 | 100.000 | 24 | +90.000 |
| single | 5.000 | 100.000 | 24 | +95.000 |
| single | 50.000 | 10.000 | 10 | -40.000 |
| single | 2.000 | 1.000 | 8 | -1.000 |
| single | nền | 100.000 | 8 | +100.000 |
| single | 5.000 | 500.000 | 8 | +495.000 |
| single | 10.000 | 50.000 | 4 | +40.000 |
| single | 2.000 | 50.000 | 4 | +48.000 |
| single_b04 | 500.000 | 20.000 | 2 | -480.000 |
| single | 10.000 | 1.000 | 2 | -9.000 |
| single | 1.000 | 50.000 | 2 | +49.000 |
| single | 200.000 | 50.000 | 2 | -150.000 |
| single | 20.000 | 500.000 | 2 | +480.000 |
| single | 500.000 | 1.000 | 2 | -499.000 |
| single_b04 | 20.000 | 5.000 | 1 | -15.000 |
| single_b04 | 500.000 | 5.000 | 1 | -495.000 |
| single | 100.000 | 500.000 | 1 | +400.000 |
| single | nền | 10.000 | 1 | +10.000 |
| single | nền | 50.000 | 1 | +50.000 |
| single | 10.000 | 200.000 | 1 | +190.000 |
| single | 1.000 | 10.000 | 1 | +9.000 |
| single | 1.000 | 5.000 | 1 | +4.000 |
| single | 20.000 | 200.000 | 1 | +180.000 |
| single | 20.000 | 10.000 | 1 | -10.000 |
| single | 20.000 | 5.000 | 1 | -15.000 |
| single | 2.000 | 10.000 | 1 | +8.000 |
| single | 500.000 | 200.000 | 1 | -300.000 |
| single | 5.000 | 200.000 | 1 | +195.000 |
| single | 5.000 | 10.000 | 1 | +5.000 |
| single | nền | 1.000 | 1 | +1.000 |

Ghi chú: "đọc sai" = trong một lần giơ tờ, thiết bị đọc ra ít nhất một mệnh giá khác mệnh giá thật. "Lần đọc nhầm trên nền" = số lần thiết bị đọc một mệnh giá khi trước camera không có tiền.
