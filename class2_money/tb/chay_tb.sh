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
# conv_engine, money_core: cần một thư mục export (EXPORT=model/exports/export_<run>/). Mặc định là mô hình chốt (commit trong repo).
EXPORT=${EXPORT:-model/exports/export_M16_64c_ck5_s2_w4f8/}
if [ -f "$EXPORT/layers.mem" ]; then
    verilator --lint-only -Wall rtl/conv_engine.v rtl/mac9.v rtl/requant.v --top-module conv_engine && echo "lint conv_engine: sạch"
    n=$(python -c "import json;print(sum(1 for r in json.load(open('$EXPORT/layers.json')) if r['type']==0))")
    for L in $(seq 0 $((n - 1))); do
        iverilog -g2001 -P tb_conv_engine.LAYER=$L -P tb_conv_engine.IMG=0 -o tb/build/sim_conv rtl/mac9.v rtl/requant.v \
            rtl/conv_engine.v tb/tb_conv_engine.v && vvp -n tb/build/sim_conv +dir=$EXPORT | grep -E "PASS|FAIL"
    done
    # cả mạng (H3): conv_engine + fc_engine + argmax_margin qua money_core, ROM trọng số đóng gói 36 bit (all_w36.mem)
    verilator --lint-only -Wall rtl/fc_engine.v rtl/mac9.v --top-module fc_engine && echo "lint fc_engine: sạch"
    verilator --lint-only -Wall rtl/money_core.v rtl/conv_engine.v rtl/fc_engine.v rtl/mac9.v rtl/requant.v rtl/argmax_margin.v \
        --top-module money_core && echo "lint money_core: sạch"
    verilator --lint-only -Wall rtl/wrom36.v && echo "lint wrom36: sạch"
    CORE="rtl/mac9.v rtl/requant.v rtl/argmax_margin.v rtl/conv_engine.v rtl/fc_engine.v rtl/money_core.v tb/tb_money_core.v"
    if [ "$(verilator --version | awk '{print int($2)}')" -ge 5 ]; then
        # Verilator 5 (--binary): M16 khoảng 1,5 giây mỗi ảnh -> chạy đủ 20 ảnh
        verilator --binary --timing -O3 -Wno-fatal -Wno-lint -Wno-style --top-module tb_money_core -Mdir tb/build/vcore $CORE \
            > tb/build/vcore.log 2>&1 && tb/build/vcore/Vtb_money_core +dir=$EXPORT +n=${N_IMG:-20} | grep -E "PASS|FAIL"
    else
        # iverilog: M16 khoảng 5 phút mỗi ảnh -> mặc định 2 ảnh
        iverilog -g2001 -o tb/build/sim_core $CORE && vvp -n tb/build/sim_core +dir=$EXPORT +n=${N_IMG:-2} | grep -E "PASS|FAIL"
    fi
    # khối top (H4): Pi giả lập gửi ảnh qua SPI 4 MHz, đọc kết quả; ROM nạp từ rtl/rom/ (bản sao export của mô hình chốt)
    TOPF="rtl/money_top.v rtl/spi_slave.v rtl/rom_sync.v rtl/wrom36.v rtl/money_core.v rtl/conv_engine.v rtl/fc_engine.v rtl/mac9.v rtl/requant.v rtl/argmax_margin.v"
    (cd rtl/rom && verilator --lint-only -Wall --top-module money_top $(for f in $TOPF; do echo ../../$f; done)) && echo "lint money_top: sạch"
    if [ "$(verilator --version | awk '{print int($2)}')" -ge 5 ]; then
        verilator --binary --timing -O3 -Wno-fatal -Wno-lint -Wno-style --top-module tb_money_top -Mdir tb/build/vtop $TOPF tb/tb_money_top.v \
            > tb/build/vtop.log 2>&1 && tb/build/vtop/Vtb_money_top +n=${N_IMG:-20} | grep -E "PASS money_top|FAIL"
    else
        echo "(bỏ qua tb_money_top: cần Verilator 5)"
    fi
else
    echo "(bỏ qua conv_engine, money_core: chưa có $EXPORT – xem rtl/README.md cách tạo)"
fi
