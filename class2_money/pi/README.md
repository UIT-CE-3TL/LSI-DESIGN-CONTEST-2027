# Raspberry Pi – chương trình đọc tiền (chế độ 1)

Pi lo phần quanh FPGA: lấy khung hình, phát hiện chuyển động ở trạng thái Chờ, cắt vùng tờ tiền, gửi sang FPGA, bỏ phiếu nhiều khung, ghép câu đọc tiếng Việt và phát âm thanh. Pi dùng chung tiền xử lý và thuật toán bỏ phiếu với phần đánh giá trên laptop (`../model/chung/preprocess.py`, `../model/chung/bo_phieu.py`), giống cách `class2_vehicle/pi/` dùng chung file với `class2_vehicle/model/`.

| File | Nội dung |
|---|---|
| `money_reader.py` | Chương trình chính: máy trạng thái Tắt/Chờ/Đọc (chế độ 1; chế độ 2 chưa có), 3 backend `fake`/`golden`/`spi`, đo thời gian từng khâu |
| `spi_link.py` | Giao thức SPI Pi ↔ FPGA (`../docs/thiet_ke/PHAN_CUNG.md` mục 3) |
| `chuyen_dong.py` | Phát hiện chuyển động rất nhẹ cho trạng thái Chờ |
| `doc_so.py` | Đổi số tiền thành câu đọc tiếng Việt, có tự kiểm tra |
| `am_thanh.py` | Phát file `.wav`: cả câu nếu có, không thì ghép từng từ |
| `giong_doc/` | 12 file giọng đọc AI cho chế độ 1 (commit), nguồn và cách tạo lại trong `giong_doc/README.md` |
| `tao_giong_doc.py` | Tạo lại giọng AI trên laptop (không chạy trên Pi) |

Giải thích: [`../documentation/09_PHAN_MEM_PI.md`](../documentation/09_PHAN_MEM_PI.md). Cài đặt và chạy: [`../documentation/08_CHAY_TU_A_DEN_Z.md`](../documentation/08_CHAY_TU_A_DEN_Z.md) Phần C.

```bash
python3 pi/doc_so.py                                                     # tự kiểm tra đọc số
python3 pi/money_reader.py --source camera --backend fake                # thử camera, máy trạng thái, loa
python3 pi/money_reader.py --source camera --backend golden             # M16 số nguyên trên CPU Pi
```

Ba backend giống `class2_vehicle/`: `fake` để làm phần mềm Pi trước khi có mô hình, `golden` chạy mô hình số nguyên trên CPU Pi (kết quả giống hệt FPGA, chậm hơn), `spi` chạy thật trên FPGA.

## Kiểm tra FPGA thật (H5, 21/12)

`python3 pi/kiem_tra_fpga.py` đọc STATUS. Thêm `--n 20` để gửi 20 ảnh kiểm thử của mô hình chốt (`model/exports/export_M16_64c_ck5_s2_w4f8/testvec/`) và so với golden.
Cần bật SPI (`sudo raspi-config`) và thêm `spidev.bufsiz=65536` vào `/boot/firmware/cmdline.txt`.

## Kiểm chứng M16 trước khi demo

Chạy trong `class2_money`, dùng Python 3.10+, NumPy và Pillow. Thư mục kết quả phải mới cho mỗi lần đo.

### 1. Thử trên laptop

```bash
python3 pi/am_thanh.py --kiem-tra
python3 -m unittest discover -s pi -p test_reader.py -v
iverilog -g2012 -s tb_spi_slave -o spi.vvp rtl/spi_slave.v tb/tb_spi_slave.v
vvp spi.vvp +vcd
iverilog -g2012 -s tb_spi_slave '-Ptb_spi_slave.S=64' -o full.vvp rtl/spi_slave.v tb/tb_spi_slave.v
vvp full.vvp
python3 pi/benchmark.py --backend cpu --out do_cpu
```

Mở `spi_slave.vcd` bằng GTKWave. Bản 4×4 tiện xem từng byte. Bản 64×64 truyền đủ 12.288 byte ảnh.
Mỗi bản phải hiện PASS TC01 đến TC10. Chạy thêm `bash tb/chay_tb.sh` trong WSL với Verilator 5 để kiểm tra toàn mạch.

| Ca thử | Điều kiện đạt |
|---|---|
| TC01–03 | 1, 2, 4 MHz. Ghi đúng địa chỉ và dữ liệu RGB → CHW, một xung start, đọc đúng STATUS, RESULT và 10 logit |
| TC04–05 | Ngắt giữa byte hoặc thiếu byte không khởi động lõi. Byte thừa không chạy lại |
| TC06–08 | Lệnh lạ không ghi ảnh. Nhận được hai ảnh liên tiếp ở spi_slave và phục hồi sau reset |
| TC09 | STATUS bằng 0 khi chưa xong, Pi cần bỏ qua RESULT |
| TC10 | 5 độ lệch pha ở 4 MHz. Mô phỏng số chưa đánh giá được metastability trên board |

Trên H4, RUN bị ngắt trước byte cuối có thể để lại STATUS=1 của ảnh trước.
`tb_money_top.v` thử trường hợp này sau ảnh đầu. Driver yêu cầu thấy 0 rồi 1 sau RUN.
Nếu hệ điều hành tạm dừng Pi suốt thời gian tính, driver cũng bỏ kết quả đó.
Khi có lỗi, kiểm tra đường truyền và chạy lại sau khi board đã rảnh. H4 chưa có số thứ tự ảnh.

### 2. Thử loa trên Pi

```bash
python3 pi/am_thanh.py 1000
python3 pi/am_thanh.py 10000
python3 pi/am_thanh.py 50000
python3 pi/money_reader.py --backend fake --source camera
```

Kiểm tra tự động xác nhận dữ liệu 12 câu chế độ một tờ. Nhờ người nghe ghi lại 9 mệnh giá
theo thứ tự ngẫu nhiên và 3 câu trạng thái rồi đối chiếu. Trình phát dùng stdin của aplay,
ưu tiên giọng tự ghi nếu đủ cả câu hoặc đủ từng từ. Xem [nguồn giọng](giong_doc/README.md).

### 3. Đo trên cùng Raspberry Pi và ZERO7

```bash
python3 pi/kiem_tra_fpga.py --n 20 --spi-mhz 1
python3 pi/kiem_tra_fpga.py --n 20 --spi-mhz 4
python3 pi/benchmark.py --backend both --repeat 3 --spi-mhz 4 --out do_pi
```

Nạp bitstream M16 H4, clock 20 MHz. Kiểm tra cả hai tốc độ khớp 20/20 gồm 10 logit trước khi đo.
Thêm `--plot` nếu đã cài matplotlib để xuất `latency.png`. `frames.csv` lưu từng lượt,
`summary.md` có trung bình, trung vị, P95, FPS và tỷ số thời gian. CPU dùng golden NumPy,
SPI dùng FPGA. Mỗi bên bỏ một lượt khởi động và chạy cùng thứ tự ảnh đã tiền xử lý.
`match` so lớp và margin nguyên với golden, `correct` so lớp với nhãn thật. Sai golden trả mã khác 0.
Không cộng `core_ms` vào `wait_ms` lần nữa. Không dùng kết quả CPU laptop thay Pi.

### 4. Chấm từng lần giơ tờ

```bash
mkdir thu_tien
python3 pi/money_reader.py --backend spi --label 20000 --log thu_tien/lan01.csv
python3 pi/money_reader.py --backend spi --label 0 --log thu_tien/lan02.csv
python3 pi/analyze_log.py thu_tien --out thong_ke
```

Một CSV cho mỗi lần thử. Bắt đầu với khung trống, giơ một tờ khoảng 5 giây, rút tờ rồi Ctrl+C.
Với nhãn 0, thử chuyển động khi không có tiền. Lặp cho 9 mệnh giá và backend golden.
Chỉ đưa lượt hoàn thành vào thư mục chấm. `trials.csv` lưu từng lượt và `safety.md` tổng hợp.
Lượt vừa đúng vừa sai tính sai. Nền có mẫu số riêng.

`decision_ms` tính từ đầu vòng lặp, gồm mở camera và chờ. `audio_ms` gồm cả chờ phát xong.
Muốn đo từ lúc giơ đến khi nghe âm đầu tiên cần đối chiếu video. `played` chỉ xác nhận aplay
chạy thành công. Kiểm tra loa riêng. Tách log giả lập và lượt lỗi khỏi kết quả board thật.

