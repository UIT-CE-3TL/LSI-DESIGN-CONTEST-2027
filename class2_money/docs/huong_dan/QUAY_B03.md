# Quay buổi b03: tường + đèn cố định, giữ tờ yên (15/12/2026)

Vì sao quay lại: video b01/b02 (cầm tay, lật nhanh, nhiều nơi) làm mạng đọc sai nhiều ở nơi lạ và với tờ mới (NHAT_KY 14–15/12).
Buổi b03 định nghĩa **cách dùng chuẩn của thiết bị**: camera cố định, nền và đèn cố định, người dùng đưa tờ vào đúng chỗ và **giữ yên**.
Demo (trực tiếp hay video quay sẵn) và tập test trong báo cáo đều theo đúng cách này.

## 1. Dựng chỗ quay (làm một lần, giữ nguyên suốt buổi)

| Thứ | Cách đặt |
|---|---|
| Bức tường | Tường trơn, một màu (tường khu b01 dùng được). Không có tranh, ổ điện trong khung hình |
| Ánh sáng | Đóng rèm, cửa sổ (ánh sáng ngoài đổi theo giờ). Bật đèn trần + **một đèn bàn chiếu xiên** vào chỗ đưa tờ (không chiếu thẳng vào camera, không để chói trên tờ polymer) |
| Điện thoại | Đặt trên giá cố định, quay ngang hay dọc như lần trước, cách tường khoảng 60–80 cm. **Không chạm vào giá cả buổi** |
| Chỗ đưa tờ | Tờ cách camera khoảng 25–30 cm, nằm giữa khung, chiếm khoảng 1/2–2/3 bề ngang ô vuông giữa khung. Dán một mẩu băng dính trên bàn chỗ đặt khuỷu tay để lần nào cũng như nhau |

Quay thử 5 giây, mở xem: tờ to, rõ, không chói, không bị cắt mép là được.

## 2. Mỗi video (một tờ), khoảng 20 giây

1. Đưa tờ vào chỗ, mặt trước hướng camera, **bấm quay**.
2. Giữ yên khoảng 3 giây → xoay **chậm** sang mặt sau → giữ yên 3 giây. Lặp 2–3 lần.
3. Thỉnh thoảng nghiêng nhẹ (khoảng 15°) hoặc dịch nhẹ lên xuống – nhưng không lật nhanh.
4. Cất tờ rồi bấm dừng (đoạn cuối trống được cắt như lần trước).

## 3. Danh sách video (57 video, khoảng 20 phút quay)

- Dùng **đúng 6 tờ như lần trước** cho mỗi mệnh giá (t01…t06 là cùng tờ thật) để giữ nguyên cách chia: t01–t03 train, t04 val, t05–t06 test.
- Tên: `<mệnh giá>_<mã tờ>_b03_thang_codinh`, ví dụ `50000_t01_b03_thang_codinh`, `500000_t06_b03_thang_codinh`.
  9 mệnh giá × 6 tờ = 54 video.
- Ba video nền, mỗi video 20 giây (tường trống, có lúc đưa bàn tay không cầm gì vào khung):
  `nen_x_b03_thang_trong` (train), `nen_x_b03_thang_trongval` (val), `nen_x_b03_thang_trongtest` (test).

## 4. Đưa lên Drive

Thư mục mới `LSI_tien_b03` (để phẳng, không cần thư mục con). Tải về và xử lý như mục 2.5–2.6 của `VIEC_CUA_BAN.md`, nhưng:
khung ra `data/class2_money/frames_b03/`, bảng chia tập `split_b03.csv`, nguồn `single_b03` (lệnh cụ thể ở checklist).
