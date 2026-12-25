# Lộ trình chuẩn bị báo cáo thầy – chiều Thứ Sáu 25/12/2026

Viết ngày 23/12/2026. Mục tiêu: trong khoảng 2 ngày, (1) hiểu sâu toàn bộ đề tài đọc tiền để tự trả lời câu hỏi của thầy,
(2) có đủ nội dung, số liệu và hình để làm slide ngắn.

**Lần báo cáo trước:** xong mô hình Python Class 1 Level 2 (phân loại 4 lớp cat, dog, deer, horse; mô hình `B3c_c4x4_128+cinic_ft`,
số nguyên 87,60 %; báo cáo giai đoạn 1 ở `class1_level2/docs/bao_cao/`).
**Lần này báo cáo:** đề tài Class 2 đọc tiền Việt Nam cho người khiếm thị, làm từ 10/12 đến 21/12, đã đi từ dữ liệu → mô hình →
an toàn → RTL → Vivado có bitstream.

**Cấu trúc repo đổi ngày 23/12 (chiều):** tài liệu chia `docs/thiet_ke/`, `docs/huong_dan/`, `docs/quan_ly/`, `docs/ket_qua/`;
hình ở `figures/<loại>/`; code Python chia `model/chung/`, `model/du_lieu/`, `model/huan_luyen/`, `model/luong_tu/`, `model/danh_gia/`, …
Đường dẫn trong file này đã theo cấu trúc mới. Bảng thư mục: [`../../model/README.md`](../../model/README.md).

Đánh dấu `[x]` khi xong. Mỗi mục làm xong thì báo trong chat để nhận mục tiếp theo.

---

## Tổng quan thời gian

| Mục | Khi nào | Thời lượng | Việc | Đầu ra |
|---|---|---|---|---|
| 0 | T4 23/12 chiều | 20 phút | Đồng bộ repo về `main`, gỡ `class2_vehicle/` | Laptop trùng GitHub |
| 1 | T4 23/12 tối | 2 giờ | Bức tranh lớn: bài toán, hệ thống, dữ liệu | Kể được dự án trong 2 phút |
| 2 | T5 24/12 sáng | 3 giờ | Mô hình, huấn luyện, lượng tử hóa INT4/INT8 + code Python | Tự tính tay một phép requant |
| 3 | T5 24/12 trưa | 1,5 giờ | An toàn: margin, bỏ phiếu, ngưỡng, cận Wilson | Giải thích vì sao 2,1 % chưa đủ chứng minh |
| 4 | T5 24/12 chiều | 3 giờ | RTL, kiểm chứng, Vivado + code Verilog | Vẽ lại sơ đồ `money_core` bằng tay |
| 5 | T5 24/12 tối | 3 giờ | Làm slide theo dàn ý mục 7 | Bản slide nháp |
| 6 | T6 25/12 sáng | 2–3 giờ | (Tùy chọn) nạp board; tập nói; ôn câu hỏi | Slide chốt, nói trơn 10 phút |

Nếu thiếu thời gian: bỏ mục 6 phần nạp board, giữ phần tập nói. Không bỏ mục 3 (thầy gần như chắc chắn hỏi về độ tin cậy).

---

## Mục 0 – Đồng bộ repo (T4, 20 phút)

Từ 23/12 làm thẳng trên `main`. Bản cập nhật này gộp nhánh `class2-money` vào `main`, gỡ thư mục `class2_vehicle/`, sửa các
tham chiếu và thêm file lộ trình này. Lệnh cụ thể Claude gửi trong chat.

- [x] 0.1 Áp dụng bản cập nhật theo lệnh trong chat, `git push` (23/12, `2860da4`).
- [x] 0.2 Mở GitHub, kiểm tra nhánh `main` không còn `class2_vehicle/`, có `class2_money/docs/huong_dan/LO_TRINH_BAO_CAO_THAY_2512.md`.
- [x] 0.3 Ghi chú: lịch sử git vẫn còn `class2_vehicle/` (xem lại được bằng `git log`). Muốn xóa sạch cả lịch sử phải viết lại lịch sử
  và `push --force`, ảnh hưởng máy của Thịnh và các nhánh khác, nên **chưa làm**; chỉ làm nếu cả nhóm đồng ý.

---

## Mục 1 – Bức tranh lớn (T4 tối, 2 giờ)

### 1.1 Đọc

| Thứ tự | Đọc gì | Thời gian | Chú ý điều gì |
|---|---|---|---|
| a | `documentation/00_HUONG_DAN_TOAN_BO.md` **mục 0** (tóm tắt một trang) | 15 phút | Học thuộc bảng "các con số chính" |
| b | 00 **mục 1** (bài toán, người dùng) | 15 phút | Vì sao đọc sai nguy hiểm hơn không đọc; vì sao làm trên FPGA |
| c | 00 **mục 2** (sơ đồ khối, thời gian một lần đọc, máy trạng thái Pi) | 20 phút | Pi làm gì, FPGA làm gì, dữ liệu đi qua SPI là gì |
| d | 00 **mục 3** (10 lớp, nguồn dữ liệu, chia tập, D1–D5, ảnh b04 cháy sáng) | 40 phút | Vì sao chia theo **tờ và buổi** chứ không theo khung |
| e | `docs/quan_ly/NHAT_KY.md`: chỉ đọc các **tiêu đề** từ 10/12 đến 21/12 | 20 phút | Thứ tự các quyết định; đây là khung cho slide "tiến trình" |

### 1.2 Tự kiểm tra (trả lời thành tiếng, không nhìn tài liệu)

- [ ] Kể dự án trong 2 phút: ai dùng, dùng thế nào, phần nào chạy trên Pi, phần nào trên FPGA.
- [ ] Vì sao có lớp 0 "nền"? Nếu bỏ lớp nền thì chuyện gì xảy ra khi không có tờ tiền trước camera?
- [ ] Nếu chia train/test ngẫu nhiên theo khung thì điểm test sẽ thế nào, vì sao? (gợi ý: khung liền nhau gần giống hệt nhau)
- [ ] D3 khác D5 ở đâu? Vì sao mỗi lần đổi dữ liệu phải đặt tên phiên bản mới?
- [ ] Buổi b04 là gì, vì sao chỉ có một tờ 5.000 và tờ đó được đưa vào tập test?

---

## Mục 2 – Mô hình và lượng tử hóa (T5 sáng, 3 giờ)

### 2.1 Đọc tài liệu (1 giờ)

| Đọc gì | Chú ý |
|---|---|
| 00 **mục 4** (tiền xử lý) | Pi và Python phải xử lý ảnh **giống hệt nhau** |
| 00 **mục 5** (12 kiến trúc → M16) | Bảng chung kết D5; quy tắc INT4 đặt **trước** thí nghiệm |
| 00 **mục 6** (huấn luyện) | Tăng cường dữ liệu, 1/4 batch là nền |
| 00 **mục 7** (INT8/INT4, công thức một tầng, ví dụ acc = 1000, shift 4 → 63) | Đây là phần thầy dễ hỏi sâu nhất |

### 2.2 Đọc code (1,5 giờ) – mở file, đọc đúng hàm ghi dưới đây

| File | Hàm / đoạn | Câu hỏi cần trả lời được sau khi đọc |
|---|---|---|
| `model/chung/config.py` | `CLASSES`, `ARCHS`, `run_name`, `MARGIN_T`, `VOTE_K`, `VOTE_N` | Tên `M16_64c_ck5_s2_w4f8` nghĩa là gì từng phần? |
| `model/chung/preprocess.py` | `crop_center_square`, `resize`, `prepare_input` | Vì sao cắt vuông **trước** rồi mới thu về 64×64? |
| `model/chung/net.py` | `build`, `layer_table` | Chạy `python model/chung/net.py --arch M16 --img 64`, đối chiếu 70.762 tham số, 13.576.192 MAC |
| `model/chung/qat.py` | `fold_bn`, `round_ste`, `fq_weight`, `choose_fw`, `choose_qcfg` | Gộp BatchNorm vào conv để làm gì? STE là gì, vì sao cần? |
| `model/chung/golden_int.py` | `requant_relu`, `conv3x3_int`, `maxpool2`, `infer`, `top2` | Đây là "chuẩn vàng" bit-exact của RTL: từng dòng tương ứng khối RTL nào? |
| `model/luong_tu/export.py` | `rom_weights`, `rom36_rows`, `write_mem` | INT4 gói 9 trọng số vào một dòng 36 bit thế nào? |

Lệnh chạy thử trên laptop (trong `class2_money/`, đã `source ~/eda-venv/bin/activate`):

```bash
python model/chung/net.py --arch M16 --img 64                       # bảng tầng, tham số, MAC
python model/chung/net.py --all                                     # 12 kiến trúc: so sánh kích thước
```

### 2.3 Tự tính tay (30 phút)

- [ ] Tính số tham số conv2 của M16: vào 16 kênh, ra 32 kênh, nhân 3×3, có bias. (Đáp số phải là 4.640.)
- [ ] Tính MAC conv1: ảnh 64×64, 3 → 16 kênh, 3×3. (1.769.472.)
- [ ] Requant: `acc = 1000`, `shift = 4` → `(1000 + 8) >> 4 = 63`, kẹp 0..255 → 63. Thử thêm `acc = −50` và `acc = 5000`.
- [ ] Vì sao thang lũy thừa của 2 thì phần cứng chỉ cần dịch bit, không cần bộ nhân?

### 2.4 Tự kiểm tra

- [ ] Vì sao chọn M16 mà không chọn E8 (nhẹ hơn, 5,0 triệu MAC)? Trả lời bằng số trong bảng chung kết D5.
- [ ] Quy tắc chấp nhận INT4 là gì? M16 đạt thế nào, E8 trượt thế nào?
- [ ] Vì sao ghi INT4 là "không kém hơn" chứ không ghi "an toàn hơn"? (0,7 % so với 0,9 % chỉ khoảng 3 video trên 1.565)
- [ ] Vì sao conv1 và fc giữ INT8, chỉ conv2–conv4 dùng INT4?
- [ ] "Đúng test 48 %" nghe rất thấp: giải thích vì sao phải đọc theo từng nguồn (hoang1910 86,7 %, b04 83,3 %, b02 36,8 %).

---

## Mục 3 – An toàn (T5 trưa, 1,5 giờ)

### 3.1 Đọc

| Đọc gì | Chú ý |
|---|---|
| 00 **mục 8** (ba lớp bảo vệ, thước đo, cỡ mẫu, ba bộ ngưỡng) | Phân biệt "đúng từng khung" và "đọc sai sau bỏ phiếu" |
| 00 **mục 9** (kết quả theo nguồn, theo mệnh giá, cặp nhầm) | Cặp nhầm 500k→20k, 2k→1k, 50k→10k, 20k→5k: vì sao (màu gần nhau, ảnh cháy sáng) |
| 00 **mục 17** (hạn chế) | Nói trước hạn chế thì thầy tin số liệu hơn |
| `docs/ket_qua/an_toan_M16_64c_ck5_s2_w4f8_theo_lop.md` | Bảng gốc của con số 2,1 % |

### 3.2 Đọc code

| File | Hàm | Câu hỏi |
|---|---|---|
| `model/chung/bo_phieu.py` | `BoPhieu.nguong`, `cap_nhat`, `mo_phong` | Một khung "chắc" là gì? Khi nào thì đọc, khi nào được đọc lại? |
| `model/danh_gia/kiem_tra_an_toan.py` | `wilson_upper`, `segment_ds`, `theo_lop` | Một "lần giơ tờ" được cắt từ video thế nào (đoạn 5 giây = 50 khung trích)? |

Thử bỏ phiếu trong Python (trong `class2_money/`):

```bash
python -c "import sys; sys.path.insert(0,'model/chung'); from bo_phieu import mo_phong; print(mo_phong([(6,5.0)]*3+[(5,1.0)]+[(6,4.0)]*4+[(0,9)]*10, T=2.0, K=4, N=7))"
```

Kết quả `[(4, 'doc', 6)]`: đến khung thứ 4 (đếm từ 0) đã có 4 khung chắc cùng lớp 6 (20.000) trong 7 khung gần nhất nên đọc,
khung lớp 5 có margin 1,0 < T bị coi là không chắc. Thử đổi margin, đổi K để thấy khi nào **không** đọc.

### 3.3 Tự kiểm tra

- [ ] Margin là gì, đơn vị gì? Vì sao 1k, 5k, 10k cần ngưỡng cao hơn (2,75 / 3,25 / 2,5)?
- [ ] 48 lần giơ tờ, sai 1 lần = 2,1 %. Vì sao cận trên 95 % lại tới 10,9 %? Cần khoảng bao nhiêu lần thử để chứng minh ≤ 1 %? (khoảng 380 lần không sai lần nào; 370 lần chỉ cho cận trên 1,03 %)
- [ ] Đọc đúng 87,5 %: 12,5 % còn lại là gì? (phần lớn là "chưa rõ, đưa lại gần", không phải đọc sai)
- [ ] Ở cảnh bếp, ban công thì sao? Báo cáo phải ghi điều kiện dùng nào?

---

## Mục 4 – Phần cứng (T5 chiều, 3 giờ)

### 4.1 Đọc tài liệu (1 giờ)

| Đọc gì | Chú ý |
|---|---|
| 00 **mục 11** (tài nguyên chip, sơ đồ RTL, các module, lõi chạy một tầng, ROM INT4 đóng gói, SPI) | Ví dụ đóng gói `[1,−2,3,0,−7,7,0,0,−1]` → `f007903e1` |
| 00 **mục 12** (kiểm chứng 4 lớp: PyTorch → golden → RTL → SPI) | Vì sao "khớp từng bit" mạnh hơn "độ chính xác gần bằng" |
| 00 **mục 13** (Vivado: tài nguyên, timing, công suất, bài học LUTRAM) | Lần 1 place lỗi, sửa thế nào |
| `reports/vivado_money_top/README.md` | Báo cáo chính thức dùng để nộp |

### 4.2 Đọc code Verilog (1,5 giờ), theo thứ tự từ nhỏ tới lớn

| File | Đọc để hiểu |
|---|---|
| `rtl/mac9.v` | Một làn: 9 phép nhân (một cửa sổ 3×3) cộng dồn; mỗi phép nhân là một DSP |
| `rtl/requant.v` | Đúng công thức `requant_relu` của `golden_int.py` |
| `rtl/conv_engine.v` | 8 làn `mac9` chạy song song 8 kênh ra; duyệt ảnh, bộ đệm, gộp MaxPool |
| `rtl/fc_engine.v`, `rtl/argmax_margin.v` | Tầng Linear và chọn lớp lớn nhất + margin trên chip |
| `rtl/wrom36.v`, `rtl/rom_sync.v` | ROM trọng số 9 bank × 1024 dòng × 36 bit, đọc vào BRAM |
| `rtl/money_core.v` | Máy trạng thái chạy lần lượt 5 tầng, bộ đệm ping-pong A/B |
| `rtl/spi_slave.v`, `rtl/money_top.v` | Lệnh RUN 0x10, STATUS 0x02, RESULT 0x03, LOGITS 0x04; nối chân board |
| `tb/tb_money_top.v`, `tb/chay_tb.sh` | 20 ảnh, so từng bit với file `.mem` do `export.py` sinh |
| `vivado/constraints/money_top.xdc` | Chân: clock B13, SPI A6/A7/A8/D9, LED A10/B10 |

Chạy lại mô phỏng trên laptop (trong `class2_money/`): `bash tb/chay_tb.sh` (phải ra toàn PASS).

### 4.3 Tự kiểm tra

- [ ] Vẽ tay sơ đồ khối `money_top`: SPI → bộ đệm ảnh → lõi (8 làn × mac9) → requant/pool → bộ đệm → fc → argmax → SPI.
- [ ] 72 DSP từ đâu ra? (8 làn × 9 phép nhân) Vì sao không dùng 16 làn? (chip chỉ có 80 DSP)
- [ ] 2.584.200 chu kỳ ở 20 MHz = 129 ms. So với cận dưới lý thuyết 13.576.192 / 72 / 20 MHz ≈ 9,4 ms thì chậm hơn khoảng 14 lần: vì sao?
  (lý do chính: cửa sổ 3×3 được đọc tuần tự từng byte, khoảng 10 chu kỳ mỗi cửa sổ, nên chỉ đạt 5,3 MAC/chu kỳ trên 72 bộ nhân;
  cách sửa: bộ đệm 9 bank. Sửa 25/12: gợi ý cũ "conv1 chỉ có 3 kênh" là sai. Đây là điểm cải tiến tiếp theo, **nên nói thật**.)
- [ ] WNS +32,0 ns ở chu kỳ 50 ns nghĩa là gì? Có thể tăng xung nhịp không? (về lý thuyết còn dư, nhưng board cấp 20 MHz; muốn nhanh hơn
  phải dùng MMCM, chưa thử)
- [ ] Bài học LUTRAM: yosys ước lượng vừa nhưng Vivado place lỗi. Sửa bằng gì? (một cổng ghi + `ram_style="block"`, ROM chia 9 bank)
- [ ] 0,108 W là đo hay ước lượng? (ước lượng của Vivado, **chưa đo trên board**)

---

## Mục 5 – Làm slide (T5 tối, 3 giờ)

**Đã có bản slide làm sẵn (25/12):** [`../bao_cao/BaoCao_TienDo_25-12-2026.pptx`](../bao_cao/BaoCao_TienDo_25-12-2026.pptx) (sửa được bằng WPS) và bản [`.pdf`](../bao_cao/BaoCao_TienDo_25-12-2026.pdf). 30 slide nền trắng (dễ photo): A (Class 1, 8 slide), B (Class 2, 17 slide: thêm buổi quay b01/b02/b04, bảng tầng M16, lớp và margin, bỏ phiếu 4/7, chọn T và K/N, thời gian từng tầng, các hướng đã dừng), C (hạn chế, kế hoạch). Nguồn số liệu ghi ở phần notes của từng slide.

Dùng dàn ý ở mục 7. Mỗi slide một ý, chữ to, ưu tiên hình và bảng có sẵn trong repo. Mọi con số ghi kèm nguồn (file) ở phần ghi chú
của slide để khi thầy hỏi mở ra được ngay.

- [ ] 5.1 Tạo khung 12 slide theo mục 7.
- [ ] 5.2 Chèn hình (đường dẫn ở cột "Hình/bảng"). Hình mermaid trong file 00 thì chụp màn hình từ GitHub (GitHub hiển thị mermaid).
- [ ] 5.3 Điền số liệu, đối chiếu lại với 00 mục 0.
- [ ] 5.4 Slide "hạn chế" và "việc tiếp theo": không bỏ.

---

## Mục 6 – Sáng Thứ Sáu (2–3 giờ)

### 6.1 (Tùy chọn, nếu sáng T6 có board và ≥ 1,5 giờ) – nạp bitstream để có demo

Làm theo `docs/quan_ly/VIEC_CUA_BAN.md` mục 5.4b và 5.4c: nạp `money_top.bit` qua JTAG (Hardware Manager, 3 MHz), rồi trên Pi chạy
`python3 pi/kiem_tra_fpga.py` (đọc STATUS) và `python3 pi/kiem_tra_fpga.py --n 20` (20 ảnh). Nếu khớp 20/20: thêm một dòng vào slide
"đã chạy trên board thật". Nếu lỗi: **không sửa vội trước giờ báo cáo**, ghi lại triệu chứng, báo thầy là bước tiếp theo.

### 6.2 Tập nói

- [ ] Nói hết slide trong 10 phút, bấm giờ.
- [ ] Ôn mục 8 (câu hỏi thầy có thể hỏi), trả lời thành tiếng.
- [ ] Mở sẵn trên laptop: file 00, `docs/quan_ly/NHAT_KY.md`, `reports/vivado_money_top/`, Vivado project (nếu muốn cho xem).

---

## 7. Dàn ý slide (12 slide)

| # | Tiêu đề | Nội dung chính (số đã đo) | Hình/bảng dùng |
|---|---|---|---|
| 1 | Tiêu đề | Đề tài, nhóm, ngày 25/12/2026 | – |
| 2 | Từ lần báo cáo trước | Class 1 L2: `B3c_c4x4_128+cinic_ft`, float 87,67 %, số nguyên 87,60 %, báo cáo giai đoạn 1 xong → giữ làm **dự phòng**. Chuyển trọng tâm sang **Class 2 (ZERO7, Level 3, đề tài tự do)** từ 10/12 | Bảng nhỏ 2 dòng |
| 3 | Bài toán | Người khiếm thị giơ tờ tiền → thiết bị đọc to mệnh giá tiếng Việt; không chắc thì nói "chưa rõ"; **đọc sai nguy hiểm hơn không đọc** | Ảnh minh họa tự vẽ hoặc sơ đồ 00 mục 1.1 |
| 4 | Kiến trúc hệ thống | Pi 5: camera, cắt vuông, 64×64 màu, SPI, bỏ phiếu, âm thanh. FPGA XC7S25: CNN số nguyên, trả lớp + margin | Sơ đồ khối 00 mục 2.1 (mermaid) |
| 5 | Dữ liệu | 10 lớp; ảnh công khai + video tự quay (b01, b02, b04); chia theo tờ và buổi; D1 → D5 (53.938 / 13.793 / 26.324 khung) | `figures/so_do/bd_du_lieu.png`, `hd_nguon_d3_d5.png`, bảng 00 mục 3.5 |
| 6 | Chọn mô hình | 12 kiến trúc → chung kết M16, E8 → chọn `M16_64c_ck5_s2_w4f8` (70.762 tham số, 13,58 triệu MAC) | `bd_kien_truc.png`, `bd_chung_ket.png` |
| 7 | Lượng tử hóa INT4/INT8 | Conv2–4 INT4, conv1/fc INT8; trọng số 41,4 KB thay vì 71,3 KB; quy tắc chấp nhận đặt trước: M16 đạt, E8 trượt | Bảng chung kết D5 (00 mục 5.3), công thức requant (00 mục 7.2) |
| 8 | Kết quả độ chính xác | Từng khung: hoang1910 86,7 %, b04 83,3 %, b02 (nền rối) 36,8 %; cặp nhầm chính | `hd_b04_menh_gia.png`, `nham_M16_64c_ck5_s2_single_b04_test.png` |
| 9 | An toàn | Margin + bỏ phiếu 4/7 + ngưỡng theo mệnh giá; test b04 48 lần giơ tờ: sai 2,1 % (cận trên 95 % 10,9 %), đúng 87,5 % | `hd_nguong.png`, sơ đồ máy trạng thái 00 mục 2.3 |
| 10 | Phần cứng RTL | 8 làn × mac9 (72 DSP), ROM INT4 đóng gói 36 bit, SPI; **khớp golden từng bit 20/20 ảnh, cả qua SPI**; 129 ms/ảnh ở 20 MHz | `bd_rtl_mac9.png`, `hd_chu_ky_tang.png`, sơ đồ RTL 00 mục 11.2 |
| 11 | Vivado 2025.2 (XC7S25) | Sau route: 3.951 LUT (27 %), 2.288 FF, 33/45 RAMB36, 72/80 DSP; WNS +32,0 ns; 0,108 W (ước lượng); có bitstream | `hd_tai_nguyen.png`, ảnh chụp báo cáo `reports/vivado_money_top/` |
| 12 | Hạn chế và việc tiếp theo | Hạn chế: nền rối đọc kém, mẫu an toàn ít (48 lần), chưa nạp board, chưa đo công suất thật, chưa so tốc độ với CPU Pi. Tiếp: nạp board + demo, đo thời gian/điện, tăng tốc lõi, thêm dữ liệu, viết báo cáo cuối (hạn 31/01/2027) | Gantt 00 mục 18 |

Nếu thầy muốn ngắn hơn: gộp 5+6, 8+9, 10+11 thành 9 slide.

### Slide "tiến trình" (có thể thêm sau slide 2)

| Ngày | Mốc (theo `docs/quan_ly/NHAT_KY.md`) |
|---|---|
| 10/12 | Đề xuất đề tài, nhóm đồng ý, viết code chế độ 1 |
| 12–13/12 | Dữ liệu công khai, sàng lọc 12 kiến trúc; quay video b01, b02; RTL `conv_engine` rồi cả mạng khớp golden |
| 14–15/12 | Phát hiện mạng dựa vào cảnh nền; thử hướng cắt sát tờ (bỏ); chốt điều kiện dùng: tường + đèn cố định |
| 19–20/12 | Buổi b04; dữ liệu D5; chốt mô hình INT4/INT8; ngưỡng an toàn; RTL INT4 + SPI khớp từng bit |
| 21/12 | Vivado route đạt timing, có bitstream; hướng dẫn toàn bộ dự án |

---

## 8. Câu hỏi thầy có thể hỏi (ôn ở mục 6.2)

| Câu hỏi | Ý trả lời | Xem |
|---|---|---|
| Sao bỏ Class 1 mà làm Class 2? | Không bỏ: Class 1 là dự phòng đã xong Python. Class 2 bắt buộc dùng ZERO7, đề tài tự do, giám khảo chấm ý tưởng + demo | `docs/tong-quan-the-le-LSI-2027.md` |
| Sao không chạy luôn trên CPU Pi 5? | Lý do thiết kế: giải phóng CPU, độ trễ ổn định, năng lượng. **Chưa đo** CPU Pi chạy `golden` mất bao lâu: nhận là việc phải làm | 00 mục 1.3, 17 |
| Độ chính xác 48 % thấp quá? | Con số gộp, bị kéo xuống bởi 20.140 khung bếp/ban công; theo nguồn: 86,7 % / 83,3 % / 36,8 %; điều kiện dùng đã chốt | 00 mục 5.3, 9.3 |
| 2,1 % đọc sai có tin được không? | Mẫu nhỏ, cận trên 95 % là 10,9 %; cần khoảng 380 lần thử không sai lần nào để chứng minh ≤ 1 %; đó là lý do có bước quay thêm/demo | 00 mục 8.3 |
| INT4 có gì mới? | Không phải kỹ thuật mới; điểm của nhóm là quy tắc chấp nhận đặt trước và chứng minh RTL khớp từng bit với ROM đóng gói | 00 mục 5.4 |
| Làm sao biết RTL đúng? | Golden số nguyên Python bit-exact; 20 ảnh, 5 tầng, 10 logit khớp từng bit, cả qua SPI | 00 mục 12 |
| Sao 129 ms mà không nhanh hơn? | Lõi chưa tối ưu (conv1 3 kênh vào để làn rảnh, nạp trọng số); với người dùng, đọc sau vài khung là đủ nhanh; tăng tốc là việc tiếp theo | 00 mục 2.2, 11.4 |
| Tờ tiền mới/cũ, bị gấp? | Chưa kiểm tra riêng; nằm trong hạn chế | 00 mục 17 |
| Phần việc của em là gì? | Nói rõ phần mình làm và phần Claude hỗ trợ (code, tài liệu), phần nhóm quay dữ liệu | – |

---

## 9. Những điều KHÔNG nói quá

- Không nói "đã chạy trên board" nếu mục 6.1 chưa làm hoặc chưa khớp 20/20.
- Không nói "tỉ lệ đọc sai dưới 1 %" hay "an toàn tuyệt đối"; nói "2,1 % trên 48 lần, cận trên 95 % là 10,9 %".
- Không nói INT4 "an toàn hơn" INT8; nói "không kém hơn theo quy tắc đặt trước".
- 0,108 W là **ước lượng** của Vivado.
- Không hứa chế độ 2 (nhiều tờ) cho vòng thi: mới có thử nghiệm Python, chưa lên FPGA.
