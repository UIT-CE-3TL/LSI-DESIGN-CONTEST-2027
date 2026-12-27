# 09 – Phần mềm trên Raspberry Pi

← [08_CHAY_TU_A_DEN_Z.md](08_CHAY_TU_A_DEN_Z.md) · [Mục lục](README.md) · [10_GIOI_HAN_VA_VIEC_TIEP.md](10_GIOI_HAN_VA_VIEC_TIEP.md) →

Code: `pi/`. Thiết kế: `../docs/thiet_ke/TONG_QUAN.md` mục 4 (trạng thái), `../docs/thiet_ke/PHAN_CUNG.md` mục 3 (SPI).

---

## 1. Pi làm gì, FPGA làm gì

```text
camera ─► Pi: phát hiện chuyển động ─► Pi: cắt ô vuông, thu 64×64 ─► FPGA: CNN M8 ─► (lớp, margin, số chu kỳ)
                                                                                    │
                     loa ◄─ Pi: ghép câu tiếng Việt ◄─ Pi: bỏ phiếu K/N ◄────────────┘
```

FPGA chỉ làm phần nặng nhất (3,8 triệu phép nhân-cộng mỗi khung). Mọi thứ còn lại chạy trên Pi.

**Về điện năng:** Pi 5 chỉ là nền tảng thử nghiệm (prototype) vì board ZERO7 được thiết kế để gắn lên Pi. Pi tốn điện hơn nhiều so với một
vi điều khiển nhỏ. Trạng thái CHỜ (dưới đây) giảm phần CNN, nhưng không biến Pi thành thiết bị tiết kiệm điện. Điểm này đã ghi trong
`../docs/thiet_ke/TONG_QUAN.md` và trong danh sách câu hỏi giám khảo.

## 2. Máy trạng thái (`money_reader.py`)

```text
TẮT ──(chạy chương trình)──► CHỜ        camera xét 5 khung/giây, CHỈ phát hiện chuyển động, CNN không chạy
CHỜ ──(chuyển động lớn)────► ĐỌC        CNN chạy mỗi khung, bỏ phiếu K/N
ĐỌC ──(chỉ thấy nền --ve-cho giây, mặc định 3)──► CHỜ
CHỜ ──(không có tiền --ngu phút, mặc định 3)────► CHỜ chậm (1 khung/giây)
CHỜ chậm ──(chuyển động lớn)──► ĐỌC
```

Khi chuyển sang ĐỌC, bộ bỏ phiếu được làm mới (`vote.reset()`), để phiếu cũ không ảnh hưởng lần đọc mới.

## 3. Ba backend

| `--backend` | Suy luận bằng | Dùng khi |
|---|---|---|
| `fake` | kết quả giả: cứ 20 khung đổi một "mệnh giá", có cả đoạn nền | thử camera, máy trạng thái, âm thanh khi chưa có mô hình |
| `golden` | `golden_int.py` trên CPU Pi | đã có `export_<run>/qparams.npz`; kết quả **giống hệt** FPGA, chỉ chậm hơn |
| `spi` | FPGA qua SPI (`spi_link.py`) | đã nạp bitstream |

`golden` và `spi` đọc `export_<run>/qparams.npz` (để biết kích thước ảnh, màu hay xám, và f_logit đổi margin sang số thực) và
`export_<run>/nguong.json` (T, K, N). Có thể ghi đè bằng `--T`, `--K`, `--N`.

## 4. Nguồn khung hình (`--source`)

| Giá trị | Đọc từ |
|---|---|
| `camera` | Picamera2 (cài `python3-picamera2`), 640×480 |
| đường dẫn thư mục | mọi ảnh `.jpg/.png/.bmp` trong thư mục, theo thứ tự tên file; thời gian giả lập bằng `--fps` (mặc định 4) |
| đường dẫn video | đọc bằng OpenCV; thời gian giả lập bằng `--fps` |

Nhờ vậy chạy được cả chương trình trên laptop với ảnh/video đã quay (`08_CHAY_TU_A_DEN_Z.md` bước A7).

## 5. Các tùy chọn khác

| Tùy chọn | Ý nghĩa |
|---|---|
| `--run M8_64c` | lượt chạy có `export_<run>/` |
| `--no-sound` | chỉ in `[LOA] ...`, không phát âm thanh |
| `--audio-device plughw:1,0` | chọn loa USB (xem số card bằng `aplay -l`) |
| `--cho-fps 5` | tốc độ xét chuyển động ở CHỜ (camera thật) |
| `--ve-cho 3` | số giây chỉ thấy nền thì về CHỜ |
| `--ngu 3` | số phút không có tiền thì sang CHỜ chậm |
| `--spi-mhz 5` | tốc độ SPI |
| `--frames 300` | dừng sau 300 khung (0 = chạy mãi) |
| `--log pi/log.csv` | ghi từng khung: số khung, giây, trạng thái, lớp, margin, sự kiện |

Khi kết thúc, chương trình in: số khung, số lần CNN chạy (tỉ lệ khung), số sự kiện, thời gian trung bình của tiền xử lý, suy luận, và
(với `spi`) thời gian tính trên FPGA = số chu kỳ ÷ 20 MHz.

## 6. Phát hiện chuyển động (`chuyen_dong.py`)

Thu khung về ảnh xám 80×60, lấy hiệu tuyệt đối với khung trước, đếm tỉ lệ điểm ảnh đổi hơn 25 mức xám. Tỉ lệ lớn hơn 8% thì coi là "có chuyển
động lớn". Rất nhẹ so với chạy CNN. Hai con số 25 và 8% là giá trị khởi đầu, **cần chỉnh khi thử với camera thật**.

## 7. Đọc số tiếng Việt (`doc_so.py`)

`doc_so(n)` đổi số thành danh sách từ, theo quy tắc giọng phổ thông:

| Số | Đọc |
|---|---|
| 1.000 | một nghìn |
| 15.000 | mười lăm nghìn |
| 21.000 | hai mươi mốt nghìn |
| 24.000 | hai mươi tư nghìn |
| 105.000 | một trăm lẻ năm nghìn |
| 1.005.000 | một triệu không trăm lẻ năm nghìn |

- `cau_mot_to(20000)` → "hai mươi nghìn đồng" (chế độ 1).
- `cau_nhieu_to([50000, 50000, 10000])` → "hai tờ năm mươi nghìn, một tờ mười nghìn, tổng một trăm mười nghìn đồng" (chế độ 2, đã viết
  sẵn).
- `python3 pi/doc_so.py` chạy bộ tự kiểm tra; ngày 10/12 in "✓ Tất cả đúng".

## 8. Âm thanh (`am_thanh.py`)

- Chế độ 1 có sẵn giọng AI trong `pi/giong_doc/` (commit): mỗi **câu** một file, ví dụ `tien_20000.wav` = "hai mươi nghìn đồng" (`CAU_NGUYEN`).
  Có file cả câu thì phát luôn. Nếu `data/class2_money/am_thanh/` có file `.wav` (nhóm tự ghi) thì dùng thư mục đó thay cho giọng AI.
- Không có file cả câu thì ghép từng từ: mỗi **từ** là một file `.wav` ghi sẵn, trong `data/class2_money/am_thanh/` (không commit). Tên file viết không dấu, ví dụ `hai.wav`,
  `muoi.wav` ("mươi"), `muoi_huyen.wav` ("mười"), `mot_sac.wav` ("mốt"), `lam.wav` ("lăm"), `dong.wav`. Bảng đủ ở `TEN_FILE`.
- Câu cố định: `chua_ro.wav` ("chưa rõ, đưa lại gần"), `da_bat.wav`, `tat.wav`.
- `Loa.noi(words)` ghép các file thành **một** file tạm (thư viện `wave` có sẵn), chèn 0,15 giây lặng ở dấu phẩy, rồi gọi `aplay`. Thiếu
  file nào thì chỉ in chữ, không dừng chương trình.
- Mọi file phải cùng định dạng (đề xuất mono 16 kHz, 16 bit), vì ghép thẳng dữ liệu mẫu.

```bash
$ python3 pi/am_thanh.py --kiem-tra          # liệt kê file còn thiếu
$ python3 pi/am_thanh.py 110000              # thử đọc "một trăm mười nghìn đồng"
```

## 9. SPI (`spi_link.py`)

Bản đề xuất, khớp `../docs/thiet_ke/PHAN_CUNG.md` mục 3. Pi là master, chế độ SPI 0, mỗi lệnh một giao dịch:

| Lệnh | Pi gửi | FPGA trả |
|---|---|---|
| `0x10` RUN_M8 | 0x10 + S·S·3 byte ảnh theo hàng, mỗi điểm R, G, B | (bỏ qua); FPGA tính khi nhận đủ |
| `0x02` STATUS | 0x02, 0x00 | byte 2: bit 0 = 1 nếu xong |
| `0x03` RESULT | 0x03, 0x00 + 9 byte 0 | 1 byte lớp, 4 byte margin int32, 4 byte số chu kỳ (big-endian) |
| `0x04` LOGITS | 0x04, 0x00 + 40 byte 0 | 10 logit int32 (gỡ lỗi) |

Ảnh 64×64 màu = 12.288 byte, lớn hơn giới hạn mặc định 4.096 byte của `spidev`: thêm `spidev.bufsiz=65536` vào
`/boot/firmware/cmdline.txt` (cần kiểm tra trên board).

---

← [08_CHAY_TU_A_DEN_Z.md](08_CHAY_TU_A_DEN_Z.md) · [Mục lục](README.md) · [10_GIOI_HAN_VA_VIEC_TIEP.md](10_GIOI_HAN_VA_VIEC_TIEP.md) →
