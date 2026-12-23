# Phần cứng – lõi CNN trên XC7S25, giao thức SPI, tốc độ và diện tích

Đây là phần giám khảo chấm nặng nhất (tốc độ, diện tích), nên slide nên dành phần lớn cho nội dung của tài liệu này (`DEMO.md` mục 5). Mọi con số dưới đây là **ước lượng trên giấy**; số thật lấy từ báo cáo tổng hợp Vivado và từ đo trên board.

Tài nguyên XC7S25 (`docs/hardware.md` ở gốc repo): 14.600 LUT, 29.200 FF, 80 DSP48E1, ~202 KB BRAM, clock 20 MHz trên board (chân B13), nâng được bằng MMCM.

## 1. Sơ đồ khối

```
            SPI0 của Pi (MOSI A6, MISO A7, SCLK A8, CE0 D9)
                 │
          ┌──────▼──────┐   ┌────────────────────────────────────────────────┐
          │  spi_slave  │──►│ bộ đệm ảnh vào (đệm đôi)                       │
          └──────▲──────┘   └───────────────┬────────────────────────────────┘
                 │                          ▼
                 │          ┌────────────────────────────────────────────────┐
                 │          │ LÕI CNN DÙNG CHUNG                             │
                 │          │  line_buffer → mac_array (P làn) → requant     │
                 │          │  → maxpool_fused → bộ đệm activation (ping-pong)│
                 │          │  layer_ctrl đọc BẢNG MÔ TẢ TẦNG:               │
                 │          │   kích thước, số kênh, pool?, shift, địa chỉ   │
                 │          │   trọng số → chạy M8 hoặc L8                   │
                 │          └───────────────┬────────────────────────────────┘
                 │          ┌───────────────▼──────┐  ┌──────────────────────┐
                 └──────────│ kết quả: argmax +    │  │ ROM trọng số M8, L8   │
                            │ margin / lưới 12×12  │  │ (BRAM, int8 hoặc int4)│
                            │ + cycle_counter      │  └──────────────────────┘
                            └──────────────────────┘
```

**Ý chính: một lõi, hai mạng.** `M8` và `L8` có cùng kiểu tầng (Conv 3×3 + ReLU + MaxPool, rồi Linear/conv 1×1), chỉ khác kích thước và trọng số. `layer_ctrl` đọc một bảng mô tả tầng nhỏ trong ROM, nên thêm mạng thứ hai chỉ tốn thêm BRAM cho trọng số, không tốn thêm mạch tính. Lớp Linear 512→10 của `M8` chạy trên chính `mac_array` như một conv 1×1 trên ảnh 1×1 có 512 kênh.

## 2. Các khối RTL dự kiến

Quy ước của repo: Verilog-2001, một module mỗi file, tên file = tên module, reset đồng bộ `rst_n`, clock `clk`, ghi định dạng fixed-point ở comment đầu module, mỗi module có testbench trong `tb/`.

| Module | Chức năng | Dùng lại từ thiết kế `class2_vehicle/rtl/` (chưa viết) |
|---|---|---|
| `line_buffer` | Giữ 2 hàng, tạo cửa sổ 3×3; độ rộng hàng là tham số lúc chạy (96, 64, 48, 32, 24, 16, 12, 8) | Có, thêm độ rộng chọn lúc chạy |
| `mac_array` | P làn nhân-cộng, tích lũy int32; tham số độ rộng trọng số 8 hoặc 4 bit | Có, thêm chế độ INT4 |
| `requant` | Cộng bias, dịch phải có làm tròn, ReLU, bão hòa uint8 | Có |
| `maxpool_fused` | Max 2×2 ngay khi ghi đầu ra | Có |
| `argmax_margin` | Argmax 10 logit (bằng điểm lấy chỉ số nhỏ hơn) và độ chênh nhất–nhì | Mới |
| `layer_ctrl` | Máy trạng thái đọc bảng mô tả tầng, sinh địa chỉ, đổi bộ đệm | Mới (tổng quát hơn) |
| `spi_slave` | Nhận ảnh, trả kết quả theo mục 3 | Có, thêm lệnh |
| `cycle_counter` | Đếm chu kỳ mỗi lần chạy | Có |
| `money_top` | Module top | Mới |

## 3. Giao thức SPI (đề xuất, sửa cả hai phía nếu đổi)

Cùng kiểu với `class2_vehicle/pi/spi_link.py`: SPI chế độ 0, bit cao trước, mỗi lệnh là một giao dịch (CE0 kéo xuống suốt giao dịch). Nhớ tăng `spidev.bufsiz` trên Pi (ảnh 64×64 màu là 12.288 byte).

| Lệnh | Pi gửi | FPGA trả |
|---|---|---|
| `0x10` RUN_M8 | `0x10` + 12.288 byte ảnh 64×64 RGB, theo hàng, mỗi điểm R, G, B | – (bắt đầu tính khi nhận đủ) |
| `0x11` RUN_L8 | `0x11` + 9.216 byte ảnh xám 96×96 theo hàng | – |
| `0x02` STATUS | `0x02 0x00` | Byte 2: bit0 = xong |
| `0x03` RESULT | `0x03 0x00` + đủ byte `0x00` | M8: 1 byte lớp + 4 byte margin (int32, big-endian) + 4 byte số chu kỳ. L8: 144 byte mã ô + 4 byte số chu kỳ |
| `0x04` LOGITS (gỡ lỗi) | `0x04 0x00` + 40 byte `0x00` | 10 logit int32 big-endian |
| `0x12` RUN_M8_MULTI (nâng cao) | `0x12` + 15.552 byte ảnh 72×72 RGB | Sau RESULT: 5 cặp (lớp, margin) cho 5 vị trí cắt 64×64 (giữa + 4 góc lệch 8 điểm ảnh) |

`0x12` là ý tưởng "bỏ phiếu ngay trong chip": truyền một lần, FPGA nhìn 5 vị trí. Truyền SPI là khâu chậm nhất (mục 4), nên đổi tốc độ tính dư thành nhiều phiếu mà không tốn thêm SPI. Làm sau khi `0x10` chạy được.

## 4. Ngân sách thời gian (ước lượng, cần đo)

Giả sử P làn MAC chạy kín (thực tế sẽ chậm hơn vì viền ảnh, đổi tầng):

| Việc | MAC | 16 làn @20 MHz | 32 làn @20 MHz | 64 làn @20 MHz | 32 làn @50 MHz |
|---|---|---|---|---|---|
| `M8` một lần nhìn | 3.838.976 | 12,0 ms | 6,0 ms | 3,0 ms | 2,4 ms |
| `M8` × 5 vị trí (`0x12`) | 19.194.880 | 60,0 ms | 30,0 ms | 15,0 ms | 12,0 ms |
| `L8` | 7.312.896 | 22,9 ms | 11,4 ms | 5,7 ms | 4,6 ms |

| Truyền SPI | Byte | 5 MHz | 10 MHz | 20 MHz |
|---|---|---|---|---|
| Ảnh `M8` 64×64 màu | 12.289 | 19,7 ms | 9,8 ms | 4,9 ms |
| Ảnh `L8` 96×96 xám | 9.217 | 14,7 ms | 7,4 ms | 3,7 ms |
| Ảnh `0x12` 72×72 màu | 15.553 | 24,9 ms | 12,4 ms | 6,2 ms |

Nhận xét:
- Với camera 30 khung/giây (33 ms mỗi khung), chế độ 1 tốn khoảng 20 + 6 = 26 ms mỗi lần nhìn ở SPI 5 MHz: **SPI là khâu chậm nhất**, FPGA phần lớn thời gian ngồi chờ. Đây là "tốc độ dư" để bỏ phiếu nhiều lần (`0x12`) hoặc để giảm số làn MAC (tiết kiệm diện tích).
- Chế độ 2 với 4 tờ: `L8` (14,7 + 11,4) + 4 × `M8` (19,7 + 6,0) ≈ 129 ms, khoảng 7–8 khung/giây; đủ cho tiền đặt yên.
- Tốc độ SPI thật trên ZERO7 chưa biết (jumper JP9/JP11, chất lượng dây). Đo sớm (`PLAN.md` tuần 3).

## 5. Diện tích và thí nghiệm INT4

Câu hỏi cần trả lời bằng số tổng hợp thật: **một làn MAC tốn bao nhiêu** với từng cách làm, và với XC7S25 thì đặt được bao nhiêu làn.

| Biến thể làn MAC | Bộ nhân | Kỳ vọng (cần kiểm chứng) |
|---|---|---|
| INT8 trên DSP | 1 DSP48E1 / làn | Tối đa 80 làn (cả chip có 80 DSP) |
| INT8 trên LUT | Bộ nhân 8×8 bằng LUT | Tốn khá nhiều LUT mỗi làn |
| **INT4 trên LUT** | Bộ nhân 4×8 bằng LUT | Rẻ hơn rõ so với 8×8; cho phép nhiều làn hơn 80 nếu cần |
| INT4 ghép 2 phép nhân vào 1 DSP | Hai trọng số 4 bit chung một DSP48E1 | Một số tài liệu làm cách này cho INT8/INT4 trên dòng DSP khác; trên DSP48E1 cần tự kiểm chứng phần xử lý dấu |

Thí nghiệm (Giai đoạn 3):
1. Viết `mac_lane` có tham số `WBITS` (8 hoặc 4) và `USE_DSP` (0/1).
2. Tổng hợp riêng từng biến thể bằng Vivado cho `xc7s25csga225-1` (`vivado/scripts/synth_xc7s25.tcl`), ghi LUT, FF, DSP, tần số tối đa. Có thể ước lượng trước bằng `yosys ... synth_xilinx`.
3. Ghi bảng "LUT / DSP mỗi làn" vào `model_spec.md` mục 5 và vào báo cáo.
4. Chọn cấu hình cuối theo luật INT4 ở `model_spec.md` mục 5.

Bộ nhớ trọng số giảm một nửa với INT4 (≈ 20,7 KB xuống ≈ 10,5 KB cho `M8`). Với mạng nhỏ thế này BRAM không phải nút thắt, nên lợi ích chính của INT4 là **mạch nhân nhỏ hơn**, và là bước chuẩn bị nếu sau này mạng lớn hơn.

Ý tưởng xa hơn (chỉ ghi lại, chưa làm): trọng số chỉ nhận giá trị ±2^k (nhân thành dịch bit, không cần bộ nhân).

## 6. Clock và tiết kiệm điện phía FPGA

- Bắt đầu ở 20 MHz của board. Nếu cần nhanh hơn: MMCM lên 50 MHz hoặc cao hơn, kiểm tra timing trong báo cáo Vivado.
- Trạng thái Chờ: Pi không gửi lệnh, lõi CNN không chạy (giữ ở trạng thái nghỉ, không chuyển mạch). Có thể thêm chân GPIO từ Pi để FPGA tắt clock enable của lõi.
- Công suất FPGA: lấy ước lượng từ `report_power` của Vivado (ghi rõ là ước lượng). Công suất cả hệ: đo bằng đồng hồ USB giữa nguồn và Pi, ở 3 trạng thái Tắt chương trình / Chờ / Đọc.

## 7. Kiểm chứng (giống `class2_vehicle/rtl/README.md`)

1. Từng module với testbench.
2. Từng tầng so với `testvec/*.mem` do `model/luong_tu/export.py` sinh.
3. Cả mạng `M8` (và `L8`) khớp từng bit với `model/chung/golden_int.py` trên vài trăm ảnh.
4. Lint `verilator --lint-only -Wall`, tổng hợp Vivado, nộp báo cáo tổng hợp.
5. Trên board: Pi gửi ảnh đã biết, so `(lớp, margin)` với golden.
