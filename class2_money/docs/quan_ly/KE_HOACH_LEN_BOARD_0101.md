# Lịch CN 27/12 → chiều T3 29/12/2026: học hết Class 2, rồi chạy thật trên phần cứng

**Gặp thầy: chiều T3 29/12.** Thắng giữ toàn bộ phần cứng và làm phần cứng một mình. Thắng và Thịnh gặp nhau **sáng T3**.

| | Sáng | Chiều | Tối |
|---|---|---|---|
| **CN 27/12** | Học khối 1, 2 | Học khối 3, 4, 5, 6 | Phần cứng 1–4: Pi, ráp board, nạp FPGA, 20 ảnh khớp golden |
| **T2 28/12** | Phần cứng 5–6: camera, cảnh chuẩn, âm thanh, đọc tờ bằng FPGA | Phần cứng 7–8: đo tốc độ, thử an toàn, quay demo. **Gửi Claude trước 17:00** | Duyệt slide số thật, tự kiểm tra lần 2 |
| **T3 29/12** | Gặp Thịnh: giảng lại, demo thử, chia phần nói | **Gặp thầy** | |

**Đích:** giơ tờ tiền ở cảnh chuẩn (tường trơn, đèn cố định, camera cố định), FPGA tính, loa đọc mệnh giá; có số đo thật và video demo.
**Không làm trước buổi gặp:** nhiều tờ một lúc, khoảng 380 lần thử an toàn, tăng tốc lõi, đọc Verilog từng dòng.

**Thịnh (làm ở nhà):** học đúng 6 khối bên dưới, trả lời được các câu tự kiểm tra trước sáng T3. Nếu được thì ghi âm 11 file ở bước 6, gửi Thắng trước trưa T2.

---

# Phần 1. Học lý thuyết – CN 27/12

"File 00" là `documentation/00_HUONG_DAN_TOAN_BO.md`. Cách học mỗi khối: đọc → gấp tài liệu lại → tự trả lời thành tiếng → câu nào vướng thì hỏi Claude ngay.
Mỗi con số phải biết: lấy từ đâu, là **đo thật**, **mô phỏng** hay **ước lượng**.

**Ba việc chen vào giữa giờ học** (không làm hôm nay thì tối kẹt):

- [ ] **Ngay bây giờ, 2 phút:** Pi chưa cắm nguồn, ướm ZERO7 lên Pi 5 (đầu Ⓛ về phía cổng USB). Chạm cổng USB thì không ấn, cần mua header cái 2×20 chồng, chân dài.
- [ ] **Giờ trưa:** mua header (nếu cần). Ghi thẻ nhớ Raspberry Pi OS 64-bit bằng Raspberry Pi Imager.
- [ ] **Trong lúc học:** để laptop chạy hai lệnh này trong `class2_money/`, xong gửi Claude hai file `docs/ket_qua/phan_tich_*_b04_int.md`:
  ```bash
  python model/danh_gia/phan_tich.py --run M16_64c_ck3_s2_w4f8 --int --nguon single_b04 --hau-to b04
  python model/danh_gia/phan_tich.py --run M16_64c_ck5_s2_w4f8 --int --nguon single_b04 --hau-to b04
  ```

### Khối 1 – Bức tranh lớn (10:00 – 11:00)

Đọc file 00 mục **0, 1, 2**.

- [ ] Kể dự án trong 2 phút: ai dùng, dùng thế nào, việc nào của Pi, việc nào của FPGA.
- [ ] Vì sao đọc sai nguy hiểm hơn không đọc?
- [ ] Pi gửi gì cho FPGA, FPGA trả về gì?

### Khối 2 – Dữ liệu và huấn luyện (11:00 – 12:00)

Đọc file 00 mục **3, 4, 6**.

- [ ] Vì sao có lớp 0 "nền"? Vì sao chia tập theo tờ và buổi quay, không chia ngẫu nhiên theo khung?
- [ ] D1 → D5 khác nhau ở đâu? b01, b02, b04 là cảnh gì? t08 dùng để làm gì?
- [ ] Ảnh cháy sáng là gì? Tăng cường ảnh gồm những bước nào, vì sao không lật gương?

### Khối 3 – Mô hình và lượng tử hóa (13:30 – 14:45)

Đọc file 00 mục **5, 7**. Chạy `python model/chung/net.py --arch M16 --img 64`. Tính tay:

- Tham số conv2 = 32 × (16 × 9 + 1) = 4.640. MAC conv1 = 64 × 64 × 16 × 3 × 9 = 1.769.472.
- Requant với shift 4: `acc = 1000` → (1000 + 8) >> 4 = 63; `acc = −50` → 0; `acc = 5000` → 313, kẹp còn 255.

- [ ] Tên `M16_64c_ck5_s2_w4f8` nghĩa là gì từng phần? Vì sao chọn M16 mà không chọn E8?
- [ ] INT4 dùng ở đâu, vì sao conv1 và fc giữ INT8? 41,4 KB so với 71,3 KB là gì?
- [ ] QAT là gì? Seed để làm gì? Vì sao thang lũy thừa của 2 chỉ cần dịch bit?

### Khối 4 – An toàn và kết quả (14:45 – 16:00)

Đọc file 00 mục **8, 9**. Thử bỏ phiếu, đổi margin và K để thấy khi nào **không** đọc:

```bash
python -c "import sys; sys.path.insert(0,'model/chung'); from bo_phieu import mo_phong; print(mo_phong([(6,5.0)]*3+[(5,1.0)]+[(6,4.0)]*4+[(0,9)]*10, T=2.0, K=4, N=7))"
```

- [ ] Margin là gì? T = 2 nghĩa là lớp nhất gấp lớp nhì bao nhiêu lần (e² ≈ 7,4)? Vì sao 1k, 5k, 10k có ngưỡng riêng?
- [ ] Bỏ phiếu 4/7 chạy thế nào khi 7 khung chưa đủ 4 phiếu?
- [ ] 86,7 % / 83,3 % / 36,8 % là của tập nào? Vì sao chốt điều kiện tường trơn, đèn cố định?
- [ ] Đọc sai 1/48 = 2,1 %, cận trên 95 % = 10,9 %: giải thích. Cần khoảng bao nhiêu lần không sai để chứng minh ≤ 1 %? (khoảng 380)

### Khối 5 – Phần cứng (16:00 – 17:15)

Đọc file 00 mục **11.1 – 11.4, 11.6, 12, 13**.

- [ ] Vẽ tay `money_top`: SPI → bộ đệm ảnh → lõi (8 làn × 9 phép nhân) → requant, pool → bộ đệm → fc → argmax → SPI. 72 DSP từ đâu ra?
- [ ] 129 ms so với cận dưới 9,4 ms: vì sao chậm? (cửa sổ 3×3 đọc tuần tự, khoảng 5,3 MAC mỗi chu kỳ trên 72)
- [ ] Bốn lớp kiểm chứng PyTorch → golden → RTL mô phỏng → board. Tối nay sẽ qua lớp nào?
- [ ] WNS +32 ns ở chu kỳ 50 ns nghĩa là gì? Vì sao SPI chạy 4 MHz, không 8 MHz như code mẫu của BTC?

### Khối 6 – Phần mềm Pi và hạn chế (17:15 – 17:45)

Đọc file 00 mục **14, 17**; mở `pi/spi_link.py`, `pi/kiem_tra_fpga.py` (tối nay chạy hai file này).

- [ ] Ba backend `fake` / `golden` / `spi` khác nhau thế nào? Khi nào thiết bị chuyển CHỜ → ĐỌC?
- [ ] Một ảnh 12.289 byte gồm gì? Vì sao bắt buộc `spidev.bufsiz=65536`?
- [ ] Nêu 3 hạn chế của dự án mà không cần nhìn tài liệu.

---

# Phần 2. Phần cứng – từ tối CN 27/12

Xong mỗi bước thì gửi Claude ảnh hoặc chữ in ra rồi mới sang bước sau.

### Bước 1 – Cài Pi (CN 19:00, 30 phút, chưa gắn ZERO7)

Vào Pi bằng SSH hoặc màn hình, chạy:

```bash
sudo apt update
sudo apt install -y python3-picamera2 python3-opencv python3-numpy python3-pil python3-spidev git
git clone https://github.com/UIT-CE-3TL/LSI-DESIGN-CONTEST-2027
sudo raspi-config nonint do_spi 0
sudo sed -i '1 s/$/ spidev.bufsiz=65536/' /boot/firmware/cmdline.txt     # chạy MỘT lần
cat /boot/firmware/cmdline.txt                                           # phải vẫn là một dòng
sudo reboot
```

- [ ] `ls /dev/spidev0.0` có file, `cat /sys/module/spidev/parameters/bufsiz` ra `65536`.

### Bước 2 – Ráp board và nối JTAG (CN 19:30, 30 phút)

1. `sudo shutdown -h now`, rút nguồn Pi.
2. Gắn header chồng (nếu cần) rồi ZERO7, đầu Ⓛ về phía cổng USB, đủ 40 chân, không lệch hàng.
3. Nối JTAG theo **tên tín hiệu trên cáp**: lỗ 4 TMS, 5 TDI, 6 TDO, 7 TCK, 8 GND, 9 VREF. Board của nhóm là bản trắng S/N 12:

![JTAG](../../figures/so_do/jtag_board_trang.png)

- [ ] Chụp ảnh gửi Claude, **Claude xác nhận rồi mới cấp nguồn**. Không cắm jack nguồn tròn, không gạt SW7.

### Bước 3 – Nạp FPGA (CN 20:00, 20 phút)

Cấp nguồn Pi, cắm USB của cáp JTAG vào laptop. Vivado → Open Hardware Manager → Open target → Open New Target → Local server →
JTAG **3 000 000 Hz** → chuột phải `xc7s25_0` → Program Device → `D:\LSI2027\money_h4\vivado\build\money_top.bit` (bản 09:43 27/12), ô .ltx để trống.

- [ ] Không báo lỗi. Sau đó **không bấm nút (2)** và **không tắt nguồn Pi**: nạp qua JTAG mất khi mất điện, phải nạp lại.

### Bước 4 – 20 ảnh khớp golden (CN 20:30, 30 phút) – mốc quan trọng nhất

```bash
cd ~/LSI-DESIGN-CONTEST-2027/class2_money
python3 pi/kiem_tra_fpga.py --spi-mhz 1            # STATUS phải 0x0 hoặc 0x1
python3 pi/kiem_tra_fpga.py --n 20 --spi-mhz 1
python3 pi/kiem_tra_fpga.py --n 20 --spi-mhz 4
```

- [ ] **20/20 PASS** ở 4 MHz. Gửi Claude toàn bộ chữ in ra (có thời gian một ảnh đo thật).

### Bước 5 – Camera và cảnh chuẩn (T2 8:00, 1,5 giờ)

1. Tắt Pi, gắn camera (Pi 5 dùng cáp dẹt đầu nhỏ 22 chân). Bật lại thì **nạp lại FPGA** (bước 3).
2. Dựng tường trơn, đèn cố định, giá camera cố định. Ghi lại khoảng cách giơ tờ (cm).
3. Chụp thử và chỉnh phơi sáng:
   ```bash
   python3 pi/thu_camera.py                              # xem camera tự chọn bao nhiêu, % điểm cháy
   python3 pi/thu_camera.py --phoi-sang 8000 --gain 1    # khóa lại, chỉnh số cho hết cháy
   ```

- [ ] Gửi Claude `thu_camera.jpg`, `thu_camera_mang.png` khi có một tờ tiền trong khung.

### Bước 6 – Âm thanh, đọc tờ bằng FPGA (T2 9:30, 2 giờ)

**Đã có giọng AI** (27/12) trong `pi/giong_doc/`, `git pull` là dùng được, không cần ghi âm. Chỉ khi muốn thay bằng giọng thật thì làm đoạn dưới.

Ghi âm **11 file .wav** (cùng một máy, cùng tần số lấy mẫu): `mot` `hai` `nam` `muoi_huyen` (mười) `muoi` (mươi) `tram` `nghin` `dong`
`chua_ro` ("chưa rõ, đưa lại gần") `da_bat` ("thiết bị đã bật") `tat` ("thiết bị tắt"). Chép vào `LSI-DESIGN-CONTEST-2027/data/class2_money/am_thanh/` trên Pi.
Các file khác mà `am_thanh.py --kiem-tra` báo thiếu chỉ dùng cho chế độ nhiều tờ.

```bash
python3 pi/am_thanh.py 20000                                                     # nghe "hai mươi nghìn đồng"
python3 pi/money_reader.py --backend golden --no-sound --phoi-sang 8000          # tính bằng CPU, thử camera trước
python3 pi/money_reader.py --backend spi --phoi-sang 8000                        # tính bằng FPGA, có loa
```

Thay 8000 bằng số đã chọn ở bước 5. Dừng bằng Ctrl+C.

- [ ] Giơ lần lượt 9 tờ, ghi tờ nào đọc đúng.

### Bước 7 – Đo tốc độ (T2 13:00, 45 phút)

```bash
python3 pi/money_reader.py --backend spi    --phoi-sang 8000 --log do_fpga.csv    # 2 phút, giơ tờ liên tục, Ctrl+C
python3 pi/money_reader.py --backend golden --phoi-sang 8000 --log do_cpu.csv     # 2 phút, như trên
```

- [ ] Có hai file CSV và phần thống kê in ra ở cuối mỗi lần chạy.

### Bước 8 – Thử an toàn và quay demo (T2 14:00, 2,5 giờ)

- 9 mệnh giá × 2 lần + 3 lần không có tiền, mỗi lần khoảng 5 giây, rút tờ ra hẳn giữa hai lần. Chạy với `--log an_toan_board.csv`, ghi tay từng lần: tờ thật, thiết bị nói gì.
- Quay video 1–2 phút: bật máy, giơ 3–4 tờ. Chụp ảnh board và cảnh demo.

- [ ] **Trước 17:00** gửi Claude: 3 file CSV, bảng ghi tay, video, ảnh.

### Tối T2 (20:00 – 22:00)

Claude gửi slide có số đo thật, kịch bản nói và patch. Thắng duyệt, sửa trực tiếp nếu cần; trả lời lại toàn bộ câu tự kiểm tra của 6 khối.

---

# Phần 3. T3 29/12

| Giờ | Việc |
|---|---|
| 8:00 – 9:00 | Thắng ráp máy, nạp FPGA, demo cho Thịnh xem; giảng lại 8 bước phần cứng |
| 9:00 – 10:00 | Hỏi đáp chéo: mỗi người hỏi người kia 15 câu trong 6 khối |
| 10:00 – 11:00 | Chia slide, tập nói theo kịch bản, bấm giờ |
| 11:00 – 11:30 | `git am` + `git push` bản cuối; kiểm đồ mang theo |
| Chiều | **Gặp thầy.** Đến sớm 15–20 phút để ráp và nạp FPGA |

Đồ mang theo: ZERO7, header chồng, Pi 5 + nguồn, thẻ nhớ, camera + giá, loa USB, cáp JTAG + laptop có Vivado (đã sạc), 9 tờ test, tấm nền trơn, đèn, ổ cắm, slide, video demo dự phòng.

# Nếu gặp sự cố

| Sự cố | Cách xử lý |
|---|---|
| Hôm nay không mua được header | Học tiếp, làm bước 1; sáng T2 mua rồi làm bước 2–4 trước, lùi các bước sau |
| Hardware Manager không thấy chip | Kiểm VREF (lỗ 9), GND (lỗ 8), Pi đã cấp nguồn chưa; giảm JTAG xuống 1 MHz; gửi ảnh |
| STATUS lạ hoặc ảnh lệch golden | Chạy `--spi-mhz 1`; kiểm `bufsiz` = 65536; nạp lại FPGA; gửi log |
| Camera cháy sáng hoặc tối | Chỉnh đèn trước, rồi `--phoi-sang` |
| Chưa có âm thanh | Chương trình vẫn in câu đọc ra màn hình |
| Trễ lịch | Bỏ theo thứ tự: bước 8 (còn 9 lần) → đo CPU. **Phải giữ:** 20/20 khớp golden, đọc tờ bằng FPGA, thời gian đo thật, video demo |
