# Testbench – Đọc tiền Việt Nam

- Testbench Verilog: `tb_<module>.v`, chạy bằng Icarus Verilog; mỗi module RTL có một testbench.
- Dữ liệu so khớp lấy từ `../model/export_<run>/testvec/` (sinh bởi `python model/export.py --run <run>`).

```bash
# Trong class2_money/
iverilog -o sim rtl/*.v tb/tb_<module>.v && vvp sim
verilator --lint-only -Wall rtl/<file>.v
```

Không commit file `.vcd` và file `sim` (đã có trong `.gitignore`).
