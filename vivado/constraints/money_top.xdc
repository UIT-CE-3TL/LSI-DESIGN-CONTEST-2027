## Ràng buộc cho money_top (class2_money, đọc tiền Việt Nam) trên ZERO7 – XC7S25CSGA225-1. H4, 20/12/2026.
## Chân theo docs/hardware.md (bảng ZERO7 FPGA Connection Table).
## Đã đối chiếu 21/12 với tài liệu BTC (Initialize_20260618_EN.pdf, ZERO7FPGA_Connection-table_261109_001.pdf):
##   - Zero7.xdc mẫu ghi "Clock (20MHz, 3.3V) ... PACKAGE_PIN B13" -> bank 15 là 3,3 V -> LVCMOS33 cho mọi chân ở bank 15.
##   - Chân CFGBVS (H5) nối VCC3V3 -> CFGBVS VCCO, CONFIG_VOLTAGE 3.3.
##   - JP9/JP11 (CUT) chỉ nối A6/A8 sang QSPI flash; A6, A7, A8, D9 vẫn nối thẳng header J6 của Pi.
##   - Bank 34 (LED riêng D5/D6 ở R3/R2) không ghi điện áp trong tài liệu -> KHÔNG dùng; LED chuyển sang D3/D9 ở bank 15.

## Clock 20 MHz (CLK20M -> B13)
set_property -dict {PACKAGE_PIN B13 IOSTANDARD LVCMOS33} [get_ports clk]
create_clock -period 50.000 -name clk20 [get_ports clk]

## SPI0 của Raspberry Pi 5 (Pi là master): MOSI GPIO10 -> A6 (JP9), MISO GPIO9 -> A7, SCLK GPIO11 -> A8 (JP11), CE0 GPIO8 -> D9
## PULLUP trên MOSI, SCLK, CE0 giống file mẫu camera-example của BTC (top_camera_filter.xdc, 27/12): khi Pi chưa bật SPI,
## CE0 nổi lên mức cao nên FPGA không nhận nhầm giao dịch.
set_property -dict {PACKAGE_PIN A6 IOSTANDARD LVCMOS33 PULLUP TRUE} [get_ports spi_mosi]
set_property -dict {PACKAGE_PIN A7 IOSTANDARD LVCMOS33} [get_ports spi_miso]
set_property -dict {PACKAGE_PIN A8 IOSTANDARD LVCMOS33 PULLUP TRUE} [get_ports spi_sclk]
set_property -dict {PACKAGE_PIN D9 IOSTANDARD LVCMOS33 PULLUP TRUE} [get_ports spi_cs_n]

## LED (bank 15, dùng chung chân GPIO của Pi – trên Pi để GPIO6 và GPIO13 ở chế độ vào, mặc định đã vậy):
##   D3 xanh dương (GPIO6 -> A10) sáng khi đang tính, D9 xanh lá (GPIO13 -> B10) sáng khi có kết quả
set_property -dict {PACKAGE_PIN A10 IOSTANDARD LVCMOS33} [get_ports led_busy]
set_property -dict {PACKAGE_PIN B10 IOSTANDARD LVCMOS33} [get_ports led_done]

## SPI bất đồng bộ với clk: sclk, mosi, cs_n đi qua 2 flip-flop đồng bộ trong spi_slave; MISO đổi sau khi dò cạnh lên
## (giao thức chừa khoảng 100 ns ở SCLK 4 MHz). Không ràng buộc thời gian cổng SPI và LED với clk20.
set_false_path -from [get_ports {spi_sclk spi_mosi spi_cs_n}]
set_false_path -to   [get_ports {spi_miso led_busy led_done}]

## Cấu hình (CFGBVS nối VCC3V3 theo bảng chân)
set_property CFGBVS VCCO [current_design]
set_property CONFIG_VOLTAGE 3.3 [current_design]
set_property BITSTREAM.GENERAL.COMPRESS TRUE [current_design]
