# RTL – Đọc tiền Việt Nam (chưa viết)

RTL viết sau cổng chế độ 1 (27/12/2026), khi đã chốt kích thước ảnh, số kênh, INT8 hay INT4 và shift từng tầng. Các khối tổng quát (`line_buffer`, `requant`, `maxpool_fused`) viết trước được.

Ý chính: **một lõi CNN dùng chung cho hai mạng** (`M8` phân loại, `L8` tìm tờ), điều khiển bằng bảng mô tả tầng. Sơ đồ khối, danh sách module, giao thức SPI, ngân sách tốc độ và thí nghiệm INT4: [`../docs/PHAN_CUNG.md`](../docs/PHAN_CUNG.md).

Quy ước: Verilog-2001, một module mỗi file, tên file = tên module; reset đồng bộ tích cực mức thấp `rst_n`; clock `clk`; ghi định dạng fixed-point ở comment đầu module.

## Chuẩn để so khớp

- Golden model: `../model/golden_int.py`.
- Tham số và vector kiểm thử: `../model/export_<run>/` (`weights/*.mem`, `testvec/*.mem`, bảng mô tả tầng).

## Tổng hợp

```bat
:: Tại thư mục gốc repo, Vivado 2025.2 Tcl Shell
vivado -mode batch -source vivado/scripts/synth_xc7s25.tcl -tclargs money_top class2_money/rtl
```
