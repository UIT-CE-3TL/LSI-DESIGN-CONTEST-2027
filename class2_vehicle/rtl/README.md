# RTL – Class 2 (chưa viết)

RTL của mạng đếm xe được viết **sau cổng quyết định 21/12/2026**. Đến lúc đó kiến trúc mới chốt: ảnh 96 hay 128, ảnh xám hay màu, số kênh mỗi lớp, conv1 dùng int8 hay int16, và giá trị shift từng lớp. Riêng các khối tổng quát (tham số hóa được) thì viết trước được. Lộ trình giao việc này cho người phụ trách RTL ngay từ tuần 1.

## Các khối dự kiến

Quy ước chung của dự án: Verilog-2001, một module mỗi file, tên file = tên module; reset đồng bộ tích cực mức thấp `rst_n`; clock tên `clk`; ghi định dạng fixed-point trong comment đầu module.

| Module | Chức năng | Phụ thuộc kiến trúc? |
|---|---|---|
| `line_buffer` | Giữ 2 hàng trước, tạo cửa sổ 3×3 trượt; độ rộng hàng là tham số (96, 48, 24, 12) | Không |
| `mac_array` | 32 phép nhân-cộng song song trên DSP48E1, tích lũy int32 | Không |
| `requant` | Cộng bias, dịch phải có làm tròn theo shift, ReLU, bão hòa uint8 | Không (shift là đầu vào) |
| `maxpool_fused` | Lấy max 2×2 ngay khi ghi đầu ra | Không |
| `head_argmax` | Conv 1×1 C → 5 và argmax từng ô (bằng điểm lấy chỉ số nhỏ hơn) | Số kênh C |
| `layer_ctrl` | Máy trạng thái: thứ tự lớp, địa chỉ trọng số, luân phiên hai bộ đệm | Có |
| `spi_slave` | Nhận ảnh, trả kết quả theo giao thức trong `../pi/spi_link.py` | Kích thước ảnh |
| `cycle_counter` | Đếm chu kỳ mỗi khung | Không |
| `vehicle_top` | Module top | Có |

## Chuẩn để so khớp

- Golden model: `../model/golden_int.py`.
- Tham số và vector kiểm thử: `../model/export_<run>/` (`weights/*.mem`, `testvec/*.mem`, `README.md` mô tả thứ tự phần tử).
- Kiểm chứng theo 4 mức như lộ trình: từng module, từng lớp, cả mạng (vài trăm ảnh), rồi lint và tổng hợp.

## Tổng hợp

```bat
:: Tại thư mục gốc repo, Vivado 2025.2 Tcl Shell
vivado -mode batch -source vivado/scripts/synth_xc7s25.tcl -tclargs vehicle_top class2_vehicle/rtl
```
