# Kế hoạch CN 27/12 → chiều T3 29/12/2026: hiểu sâu Class 2 và chạy thật trên phần cứng (Thắng, Thịnh)

**Gặp thầy: chiều T3 29/12/2026.** Bắt đầu từ sáng CN 27/12, còn 2 ngày rưỡi: CN, T2 và sáng T3.

Gộp hai việc:

1. **Học:** coi như chưa biết gì về Class 2. Đến chiều T3 cả hai người tự giải thích được dữ liệu, mô hình, lượng tử hóa, an toàn,
   phần mềm Pi, SPI và tổng thể RTL mà không nhìn tài liệu. Phần đọc Verilog từng dòng làm tiếp sau buổi gặp.
2. **Làm:** chế độ 1 chạy trọn trên phần cứng thật ở cảnh chuẩn (tường trơn, đèn cố định, camera cố định):
   camera → Pi 5 → SPI → FPGA ZERO7 → bỏ phiếu → loa đọc mệnh giá, kèm số đo thật và video demo.

**Không làm trước buổi gặp:** chế độ 2 (nhiều tờ), quay thêm khoảng 380 lần thử an toàn, bộ đệm 9 bank (tăng tốc lõi).

**Người làm:** Thắng (board, Vivado, JTAG, cảnh demo) · Thịnh (Pi: hệ điều hành, SPI, camera, âm thanh, ghi bảng kết quả) ·
Claude (code, đọc log, sửa lỗi, cập nhật slide và tài liệu). Thành viên thứ ba phân việc sau. **Phần học thì cả hai cùng học đủ.**

Thông tin từ Slack của BTC (đầu nối, chân JTAG, code mẫu camera, quy định Class 2): [`THONG_TIN_BTC.md`](THONG_TIN_BTC.md).

## Cách học

- Đọc đúng mục ghi trong ngày ở `documentation/00_HUONG_DAN_TOAN_BO.md` ("file 00"), rồi mở code đúng hàm trong bảng.
  Đọc xong mỗi file code ghi 3 dòng: file làm gì, vào gì, ra gì. **Tranh thủ đọc lúc chờ Vivado chạy hoặc chờ Pi cài đặt.**
- Tối: mỗi người giảng một nửa câu "Tự kiểm tra" cho người kia, không nhìn tài liệu. Câu nào chưa trả lời được thì gửi Claude ngay.
- Không học vẹt số liệu. Mỗi con số phải trả lời được: lấy từ file nào, là đo thật, mô phỏng hay ước lượng.

Lệnh trên laptop chạy trong `class2_money/` sau `source ~/eda-venv/bin/activate`. Lệnh trên Pi chạy trong `LSI-DESIGN-CONTEST-2027/class2_money/`.

## Đã xong

- [x] 25/12: Vivado với chân mới (LED A10/B10): WNS +32,0 ns, WHS +0,028 ns, 0 Critical Warning. Đối chiếu 7 chân với bảng chân BTC: khớp.
- [x] 27/12: đối chiếu thêm với `top_camera_filter.xdc` trong code mẫu của BTC: cùng chân B13, A6, A7, A8, D9, LVCMOS33. Thêm `PULLUP` cho MOSI, SCLK, CE0 giống file mẫu (phải chạy lại Vivado, xem CN sáng).

---

## CN 27/12 – Nạp board, SPI, 20 ảnh khớp golden; dữ liệu và phần mềm Pi

### Sáng (9:30 – 12:30)

| Thắng | Thịnh |
|---|---|
| 1. `git am` patch 55 rồi `git push` (lệnh ở cuối file) | 1. Thẻ nhớ Raspberry Pi OS 64-bit, bật SSH |
| 2. Chép file sang `money_h4` và chạy lại Vivado (lệnh ở cuối file, 15–30 phút); trong lúc chờ thì đọc phần "Đọc sáng" | 2. `sudo apt install -y python3-picamera2 python3-opencv python3-numpy python3-spidev git` |
| 3. Thử cắm ZERO7 lên Pi 5: nếu đầu nối đen chạm vỏ cổng USB, **không ấn mạnh**; mua **header cái 2×20 chồng (stackable) chân dài** cho Raspberry Pi, chèn giữa Pi và ZERO7 | 3. `git clone https://github.com/UIT-CE-3TL/LSI-DESIGN-CONTEST-2027` |
| 4. Xem board là bản nào: giống ảnh `Initialize` trang 42 hay bản trắng "Q-SPARC ZERO7 / SMART NINJA" (chân JTAG khác, xem `THONG_TIN_BTC.md`); chụp ảnh gửi Claude trước khi nối JTAG | 4. `sudo raspi-config` → Interface Options → SPI → Enable; thêm ` spidev.bufsiz=65536` vào cuối dòng `/boot/firmware/cmdline.txt`; khởi động lại; kiểm `ls /dev/spidev0.0` và `cat /sys/module/spidev/parameters/bufsiz` (phải 65536) |

**Đọc sáng (cả hai, khoảng 1,5 giờ, lúc chờ):**

| Đọc | Chú ý |
|---|---|
| File 00 mục 0, 1, 2 (tóm tắt, bài toán, sơ đồ khối, máy trạng thái Pi) | Pi làm gì, FPGA làm gì, qua SPI gửi gì; vì sao đọc sai nguy hiểm hơn không đọc |
| File 00 mục 11.6 (SPI), 12 (kiểm chứng 4 lớp), 13.4 (đối chiếu chân) | Lệnh RUN 0x10, STATUS 0x02, RESULT 0x03, LOGITS 0x04; "khớp từng bit" nghĩa là gì |
| `pi/spi_link.py` (`pack_frame`, `parse_result`, `SpiLink.infer`), `pi/kiem_tra_fpga.py` | Một ảnh 12.289 byte; kết quả trả về những gì |

### Chiều (13:30 – 17:30)

| Thắng | Thịnh |
|---|---|
| 5. Ráp ZERO7 lên Pi (qua header chồng nếu cần), nối JTAG-H53 theo đúng bản board, nạp `money_top.bit` mới: Hardware Manager → Open New Target → Local server → JTAG 3 000 000 Hz → Program Device, ô .ltx để trống | 5. Làm chung với Thắng: `python3 pi/kiem_tra_fpga.py --spi-mhz 1` (đọc STATUS, phải ra 0x0 hoặc 0x1) |
| 6. `python3 pi/kiem_tra_fpga.py --n 20 --spi-mhz 1` rồi `--spi-mhz 4` (20 ảnh: lớp, margin, 10 logit so với golden, thời gian một ảnh) | 6. `python3 pi/money_reader.py --backend golden --no-sound` (camera + bỏ phiếu bằng CPU): giơ thử vài tờ để kiểm camera |

- [ ] **Xong khi:** **20/20 ảnh trên board khớp golden** ở 4 MHz; có thời gian một ảnh đo thật; camera chạy.
- Gửi Claude ngay: ảnh board và chỗ nối JTAG, ảnh Hardware Manager sau khi nạp, toàn bộ chữ in ra của `kiem_tra_fpga.py`.

### Tối (19:30 – 22:00)

- Thịnh: ghi âm khoảng 28 file `.wav` theo bảng `TEN_FILE` trong `pi/am_thanh.py`, chép vào `data/class2_money/am_thanh/` trên Pi,
  `python3 pi/am_thanh.py --kiem-tra` không còn thiếu, `aplay -l` thấy loa USB.
- Thắng: chạy hai lệnh trên laptop, gửi Claude hai file `docs/ket_qua/phan_tich_*_b04_int.md`:
  ```bash
  python model/danh_gia/phan_tich.py --run M16_64c_ck3_s2_w4f8 --int --nguon single_b04 --hau-to b04
  python model/danh_gia/phan_tich.py --run M16_64c_ck5_s2_w4f8 --int --nguon single_b04 --hau-to b04
  ```
- Cả hai đọc (1 giờ): file 00 mục 3 (lớp, nguồn dữ liệu, chia tập, D1–D5, ảnh b04 cháy sáng), mục 4 (tiền xử lý), mục 6 (huấn luyện, tăng cường),
  mục 14 (phần mềm Pi); code `model/chung/preprocess.py`, `pi/money_reader.py` (`frames`, `make_backend`, `main`), `pi/doc_so.py`.

### Tự kiểm tra (tối CN)

- [ ] Kể dự án trong 2 phút: ai dùng, dùng thế nào, phần nào chạy trên Pi, phần nào trên FPGA.
- [ ] Một ảnh gửi qua SPI gồm những byte gì? Vì sao bắt buộc `spidev.bufsiz=65536`? Vì sao thêm PULLUP cho CE0?
- [ ] Bốn lớp kiểm chứng: PyTorch → golden → RTL mô phỏng → board. Hôm nay đã qua lớp nào?
- [ ] WNS +32 ns ở chu kỳ 50 ns nghĩa là gì? Vì sao SPI để 4 MHz mà không 8 MHz như code mẫu? (FPGA mình lấy mẫu SCLK bằng clock 20 MHz, code mẫu dùng 100 MHz)
- [ ] Vì sao có lớp 0 "nền"? Chia train/test ngẫu nhiên theo khung thì điểm test thế nào, vì sao?
- [ ] D3 khác D5 ở đâu? 48 lần giơ tờ của test b04 gồm những tờ nào? Ảnh cháy sáng là gì, mô hình xử lý thế nào? Vì sao không lật gương?

---

## T2 28/12 – Mô hình, lượng tử, an toàn; đọc tờ bằng FPGA, đo, thử an toàn, quay demo

### Sáng (8:00 – 11:30): đọc (cả hai)

| Đọc | Thời gian | Chú ý |
|---|---|---|
| File 00 mục 5 (12 kiến trúc → M16), mục 7 (INT8/INT4, công thức một tầng) | 1 giờ | Bảng chung kết D5; quy tắc INT4 đặt **trước** thí nghiệm |
| `model/chung/net.py` (`build`, `layer_table`), `model/chung/golden_int.py` (`requant_relu`, `conv3x3_int`, `maxpool2`, `infer`, `top2`); chạy `python model/chung/net.py --arch M16 --img 64` | 30 phút | Tên `M16_64c_ck5_s2_w4f8` nghĩa là gì từng phần |
| Tính tay: tham số conv2 = 32 × (16 × 9 + 1) = 4.640; MAC conv1 = 64 × 64 × 16 × 3 × 9 = 1.769.472; requant `acc = 1000`, shift 4 → 63; `acc = −50` → 0; `acc = 5000` → kẹp 255 | 15 phút | |
| File 00 mục 8 (ba lớp bảo vệ, cỡ mẫu, ba bộ ngưỡng), mục 9 (kết quả, cặp nhầm) | 1 giờ | "Đúng từng khung" khác "đọc sai sau bỏ phiếu" |
| `model/chung/bo_phieu.py` (`cap_nhat`, `mo_phong`); thử lệnh `mo_phong` dưới đây | 30 phút | Khi nào **không** đọc |

```bash
python -c "import sys; sys.path.insert(0,'model/chung'); from bo_phieu import mo_phong; print(mo_phong([(6,5.0)]*3+[(5,1.0)]+[(6,4.0)]*4+[(0,9)]*10, T=2.0, K=4, N=7))"
```

### Chiều (13:00 – 17:30): làm chung

| Thắng | Thịnh |
|---|---|
| 1. Dựng cảnh chuẩn: tường trơn sáng màu, đèn cố định, giá đỡ camera cố định, ghi khoảng cách giơ tờ (cm) | 1. `python3 pi/money_reader.py --backend spi`: giơ 9 tờ test, có âm thanh; ghi tờ nào đọc đúng |
| 2. Đo: `python3 pi/money_reader.py --backend spi --log do_fpga.csv` 2 phút có giơ tờ | 2. Đo: `python3 pi/money_reader.py --backend golden --log do_cpu.csv` 2 phút (CPU Pi để so); công suất nếu có đồng hồ USB |
| 3. Thử an toàn: 9 mệnh giá × 2 lần = 18 lần (mỗi lần khoảng 5 giây, rút tờ ra hẳn giữa hai lần) + 3 lần không có tiền, `--log an_toan_board.csv` | 3. Ghi bảng từng lần: mệnh giá thật, thiết bị nói gì (đúng / sai / chưa rõ / im lặng) |
| 4. Quay video demo 1–2 phút (bật máy, giơ 3–4 tờ, có một lần "chưa rõ") | 4. Chụp ảnh board, Pi, cảnh demo cho slide |

- [ ] **Xong khi:** loa đọc đúng mệnh giá với phần tính trên FPGA; có hai CSV tốc độ, bảng an toàn trên board, video demo.
- **Gửi Claude trước 18:00:** ba file CSV, bảng ghi tay, video, ảnh. Claude cập nhật slide (phần "Chạy trên phần cứng"), NHAT_KY, file 00, kịch bản nói, gửi patch trong tối.

### Tối (20:00 – 22:30)

- Thắng duyệt slide, Thịnh duyệt bảng số đo và kịch bản; sửa trực tiếp nếu cần.
- Cả hai đọc file 00 mục 11.1–11.4 (tài nguyên chip, sơ đồ RTL, lõi chạy một tầng) và mục 13 (Vivado, bài học LUTRAM).

### Tự kiểm tra (tối T2)

- [ ] Vì sao chọn M16 mà không chọn E8? Quy tắc INT4 là gì, vì sao conv1 và fc giữ INT8? Bộ nhớ 41,4 KB so với 71,3 KB?
- [ ] Float 78,8 % → số nguyên 78,1 % (val): QAT là gì? Seed để làm gì? Vì sao thang lũy thừa của 2 chỉ cần dịch bit?
- [ ] Margin là gì, T = 2 nghĩa là gấp bao nhiêu lần (e² ≈ 7,4)? Bỏ phiếu 4/7 chạy thế nào? Vì sao 1k, 5k, 10k có ngưỡng riêng?
- [ ] Đọc sai 1/48 = 2,1 %, cận trên Wilson 95 % = 10,9 %: giải thích; cần khoảng bao nhiêu lần để chứng minh ≤ 1 %? (khoảng 380 lần không sai)
- [ ] Vẽ tay sơ đồ `money_top`; 72 DSP từ đâu ra; 129 ms so với cận dưới 9,4 ms, vì sao chậm (cửa sổ 3×3 đọc tuần tự, 5,3 MAC/chu kỳ)?
- [ ] Khung/giây đo được hôm nay so với khoảng 6,5 khung/giây ước lượng: lệch bao nhiêu, vì sao?

---

## T3 29/12 – Sáng ôn và chạy thử; chiều gặp thầy

| Giờ | Việc |
|---|---|
| 8:00 – 9:00 | Thắng: `git am` + `git push` bản cuối Claude gửi. Cả hai: đọc file 00 mục 10 (hướng đã bỏ), 17 (hạn chế), 19 (câu hỏi giám khảo) |
| 9:00 – 10:00 | Hỏi đáp thử: mỗi người hỏi người kia 15 câu bất kỳ trong các mục "Tự kiểm tra" |
| 10:00 – 11:00 | Tháo ra, ráp lại từ đầu, demo đủ 9 tờ như lúc gặp thầy; tập nói theo kịch bản, mỗi người một nửa slide, bấm giờ |
| 11:00 – 11:30 | Thịnh kiểm đồ mang theo |

Đồ mang theo: board ZERO7 + header chồng + Pi 5 + nguồn, camera + giá đỡ, loa USB, thẻ nhớ (thêm một thẻ dự phòng đã cài sẵn), cáp JTAG-H53 + laptop có Vivado,
9 tờ test, tấm nền trơn, đèn bàn, ổ cắm, slide trên laptop và USB, video demo dự phòng.

Sau buổi gặp: gửi Claude góp ý của thầy. Việc tiếp theo (T4 trở đi): đọc Verilog từng dòng (`mac9` → `requant` → `conv_engine` → `fc_engine`,
`argmax_margin` → `wrom36`, `rom_sync` → `money_core` → `spi_slave`, `money_top` → `tb/chay_tb.sh`), bộ đệm 9 bank, sửa theo góp ý.

## Nếu gặp sự cố

| Sự cố | Cách xử lý |
|---|---|
| ZERO7 không cắm hết vào Pi 5 | Không ấn mạnh; chèn header cái 2×20 chồng chân dài (cách các đội khác đã dùng) |
| Hardware Manager không thấy chip | Kiểm đúng chân JTAG theo bản board (Vref, GND); Pi phải đang cấp nguồn cho ZERO7; giảm JTAG clock xuống 1 MHz; gửi ảnh cho Claude |
| `kiem_tra_fpga.py` đọc STATUS sai hoặc 20 ảnh lệch golden | Thử `--spi-mhz 1`; kiểm `bufsiz` phải 65536; kiểm GND chung; gửi log cho Claude |
| Camera tối, cháy sáng hoặc nhòe | Chỉnh đèn và khoảng cách trước; nếu chưa kịp, demo bằng ảnh tĩnh gửi qua SPI (vẫn tính trên FPGA thật) |
| Chưa có file âm thanh | `money_reader.py --no-sound` vẫn in câu đọc ra màn hình |
| Trễ lịch | Cắt theo thứ tự: đo công suất → thử an toàn trên board (còn 9 lần) → đo CPU. **Giữ bằng mọi giá:** 20/20 khớp golden trên board, đọc tờ bằng FPGA, thời gian đo thật, video demo. Phần học không cắt, chỉ dồn sang tối |

## Lệnh (Thắng, sáng CN)

```bash
# WSL: đưa patch lên GitHub và chép thiết kế sang money_h4
cd ~/projects/lsi-design-contest-2027
git am "/mnt/d/LSI DESIGN/reference/money_55_pullup_btc_2712.patch"
git push origin main
cp -r class2_money/rtl /mnt/d/LSI2027/money_h4/class2_money/
cp -r vivado /mnt/d/LSI2027/money_h4/
```

```powershell
# PowerShell: chạy lại Vivado (15–30 phút)
cd D:\LSI2027\money_h4
& "D:\fpga\2025.2\Vivado\bin\vivado.bat" -mode batch -source vivado/scripts/synth_xc7s25.tcl -log vivado_money_top.log -nojournal `
    -tclargs money_top class2_money/rtl vivado/constraints/money_top.xdc impl
Select-String -Path vivado_money_top.log -Pattern "WNS|Critical Warnings|write_bitstream completed" | Select-Object -Last 6
```
