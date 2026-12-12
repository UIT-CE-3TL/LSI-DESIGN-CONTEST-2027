// Testbench argmax_margin: 20.000 nhóm 10 logit (một nửa giá trị nhỏ để có nhiều trường hợp bằng điểm),
// so (lớp, margin) với golden_int.top2. Vector: tb/vec/argmax_in.mem (logit int32), argmax_out.mem ({lớp 4 bit, margin 32 bit}).
`timescale 1ns / 1ps
module tb_argmax_margin;
    localparam N = 20000, K = 10;
    reg clk = 1'b0, rst_n = 1'b0, in_valid = 1'b0, in_first = 1'b0;
    reg  signed [31:0] logit;
    wire out_valid;
    wire [3:0]  cls;
    wire [31:0] margin;
    reg [31:0] vin  [0:N*K-1];
    reg [35:0] vout [0:N-1];
    integer i, n_out = 0, errors = 0;

    argmax_margin #(.N_CLASS(K)) dut (.clk(clk), .rst_n(rst_n), .in_valid(in_valid), .in_first(in_first), .logit(logit),
                                      .out_valid(out_valid), .cls(cls), .margin(margin));
    always #5 clk = ~clk;

    always @(posedge clk) begin
        if (out_valid) begin
            if ({cls, margin} !== vout[n_out]) begin
                errors = errors + 1;
                if (errors <= 10) $display("SAI nhóm %0d: lớp %0d margin %0d, mong đợi lớp %0d margin %0d",
                                           n_out, cls, margin, vout[n_out][35:32], vout[n_out][31:0]);
            end
            n_out = n_out + 1;
        end
    end

    initial begin
        $readmemh("tb/vec/argmax_in.mem", vin);
        $readmemh("tb/vec/argmax_out.mem", vout);
        repeat (2) @(posedge clk);
        rst_n <= 1'b1;
        for (i = 0; i < N * K; i = i + 1) begin
            @(posedge clk);
            in_valid <= 1'b1;
            in_first <= (i % K) == 0;
            logit    <= vin[i];
        end
        @(posedge clk) in_valid <= 1'b0;
        repeat (3) @(posedge clk);
        if (errors == 0 && n_out == N) $display("PASS argmax_margin: %0d/%0d nhóm khớp golden", n_out, N);
        else $display("FAIL argmax_margin: %0d lỗi, %0d/%0d nhóm", errors, n_out, N);
        $finish;
    end
endmodule
