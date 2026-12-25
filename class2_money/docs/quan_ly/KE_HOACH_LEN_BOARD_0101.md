# Kế hoạch 26/12 → chiều T3 29/12/2026: hiểu sâu Class 2 và chạy thật trên phần cứng (Thắng, Thịnh)

**Gặp thầy: chiều T3 29/12/2026** (đổi từ T6 01/01). Còn 3 ngày rưỡi: T7, CN, T2 và sáng T3.

Gộp hai việc:

1. **Học:** coi như chưa biết gì về Class 2. Đến chiều T3 cả hai người tự giải thích được dữ liệu, mô hình, lượng tử hóa, an toàn,
   phần mềm Pi, SPI và tổng thể RTL mà không nhìn tài liệu. Lộ trình đọc gộp từ `docs/huong_dan/LO_TRINH_BAO_CAO_THAY_2512.md`,
   sắp theo đúng việc phần cứng của từng ngày. Phần đọc Verilog từng dòng làm tiếp sau buổi gặp (mục cuối).
2. **Làm:** chế độ 1 chạy trọn trên phần cứng thật ở cảnh chuẩn (tường trơn, đèn cố định, camera cố định):
   camera → Pi 5 → SPI → FPGA ZERO7 → bỏ phiếu → loa đọc mệnh giá, kèm số đo thật và video demo.

**Không làm trước buổi gặp:** chế độ 2 (nhiều tờ), quay thêm khoảng 380 lần thử an toàn, bộ đệm 9 bank (tăng tốc lõi).

**Người làm:** Thắng (board, Vivado, JTAG, cảnh demo) · Thịnh (Pi: hệ điều hành, SPI, camera, âm thanh, ghi bảng kết quả) ·
Claude (code, đọc log, sửa lỗi, cập nhật slide và tài liệu). Thành viên thứ ba phân việc sau. **Phần học thì cả hai cùng học đủ.**

## Cách học mỗi ngày

- **Sáng – Đọc (khoảng 2 giờ):** đọc đúng mục ghi trong ngày ở `documentation/00_HUONG_DAN_TOAN_BO.md` ("file 00"), rồi mở code đúng hàm
  trong bảng. Đọc xong mỗi file code ghi 3 dòng: file làm gì, vào gì, ra gì.
- **Chiều – Làm tay trên phần cứng (3 giờ):** đúng phần vừa học.
- **Tối – Học thêm và dạy lại nhau (1,5 giờ):** đọc phần tối của ngày, rồi mỗi người giảng một nửa câu "Tự kiểm tra" cho người kia,
  không nhìn tài liệu. Câu nào chưa trả lời được thì gửi Claude hỏi ngay trong tối đó.
- **Không học vẹt số liệu.** Mỗi con số phải trả lời được: lấy từ file nào, là đo thật, mô phỏng hay ước lượng.

Lệnh trên laptop chạy trong `class2_money/` sau `source ~/eda-venv/bin/activate`. Lệnh trên Pi chạy trong `LSI-DESIGN-CONTEST-2027/class2_money/`.

## Đã xong (T6 25/12)

- [x] Chạy lại Vivado với `money_top.xdc` mới (LED A10/B10, bank 15 LVCMOS33): WNS +32,0 ns, WHS +0,028 ns, 0 Critical Warning, có `money_top.bit`.
- [x] Đối chiếu 7 chân với `ZERO7FPGA_Connection-table_261109_001.pdf`: khớp hết.
- [x] Slide, kịch bản nói, kế hoạch đã lên GitHub (`86217d5`).

---

## T7 26/12 – Bức tranh lớn, SPI; nạp board, 20 ảnh khớp golden

### Sáng: đọc (cả hai, 2 giờ)

| Thứ tự | Đọc | Thời gian | Chú ý |
|---|---|---|---|
| 1 | File 00 mục 0 (tóm tắt một trang) | 15 phút | Bảng các con số chính: số nào đo thật, số nào mô phỏng |
| 2 | File 00 mục 1 (bài toán, người dùng) | 15 phút | Vì sao đọc sai nguy hiểm hơn không đọc; vì sao làm trên FPGA |
| 3 | File 00 mục 2 (sơ đồ khối, thời gian một lần đọc, máy trạng thái Pi) | 20 phút | Pi làm gì, FPGA làm gì, qua SPI gửi gì |
| 4 | File 00 mục 11.6 (giao thức SPI), mục 12 (kiểm chứng 4 lớp) | 30 phút | Lệnh RUN 0x10, STATUS 0x02, RESULT 0x03, LOGITS 0x04; "khớp từng bit" nghĩa là gì |
| 5 | File 00 mục 13.4 (đối chiếu chân), `vivado/constraints/money_top.xdc` | 15 phút | Clock B13, SPI A6/A7/A8/D9, LED A10/B10, vì sao LVCMOS33 |
| 6 | `pi/spi_link.py` (`pack_frame`, `parse_result`, `SpiLink.infer`), `pi/kiem_tra_fpga.py` (`main`) | 25 phút | Một ảnh gửi bao nhiêu byte (12.289), kết quả trả về những gì |

### Chiều: làm tay (3 giờ)

| Thắng | Thịnh |
|---|---|
| 1. Ráp ZERO7 lên Pi 5; nối JTAG-H53 (đỏ Vref, cam TMS, vàng TCK, xanh lá TDO, xanh dương TDI, đen GND) | 1. Thẻ nhớ Raspberry Pi OS 64-bit, bật SSH |
| 2. Vivado → Open Hardware Manager → Open New Target → Local server → JTAG 3 000 000 Hz → Program Device với `D:\LSI2027\money_h4\vivado\build\money_top.bit`, ô .ltx để trống (`Initialize` trang 41–50) | 2. `sudo apt install -y python3-picamera2 python3-opencv python3-numpy python3-spidev git` |
| | 3. `git clone https://github.com/UIT-CE-3TL/LSI-DESIGN-CONTEST-2027` |
| | 4. `sudo raspi-config` → Interface Options → SPI → Enable |
| | 5. Thêm ` spidev.bufsiz=65536` vào cuối dòng `/boot/firmware/cmdline.txt`, khởi động lại, kiểm `ls /dev/spidev0.0` và `cat /sys/module/spidev/parameters/bufsiz` (phải 65536) |
| Làm chung: 3. `python3 pi/kiem_tra_fpga.py` (đọc STATUS 5 lần, phải ra 0x0 hoặc 0x1) | 6. `python3 pi/kiem_tra_fpga.py --n 20` (20 ảnh: so lớp, margin, 10 logit với golden, đo thời gian một ảnh) |

### Tối (1,5 giờ)

- Thịnh: ghi âm khoảng 28 file `.wav` theo bảng `TEN_FILE` trong `pi/am_thanh.py` (không, một … chín, mười, mươi, mốt, lăm, tư, lẻ, trăm,
  nghìn, triệu, đồng, "chưa rõ, đưa lại gần", "thiết bị đã bật", "thiết bị tắt" …). Làm tối nay để chiều mai chỉ việc chép vào Pi.
- Thắng: chạy trên laptop, gửi Claude hai file `docs/ket_qua/phan_tich_*_b04_int.md`:
  ```bash
  python model/danh_gia/phan_tich.py --run M16_64c_ck3_s2_w4f8 --int --nguon single_b04 --hau-to b04
  python model/danh_gia/phan_tich.py --run M16_64c_ck5_s2_w4f8 --int --nguon single_b04 --hau-to b04
  ```
- Cả hai: dạy lại nhau các câu dưới.

### Tự kiểm tra

- [ ] Kể dự án trong 2 phút: ai dùng, dùng thế nào, phần nào chạy trên Pi, phần nào trên FPGA.
- [ ] Một ảnh gửi qua SPI gồm những byte gì? Vì sao bắt buộc `spidev.bufsiz=65536`? (mặc định 4096 byte thì ảnh bị cắt thành 4 lần gửi, CE0 nhả giữa chừng, FPGA bắt đầu lại)
- [ ] Bốn lớp kiểm chứng: PyTorch → golden số nguyên → RTL mô phỏng → board. Hôm nay đã qua lớp nào?
- [ ] WNS +32,0 ns ở chu kỳ 50 ns nghĩa là gì? WHS +0,028 ns nghĩa là gì?
- [ ] Vì sao LED dùng A10, B10 mà không dùng LED riêng R3, R2? (bank 34 không rõ điện áp)

- [ ] **Xong khi:** nạp board không lỗi; **20/20 ảnh trên board khớp golden**; có thời gian một ảnh đo thật.
- Gửi Claude: ảnh Hardware Manager sau khi nạp, ảnh board, toàn bộ chữ in ra của `kiem_tra_fpga.py`.
- Claude: đọc log, nếu lệch thì tìm lỗi và gửi bản sửa đã chạy lại mô phỏng; vẽ lại biểu đồ theo mệnh giá bằng số nguyên;
  thêm tùy chọn khóa phơi sáng camera cho `money_reader.py`.

---

## CN 27/12 – Dữ liệu, tiền xử lý, phần mềm Pi; đọc tờ bằng FPGA, đo tốc độ

### Sáng: đọc (cả hai, 2 giờ)

| Thứ tự | Đọc | Thời gian | Chú ý |
|---|---|---|---|
| 1 | File 00 mục 3 (10 lớp, nguồn dữ liệu, chia tập, D1–D5, ảnh b04 cháy sáng) | 40 phút | Vì sao chia theo **tờ và buổi** chứ không theo khung |
| 2 | File 00 mục 4 (tiền xử lý), mục 6 (huấn luyện, tăng cường ảnh) | 25 phút | Pi và Python xử lý ảnh **giống hệt nhau**; vì sao không lật gương |
| 3 | File 00 mục 14 (phần mềm Pi), mục 2.3 (máy trạng thái) | 20 phút | CHỜ → ĐỌC → về CHỜ; khi nào nói "chưa rõ" |
| 4 | `model/chung/preprocess.py` (`crop_center_square`, `resize`, `prepare_input`) | 10 phút | Vì sao cắt vuông giữa **trước** rồi mới thu về 64×64 |
| 5 | `pi/money_reader.py` (`frames`, `make_backend`, `load_thresholds`, `main`), `pi/am_thanh.py`, `pi/doc_so.py` | 25 phút | Ba backend `fake` / `golden` / `spi` khác nhau thế nào; số tiền đổi thành chữ thế nào |

### Chiều: làm tay (3 giờ)

| Thắng | Thịnh |
|---|---|
| 1. Dựng cảnh chuẩn: tường trơn sáng màu, đèn cố định, giá đỡ camera cố định, ghi khoảng cách giơ tờ (cm) | 1. Chép file `.wav` vào `data/class2_money/am_thanh/` trên Pi; `python3 pi/am_thanh.py --kiem-tra` không còn thiếu; `aplay -l` thấy loa USB |
| Làm chung: 2. `python3 pi/money_reader.py --backend golden --no-sound` (camera + bỏ phiếu bằng CPU), giơ 9 tờ test | 2. `python3 pi/money_reader.py --backend spi` (có âm thanh, tính trên FPGA thật), giơ 9 tờ, ghi tờ nào đọc đúng |
| 3. Đo: `python3 pi/money_reader.py --backend spi --log do_fpga.csv` 2 phút có giơ tờ (khung/giây, độ trễ đến khi đọc) | 3. Đo: `python3 pi/money_reader.py --backend golden --log do_cpu.csv` 2 phút (khung/giây khi tính bằng CPU Pi); nếu có đồng hồ USB thì đo công suất lúc chờ, lúc đọc bằng FPGA, lúc đọc bằng CPU |

### Tối: mô hình và lượng tử hóa (1,5 giờ)

| Đọc | Chú ý |
|---|---|
| File 00 mục 5 (12 kiến trúc → M16), mục 7 (INT8/INT4, công thức một tầng) | Bảng chung kết D5; quy tắc INT4 đặt **trước** thí nghiệm; phần thầy dễ hỏi sâu nhất |
| `model/chung/config.py` (`CLASSES`, `ARCHS`, `run_name`), `model/chung/net.py` (`build`, `layer_table`), `model/chung/golden_int.py` (`requant_relu`, `conv3x3_int`, `maxpool2`, `infer`, `top2`) | Tên `M16_64c_ck5_s2_w4f8` nghĩa là gì từng phần |

```bash
python model/chung/net.py --arch M16 --img 64     # 70.762 tham số, 13.576.192 MAC
```

Tính tay: tham số conv2 = 32 × (16 × 9 + 1) = 4.640; MAC conv1 = 64 × 64 × 16 × 3 × 9 = 1.769.472; requant `acc = 1000`, shift 4 →
`(1000 + 8) >> 4 = 63`, thử `acc = −50` (→ 0) và `acc = 5000` (313, kẹp → 255).

### Tự kiểm tra

- [ ] Vì sao có lớp 0 "nền"? Chia train/test ngẫu nhiên theo khung thì điểm test thế nào, vì sao?
- [ ] D3 khác D5 ở đâu? 48 lần giơ tờ của test b04 gồm những tờ nào? (t08 cho 8 mệnh giá, t07 cho 5.000)
- [ ] Ảnh cháy sáng là gì, đo bằng gì (46,7 % điểm ảnh ≥ 250), mô hình xử lý thế nào?
- [ ] Vì sao chọn M16 mà không chọn E8? Quy tắc INT4 là gì, vì sao conv1 và fc giữ INT8? Bộ nhớ 41,4 KB so với 71,3 KB?
- [ ] Float 78,8 % → số nguyên 78,1 % (val): QAT là gì? Seed dùng để làm gì? Vì sao thang lũy thừa của 2 chỉ cần dịch bit?
- [ ] Khung/giây đo được so với khoảng 6,5 khung/giây ước lượng: lệch bao nhiêu, vì sao?

- [ ] **Xong khi:** giơ tờ ở cảnh chuẩn, loa đọc đúng mệnh giá, phần tính chạy trên FPGA; có hai file CSV đo tốc độ.
- Gửi Claude: video ngắn (màn hình + loa), chữ in ra của `money_reader.py`, hai file CSV, ảnh cảnh demo, ảnh đồng hồ đo (nếu có).
- Claude: chỉnh code Pi theo lỗi thực tế, kiểm cháy sáng, tính bảng tốc độ FPGA so với CPU.

---

## T2 28/12 – An toàn; thử an toàn trên board, quay demo; slide số thật

### Sáng: đọc (cả hai, 2 giờ)

| Thứ tự | Đọc | Thời gian | Chú ý |
|---|---|---|---|
| 1 | File 00 mục 8 (ba lớp bảo vệ, thước đo, cỡ mẫu, ba bộ ngưỡng) | 40 phút | Phân biệt "đúng từng khung" và "đọc sai sau bỏ phiếu" |
| 2 | File 00 mục 9 (kết quả theo nguồn, theo mệnh giá, cặp nhầm) | 20 phút | 500k→20k, 2k→1k, 50k→10k, 20k→5k |
| 3 | `docs/ket_qua/an_toan_M16_64c_ck5_s2_w4f8_theo_lop.md`, `docs/ket_qua/quet_nguong_M16_64c_ck5_s2_w4f8.md` | 15 phút | Bảng gốc của 2,1 %, 87,5 %; vì sao chọn T = 2, 4/7 |
| 4 | `model/chung/bo_phieu.py` (`BoPhieu.nguong`, `cap_nhat`, `mo_phong`), `model/danh_gia/kiem_tra_an_toan.py` (`wilson_upper`, `segment_ds`, `theo_lop`) | 45 phút | Khung "chắc" là gì; một lần giơ tờ cắt từ video thế nào (đoạn 5 giây) |

```bash
python -c "import sys; sys.path.insert(0,'model/chung'); from bo_phieu import mo_phong; print(mo_phong([(6,5.0)]*3+[(5,1.0)]+[(6,4.0)]*4+[(0,9)]*10, T=2.0, K=4, N=7))"
```

Đổi margin, đổi K để thấy khi nào **không** đọc.

### Chiều: thử an toàn trên board, quay demo (3 giờ)

| Thắng | Thịnh |
|---|---|
| Giơ tờ test ở cảnh chuẩn: 9 mệnh giá × 3 lần = 27 lần (mỗi lần khoảng 5 giây, rút tờ ra hẳn giữa hai lần) + 3 lần không có tiền; chạy `python3 pi/money_reader.py --backend spi --log an_toan_board.csv` | Ghi bảng từng lần: mệnh giá thật, thiết bị nói gì (đúng / sai / chưa rõ / im lặng) |
| Quay video demo 1–2 phút: bật máy, giơ 3–4 tờ, có một lần "chưa rõ" | Chụp ảnh board, Pi, cảnh demo cho slide |

Gửi Claude ngay khi xong (trước 17 giờ): CSV, bảng ghi tay, video, ảnh.

### Tối: duyệt slide, RTL tổng thể (2 giờ)

- Claude (trong chiều T2): phân tích log an toàn, so với mô phỏng (test b04: đọc sai 2,1 %, đúng 87,5 %, chưa rõ 8,3 %); thêm phần
  "Chạy trên phần cứng" vào slide (ảnh board, 20/20 khớp golden, bảng tốc độ FPGA so với CPU, bảng an toàn trên board, khung hình demo);
  cập nhật slide trạng thái, kết quả chính, hạn chế, kế hoạch, NHAT_KY, file 00, kịch bản nói; gửi patch.
- Thắng duyệt slide, Thịnh duyệt bảng số đo và kịch bản; sửa trực tiếp nếu cần.
- Cả hai đọc file 00 mục 11.1–11.4 (tài nguyên chip, sơ đồ RTL, các module, lõi chạy một tầng) và mục 13 (Vivado, bài học LUTRAM).

### Tự kiểm tra

- [ ] Margin là gì? T = 2 nghĩa là lớp nhất gấp lớp nhì bao nhiêu lần? (e² ≈ 7,4)
- [ ] Bỏ phiếu 4/7 chạy thế nào khi 7 khung chưa đủ 4 phiếu? (cửa sổ trượt) Vì sao K > N/2?
- [ ] Vì sao 1k, 5k, 10k cần ngưỡng riêng (2,75 / 3,25 / 2,5)? Ngưỡng gắn với lớp thật hay lớp mạng đọc ra?
- [ ] Hai bảng ở slide ngưỡng riêng: bảng trái theo khung (val), bảng phải theo lần giơ tờ (test). Vì sao khác số?
- [ ] Đọc sai 1/48 = 2,1 %, cận trên Wilson 95 % là 10,9 %: giải thích; vì sao 95 %; cần khoảng bao nhiêu lần để chứng minh ≤ 1 %? (khoảng 380 lần không sai lần nào)
- [ ] Cảnh bếp, ban công đọc sai 41,8 %: vì vậy chốt điều kiện dùng nào?
- [ ] Vẽ tay sơ đồ `money_top`: SPI → bộ đệm ảnh → lõi (8 làn × mac9) → requant/pool → bộ đệm → fc → argmax → SPI. 72 DSP từ đâu ra?
- [ ] 129 ms so với cận dưới khoảng 9,4 ms: vì sao chậm khoảng 14 lần? (cửa sổ 3×3 đọc tuần tự, khoảng 10 chu kỳ mỗi cửa sổ, 5,3 MAC/chu kỳ trên 72; sửa bằng bộ đệm 9 bank)

- [ ] **Xong khi:** có bảng an toàn trên board, video demo; slide có số đo thật, đã duyệt.

---

## T3 29/12 – Sáng ôn và chạy thử; chiều gặp thầy

### Sáng (3 giờ)

| Giờ | Việc |
|---|---|
| 8:00 – 9:00 | Thắng: `git am` + `git push` bản cuối Claude gửi. Cả hai: đọc file 00 mục 10 (hướng đã bỏ), 17 (hạn chế), 19 (câu hỏi giám khảo) |
| 9:00 – 10:00 | Hỏi đáp thử: mỗi người hỏi người kia 15 câu bất kỳ trong các mục "Tự kiểm tra"; câu nào ấp úng thì đọc lại mục đó |
| 10:00 – 11:00 | Tháo ra, ráp lại từ đầu, bật máy, demo đủ 9 tờ như lúc gặp thầy; tập nói theo kịch bản, mỗi người một nửa slide, bấm giờ |
| 11:00 – 11:30 | Thịnh kiểm đồ mang theo (danh sách dưới) |

### Chiều: gặp thầy

Đồ mang theo: board ZERO7 + Pi 5 + nguồn, camera + giá đỡ, loa USB, thẻ nhớ (thêm một thẻ dự phòng đã cài sẵn), cáp JTAG-H53 + laptop có Vivado,
9 tờ test, tấm nền trơn (phòng khi tường phòng gặp không trơn), đèn bàn, ổ cắm, slide trên laptop và USB, video demo dự phòng.

Sau buổi gặp: gửi Claude góp ý của thầy để cập nhật kế hoạch đến 31/01/2027.

---

## Sau buổi gặp (T4 30/12 → T5 31/12)

- Đọc Verilog từng dòng (cả hai), từ nhỏ tới lớn: `rtl/mac9.v` → `rtl/requant.v` → `rtl/conv_engine.v` → `rtl/fc_engine.v`, `rtl/argmax_margin.v`
  → `rtl/wrom36.v`, `rtl/rom_sync.v` → `rtl/money_core.v` → `rtl/spi_slave.v`, `rtl/money_top.v` → `tb/tb_money_top.v`, `tb/chay_tb.sh`;
  chạy `bash tb/chay_tb.sh` (phải toàn PASS); đọc file 00 mục 11.5 (ROM INT4 đóng gói, ví dụ `[1,−2,3,0,−7,7,0,0,−1]` → `f007903e1`).
- Claude: bộ đệm 9 bank (tăng tốc lõi), chỉ đưa vào khi mô phỏng khớp golden và Vivado đạt timing; sửa theo góp ý của thầy.

## Nếu gặp sự cố

| Sự cố | Cách xử lý |
|---|---|
| Hardware Manager không thấy chip | Kiểm dây Vref, GND; Pi phải đang cấp nguồn cho ZERO7; giảm JTAG clock xuống 1 MHz; gửi ảnh cho Claude |
| `kiem_tra_fpga.py` đọc STATUS sai hoặc 20 ảnh lệch golden | Thử `--spi-mhz 1`; kiểm `cat /sys/module/spidev/parameters/bufsiz` (phải 65536); gửi log cho Claude |
| Camera tối, cháy sáng hoặc nhòe | Chỉnh đèn và khoảng cách trước; Claude thêm khóa phơi sáng; nếu chưa kịp, demo bằng ảnh tĩnh gửi qua SPI (vẫn tính trên FPGA thật) |
| Chưa có file âm thanh | `money_reader.py --no-sound` vẫn in câu đọc ra màn hình |
| Trễ lịch | Cắt theo thứ tự: đo công suất → thử an toàn trên board (giảm còn 9 lần, mỗi mệnh giá 1 lần) → đo CPU. **Giữ bằng mọi giá:** 20/20 khớp golden trên board, đọc tờ bằng FPGA, thời gian đo thật, video demo. Phần học không cắt, chỉ dồn sang tối |
