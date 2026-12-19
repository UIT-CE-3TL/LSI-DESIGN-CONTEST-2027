#!/usr/bin/env bash
# Ước lượng diện tích MỘT làn mac9 bằng yosys (synth_xilinx, họ 7-series) cho 4 biến thể của thí nghiệm INT4
# (documentation/14 mục 6). Chỉ là ước lượng; số chính thức lấy từ Vivado cho xc7s25csga225-1.
# Chạy trong class2_money/:   bash tb/uoc_luong_mac9.sh
cd "$(dirname "$0")/.."
printf "%-24s %6s %6s %6s %6s\n" "biến thể" "DSP" "LUT" "FF" "CARRY4"
for wb in 8 4; do
  for opt in "" "-nodsp"; do
    out=$(yosys -p "read_verilog rtl/mac9.v; chparam -set WBITS $wb mac9; synth_xilinx -family xc7 -top mac9 $opt; stat" 2>&1 \
          | awk '/^4. Printing statistics/{f=1} f')
    dsp=$(echo "$out" | awk '/DSP48E1/{print $2}'); dsp=${dsp:-0}
    lut=$(echo "$out" | awk '/ LUT[1-6] /{s+=$2} END{print s+0}')
    ff=$(echo "$out" | awk '/ FD[A-Z]+ /{s+=$2} END{print s+0}')
    cy=$(echo "$out" | awk '/CARRY4/{print $2}'); cy=${cy:-0}
    name="int$wb $( [ -z "$opt" ] && echo 'dùng DSP' || echo 'chỉ LUT' )"
    printf "%-24s %6s %6s %6s %6s\n" "$name" "$dsp" "$lut" "$ff" "$cy"
  done
done
