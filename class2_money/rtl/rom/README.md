# ROM của `money_top`

Bản sao 3 file `.mem` của mô hình đang nạp vào FPGA (hiện là **`M16_64c_ck5_s2_w4f8`**, xem `MO_HINH.txt`):

| File | Nội dung | Module đọc |
|---|---|---|
| `all_w36.mem` | Trọng số đóng gói, mỗi dòng 36 bit (int4: 1 dòng = 9 trọng số; int8: 2 dòng) | `wrom36.v` |
| `all_b.mem` | Bias int32 của mọi tầng | `rom_sync.v` |
| `layers.mem` | Bảng mô tả tầng, 9 trường 16 bit mỗi tầng | `rom_sync.v` |

Vivado (`vivado/scripts/synth_xc7s25.tcl`) tự thêm mọi file `.mem` trong `class2_money/rtl/` nên `$readmemh("all_w36.mem")` tìm được.
Đổi mô hình: `python model/export.py --run <tên> --rtl`, rồi sửa `N_LAYERS` của `money_top` nếu số tầng khác 5.
