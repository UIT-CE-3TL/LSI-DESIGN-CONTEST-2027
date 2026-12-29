# RTL – Đọc tiền Việt Nam

Lộ trình đầy đủ (kiến trúc lõi, 10 module, giai đoạn H0–H7, ai làm gì): [`../documentation/14_LO_TRINH_PHAN_CUNG.md`](../documentation/14_LO_TRINH_PHAN_CUNG.md).
Thiết kế khối, giao thức SPI: [`../docs/thiet_ke/PHAN_CUNG.md`](../docs/thiet_ke/PHAN_CUNG.md).

Quy ước: Verilog-2001, một module mỗi file, tên file = tên module; reset đồng bộ tích cực mức thấp `rst_n`; clock `clk`; ghi định dạng
fixed-point ở comment đầu module. Chuẩn để so khớp: `../model/chung/golden_int.py`.

## Trạng thái

| Module | Giai đoạn | Trạng thái (13/12/2026) |
|---|---|---|
| `requant.v` | H1 | ✅ Lint sạch; khớp golden 100.000/100.000 mẫu ngẫu nhiên (kể cả acc = ±2^31) |
| `mac9.v` (tham số `WBITS` 8/4) | H1 | ✅ Lint sạch; khớp 3.000/3.000 điểm ảnh (≈ 50.000 cửa sổ) cho cả int8 và int4 |
| `argmax_margin.v` | H3 (làm sớm) | ✅ Lint sạch; khớp 20.000/20.000 nhóm 10 logit, kể cả bằng điểm |
| `conv_engine.v` (bản H2a: đọc cửa sổ tuần tự, pool gộp trong thanh ghi) | H2 | ✅ Khớp golden từng byte cả 5 tầng conv của một mạng `E8_64c` (có tầng conv không pool), 8 ảnh kiểm thử; khoảng 0,97 triệu chu kỳ cho 5 tầng (≈ 48 ms @20 MHz). 13/12: địa chỉ tính bằng bộ đếm + phép cộng (không còn phép nhân), bớt 7 DSP48, vẫn khớp golden |
| Bản H2b: 9 ngân hàng nhớ đọc cửa sổ trong 1 chu kỳ (`window_gen`) | H2 | chưa viết – nhanh hơn khoảng 9 lần |
| `fc_engine.v` (tầng Linear, 1 bộ nhân, mỗi chu kỳ 1 tích) | H3 | ✅ Lint sạch; khớp 10/10 logit của 8/8 ảnh (qua `money_core`); khoảng 10,3 nghìn chu kỳ cho fc 1024 → 10 |
| `money_core.v` (điều khiển tầng theo `layers.mem` + 2 bộ đệm ping-pong + `conv_engine` + `fc_engine` + `argmax_margin`) | H3 | ✅ **Cả mạng E8 (6 tầng) khớp golden từng bit: 8/8 ảnh, 10/10 logit, (lớp, margin) đúng**; 985.027 chu kỳ/ảnh (≈ 49 ms @20 MHz). Ước lượng yosys: 73 DSP48, khoảng 2.900 LUT, 2.130 FF, 24 RAMB36 (chưa gồm ROM trọng số). **20/12: ROM trọng số đóng gói 36 bit, 2 cổng (int4: 1 dòng mỗi từ, int8: 2 dòng), giải nén int4 trong `money_core`. Mô hình chốt `M16_64c_ck5_s2_w4f8` khớp golden 20/20 ảnh**, 2.584.200 chu kỳ/ảnh (129 ms @20 MHz) |
| `spi_slave.v` (SPI chế độ 0 theo `pi/spi_link.py`: RUN 0x10 đổi thứ tự RGB theo hàng → kênh, hàng, cột; STATUS 0x02; RESULT 0x03; LOGITS 0x04) | H4 (20/12) | ✅ Lint sạch; kiểm qua `tb_money_top` |
| `rom_sync.v` (ROM 1 cổng cho bias và bảng tầng) | H4 (20/12) | ✅ Lint sạch |
| `money_top.v` (top trên ZERO7: `spi_slave` + `money_core` + 3 ROM + 10 logit + bộ đếm chu kỳ + reset khi bật nguồn; ROM nạp từ `rtl/rom/`) | H4 (20/12) | ✅ **`tb_money_top`: Pi giả lập gửi ảnh qua SPI 4 MHz, 20/20 ảnh khớp golden** (lớp, margin, 10 logit, số chu kỳ 2.584.200). Yosys: 73 DSP, khoảng 3.670 LUT, khoảng 2.890 FF, 33 RAMB36. Chờ Vivado |
| `wrom36.v` (ROM trọng số đóng gói, 2 cổng × 36 bit; 21/12: chia 9 bank × 1.024 dòng, nạp `all_w36_b<k>.mem`) | H6 (kéo lên 20/12) | ✅ Lint sạch; yosys: 9 RAMB36E1 + khoảng 1.280 LUT bộ chọn bank. Bản một mảng bị Vivado đặt 18 RAMB36 |
| ROM trọng số / bias / mô tả tầng (`$readmemh`) | H4 | testbench đang đóng vai ROM; ROM thật nằm trong `money_top` |
| `spi_slave`, `cycle_counter`, `money_top` | H4 | chưa viết |

Kiểm tra lại: `bash tb/chay_tb.sh` (trong `class2_money/`). `conv_engine` cần một thư mục export (vector thật của một mạng):

```bash
python model/huan_luyen/train.py --arch E8 --img 64 --epochs 2 --tag rtl      # mạng bất kỳ, độ chính xác không quan trọng cho kiểm thử RTL
python model/luong_tu/quantize.py --run E8_64c_rtl && python model/luong_tu/export.py --run E8_64c_rtl --n 8
iverilog -g2001 -P tb_conv_engine.LAYER=0 -P tb_conv_engine.IMG=0 -o sim rtl/mac9.v rtl/requant.v rtl/conv_engine.v tb/tb_conv_engine.v
vvp sim +dir=model/exports/export_E8_64c_rtl/        # LAYER 0..4 = conv1..conv5; IMG 0..7
# cả mạng (mỗi ảnh khoảng 2 phút trên iverilog):
iverilog -g2001 -o sim rtl/mac9.v rtl/requant.v rtl/argmax_margin.v rtl/conv_engine.v rtl/fc_engine.v rtl/money_core.v tb/tb_money_core.v
vvp sim +dir=model/exports/export_E8_64c_rtl/ +n=8
```

Lưu ý `export.py` (13/12): trong `weights/all_w.mem`, mỗi hàng trọng số fc được đệm 0 cho đủ bội số của 9 (1024 → 1026) để mỗi từ ROM
9 trọng số thuộc trọn một hàng. Thư mục export tạo trước ngày này phải chạy lại `export.py`.

## Ước lượng diện tích cả lõi `money_core` (yosys `synth_xilinx`, 13/12/2026; chưa phải số Vivado)

```bash
yosys -q -p "read_verilog rtl/mac9.v rtl/requant.v rtl/argmax_margin.v rtl/conv_engine.v rtl/fc_engine.v rtl/money_core.v; \
             synth_xilinx -family xc7 -top money_core; stat"
```

> 29/12: `money_top` thêm mạch giữ clock 512 chu kỳ lúc khởi động (BUFGCE) để ROM trong BRAM không bị hỏng. Bản mới: LUT 3.960, FF 2.298,
> BRAM 33, DSP 72, WNS +31,780 ns; trên board 10/10 lần nạp khớp 20/20 ảnh.

**Số chính thức Vivado 2025.2 sau place & route (21/12, `money_top`, `reports/vivado_money_top/`):**

| Tài nguyên | Dùng | XC7S25 có | Tỉ lệ |
|---|---|---|---|
| LUT (logic) | 3.951 | 14.600 | 27,1% |
| LUT làm bộ nhớ | 0 | 5.000 | 0% |
| FF | 2.288 | 29.200 | 7,8% |
| RAMB36 | 33 (bộ đệm 16, RAM trọng số các làn 8, ROM trọng số 9) | 45 | 73,3% |
| DSP48E1 | 72 | 80 | 90,0% |
| IOB | 7 | 150 | 4,7% |
| Timing ở 20 MHz | WNS +32,012 ns, WHS +0,029 ns, mọi ràng buộc đạt | | |
| Công suất (ước lượng) | 0,108 W (động 0,045 W, tĩnh 0,063 W) | | |

Bảng cũ dưới đây là ước lượng bằng yosys (20/12), chỉ giữ để so sánh: yosys không bắt được lỗi LUTRAM của `buf_a` (xem nhật ký 21/12).

Bảng cập nhật 20/12: `money_core` có ROM đóng gói 36 bit, cộng thêm ROM `wrom36` của mô hình chốt M16 w4f8. Ước lượng bằng yosys 0.33, chưa phải số Vivado.

| Tài nguyên | `money_core` (PAR 8, bộ đệm 2 × 32 KB) | `wrom36` (M16 w4f8, 9.032 × 36 bit) | Tổng | XC7S25 có | Tỉ lệ |
|---|---|---|---|---|---|
| DSP48E1 | 73 (8 làn × 9 + 1 của fc) | 0 | 73 | 80 | 91% |
| LUT | khoảng 3.050 | khoảng 220 (ghép đầu ra 9 khối) | khoảng 3.270 | 14.600 | 22% |
| FF | 2.167 | 8 | khoảng 2.180 | 29.200 | 7% |
| RAMB36E1 | 24 (16 bộ đệm + 8 RAM trọng số các làn) | 9 | **33** | 45 | 73% |

Chưa tính: ROM bias (186 × 32 bit), ROM bảng tầng (45 × 16 bit), khối SPI. Cả ba đều nhỏ, ước tối đa 1–2 RAMB18.

- **Bản đầu dùng 90 DSP (quá 80)**: 7 DSP cho phép nhân tính địa chỉ trong `conv_engine` (c·S·S, h·S, o·So·So…) và 9 DSP cho một làn
  `mac9` của fc. Sửa: địa chỉ tính bằng bộ đếm; fc dùng 1 bộ nhân (fc chỉ khoảng 1% tổng thời gian nên không cần nhanh).
- **BRAM là chỗ chật tiếp theo (đã xử lý 20/12 bằng ROM đóng gói, xem bảng trên)**: ROM trọng số chưa tính ở bảng cũ. Từ ROM 72 bit (9 trọng số int8): E8 44 KB khoảng 10 RAMB36,
  M16 71 KB khoảng 16 RAMB36 → tổng khoảng 40/45. Hai cách giảm: bộ đệm 16 KB (`ABITS = 14`, đủ cho mọi mạng phân loại 64×64, bớt 8 RAMB36);
  trọng số INT4 (ROM giảm một nửa). Đây là thêm một lý do chọn INT4 cho M16.

## Ước lượng diện tích một làn `mac9` (yosys `synth_xilinx`, 7-series; chưa phải số Vivado)

`bash tb/uoc_luong_mac9.sh`:

| Biến thể | DSP48E1 | LUT | FF |
|---|---|---|---|
| int8, dùng DSP | 9 | 34 | 100 |
| int8, chỉ LUT | 0 | 1.311 | 253 |
| int4, dùng DSP | 9 | 34 | 100 |
| **int4, chỉ LUT** | 0 | **733** | 217 |

Ý nghĩa: int4 làm bộ nhân bằng LUT rẻ hơn khoảng 44% so với int8. 8 làn int4 không dùng DSP ≈ 5.900 LUT (40% chip), còn 8 làn int8
chỉ LUT ≈ 10.500 LUT (72%, quá chật). Số chính thức: tổng hợp bằng Vivado ở giai đoạn H6.

## Tổng hợp chính thức

```bat
:: Tại thư mục gốc repo, Vivado 2025.2 Tcl Shell
vivado -mode batch -source vivado/scripts/synth_xc7s25.tcl -tclargs money_top class2_money/rtl
```
