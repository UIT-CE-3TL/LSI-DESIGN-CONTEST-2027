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
# conv_engine: cần một thư mục export (EXPORT=model/export_<run>/). Mặc định thử model/export_E8_64c_rtl/ nếu có.
EXPORT=${EXPORT:-model/export_E8_64c_rtl/}
if [ -f "$EXPORT/layers.mem" ]; then
    verilator --lint-only -Wall rtl/conv_engine.v rtl/mac9.v rtl/requant.v --top-module conv_engine && echo "lint conv_engine: sạch"
    n=$(python -c "import json;print(sum(1 for r in json.load(open('$EXPORT/layers.json')) if r['type']==0))")
    for L in $(seq 0 $((n - 1))); do
        iverilog -g2001 -P tb_conv_engine.LAYER=$L -P tb_conv_engine.IMG=0 -o tb/build/sim_conv rtl/mac9.v rtl/requant.v \
            rtl/conv_engine.v tb/tb_conv_engine.v && vvp -n tb/build/sim_conv +dir=$EXPORT | grep -E "PASS|FAIL"
    done
    # cả mạng (H3): conv_engine + fc_engine + argmax_margin qua money_core; mỗi ảnh khoảng 2 phút trên iverilog
    verilator --lint-only -Wall rtl/fc_engine.v rtl/mac9.v --top-module fc_engine && echo "lint fc_engine: sạch"
    verilator --lint-only -Wall rtl/money_core.v rtl/conv_engine.v rtl/fc_engine.v rtl/mac9.v rtl/requant.v rtl/argmax_margin.v \
        --top-module money_core && echo "lint money_core: sạch"
    iverilog -g2001 -o tb/build/sim_core rtl/mac9.v rtl/requant.v rtl/argmax_margin.v rtl/conv_engine.v rtl/fc_engine.v \
        rtl/money_core.v tb/tb_money_core.v && vvp -n tb/build/sim_core +dir=$EXPORT +n=${N_IMG:-2} | grep -E "PASS|FAIL"
else
    echo "(bỏ qua conv_engine, money_core: chưa có $EXPORT – xem rtl/README.md cách tạo)"
fi
