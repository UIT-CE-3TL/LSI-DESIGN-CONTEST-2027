# Ràng buộc (XDC)

- `Zero7.xdc`: file ràng buộc mẫu đi kèm tài liệu hướng dẫn ZERO7 (lấy từ ban tổ chức / người cho mượn board).
- `money_top.xdc`: ràng buộc của `class2_money` (đọc tiền): clock B13 20 MHz, SPI0 của Pi (A6, A7, A8, D9, có PULLUP), LED A10/B10 (D3, D9, dùng chung GPIO6/GPIO13 của Pi). Đã đối chiếu 21/12 với `ZERO7FPGA_Connection-table_261109_001.pdf` và trang 31 của `Initialize_20260618_EN.pdf`, và 27/12 với `top_camera_filter.xdc` trong `camera-example.zip` của BTC (cùng chân B13, A6, A7, A8, D9, LVCMOS33).
- `top.xdc`: ràng buộc cho thiết kế chính (clock, chân GPIO nối Raspberry Pi). Script
  `../scripts/synth_xc7s25.tcl` đọc file này nếu có.

Gán chân theo bảng ZERO7 FPGA Connection Table (xem `docs/README.md`).
