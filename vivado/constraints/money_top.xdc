## Ràng buộc cho money_top (class2_money, đọc tiền Việt Nam) trên ZERO7 – XC7S25CSGA225-1. H4, 20/12/2026.
## Chân theo docs/hardware.md (bảng ZERO7 FPGA Connection Table).
## CẦN KIỂM CHỨNG trước khi nạp board: IOSTANDARD (giả định LVCMOS33 vì GPIO của Pi là 3,3 V) và CFGBVS/CONFIG_VOLTAGE,
## đối chiếu với file mẫu Zero7.xdc của BTC; trạng thái jumper JP9/JP11 trên đường SPI (docs/hardware.md).

## Clock 20 MHz (CLK20M -> B13)
set_property -dict {PACKAGE_PIN B13 IOSTANDARD LVCMOS33} [get_ports clk]
create_clock -period 50.000 -name clk20 [get_ports clk]

## SPI0 của Raspberry Pi 5 (Pi là master): MOSI GPIO10 -> A6 (JP9), MISO GPIO9 -> A7, SCLK GPIO11 -> A8 (JP11), CE0 GPIO8 -> D9
set_property -dict {PACKAGE_PIN A6 IOSTANDARD LVCMOS33} [get_ports spi_mosi]
set_property -dict {PACKAGE_PIN A7 IOSTANDARD LVCMOS33} [get_ports spi_miso]
set_property -dict {PACKAGE_PIN A8 IOSTANDARD LVCMOS33} [get_ports spi_sclk]
set_property -dict {PACKAGE_PIN D9 IOSTANDARD LVCMOS33} [get_ports spi_cs_n]

## LED riêng của FPGA: D5 (GPIO_LED1 -> R3) sáng khi đang tính, D6 (GPIO_LED2 -> R2) sáng khi có kết quả
set_property -dict {PACKAGE_PIN R3 IOSTANDARD LVCMOS33} [get_ports led_busy]
set_property -dict {PACKAGE_PIN R2 IOSTANDARD LVCMOS33} [get_ports led_done]

## SPI bất đồng bộ với clk: sclk, mosi, cs_n đi qua 2 flip-flop đồng bộ trong spi_slave; MISO đổi sau khi dò cạnh lên
## (giao thức chừa khoảng 100 ns ở SCLK 4 MHz). Không ràng buộc thời gian cổng SPI và LED với clk20.
set_false_path -from [get_ports {spi_sclk spi_mosi spi_cs_n}]
set_false_path -to   [get_ports {spi_miso led_busy led_done}]

## Cấu hình (giả định bank 0 dùng 3,3 V – kiểm chứng với Zero7.xdc)
set_property CFGBVS VCCO [current_design]
set_property CONFIG_VOLTAGE 3.3 [current_design]
set_property BITSTREAM.GENERAL.COMPRESS TRUE [current_design]
