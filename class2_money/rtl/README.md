# RTL – Đọc tiền Việt Nam

Lộ trình đầy đủ (kiến trúc lõi, 10 module, giai đoạn H0–H7, ai làm gì): [`../documentation/14_LO_TRINH_PHAN_CUNG.md`](../documentation/14_LO_TRINH_PHAN_CUNG.md).
Thiết kế khối, giao thức SPI: [`../docs/PHAN_CUNG.md`](../docs/PHAN_CUNG.md).

Quy ước: Verilog-2001, một module mỗi file, tên file = tên module; reset đồng bộ tích cực mức thấp `rst_n`; clock `clk`; ghi định dạng
fixed-point ở comment đầu module. Chuẩn để so khớp: `../model/golden_int.py`.

## Trạng thái

| Module | Giai đoạn | Trạng thái (12/12/2026) |
|---|---|---|
| `requant.v` | H1 | ✅ Lint sạch; khớp golden 100.000/100.000 mẫu ngẫu nhiên (kể cả acc = ±2^31) |
| `mac9.v` (tham số `WBITS` 8/4) | H1 | ✅ Lint sạch; khớp 3.000/3.000 điểm ảnh (≈ 50.000 cửa sổ) cho cả int8 và int4 |
| `argmax_margin.v` | H3 (làm sớm) | ✅ Lint sạch; khớp 20.000/20.000 nhóm 10 logit, kể cả bằng điểm |
| `conv_engine.v` (bản H2a: đọc cửa sổ tuần tự, pool gộp trong thanh ghi) | H2 | ✅ Khớp golden từng byte cả 5 tầng conv của một mạng `E8_64c` (có tầng conv không pool), 8 ảnh kiểm thử; khoảng 0,97 triệu chu kỳ cho 5 tầng (≈ 48 ms @20 MHz) |
| Bản H2b: 9 ngân hàng nhớ đọc cửa sổ trong 1 chu kỳ (`window_gen`) | H2 | chưa viết – nhanh hơn khoảng 9 lần |
| `layer_ctrl`, ROM trọng số | H3 | chưa viết |
| `spi_slave`, `cycle_counter`, `money_top` | H4 | chưa viết |

Kiểm tra lại: `bash tb/chay_tb.sh` (trong `class2_money/`). `conv_engine` cần một thư mục export (vector thật của một mạng):

```bash
python model/train.py --arch E8 --img 64 --epochs 2 --tag rtl      # mạng bất kỳ, độ chính xác không quan trọng cho kiểm thử RTL
python model/quantize.py --run E8_64c_rtl && python model/export.py --run E8_64c_rtl --n 8
iverilog -g2001 -P tb_conv_engine.LAYER=0 -P tb_conv_engine.IMG=0 -o sim rtl/mac9.v rtl/requant.v rtl/conv_engine.v tb/tb_conv_engine.v
vvp sim +dir=model/export_E8_64c_rtl/        # LAYER 0..4 = conv1..conv5; IMG 0..7
```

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
