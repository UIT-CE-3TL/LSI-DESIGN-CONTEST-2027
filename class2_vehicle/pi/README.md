# Raspberry Pi 5 – chương trình đếm xe

Pi lo phần quanh FPGA: lấy khung hình, cắt vùng quan sát, đổi sang ảnh xám 96×96, gửi sang FPGA, nhận lưới mã lớp, đổi ô sáng thành xe, đếm và hiển thị. Pi dùng chung file tiền xử lý và hậu xử lý với phần huấn luyện (`../model/preprocess.py`, `../model/postprocess.py`). Nhờ vậy ảnh gửi sang FPGA xử lý giống hệt ảnh mô hình đã học.

| File | Nội dung |
|---|---|
| `vehicle_counter.py` | Chương trình chính: nguồn khung hình, 3 chế độ suy luận, vẽ kết quả, đo thời gian từng khâu |
| `spi_link.py` | Giao thức SPI Pi ↔ FPGA (bản đề xuất; RTL `spi_slave` viết theo đúng giao thức này) |

## Ba chế độ suy luận

Nhờ ba chế độ này, người phụ trách tích hợp làm được phần mềm Pi ngay từ tuần đầu, không phải chờ RTL.

| `--backend` | Khi nào dùng | Cần gì |
|---|---|---|
| `fake` | Thử camera, hiển thị, đo thời gian khi chưa có mô hình | Không cần gì |
| `golden` | Chạy mô hình số nguyên trên CPU của Pi. Kết quả giống hệt FPGA sẽ cho, nhưng chậm hơn | `../model/export_<run>/qparams.npz` |
| `spi` | Chạy thật trên FPGA | Bitstream đã nạp; SPI đã bật; `spidev.bufsiz` đã tăng |

## Lệnh mẫu (chạy trong `class2_vehicle/`)

```bash
python pi/vehicle_counter.py --source camera --backend fake --show
python pi/vehicle_counter.py --source ~/anh_test --backend golden --run F8_96g --save pi/captures
python pi/vehicle_counter.py --source video_giao_thong.mp4 --backend spi --run F8_96g --show --spi-mhz 8
```

- `--roi x0,y0,cạnh`: vùng quan sát vuông theo điểm ảnh của khung gốc. Bỏ trống thì lấy ô vuông ở giữa khung.
- Bấm `q` để thoát cửa sổ hiển thị. Cuối chương trình in số khung/giây và thời gian trung bình của từng khâu (`pre` tiền xử lý, `infer` suy luận, `post` gộp ô và đếm, `draw` vẽ và hiển thị).

## Giao thức SPI (tóm tắt, chi tiết trong `spi_link.py`)

| Lệnh | Pi gửi | FPGA trả |
|---|---|---|
| `0x01` FRAME | `0x01` + 9.216 byte ảnh xám theo hàng | – |
| `0x02` STATUS | `0x02 0x00` | Byte thứ 2, bit 0 = đã tính xong |
| `0x03` RESULT | `0x03 0x00` + 148 byte `0x00` | Từ byte thứ 3: 144 mã lớp theo hàng, rồi 4 byte số chu kỳ (big-endian) |

SPI0 của Pi nối vào FPGA như sau: MOSI GPIO10 → A6, MISO GPIO9 → A7, SCLK GPIO11 → A8, CE0 GPIO8 → D9. Trên đường SPI này có jumper JP9 và JP11 được đánh dấu "CUT". Ý nghĩa của hai jumper này phải hỏi BTC hoặc người cho mượn board trước khi dùng SPI.

## Cài đặt trên Pi

Xem mục "Raspberry Pi" trong [`../docs/HUONG_DAN_MAY_BAN.md`](../docs/HUONG_DAN_MAY_BAN.md).
