# Ràng buộc (XDC)

- `Zero7.xdc`: file ràng buộc mẫu đi kèm tài liệu hướng dẫn ZERO7 (lấy từ ban tổ chức / người cho mượn board).
- `money_top.xdc` (20/12): ràng buộc của `class2_money` (đọc tiền): clock B13 20 MHz, SPI0 của Pi (A6, A7, A8, D9), LED R3/R2. IOSTANDARD LVCMOS33 và CFGBVS là giả định, cần đối chiếu `Zero7.xdc`.
- `top.xdc`: ràng buộc cho thiết kế chính (clock, chân GPIO nối Raspberry Pi). Script
  `../scripts/synth_xc7s25.tcl` đọc file này nếu có.

Gán chân theo bảng ZERO7 FPGA Connection Table (xem `docs/README.md`).
