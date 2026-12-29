# Báo cáo Vivado chính thức – `money_top` (chạy lại 27/12/2026)

Vivado ML Standard 2025.2 (Windows), part **xc7s25csga225-1**, mô hình chốt `M16_64c_ck5_s2_w4f8`, clock 20 MHz.
Lệnh (tại bản chép `D:\LSI2027\money_h4`):
`vivado -mode batch -source vivado/scripts/synth_xc7s25.tcl -tclargs money_top class2_money/rtl vivado/constraints/money_top.xdc impl`

| File | Nội dung |
|---|---|
| `money_top_route_utilization.rpt`, `_route_utilization_hier.rpt` | Tài nguyên sau place & route (bản nộp) |
| `money_top_route_timing_summary.rpt` | Timing sau route: WNS +32,012 ns, WHS +0,029 ns ở chu kỳ 50 ns, mọi ràng buộc đạt |
| `money_top_route_power.rpt` | Công suất ước lượng 0,108 W (không có file hoạt động chuyển mạch) |
| `money_top_drc.rpt` | DRC sau route: 0 lỗi, 72 cảnh báo DPIP-1 (gợi ý thêm thanh ghi đầu vào DSP) |
| `money_top_utilization.rpt`, `money_top_timing_summary.rpt` | Sau tổng hợp (trước place) |

Bitstream `vivado/build/money_top.bit` không commit (thư mục build).
