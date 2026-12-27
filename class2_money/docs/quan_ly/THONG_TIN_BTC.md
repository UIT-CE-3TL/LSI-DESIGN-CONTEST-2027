# Thông tin từ ban tổ chức (Slack `lsidesigncontest2027`, đọc ngày 27/12/2026)

Chỉ ghi những điều liên quan tới nhóm (Class 2, board ZERO7, Raspberry Pi 5). Trích theo trả lời trong thread Slack và trang đề
[`shiyou_1e.html`](https://www.lsi-contest.com/shiyou_1e.html). Khi BTC trả lời thêm thì cập nhật file này.

## Quy định

| Vấn đề | Trả lời của BTC | Ảnh hưởng tới nhóm |
|---|---|---|
| Class 2 có những level nào | Trang đề: Class 2 chỉ có **Level 3**, board bắt buộc là ZERO7, đề tài tự do | Nhóm đúng hạng mục (Class 2 Level 3) |
| "Ảnh kiểm thử do BTC đưa" và "camera thời gian thực" có áp cho Class 2 Level 3 không (Justin_ITB) | YuheiNagao: **không áp cho Class 2 Level 3**; CNN cũng không bắt buộc, thuật toán và kiến trúc nào cũng được | Không bắt buộc chấm ảnh của BTC; vẫn nên demo camera thời gian thực vì đó là điểm mạnh của đề tài |
| Báo cáo cuối: định dạng, số trang (nam_vb) | YuheiNagao: tùy nhóm; **nên có phần tóm tắt kiểu abstract**; quá dài thì khó đọc, quá ngắn thì không chấm được | Báo cáo 31/01: thêm trang tóm tắt đầu, phần chính vừa phải |
| Báo cáo tổng hợp XC7S25 phải gồm cả hệ thống hay chỉ lõi CNN (nam_vb, cho Class 1 Level 3) | "Tùy cách các bạn trình bày, thuyết phục được là được" | Nhóm đã tổng hợp cả `money_top` (lõi + SPI) trên XC7S25 |
| Báo cáo XC7S25 dùng để làm gì (thread của thầy Nagao) | "XC7S25 chỉ để so sánh giữa các đội" | |
| Cách chọn Class (tin tiếng Nhật của thầy Nagao, tóm tắt) | Chọn Class 2 để tránh đấu với đội dùng board FPGA mạnh ở bài nhận dạng ảnh; khi đó phải thắng bằng **demo hấp dẫn** hoặc đề tài khác nhận dạng ảnh. Đây là ý kiến riêng của thầy | Nhấn mạnh demo thiết bị đọc tiền cho người khiếm thị chạy thật |
| Đi Nhật | Đội vào chung kết được mời sang Nhật, **chỉ hỗ trợ một phần** chi phí đi lại | |
| Tên Slack | Đổi thành `TenHo_TruongHoc`; ai không rõ trường sẽ bị xóa khỏi workspace | Thành viên khác vào Slack thì đổi tên ngay |
| Mượn ZERO7 ở Việt Nam | PGS. Lâm Đức Khải (UIT, khaild@uit.edu.vn) | |

## Phần cứng

### Cắm ZERO7 lên Raspberry Pi 5

- Lỗi (SojuOchiai_Chiba): đầu nối đen bên trái ZERO7 chạm vỏ kim loại cổng USB của Pi 5 trước khi header 40 chân cắm hết.
- Cách các đội đã dùng (MuhammadHafiz_Telkom): chèn **header cái 2×20 chồng (stackable female header) chân dài** cho Raspberry Pi giữa Pi và ZERO7.
  SojuOchiai xác nhận: ZERO7 được thiết kế để dùng với header nối dài khi gắn lên Pi 5.
- **Không ấn mạnh** khi chưa có header nối dài.

### Chân JTAG của bản board màu trắng "Q-SPARC ZERO7 / SMART NINJA"

Bản này khác board trong `Initialize_20260618_EN.pdf`. JTAG là header cái 10 chân cạnh U7/U8 (đánh số 1–10 trên board).
YukiImamura_Kyutech (BTC) trả lời:

| Tín hiệu | Chân |
|---|---|
| VREF | 9 |
| GND | 8 |
| TCK | 7 |
| TMS | 4 |
| TDI | 5 |
| TDO | 6 |

Bản giống ảnh trong `Initialize` (trang 42) thì nối theo nhãn in trên board: Vref, TMS, TCK, TDO, TDI, GND.
**Board của nhóm (S/N 12) là bản trắng** (xem ảnh chụp 27/12), nên dùng bảng trên. Để LED và jack nguồn về phía mình thì lỗ 1 ở ngoài cùng bên trái;
lỗ 4 có vệt sơn trắng:

![Chân JTAG trên board của nhóm](../../figures/so_do/jtag_board_trang.png)

### Code mẫu camera + SPI của BTC (`camera-example.zip`, YukiImamura_Kyutech, kênh technical-announce)

Thiết kế mẫu: Pi chụp 640×480, thu về 160×120, gửi qua SPI 8 MHz cho ZERO7 lọc ảnh (blur, edge, gray), nhận lại và hiện lên HDMI.
Đối chiếu với thiết kế của nhóm (27/12):

| Điểm | Code mẫu | Nhóm (`money_top`, `pi/spi_link.py`) | Kết luận |
|---|---|---|---|
| Chân | B13 clock; A6 MOSI, A7 MISO, A8 SCLK, D9 CE0; LVCMOS33 | Giống hệt | Xác nhận lần thứ ba (sau bảng chân và trang 31 `Initialize`) |
| Pull-up | `PULLUP TRUE` cho MOSI, SCLK, CE0 | Chưa có | **Đã thêm** vào `money_top.xdc` (27/12), cần chạy lại Vivado |
| LED | R3, R2 (D5, D6, bank 34) với LVCMOS33 | A10, B10 (D3, D9, bank 15) | File mẫu dùng LVCMOS33 cho R3/R2, nên bank 34 nhiều khả năng cũng 3,3 V; giữ A10/B10 vẫn đúng, không cần đổi |
| Chế độ SPI | mode 0, `xfer2` | mode 0, `writebytes2` + `xfer2` | Giống |
| Giới hạn 4096 byte của spidev | Gửi từng hàng ảnh để mỗi lần gửi < 4096 byte | Gửi cả ảnh 12.289 byte một lần, cần `spidev.bufsiz=65536` | Cách của nhóm vẫn đúng, nhưng **bắt buộc** đặt `bufsiz`; nếu không đặt được thì phải đổi sang gửi từng phần |
| Tốc độ SCLK | 8 MHz, FPGA lấy mẫu bằng 100 MHz (MMCM), ghi "SCLK ≤ clk/10" | 4 MHz, lấy mẫu bằng 20 MHz | Nhóm ở clk/5, mô phỏng còn khoảng 100 ns dư. **Thử 1 MHz trước, rồi 4 MHz** |
| Bật SPI trên Pi | `dtparam=spi=on` trong `/boot/firmware/config.txt` | `raspi-config` (ghi cùng dòng đó) | Giống |
| Camera | `Picamera2`, `RGB888` (byte xếp B, G, R), không khóa phơi sáng | Giống, đã đảo B, G, R → R, G, B | Giống |
| Kiểm tra kết nối | Byte đầu trả về `0xA5`; `0x00`/`0xFF` là chưa nạp hoặc sai dây MISO, GND | Đọc STATUS phải ra 0x0 hoặc 0x1 | Nếu STATUS ra 0xFF hoặc giá trị khác 0x0, 0x1: kiểm đã nạp bitstream chưa, dây MISO, GND |
