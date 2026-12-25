# Kế hoạch 26/12/2026 → 01/01/2027: hiểu sâu Class 2 và chạy thật trên phần cứng (Thắng, Thịnh)

Gộp hai việc trong một tuần:

1. **Học:** coi như chưa biết gì về Class 2. Đến T6 01/01 cả hai người phải tự giải thích được mọi phần mà không cần nhìn tài liệu:
   dữ liệu, mô hình, lượng tử hóa, an toàn, RTL, Vivado, phần mềm Pi. Lộ trình đọc gộp từ `docs/huong_dan/LO_TRINH_BAO_CAO_THAY_2512.md`
   và sắp lại theo đúng việc phần cứng của từng ngày: học phần nào thì hôm đó làm tay đúng phần đó.
2. **Làm:** chế độ 1 chạy trọn trên phần cứng thật ở cảnh chuẩn (tường trơn, đèn cố định, camera cố định):
   camera → Pi 5 → SPI → FPGA ZERO7 → bỏ phiếu → loa đọc mệnh giá, kèm số đo thật.

**Không làm tuần này:** chế độ 2 (nhiều tờ), quay thêm khoảng 380 lần thử an toàn. Bộ đệm 9 bank (tăng tốc lõi) chỉ làm nếu dư thời gian.

**Người làm:** Thắng (board, Vivado, JTAG, cảnh demo) · Thịnh (Pi: hệ điều hành, SPI, camera, âm thanh, ghi bảng kết quả) ·
Claude (code, đọc log, sửa lỗi, cập nhật slide và tài liệu). Thành viên thứ ba phân việc sau. **Phần học thì cả hai cùng học đủ.**

## Cách học mỗi ngày (áp dụng cho cả tuần)

- **Sáng – Đọc (khoảng 2 giờ):** đọc đúng mục ghi trong ngày ở `documentation/00_HUONG_DAN_TOAN_BO.md` (gọi tắt là "file 00"),
  rồi mở code đúng hàm ghi trong bảng. Đọc xong mỗi file code thì ghi 3 dòng: file làm gì, vào gì, ra gì.
- **Chiều – Làm tay trên phần cứng (2–3 giờ):** đúng phần vừa học.
- **Tối – Dạy lại nhau (45 phút):** mỗi người giảng một nửa câu hỏi tự kiểm tra của ngày cho người kia, không nhìn tài liệu.
  Câu nào chưa trả lời được thì đánh dấu, gửi Claude hỏi lại ngay trong tối đó.
- **Không học vẹt số liệu.** Mỗi con số phải trả lời được hai câu: lấy từ đâu (file nào), là đo thật, mô phỏng hay ước lượng.

Lệnh trên laptop chạy trong `class2_money/` sau `source ~/eda-venv/bin/activate`. Lệnh trên Pi chạy trong `LSI-DESIGN-CONTEST-2027/class2_money/`.

## Đã xong (T6 25/12)

- [x] Chạy lại Vivado với `money_top.xdc` mới (LED A10/B10, bank 15 LVCMOS33): WNS +32,0 ns, WHS +0,028 ns, 0 Critical Warning, có `money_top.bit`.
- [x] Đối chiếu 7 chân với `ZERO7FPGA_Connection-table_261109_001.pdf`: khớp hết.

---

## T7 26/12 – Bức tranh lớn, SPI, nạp board, 20 ảnh khớp golden

### Sáng: đọc (cả hai, 2 giờ)

| Thứ tự | Đọc | Thời gian | Chú ý |
|---|---|---|---|
| 1 | File 00 mục 0 (tóm tắt một trang) | 15 phút | Bảng các con số chính: số nào đo thật, số nào mô phỏng |
| 2 | File 00 mục 1 (bài toán, người dùng) | 15 phút | Vì sao đọc sai nguy hiểm hơn không đọc; vì sao làm trên FPGA |
| 3 | File 00 mục 2 (sơ đồ khối, thời gian một lần đọc, máy trạng thái Pi) | 20 phút | Pi làm gì, FPGA làm gì, qua SPI gửi gì |
| 4 | File 00 mục 11.6 (giao thức SPI) và mục 12 (kiểm chứng 4 lớp) | 30 phút | Lệnh RUN 0x10, STATUS 0x02, RESULT 0x03, LOGITS 0x04; "khớp từng bit" nghĩa là gì |
| 5 | File 00 mục 13.4 (đối chiếu chân) và `vivado/constraints/money_top.xdc` | 15 phút | Chân clock B13, SPI A6/A7/A8/D9, LED A10/B10, vì sao LVCMOS33 |
| 6 | Code `pi/spi_link.py` (`pack_frame`, `parse_result`, `SpiLink.infer`), `pi/kiem_tra_fpga.py` (`main`) | 25 phút | Một ảnh gửi bao nhiêu byte (12.289), kết quả trả về những gì |

### Chiều: làm tay (2–3 giờ)

| Thắng | Thịnh |
|---|---|
| 1. `git am` 3 patch 51, 52, 53 rồi `git push origin main` (lệnh ở cuối file) | 1. Thẻ nhớ Raspberry Pi OS 64-bit, bật SSH |
| 2. Ráp ZERO7 lên Pi 5; nối JTAG-H53 (đỏ Vref, cam TMS, vàng TCK, xanh lá TDO, xanh dương TDI, đen GND) | 2. `sudo apt install -y python3-picamera2 python3-opencv python3-numpy python3-spidev git` |
| 3. Vivado → Open Hardware Manager → Open New Target → Local server → JTAG 3 000 000 Hz → Program Device với `D:\LSI2027\money_h4\vivado\build\money_top.bit`, ô .ltx để trống (`Initialize` trang 41–50) | 3. `git clone https://github.com/UIT-CE-3TL/LSI-DESIGN-CONTEST-2027` |
| | 4. `sudo raspi-config` → Interface Options → SPI → Enable |
| | 5. Thêm ` spidev.bufsiz=65536` vào cuối dòng `/boot/firmware/cmdline.txt`, khởi động lại, kiểm `ls /dev/spidev0.0` và `cat /sys/module/spidev/parameters/bufsiz` (phải ra 65536) |
| Làm chung: 6. `python3 pi/kiem_tra_fpga.py` (đọc STATUS 5 lần, phải ra 0x0 hoặc 0x1) | 7. `python3 pi/kiem_tra_fpga.py --n 20` (20 ảnh: so lớp, margin, 10 logit với golden, đo thời gian một ảnh) |

### Tối

- Thắng chạy trên laptop hai lệnh `phan_tich.py --int` (D3, D5), gửi Claude hai file `docs/ket_qua/phan_tich_*_b04_int.md`:
  ```bash
  python model/danh_gia/phan_tich.py --run M16_64c_ck3_s2_w4f8 --int --nguon single_b04 --hau-to b04
  python model/danh_gia/phan_tich.py --run M16_64c_ck5_s2_w4f8 --int --nguon single_b04 --hau-to b04
  ```
- Dạy lại nhau các câu dưới.

### Tự kiểm tra

- [ ] Kể dự án trong 2 phút: ai dùng, dùng thế nào, phần nào chạy trên Pi, phần nào trên FPGA.
- [ ] Một ảnh gửi qua SPI gồm những byte gì? Vì sao bắt buộc `spidev.bufsiz=65536`? (mặc định 4096 byte thì ảnh bị cắt thành 4 lần gửi, CE0 nhả giữa chừng, FPGA bắt đầu lại)
- [ ] Bốn lớp kiểm chứng: PyTorch → golden số nguyên → RTL mô phỏng → board. Hôm nay mình đã qua lớp nào?
- [ ] WNS +32,0 ns ở chu kỳ 50 ns nghĩa là gì? WHS +0,028 ns nghĩa là gì?
- [ ] Vì sao LED dùng A10, B10 mà không dùng LED riêng R3, R2? (bank 34 không rõ điện áp)

- [ ] **Xong khi:** nạp board không lỗi; **20/20 ảnh trên board khớp golden**; có thời gian một ảnh đo thật.
- Gửi Claude: ảnh Hardware Manager sau khi nạp, ảnh board, toàn bộ chữ in ra của `kiem_tra_fpga.py`.
- Claude: đọc log; nếu lệch thì tìm lỗi và gửi bản sửa đã chạy lại mô phỏng; vẽ lại biểu đồ theo mệnh giá bằng số nguyên;
  thêm tùy chọn khóa phơi sáng camera cho `money_reader.py`.

---

## CN 27/12 – Dữ liệu, tiền xử lý, phần mềm Pi; camera và âm thanh

### Sáng: đọc (cả hai, 2 giờ)

| Thứ tự | Đọc | Thời gian | Chú ý |
|---|---|---|---|
| 1 | File 00 mục 3 (10 lớp, nguồn dữ liệu, chia tập, D1–D5, ảnh b04 cháy sáng) | 40 phút | Vì sao chia theo **tờ và buổi** chứ không theo khung |
| 2 | File 00 mục 4 (tiền xử lý) | 15 phút | Pi và Python phải xử lý ảnh **giống hệt nhau** |
| 3 | File 00 mục 14 (phần mềm Pi) và mục 2.3 (máy trạng thái) | 20 phút | CHỜ → ĐỌC → về CHỜ; khi nào nói "chưa rõ" |
| 4 | Code `model/chung/preprocess.py` (`crop_center_square`, `resize`, `prepare_input`) | 15 phút | Vì sao cắt vuông giữa **trước** rồi mới thu về 64×64 |
| 5 | Code `pi/money_reader.py` (`frames`, `make_backend`, `load_thresholds`, `main`), `pi/am_thanh.py`, `pi/doc_so.py` | 30 phút | Ba backend `fake` / `golden` / `spi` khác nhau thế nào; số tiền đổi thành chữ thế nào |

### Chiều: làm tay (2–3 giờ)

| Thắng | Thịnh |
|---|---|
| Dựng cảnh chuẩn: tường trơn sáng màu, đèn cố định, giá đỡ camera cố định, ghi lại khoảng cách giơ tờ (cm) | Ghi âm khoảng 28 file `.wav` theo bảng `TEN_FILE` trong `pi/am_thanh.py` (không, một … chín, mười, mươi, mốt, lăm, tư, lẻ, trăm, nghìn, triệu, đồng, "chưa rõ, đưa lại gần", "thiết bị đã bật", "thiết bị tắt" …), chép vào `data/class2_money/am_thanh/` trên Pi; `python3 pi/am_thanh.py --kiem-tra` không còn thiếu; `aplay -l` thấy loa USB |
| Làm chung: `python3 pi/money_reader.py --backend golden --no-sound` (camera + bỏ phiếu bằng CPU, chưa cần FPGA), giơ 9 tờ test | Rồi `python3 pi/money_reader.py --backend spi` (có âm thanh, tính trên FPGA thật), giơ 9 tờ, ghi tờ nào đọc đúng |

### Tự kiểm tra

- [ ] Vì sao có lớp 0 "nền"? Bỏ lớp nền thì khi không có tờ trước camera chuyện gì xảy ra?
- [ ] Chia train/test ngẫu nhiên theo khung thì điểm test sẽ thế nào, vì sao? (khung liền nhau gần giống hệt nhau)
- [ ] D3 khác D5 ở đâu? Buổi b04 là gì, vì sao tờ 5.000 duy nhất được đưa vào test?
- [ ] 48 lần giơ tờ của test b04 gồm những tờ nào? (t08 cho 8 mệnh giá, t07 cho 5.000)
- [ ] Ảnh cháy sáng là gì, đo bằng gì (46,7 % điểm ảnh ≥ 250)? Mô hình xử lý thế nào? (không bỏ, tăng cường độ sáng lúc học; demo khóa phơi sáng)
- [ ] Tăng cường ảnh có những bước nào? Vì sao không lật gương?

- [ ] **Xong khi:** giơ tờ ở cảnh chuẩn, loa đọc đúng mệnh giá, phần tính chạy trên FPGA.
- Gửi Claude: video ngắn (màn hình + loa), chữ in ra của `money_reader.py`, ảnh cảnh demo.
- Claude: chỉnh code Pi theo lỗi thực tế, kiểm ảnh camera có cháy sáng không, đề xuất mức phơi sáng.

---

## T2 28/12 – Mô hình, huấn luyện, lượng tử hóa; đo đạc

### Sáng: đọc và tính tay (cả hai, 2,5 giờ)

| Thứ tự | Đọc | Thời gian | Chú ý |
|---|---|---|---|
| 1 | File 00 mục 5 (12 kiến trúc → M16) | 25 phút | Bảng chung kết D5; quy tắc INT4 đặt **trước** thí nghiệm |
| 2 | File 00 mục 6 (huấn luyện) | 15 phút | 2 seed, chọn theo val; 1/4 batch là nền; QAT 12 epoch |
| 3 | File 00 mục 7 (INT8/INT4, công thức một tầng, xuất cho RTL) | 40 phút | Phần thầy dễ hỏi sâu nhất |
| 4 | Code `model/chung/config.py` (`CLASSES`, `ARCHS`, `run_name`), `model/chung/net.py` (`build`, `layer_table`) | 15 phút | Tên `M16_64c_ck5_s2_w4f8` nghĩa là gì từng phần |
| 5 | Code `model/chung/qat.py` (`fold_bn`, `round_ste`, `fq_weight`, `choose_fw`), `model/chung/golden_int.py` (`requant_relu`, `conv3x3_int`, `maxpool2`, `infer`, `top2`), `model/luong_tu/export.py` (`rom_weights`, `rom36_rows`) | 40 phút | Từng dòng của golden tương ứng khối RTL nào |
| 6 | Tính tay (mục dưới) | 15 phút | |

Chạy trên laptop:

```bash
python model/chung/net.py --arch M16 --img 64     # bảng tầng: 70.762 tham số, 13.576.192 MAC
python model/chung/net.py --all                   # 12 kiến trúc
```

Tính tay:

- [ ] Tham số conv2 của M16: vào 16, ra 32 kênh, 3×3, có bias → 32 × (16 × 9 + 1) = 4.640.
- [ ] MAC conv1: 64 × 64 × 16 × 3 × 9 = 1.769.472.
- [ ] Requant: `acc = 1000`, shift 4 → `(1000 + 8) >> 4 = 63`. Thử `acc = −50` (ReLU → 0) và `acc = 5000` (313, kẹp → 255).
- [ ] Bộ nhớ: 41,4 KB gồm những gì? Vì sao nếu mọi tầng INT8 thì là 71,3 KB?

### Chiều: đo đạc (làm chung, 2–3 giờ)

| Thắng | Thịnh |
|---|---|
| 1. `python3 pi/kiem_tra_fpga.py --n 20`: thời gian lõi + SPI mỗi ảnh | 3. `python3 pi/money_reader.py --backend golden --log do_cpu.csv` 2 phút: khung/giây khi tính bằng CPU Pi |
| 2. `python3 pi/money_reader.py --backend spi --log do_fpga.csv` 2 phút có giơ tờ: khung/giây, độ trễ đến khi đọc | 4. Nếu có đồng hồ đo USB: công suất Pi lúc chờ, lúc đọc bằng FPGA, lúc đọc bằng CPU (chụp màn hình đồng hồ) |

### Tự kiểm tra

- [ ] Vì sao chọn M16 mà không chọn E8 (nhẹ hơn, 5,0 triệu MAC)? Trả lời bằng số trong bảng chung kết D5.
- [ ] Quy tắc chấp nhận INT4 là gì? M16 đạt thế nào, E8 trượt thế nào? Vì sao conv1 và fc giữ INT8?
- [ ] Float 78,8 % → số nguyên 78,1 % (val): QAT là gì, vì sao giảm ít? Seed dùng để làm gì?
- [ ] Gộp BatchNorm vào conv để làm gì? STE là gì, vì sao cần?
- [ ] Vì sao thang lũy thừa của 2 thì phần cứng chỉ cần dịch bit?
- [ ] Số đo hôm nay so với 129 ms mô phỏng và khoảng 6,5 khung/giây ước lượng: lệch bao nhiêu, vì sao?

- [ ] **Xong khi:** có bảng thời gian lõi FPGA, SPI, cả vòng; khung/giây FPGA so với CPU; công suất nếu đo được.
- Gửi Claude: hai file CSV, ảnh đồng hồ đo. Claude tính bảng số đo và so với mô phỏng.

---

## T3 29/12 – An toàn; thử an toàn trên board, quay demo

### Sáng: đọc (cả hai, 2 giờ)

| Thứ tự | Đọc | Thời gian | Chú ý |
|---|---|---|---|
| 1 | File 00 mục 8 (ba lớp bảo vệ, thước đo, cỡ mẫu, ba bộ ngưỡng) | 40 phút | Phân biệt "đúng từng khung" và "đọc sai sau bỏ phiếu" |
| 2 | File 00 mục 9 (kết quả theo nguồn, theo mệnh giá, cặp nhầm) | 25 phút | 500k→20k, 2k→1k, 50k→10k, 20k→5k |
| 3 | `docs/ket_qua/an_toan_M16_64c_ck5_s2_w4f8_theo_lop.md`, `docs/ket_qua/quet_nguong_M16_64c_ck5_s2_w4f8.md` | 15 phút | Bảng gốc của 2,1 %, 87,5 %; vì sao chọn T = 2, 4/7 |
| 4 | Code `model/chung/bo_phieu.py` (`BoPhieu.nguong`, `cap_nhat`, `mo_phong`), `model/danh_gia/kiem_tra_an_toan.py` (`wilson_upper`, `segment_ds`, `theo_lop`) | 40 phút | Một khung "chắc" là gì; một lần giơ tờ được cắt từ video thế nào (đoạn 5 giây) |

Thử bỏ phiếu bằng Python trên laptop:

```bash
python -c "import sys; sys.path.insert(0,'model/chung'); from bo_phieu import mo_phong; print(mo_phong([(6,5.0)]*3+[(5,1.0)]+[(6,4.0)]*4+[(0,9)]*10, T=2.0, K=4, N=7))"
```

Đổi margin, đổi K để thấy khi nào **không** đọc.

### Chiều: thử an toàn trên board (làm chung, 3 giờ), tối quay demo (1 giờ)

| Thắng | Thịnh |
|---|---|
| Giơ tờ test ở cảnh chuẩn: 9 mệnh giá × 5 lần = 45 lần (mỗi lần khoảng 5 giây, rút tờ ra hẳn giữa hai lần) + 5 lần không có tiền; chạy `python3 pi/money_reader.py --backend spi --log an_toan_board.csv` | Ghi bảng từng lần: mệnh giá thật, thiết bị nói gì (đúng / sai / chưa rõ / im lặng) |
| Quay video demo 1–2 phút: bật máy, giơ 3–4 tờ, có một lần "chưa rõ" | Chụp ảnh board, Pi, cảnh demo cho slide |

### Tự kiểm tra

- [ ] Margin là gì, đơn vị gì? T = 2 nghĩa là lớp nhất gấp lớp nhì bao nhiêu lần? (e² ≈ 7,4)
- [ ] Bỏ phiếu 4/7 chạy thế nào khi 7 khung chưa đủ 4 phiếu? (cửa sổ trượt) Vì sao K > N/2?
- [ ] Vì sao 1k, 5k, 10k cần ngưỡng riêng (2,75 / 3,25 / 2,5)? Ngưỡng gắn với lớp thật hay lớp mạng đọc ra?
- [ ] Bảng trái slide ngưỡng riêng tính theo khung (val), bảng phải theo lần giơ tờ (test): vì sao hai bảng khác số?
- [ ] Đọc sai 1/48 = 2,1 %, cận trên Wilson 95 % là 10,9 %: giải thích; vì sao 95 %; cần khoảng bao nhiêu lần để chứng minh ≤ 1 %? (khoảng 380 lần không sai lần nào)
- [ ] Ở cảnh bếp, ban công thì sao (41,8 % đọc sai)? Vì vậy chốt điều kiện dùng nào?

- [ ] **Xong khi:** có bảng an toàn trên board và video demo.
- Gửi Claude: CSV, bảng ghi tay, video, ảnh. Claude so tỉ lệ trên board với mô phỏng (test b04: đọc sai 2,1 %, đúng 87,5 %, chưa rõ 8,3 %).

---

## T4 30/12 – RTL lõi và Vivado; duyệt slide số thật

### Sáng: đọc code Verilog (cả hai, 2,5 giờ), từ nhỏ tới lớn

| Thứ tự | Đọc | Để hiểu |
|---|---|---|
| 1 | File 00 mục 11.1–11.5 | Tài nguyên chip, sơ đồ RTL, lõi chạy một tầng, ROM INT4 đóng gói (ví dụ `[1,−2,3,0,−7,7,0,0,−1]` → `f007903e1`) |
| 2 | `rtl/mac9.v` | Một làn: 9 phép nhân của cửa sổ 3×3 cộng dồn, mỗi phép nhân một DSP |
| 3 | `rtl/requant.v` | Đúng công thức `requant_relu` của golden |
| 4 | `rtl/conv_engine.v` | 8 làn `mac9` song song 8 kênh ra; duyệt ảnh, gộp MaxPool |
| 5 | `rtl/fc_engine.v`, `rtl/argmax_margin.v` | Tầng Linear; chọn lớp lớn nhất và margin trên chip |
| 6 | `rtl/wrom36.v`, `rtl/rom_sync.v` | ROM trọng số 9 bank × 1024 dòng × 36 bit trong BRAM |
| 7 | `rtl/money_core.v` | Máy trạng thái chạy lần lượt 5 tầng, bộ đệm ping-pong A/B |
| 8 | `rtl/spi_slave.v`, `rtl/money_top.v` (đọc lại sau khi đã chạy board) | Lệnh SPI, nối chân |
| 9 | `tb/tb_money_top.v`, `tb/chay_tb.sh`; file 00 mục 13 (Vivado, bài học LUTRAM) | So từng bit với file `.mem` |

Chạy lại mô phỏng trên laptop: `bash tb/chay_tb.sh` (phải ra toàn PASS).

### Tối: duyệt slide (1,5 giờ)

- Claude đã thêm phần "Chạy trên phần cứng" vào slide (ảnh board, 20/20 khớp golden, bảng thời gian và khung/giây, bảng an toàn trên board,
  khung hình từ video demo) và cập nhật slide trạng thái, kết quả chính, hạn chế, kế hoạch, NHAT_KY, file 00, kịch bản nói.
- Thắng duyệt slide, Thịnh duyệt bảng số đo và kịch bản nói; sửa trực tiếp trên file nếu cần.

### Tự kiểm tra

- [ ] Vẽ tay sơ đồ khối `money_top`: SPI → bộ đệm ảnh → lõi (8 làn × mac9) → requant/pool → bộ đệm → fc → argmax → SPI.
- [ ] 72 DSP từ đâu ra (8 × 9)? Vì sao không dùng 16 làn? (chip chỉ có 80 DSP)
- [ ] 2.584.200 chu kỳ ở 20 MHz = 129 ms, cận dưới lý thuyết khoảng 9,4 ms: vì sao chậm khoảng 14 lần?
  (**lý do chính:** cửa sổ 3×3 được đọc tuần tự từng byte, khoảng 10 chu kỳ mỗi cửa sổ, nên chỉ đạt 5,3 MAC/chu kỳ trên 72 bộ nhân;
  cách sửa: bộ đệm 9 bank đọc cả cửa sổ trong 1 chu kỳ)
- [ ] Bài học LUTRAM: yosys ước lượng vừa nhưng Vivado place lỗi, sửa thế nào? (một cổng ghi + `ram_style="block"`, ROM chia 9 bank)
- [ ] 0,108 W là đo hay ước lượng? So với số đo hôm T2 (nếu có).

- [ ] **Xong khi:** `bash tb/chay_tb.sh` PASS trên laptop; slide có số đo thật, nhóm đã duyệt.
- Nếu dư thời gian: Claude làm bộ đệm 9 bank (chỉ đưa vào khi mô phỏng khớp golden và Vivado đạt timing).

---

## T5 31/12 – Ôn tổng, hỏi đáp thử, chạy demo như lúc báo cáo

### Sáng: ôn (cả hai, 2 giờ)

| Đọc | Chú ý |
|---|---|
| File 00 mục 10 (hướng đã thử và bỏ), 17 (hạn chế), 18 (việc tiếp theo), 19 (câu hỏi giám khảo) | Nói trước hạn chế thì thầy tin số liệu hơn |
| `docs/bao_cao/KICH_BAN_THUYET_TRINH_25-12-2026.md` (bản Claude cập nhật số thật) | Mỗi người nhận một nửa slide để nói |
| Hỏi đáp thử: mỗi người hỏi người kia 15 câu bất kỳ trong các mục "Tự kiểm tra" cả tuần | Câu nào ấp úng thì đọc lại mục đó |

### Chiều: chạy thử như lúc báo cáo (làm chung, 2 giờ)

- Tháo ra, ráp lại từ đầu, bật máy, demo đủ 9 tờ; ghi lại mọi trục trặc và gửi Claude.
- Tập nói đủ slide, bấm giờ.

### Tối (1 giờ)

- Thắng: `git am` + `git push` bản cuối Claude gửi.
- Thịnh: kiểm đồ mang theo (danh sách dưới).

- [ ] **Xong khi:** demo chạy lại từ đầu không lỗi; cả hai trả lời được mọi câu "Tự kiểm tra"; bản cuối đã lên GitHub.

---

## T6 01/01/2027 – Báo cáo thầy

Đồ mang theo: board ZERO7 + Pi 5 + nguồn, camera + giá đỡ, loa USB, thẻ nhớ (thêm một thẻ dự phòng đã cài sẵn), cáp JTAG-H53 + laptop có Vivado,
9 tờ test, tấm nền trơn (phòng khi tường phòng báo cáo không trơn), đèn bàn, ổ cắm, slide trên laptop và USB, video demo dự phòng.

## Nếu gặp sự cố

| Sự cố | Cách xử lý |
|---|---|
| Hardware Manager không thấy chip | Kiểm dây Vref, GND; Pi phải đang cấp nguồn cho ZERO7; giảm JTAG clock xuống 1 MHz; gửi ảnh cho Claude |
| `kiem_tra_fpga.py` đọc STATUS sai hoặc 20 ảnh lệch golden | Thử `--spi-mhz 1`; kiểm `cat /sys/module/spidev/parameters/bufsiz` (phải 65536); gửi log cho Claude |
| Camera tối, cháy sáng hoặc nhòe | Chỉnh đèn và khoảng cách trước; Claude thêm khóa phơi sáng; nếu chưa kịp, demo bằng ảnh tĩnh gửi qua SPI (vẫn tính trên FPGA thật) |
| Chưa có file âm thanh | `money_reader.py --no-sound` vẫn in câu đọc ra màn hình |
| Trễ hơn một ngày so với lịch | Bỏ đo công suất và bộ đệm 9 bank trước; giữ: 20/20 khớp golden, đọc tờ bằng FPGA, thời gian thật, video demo. Phần học không cắt, chỉ dồn sang tối |

## Lệnh đưa patch lên GitHub (Thắng, chiều T7)

```bash
cd ~/projects/lsi-design-contest-2027
git am "/mnt/d/LSI DESIGN/reference/money_51_slide_25-12.patch" "/mnt/d/LSI DESIGN/reference/money_52_phan_tich_int.patch" "/mnt/d/LSI DESIGN/reference/money_53_ke_hoach_len_board.patch"
git push origin main
```
