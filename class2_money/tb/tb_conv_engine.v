// Testbench conv_engine: chạy MỘT tầng conv của mạng đã xuất (python model/luong_tu/export.py --run <run>) và so từng byte với golden.
// Chạy (trong class2_money/), ví dụ tầng 2 (chỉ số 1) của ảnh 3:
//   iverilog -g2001 -P tb_conv_engine.LAYER=1 -P tb_conv_engine.IMG=3 -o sim rtl/mac9.v rtl/requant.v rtl/conv_engine.v \
//            tb/tb_conv_engine.v && vvp sim +dir=model/exports/export_E8_64c_rtl/
// Đọc: layers.mem (9 trường 16 bit mỗi tầng), weights/all_w.mem (1 trọng số mỗi dòng), weights/all_b.mem (int32),
//      testvec/img<IMG>_input.mem hoặc _conv<LAYER> (đầu vào), testvec/img<IMG>_conv<LAYER+1>.mem (đáp án).
`timescale 1ns / 1ps
module tb_conv_engine;
    parameter LAYER = 0, IMG = 0, PAR = 8, WBITS = 8;
    reg clk = 1'b0, rst_n = 1'b0, start = 1'b0;
    always #5 clk = ~clk;

    reg [15:0] desc [0:89];
    reg [WBITS-1:0] wmem [0:262143];
    reg [31:0] bmem [0:4095];
    reg [7:0]  fin [0:65535];
    reg [7:0]  fexp [0:65535];
    reg [7:0]  fout [0:65535];
    reg [8*256-1:0] dir, fname;

    wire [16:0] fin_addr, fout_addr;
    wire [15:0] w_addr, b_addr;
    reg  [7:0]  fin_q;
    reg  [9*WBITS-1:0] w_q;
    reg  signed [31:0] b_q;
    wire fout_we, done;
    wire [7:0] fout_d;
    integer i, j, n_out, errors, cycles;
    reg [15:0] typ, cin, cout, sz, pl, sh, wb, wbase, bbase;

    conv_engine #(.PAR(PAR), .WBITS(WBITS), .CMAX(64)) dut (
        .clk(clk), .rst_n(rst_n), .start(start), .c_in(cin[7:0]), .c_out(cout[7:0]), .size(sz[7:0]), .pool(pl[0]),
        .shift(sh[4:0]), .w_word(wbase / 9), .b_base(bbase), .done(done),
        .fin_addr(fin_addr), .fin_data(fin_q), .w_addr(w_addr), .w_data(w_q), .b_addr(b_addr), .b_data(b_q),
        .fout_we(fout_we), .fout_addr(fout_addr), .fout_data(fout_d));

    always @(posedge clk) begin                         // bộ nhớ đọc đồng bộ, trễ 1 chu kỳ
        fin_q <= fin[fin_addr];
        for (j = 0; j < 9; j = j + 1) w_q[WBITS*j +: WBITS] <= wmem[w_addr * 9 + j];
        b_q <= bmem[b_addr];
        if (fout_we) fout[fout_addr] <= fout_d;
    end

    initial begin
        if (!$value$plusargs("dir=%s", dir)) dir = "model/exports/export_E8_64c_rtl/";
        $sformat(fname, "%0slayers.mem", dir);            $readmemh(fname, desc);
        $sformat(fname, "%0sweights/all_w.mem", dir);     $readmemh(fname, wmem);
        $sformat(fname, "%0sweights/all_b.mem", dir);     $readmemh(fname, bmem);
        if (LAYER == 0) $sformat(fname, "%0stestvec/img%02d_input.mem", dir, IMG);
        else            $sformat(fname, "%0stestvec/img%02d_conv%0d.mem", dir, IMG, LAYER);
        $readmemh(fname, fin);
        $sformat(fname, "%0stestvec/img%02d_conv%0d.mem", dir, IMG, LAYER + 1);
        $readmemh(fname, fexp);
        typ = desc[LAYER*9+0]; cin = desc[LAYER*9+1]; cout = desc[LAYER*9+2]; sz = desc[LAYER*9+3]; pl = desc[LAYER*9+4];
        sh = desc[LAYER*9+5]; wb = desc[LAYER*9+6]; wbase = desc[LAYER*9+7]; bbase = desc[LAYER*9+8];
        if (typ != 0) begin $display("Tầng %0d không phải conv (type %0d)", LAYER, typ); $finish; end
        if (wb != WBITS) $display("Lưu ý: tầng dùng int%0d, testbench WBITS = %0d", wb, WBITS);
        n_out = cout * (pl ? sz / 2 : sz) * (pl ? sz / 2 : sz);
        repeat (3) @(posedge clk);
        rst_n <= 1'b1;
        @(posedge clk) start <= 1'b1;
        @(posedge clk) start <= 1'b0;
        cycles = 0;
        while (!done) begin @(posedge clk); cycles = cycles + 1; end
        @(posedge clk);
        errors = 0;
        for (i = 0; i < n_out; i = i + 1)
            if (fout[i] !== fexp[i]) begin
                errors = errors + 1;
                if (errors <= 8) $display("SAI tại %0d: %0d, mong đợi %0d", i, fout[i], fexp[i]);
            end
        if (errors == 0) $display("PASS conv tầng %0d ảnh %0d: %0d/%0d byte khớp golden (C_in %0d, C_out %0d, S %0d, pool %0d, shift %0d), %0d chu kỳ",
                                  LAYER + 1, IMG, n_out, n_out, cin, cout, sz, pl, sh, cycles);
        else $display("FAIL conv tầng %0d ảnh %0d: %0d/%0d byte sai", LAYER + 1, IMG, errors, n_out);
        $finish;
    end
endmodule
