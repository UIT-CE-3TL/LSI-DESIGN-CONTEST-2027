#!/usr/bin/env bash
# Chạy mọi testbench khối số học (trong class2_money/):   bash tb/chay_tb.sh
# 1) sinh vector bằng Python (golden_int.py)  2) lint verilator  3) mô phỏng iverilog. Mỗi bài in PASS hoặc FAIL.
set -e
cd "$(dirname "$0")/.."
python tb/gen_vectors.py
for f in requant mac9 argmax_margin; do
    verilator --lint-only -Wall rtl/$f.v && echo "lint $f: sạch"
done
verilator --lint-only -Wall -GWBITS=4 rtl/mac9.v && echo "lint mac9 (WBITS=4): sạch"
mkdir -p tb/build
iverilog -g2001 -o tb/build/sim_requant rtl/requant.v tb/tb_requant.v && vvp -n tb/build/sim_requant | grep -E "PASS|FAIL"
iverilog -g2001 -o tb/build/sim_mac9_w8 rtl/mac9.v tb/tb_mac9.v && vvp -n tb/build/sim_mac9_w8 | grep -E "PASS|FAIL"
iverilog -g2001 -P tb_mac9.WBITS=4 -o tb/build/sim_mac9_w4 rtl/mac9.v tb/tb_mac9.v && vvp -n tb/build/sim_mac9_w4 | grep -E "PASS|FAIL"
iverilog -g2001 -o tb/build/sim_argmax rtl/argmax_margin.v tb/tb_argmax_margin.v && vvp -n tb/build/sim_argmax | grep -E "PASS|FAIL"
