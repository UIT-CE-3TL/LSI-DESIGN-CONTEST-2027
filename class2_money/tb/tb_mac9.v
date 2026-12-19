// Testbench mac9: so tổng tích lũy của 3.000 điểm ảnh (mỗi điểm 1–32 cửa sổ 3x3) với Python (bias + Σ x·w).
// Chạy hai lần: WBITS = 8 (mặc định) và WBITS = 4:
//   iverilog -o sim rtl/mac9.v tb/tb_mac9.v && vvp sim
//   iverilog -P tb_mac9.WBITS=4 -o sim rtl/mac9.v tb/tb_mac9.v && vvp sim
// tb/vec/mac9_in_w<WBITS>.mem: mỗi dòng {first, last, bias 32, w 9*WBITS, x 72} (đệm 0 bên trái);
// tb/vec/mac9_out_w<WBITS>.mem: mỗi điểm ảnh một acc int32.
`timescale 1ns / 1ps
module tb_mac9;
    parameter WBITS = 8;
    localparam W  = 2 + 32 + 9 * WBITS + 72;
    localparam WP = ((W + 3) / 4) * 4;                       // độ rộng đã đệm theo số chữ số hex
    localparam NI = 60000, NO = 3000;
    reg clk = 1'b0, rst_n = 1'b0;
    reg in_valid = 1'b0, in_first = 1'b0, in_last = 1'b0;
    reg [71:0] x;
    reg [9*WBITS-1:0] w;
    reg signed [31:0] bias;
    wire out_valid;
    wire signed [31:0] acc_out;
    reg [WP-1:0] vin [0:NI-1];
    reg [31:0]   vout [0:NO-1];
    integer i, n_in, n_out = 0, errors = 0;

    mac9 #(.WBITS(WBITS)) dut (.clk(clk), .rst_n(rst_n), .in_valid(in_valid), .in_first(in_first), .in_last(in_last),
                               .x(x), .w(w), .bias(bias), .out_valid(out_valid), .acc_out(acc_out));
    always #5 clk = ~clk;

    always @(posedge clk) begin
        if (out_valid) begin
            if (acc_out !== vout[n_out]) begin
                errors = errors + 1;
                if (errors <= 10) $display("SAI điểm ảnh %0d: acc = %0d, mong đợi %0d", n_out, acc_out, $signed(vout[n_out]));
            end
            n_out = n_out + 1;
        end
    end

    initial begin
        for (i = 0; i < NI; i = i + 1) vin[i] = {WP{1'bx}};
        if (WBITS == 8) begin
            $readmemh("tb/vec/mac9_in_w8.mem", vin);  $readmemh("tb/vec/mac9_out_w8.mem", vout);
        end else begin
            $readmemh("tb/vec/mac9_in_w4.mem", vin);  $readmemh("tb/vec/mac9_out_w4.mem", vout);
        end
        n_in = 0;
        while (n_in < NI && vin[n_in][0] !== 1'bx) n_in = n_in + 1;
        repeat (2) @(posedge clk);
        rst_n <= 1'b1;
        for (i = 0; i < n_in; i = i + 1) begin
            @(posedge clk);
            in_valid <= 1'b1;
            in_first <= vin[i][W-1];
            in_last  <= vin[i][W-2];
            bias     <= vin[i][W-3 -: 32];
            w        <= vin[i][72 +: 9*WBITS];
            x        <= vin[i][71:0];
        end
        @(posedge clk) in_valid <= 1'b0;
        repeat (4) @(posedge clk);
        if (errors == 0 && n_out == NO) $display("PASS mac9 (int%0d): %0d/%0d điểm ảnh khớp (%0d cửa sổ)", WBITS, n_out, NO, n_in);
        else $display("FAIL mac9 (int%0d): %0d lỗi, %0d/%0d điểm ảnh", WBITS, errors, n_out, NO);
        $finish;
    end
endmodule
