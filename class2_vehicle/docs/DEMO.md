# Kế hoạch demo – Class 2

Demo phải cho giám khảo thấy hai điều: hệ thống **đếm và định vị xe theo thời gian thực trên ZERO7**, và **tốc độ trả kết quả**, vì đề thi yêu cầu trình bày tốc độ. Thuyết trình ngày 05/03/2027 theo hình thức hybrid, 10 phút, tối đa 10 slide, cộng 5 phút hỏi đáp.

## 1. Bố trí

```
 Màn hình / laptop chiếu video giao thông (đoạn dành riêng cho demo)
            ▲
            │ camera Pi quay màn hình
 Raspberry Pi 5 ──(header 40 chân, SPI)── ZERO7 (FPGA XC7S25 chạy mạng)
            │
            ▼ HDMI
 Màn hình kết quả: khung hình + chấm màu tại từng xe + số xe mỗi loại + thời gian mỗi khung
```

| Thành phần | Vai trò |
|---|---|
| Video demo | Đoạn video nhóm **tự quay**, chưa dùng để huấn luyện hay test (xem [`VIDEO_VA_GAN_NHAN.md`](VIDEO_VA_GAN_NHAN.md), mục 3) |
| Raspberry Pi 5 + camera | Lấy khung hình, cắt vùng quan sát, đổi xám 96×96, gửi sang FPGA, nhận 144 mã lớp, đổi ô ra xe, đếm, vẽ |
| ZERO7 | Chạy toàn bộ mạng CNN, trả lưới mã lớp và số chu kỳ clock đã tính |
| Màn hình kết quả | Hiển thị cho giám khảo |

## 2. Ba chế độ chạy (chuẩn bị cả ba)

| Chế độ | Lệnh (trong `class2_vehicle/` trên Pi) | Khi nào dùng |
|---|---|---|
| **Chính**: camera quay màn hình | `python3 pi/vehicle_counter.py --source camera --backend spi --run F8_96g --show` | Trình diễn thời gian thực |
| Dự phòng 1: Pi đọc thẳng file video | `... --source video_demo.mp4 --backend spi ...` | Camera hoặc ánh sáng tại chỗ gây lỗi |
| Dự phòng 2: ảnh trên thẻ SD | `... --source ~/anh_demo --backend spi --save pi/captures` | Không có màn hình phụ; hoặc cần kết quả cố định để chụp lại |

Nếu FPGA gặp sự cố, chạy `--backend golden` (mô hình số nguyên trên CPU của Pi). Kết quả giống hệt FPGA nhưng chậm hơn; nói rõ với giám khảo là đang chạy chế độ dự phòng.

## 3. Màn hình kết quả hiển thị gì

- Khung hình gốc, viền trắng quanh vùng quan sát.
- Chấm màu tại tâm từng xe: đỏ ô tô, vàng xe máy, xanh dương xe buýt, xanh lá xe tải.
- Dòng đếm: số xe mỗi loại trong khung hiện tại.
- Thời gian: thời gian suy luận mỗi khung và thời gian tính trên FPGA (số chu kỳ ÷ 20 MHz).

Cuối buổi chạy, `vehicle_counter.py` in số khung/giây và thời gian trung bình từng khâu (tiền xử lý, suy luận gồm SPI + FPGA, đổi ô ra xe, vẽ). Đây là số liệu cho slide "Kết quả" và cho báo cáo.

## 4. Rủi ro và cách kiểm tra sớm

| Rủi ro | Kiểm tra khi nào | Cách xử lý |
|---|---|---|
| Camera quay màn hình làm ảnh khác video gốc (lóa, sọc nhiễu) | Ngay khi mượn được Pi | So số đếm giữa `--source camera` và `--source video.mp4`; nếu tụt nhiều thì huấn luyện thêm với khung "camera nhìn màn hình", chỉnh độ sáng và góc |
| SPI không truyền được (jumper JP9/JP11, tốc độ) | Tuần 6 (11–17/01) | Hỏi BTC/thầy về jumper; bắt đầu `--spi-mhz 1` rồi tăng dần; dự phòng truyền song song qua GPIO |
| Mạng đếm sai nhiều trên video demo | Trước 21/12, đo trên tập test giống cảnh demo | Thêm dữ liệu giống cảnh demo; chọn vùng quan sát hợp lý |
| Thiết bị hỏng hoặc thiếu khi thi | Trước ngày thi | Mang dự phòng: cáp, thẻ SD có sẵn hệ điều hành + repo + video; ảnh và video quay màn hình kết quả để chiếu nếu không chạy trực tiếp được |
| Thi hybrid, trình bày từ xa | Hỏi BTC | Quay sẵn video hệ thống chạy thật (có đồng hồ thời gian) để chiếu; chuẩn bị chạy trực tiếp qua camera thứ hai nếu được |

## 5. Câu hỏi cần hỏi BTC

1. Nhóm chưa đăng ký class nào. Có đúng là chỉ cần nộp báo cáo cuối và báo cáo tổng hợp trước 31/01/2027 để dự thi không, hay phải báo trước cho BTC?
2. Đề tài đếm và định vị xe có hợp lệ cho Class 2 không? Class 2 được chấm theo tiêu chí nào (độ chính xác, tốc độ, demo, ý tưởng)?
3. Ngày thi có yêu cầu chạy trên dữ liệu của BTC không, hay nhóm tự chọn nguồn video?
4. Với hình thức hybrid, nhóm trình diễn hệ thống thế nào (chạy trực tiếp qua camera, hay chiếu video quay sẵn)?
5. Ý nghĩa của jumper JP9/JP11 ("CUT") trên đường SPI của ZERO7.

Email mẫu (bản tiếng Anh để gửi, kèm bản tiếng Việt để đọc): [`EMAIL_MAU.md`](EMAIL_MAU.md), Email 3.

## 6. Danh sách kiểm tra trước ngày thi

- [ ] Bitstream cuối cùng đã nạp vào flash (khởi động là chạy), có bản `.bit` dự phòng
- [ ] Pi khởi động, chạy `vehicle_counter.py` với cả ba chế độ
- [ ] Video demo, ảnh demo, video quay sẵn kết quả chạy thật trên thẻ SD và USB dự phòng
- [ ] Đã đo: số khung/giây, thời gian từng khâu, tài nguyên FPGA, F1 trên tập test giống cảnh demo
- [ ] Slide có ghi nguồn mọi video không do nhóm tự quay
- [ ] Đã chạy thử toàn bộ buổi demo ít nhất 2 lần, có bấm giờ 10 phút
