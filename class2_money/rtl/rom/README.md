# ROM của `money_top`

Bản sao 3 file `.mem` của mô hình đang nạp vào FPGA (hiện là **`M16_64c_ck5_s2_w4f8`**, xem `MO_HINH.txt`):

| File | Nội dung | Module đọc |
|---|---|---|
| `all_w36_b0.mem` … `all_w36_b8.mem` | Trọng số đóng gói, mỗi dòng 36 bit (int4: 1 dòng = 9 trọng số; int8: 2 dòng), chia bank 1.024 dòng (21/12) | `wrom36.v` (mỗi bank 1 RAMB36) |
| `all_b.mem` | Bias int32 của mọi tầng | `rom_sync.v` |
| `layers.mem` | Bảng mô tả tầng, 9 trường 16 bit mỗi tầng | `rom_sync.v` |

Vivado (`vivado/scripts/synth_xc7s25.tcl`) tự thêm mọi file `.mem` trong `class2_money/rtl/` nên `$readmemh("all_w36_b0.mem")` tìm được.
Đổi mô hình: `python model/luong_tu/export.py --run <tên> --rtl`, rồi sửa `N_LAYERS` (số tầng) và `W_NBANK` (số bank) của `money_top` theo `MO_HINH.txt`.
