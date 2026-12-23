# 14 – Lộ trình phần cứng từ A đến Z (RTL → Vivado → board)

← [13_CHE_DO_2.md](13_CHE_DO_2.md) · [Mục lục](README.md) · [README.md](README.md) →

Chương này nói **làm phần cứng theo thứ tự nào, ai làm gì, xong mỗi bước thì kiểm tra bằng gì**. Thiết kế khối (vì sao) ở
[`../docs/thiet_ke/PHAN_CUNG.md`](../docs/thiet_ke/PHAN_CUNG.md); số học số nguyên ở [06_LUONG_TU_HOA_PHAN_CUNG.md](06_LUONG_TU_HOA_PHAN_CUNG.md).
Mọi con số thời gian ở đây là **ước lượng trên giấy** (công thức ở mục 2), số thật lấy từ mô phỏng, Vivado và board.

Phân công: **Claude** viết RTL + testbench + script, chạy lint/mô phỏng trên máy cloud khi có công cụ; **nhóm** chạy lại mô phỏng trên
laptop, chạy Vivado trên Windows, nạp board, đo. Việc của nhóm được tách thành mục nhỏ ở [`../docs/quan_ly/VIEC_CUA_BAN.md`](../docs/quan_ly/VIEC_CUA_BAN.md)
Phần 5, gửi từng mục trong chat.

---

## 1. Ranh giới Python ↔ RTL: RTL phải làm đúng cái gì

RTL không cần "hiểu" mạng nơ-ron. Nó chỉ cần cho ra **đúng từng bit** những gì `model/chung/golden_int.py` tính. Python giao cho RTL:

| File (trong `model/exports/export_<run>/`) | Do script nào sinh | RTL dùng để |
|---|---|---|
| `qparams.json`, `README.md` | `quantize.py` (bộ phân loại), `finder.py quantize` (bộ tìm tờ) | Biết số tầng, số kênh, `shift`, độ rộng trọng số |
| `weights/<tầng>_w.mem`, `_b.mem`, `all_w.mem`, `all_b.mem` | `export.py` | Nạp ROM trọng số/bias bằng `$readmemh` |
| `layers.mem`, `layers.json` | `export.py` | **Bảng mô tả tầng** cho `layer_ctrl` (9 trường mỗi tầng) |
| `testvec/imgXX_input.mem`, `_conv1` … `_fc`, `_result` | `export.py` | Vector kiểm thử: so **từng tầng** và kết quả cuối |

Phép toán duy nhất RTL phải làm (giống nhau ở mọi tầng conv):

```
acc  = Σ_{c, ky, kx} W[o,c,ky,kx] · x[c, h+ky−1, w+kx−1] + b[o]       (int32; ngoài biên ảnh x = 0)
y    = clamp((acc + 2^(shift−1)) >> shift, 0, 255)                   (dịch số học, làm tròn, ReLU, bão hòa)
y    = max 2×2 nếu tầng có pool
fc   : logit[k] = Σ_i W[k,i] · x[i] + b[k],  i = c·S·S + h·S + w      (int32)
kết quả: lớp = argmax (bằng điểm lấy chỉ số nhỏ hơn), margin = logit nhất − logit nhì
```

Mọi thứ khác (bỏ phiếu, ngưỡng, âm thanh, tính tổng chế độ 2) nằm trên Pi.

## 2. Kiến trúc lõi đề xuất: "9 nhân mỗi làn, P làn theo kênh ra"

```
            ┌─────────────── bộ đệm đặc trưng A (BRAM) ───────────────┐
            │   ảnh vào / đầu ra tầng lẻ, uint8, thứ tự [c][h][w]     │
            └──────────────┬──────────────────────────────────────────┘
                           ▼ window_gen: mỗi chu kỳ 1 cửa sổ 3×3 của 1 kênh vào (9 byte)
         ┌─────────┬─────────┬─────────┬─────────┐
         │ làn 0   │ làn 1   │  …      │ làn P−1 │   mỗi làn = 9 bộ nhân 8×8 + cây cộng + thanh ghi tích lũy int32
         │ kênh ra │ kênh ra │         │ kênh ra │   (trọng số làn p: ROM riêng, 9 trọng số/chu kỳ)
         │  o+0    │  o+1    │         │  o+P−1  │
         └────┬────┴────┬────┴─────────┴────┬────┘
              ▼ sau C_in chu kỳ: + bias → requant (dịch, làm tròn, ReLU, bão hòa) → maxpool_fused
            ┌─────────────── bộ đệm đặc trưng B (BRAM) ───────────────┐   (A, B đổi vai mỗi tầng: ping-pong)
            └─────────────────────────────────────────────────────────┘
   layer_ctrl đọc layers.mem: kích thước, số kênh, pool, shift, địa chỉ trọng số → sinh vòng lặp và địa chỉ
```

Thứ tự vòng lặp mỗi tầng conv: `for nhóm kênh ra (P kênh) → for hàng h → for cột w → for kênh vào c` (C_in chu kỳ, mỗi chu kỳ một
cửa sổ 3×3). Sau vòng `c` mỗi làn có xong `acc` của một điểm ảnh, đưa qua `requant`. Pool 2×2 làm ngay khi ghi (giữ max của 2 hàng).
Tầng `fc` chạy trên chính các làn đó: mỗi chu kỳ 9 đầu vào, mỗi làn một lớp.

**Đọc một cửa sổ 3×3 trong một chu kỳ: 9 ngân hàng nhớ (đề xuất cho `window_gen`, giai đoạn H2).** Vòng `c` nằm trong cùng nên
không dùng được bộ đệm dòng (line buffer) kiểu quét ảnh. Thay vào đó chia bộ đệm đặc trưng thành **9 ngân hàng** theo `(h mod 3, w mod 3)`:
điểm `(c, h, w)` nằm ở ngân hàng `3·(h mod 3) + (w mod 3)`, địa chỉ `c·⌈H/3⌉·⌈W/3⌉ + ⌊h/3⌋·⌈W/3⌉ + ⌊w/3⌋`. Mọi cửa sổ 3×3 chạm đúng
**một** điểm của mỗi ngân hàng, nên đọc 9 ngân hàng song song là đủ cửa sổ; một bộ chọn (mux) xếp lại 9 byte đúng vị trí, điểm ngoài
biên thay bằng 0. Mỗi bộ đệm (ảnh vào lớn nhất 12 KB) thành 9 khối nhỏ ≈ 1,4 KB, mỗi khối một BRAM 18 Kb. Duyệt điểm ra theo **khối 2×2**
(trái trên, phải trên, trái dưới, phải dưới) để MaxPool lấy max ngay trong thanh ghi, không cần bộ đệm dòng cho pool.

**Số chu kỳ** (bỏ qua viền và đổi tầng): conv = `S² × ceil(C_out / P) × C_in`; fc = `ceil(N_in / 9) × ceil(10 / P)`.

| Mạng | Triệu MAC | P = 4 (36 DSP) | **P = 8 (72 DSP)** | P = 16 (LUT, >80 DSP) |
|---|---|---|---|---|
| `T4_64c` | 1,18 | 1,6 ms @20 MHz | 1,1 ms | 1,0 ms |
| `M8_48c` | 2,16 | 3,0 ms | 1,5 ms | 0,9 ms |
| `M8_64c` | 3,84 | 5,3 ms | **2,7 ms** | 1,6 ms |
| `D8_64c` | 4,14 | 5,8 ms | **2,9 ms** | 1,7 ms |
| `E8_64c` | 5,02 | 7,0 ms | 3,5 ms | 2,1 ms |
| `B3c_32c` | 4,00 | 5,6 ms | 2,8 ms | 1,4 ms |
| `M16_64c` | 13,6 | 18,9 ms | 9,4 ms | 4,7 ms |

(Tính bằng đoạn code trong `NHAT_KY.md` 12/12. Ở 100 MHz chia 5.) Với P = 8, mạng cỡ `M8`/`D8` tính xong trong khoảng 3 ms ở clock gốc
20 MHz, nhanh hơn truyền ảnh qua SPI (≈ 20 ms ở 5 MHz). Vì vậy **không cần nâng clock** cho chế độ 1; phần dư dùng cho bỏ phiếu
nhiều vị trí trong chip (`0x12` RUN_M8_MULTI) hoặc giảm P để tiết kiệm diện tích. Đây là phần nói với giám khảo về tốc độ/diện tích.

Vì sao chọn kiểu này: 9 nhân/làn tận dụng hết cửa sổ 3×3 mỗi chu kỳ (không phải đọc lại ảnh vào 9 lần); P làn theo kênh ra dùng chung
một cửa sổ (đọc bộ đệm một lần, tính P kênh); với 80 DSP48E1, P = 8 dùng 72 DSP, còn 8 DSP cho việc khác. Với INT4, bộ nhân 4×8 bằng LUT
đủ rẻ để thử P = 16 không cần DSP (mục 6).

**Bộ nhớ** (mạng cỡ `M8_64c`/`D8_64c`, int8): trọng số ≈ 20–44 KB; bộ đệm A + B ≈ 2 × 12 KB (ảnh vào 64×64×3 lớn nhất) ; ảnh vào đệm đôi
cho SPI 12 KB; bộ tìm tờ `L8` thêm ≈ 15 KB trọng số và 18 KB bộ đệm. Tổng dưới 120 KB trên ~202 KB BRAM của XC7S25.

## 3. Danh sách module (Verilog-2001, một module mỗi file, `clk`, `rst_n` đồng bộ tích cực thấp)

| # | Module | Vào → ra (tóm tắt) | Định dạng số | Kiểm tra bằng |
|---|---|---|---|---|
| 1 ✅ | `requant` | `acc` int32, `shift` 5 bit → `y` uint8 | `(acc + 2^(s−1)) >>> s`, kẹp 0..255; `s = 0` thì không cộng | tb ngẫu nhiên 100.000 giá trị so công thức (Python sinh `.mem`) |
| 2 ✅ | `mac9` | 9 × uint8 x, 9 × int8 w (hoặc int4) → tổng int32, cộng dồn | int8×uint8 → int17; tổng 9 số + tích lũy int32 | tb ngẫu nhiên |
| 3 | `window_gen` | đọc bộ đệm [c][h][w] → cửa sổ 3×3, số 0 ngoài biên | uint8 | so cửa sổ tại mọi (c,h,w) với Python |
| 4 | `maxpool_fused` | dãy y theo hàng → max 2×2 khi tầng có pool | uint8 | so `_convN.mem` |
| 5 ✅ (H2a) | `conv_engine` | ghép 2–4 + P làn `mac9` + ROM trọng số | – | **một tầng**: vào `imgXX_input.mem` → so `imgXX_conv1.mem` |
| 6 | `layer_ctrl` | đọc `layers.mem`, chạy tuần tự mọi tầng, đổi ping-pong | 9 trường × 16 bit | **cả mạng**: so `_convN`, `_fc` của 20 ảnh |
| 7 ✅ | `argmax_margin` | 10 logit int32 → (lớp 4 bit, margin int32) | bằng điểm lấy chỉ số nhỏ hơn | so `imgXX_result.mem` |
| 8 | `spi_slave` | SPI chế độ 0 (Pi là master) → lệnh, ảnh; trả kết quả | byte | tb giả lập Pi gửi `0x10` + ảnh |
| 9 | `cycle_counter` | đếm chu kỳ từ lúc bắt đầu đến xong | 32 bit | so số chu kỳ dự đoán ở mục 2 |
| 10 | `money_top` | spi_slave + lõi + kết quả + LED | – | tb toàn hệ: byte SPI vào → byte SPI ra = golden |

✅ = đã viết, lint sạch, khớp golden (12/12/2026; `bash tb/chay_tb.sh`, chi tiết `../rtl/README.md`).

Thứ tự trường trong `layers.mem` (`export.py`): `type` (0 conv, 1 fc, 2 head), `in_ch`, `out_ch`, `in_size`, `pool`, `shift`, `wbits`,
`w_base`, `b_base`. Một lõi chạy được **mọi** kiến trúc trong `config.ARCHS` và cả bộ tìm tờ, chỉ đổi file `.mem`.

## 4. Các giai đoạn, mốc và cổng kiểm tra

| Giai đoạn | Thời gian | Claude làm | Nhóm làm (mục trong `VIEC_CUA_BAN.md` Phần 5) | Xong khi |
|---|---|---|---|---|
| **H0** Công cụ | 14–16/12 | Script cài, testbench mẫu đọc `.mem` | Cài `iverilog`, `verilator`, `yosys` trong WSL; mở Vivado chạy script tổng hợp có sẵn | `iverilog -V`, `verilator --version`, Vivado chạy được |
| **H1** Khối số học | 16–20/12 (**xong sớm 12/12**: `requant`, `mac9`, `argmax_margin`) | `requant`, `mac9` + tb | Chạy lại tb trên laptop (mục 5.1) | 0 lỗi trên 100.000 mẫu ngẫu nhiên, lint sạch |
| **H2** Một tầng | 20–27/12 (**H2a xong sớm 13/12**: `conv_engine` khớp golden cả 5 tầng conv của E8; còn H2b tăng tốc) | `window_gen`, `maxpool_fused`, `conv_engine` | Chạy tb conv1 | `conv1` của 20 ảnh khớp từng bit |
| **H3** Cả mạng | 28/12–03/01 (**xong sớm 13/12**: `money_core` = điều khiển tầng + `conv_engine` + `fc_engine` + `argmax_margin`, E8 8/8 ảnh khớp từng bit; yosys 73/80 DSP) | `layer_ctrl` (trong `money_core`), `fc_engine`, `argmax_margin`, ROM | Chạy tb cả mạng; `yosys` ước lượng | 20 ảnh khớp mọi tầng + (lớp, margin) |
| **H4** Tổng hợp (**xong 21/12**: Vivado route đạt timing, 3.950 LUT, 33/45 RAMB36, 72/80 DSP, có bitstream) | 04–10/01 | `spi_slave`, `money_top`, `.xdc` theo bảng chân ZERO7 | **Vivado** tổng hợp + implement cho `xc7s25csga225-1`, gửi báo cáo utilization/timing | Vừa chip, timing đạt 20 MHz (thử 50/100 MHz bằng MMCM) |
| **H5** Lên board | 11–17/01 | Script Pi gửi ảnh qua SPI, so golden | Nạp bitstream (JTAG), chạy script trên Pi, chụp kết quả | 100 ảnh: (lớp, margin) trên board = golden |
| **H3b** Mô hình chốt (20/12) | 20/12 | `money_core` chạy **M16_64c_ck5_s2_w4f8**; **ROM trọng số INT4 đóng gói** 36 bit (`wrom36.v`, `all_w36.mem`) | `tb_money_core` (Verilator) | **Xong 20/12**: 20/20 ảnh khớp từng bit, 2.584.200 chu kỳ/ảnh = 129 ms ở 20 MHz; yosys: 73 DSP, khoảng 3.270 LUT, 33/45 RAMB36 |
| **H6** Đo + mở rộng | 18–24/01 | Biến thể INT4/LUT, chạy `L8` trên cùng lõi, `0x12` nếu kịp | Tổng hợp từng biến thể, đo chu kỳ, `report_power`, đo công suất Pi | Bảng tốc độ/diện tích/công suất cho báo cáo |
| **H7** Báo cáo | 25–31/01 | Viết phần phần cứng | Báo cáo tổng hợp XC7S25 (bắt buộc), nộp | **CN 31/01** |

**Cổng H3 (03/01):** nếu cả mạng chưa khớp từng bit thì dừng mở rộng (INT4, L8, `0x12`), dồn sức sửa cho khớp. **Cổng H4 (10/01):** nếu
không vừa chip hoặc không đạt 20 MHz thì giảm P (8 → 4) hoặc dùng mạng nhỏ hơn trong bảng so sánh (ví dụ `M8_48c`).

Kiến trúc nào lên RTL: lấy mạng chốt ở cổng chế độ 1 (bảng [12_SO_SANH_KIEN_TRUC.md](12_SO_SANH_KIEN_TRUC.md) và dữ liệu tự quay).
Lõi tổng quát nên đổi mạng chỉ là đổi file `.mem` + chạy lại tb, không viết lại RTL.

## 5. Kiểm chứng 4 lớp (giống `class2_vehicle/rtl/README.md`)

1. **Từng module**: testbench tự kiểm tra (in `PASS`/`FAIL`, đếm lỗi), dữ liệu kiểm thử do Python sinh.
2. **Từng tầng**: so với `testvec/imgXX_<tầng>.mem` của `export.py`.
3. **Cả mạng**: 20 ảnh trong `testvec/` (chia đều các lớp), sau đó vài trăm ảnh val qua script sinh thêm.
4. **Trên board**: Pi gửi ảnh đã biết qua SPI (`pi/spi_link.py`), so `(lớp, margin)` với `golden_int.py` chạy trên chính Pi.

Lệnh (trong `class2_money/`): lint `verilator --lint-only -Wall rtl/<file>.v`; mô phỏng `iverilog -o sim rtl/*.v tb/tb_<x>.v && vvp sim`;
ước lượng `yosys -p "read_verilog rtl/*.v; synth_xilinx -family xc7 -top money_top; stat"`; tổng hợp chính thức (Windows, gốc repo)
`vivado -mode batch -source vivado/scripts/synth_xc7s25.tcl -tclargs money_top class2_money/rtl`.

## 6. Thí nghiệm diện tích INT4 (điểm nhấn, làm ở H6)

| Biến thể làn | Bộ nhân | Cần đo |
|---|---|---|
| A. INT8 trên DSP (mặc định) | 9 DSP48E1 / làn | LUT, FF, DSP, Fmax |
| B. INT8 trên LUT | 9 nhân 8×8 bằng LUT | LUT / làn |
| C. **INT4 trên LUT** | 9 nhân 4×8 bằng LUT | LUT / làn: kỳ vọng nhỏ hơn rõ so với B |
| D. INT4, 2 trọng số chung 1 DSP | 5 DSP / làn | cần tự kiểm chứng phần xử lý dấu trên DSP48E1 |

Chỉ dùng INT4 cho bản đi thi khi đạt luật ở `../docs/thiet_ke/model_spec.md` mục 5 (độ chính xác giảm ≤ 1 điểm %, không tăng tỉ lệ đọc sai).
Dù không dùng, bảng này vẫn là kết quả tốt cho báo cáo.

## 7. Rủi ro và cách xử lý

| Rủi ro | Dấu hiệu | Xử lý |
|---|---|---|
| Lệch 1 bit ở `requant` (dịch số âm, làm tròn) | tầng 1 lệch ±1 vài điểm | Dịch **số học** (`>>>` trên số có dấu), cộng `2^(s−1)` trước khi dịch; so công thức ở mục 1 |
| Sai thứ tự trọng số/ảnh | lệch hàng loạt từ tầng 1 | Thứ tự ở `export.py`: W[o][c][ky][kx], ảnh [c][h][w]; SPI gửi R,G,B xen kẽ theo điểm → `spi_slave` đổi chỗ |
| Không đạt timing | Vivado báo WNS âm | Thêm tầng thanh ghi sau bộ nhân/cây cộng; giữ 20 MHz |
| SPI trên board chậm/lỗi | byte nhận sai | Giảm xung SPI (1–2 MHz), kiểm jumper JP9/JP11 (hỏi BTC), thêm checksum |
| Chưa mượn được board | – | Làm hết H0–H4 bằng mô phỏng + Vivado (báo cáo tổng hợp vẫn nộp được); demo bằng backend `golden` trên Pi |

← [13_CHE_DO_2.md](13_CHE_DO_2.md) · [Mục lục](README.md) · [README.md](README.md) →
