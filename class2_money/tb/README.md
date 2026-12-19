# Testbench – Đọc tiền Việt Nam

- Testbench Verilog: `tb_<module>.v` (`tb_money_core.v`: cả mạng, so 10 logit + lớp + margin của từng ảnh), chạy bằng Icarus Verilog; mỗi module RTL có một testbench tự kiểm tra (in `PASS`/`FAIL`).
- Vector kiểm thử khối số học: `python tb/gen_vectors.py` sinh `tb/vec/*.mem` (không commit), đáp án tính bằng chính các hàm của
  `../model/golden_int.py`. Vector cả mạng: `../model/export_<run>/testvec/` (sinh bởi `python model/export.py --run <run>`).

```bash
# Trong class2_money/
bash tb/chay_tb.sh                 # sinh vector + lint + mô phỏng mọi khối đã có (cả mạng: 2 ảnh; N_IMG=8 bash tb/chay_tb.sh cho 8 ảnh)
bash tb/uoc_luong_mac9.sh          # ước lượng LUT/DSP một làn mac9 (int8/int4, có/không DSP) bằng yosys
iverilog -g2001 -o sim rtl/<module>.v tb/tb_<module>.v && vvp sim
verilator --lint-only -Wall rtl/<file>.v
```

Không commit file `.vcd`, `sim`, `tb/vec/`, `tb/build/` (đã có trong `.gitignore`).
