// Testbench requant: so 100.000 mẫu ngẫu nhiên với golden_int.requant_relu (vector: python tb/gen_vectors.py).
// tb/vec/requant.mem: mỗi dòng 48 bit {acc int32, shift 8 bit, y mong đợi 8 bit}.
`timescale 1ns / 1ps
module tb_requant;
    localparam N = 100000;
    reg clk = 1'b0, rst_n = 1'b0, in_valid = 1'b0;
    reg  signed [31:0] acc;
    reg         [4:0]  shift;
    wire               out_valid;
    wire        [7:0]  y;
    reg [47:0] vec [0:N-1];
    integer i, errors = 0, checked = 0;

    requant dut (.clk(clk), .rst_n(rst_n), .in_valid(in_valid), .acc(acc), .shift(shift), .out_valid(out_valid), .y(y));
    always #5 clk = ~clk;

    always @(posedge clk) begin                   // đầu ra thứ k so với đáp án của mẫu thứ k (đếm, không so theo chu kỳ)
        if (out_valid) begin
            if (y !== vec[checked][7:0]) begin
                errors = errors + 1;
                if (errors <= 10) $display("SAI mẫu %0d: y = %0d, mong đợi %0d", checked, y, vec[checked][7:0]);
            end
            checked = checked + 1;
        end
    end

    initial begin
        $readmemh("tb/vec/requant.mem", vec);
        repeat (2) @(posedge clk);
        rst_n <= 1'b1;
        for (i = 0; i < N; i = i + 1) begin
            @(posedge clk);
            in_valid <= 1'b1;
            acc      <= vec[i][47:16];
            shift    <= vec[i][12:8];
        end
        @(posedge clk) in_valid <= 1'b0;
        repeat (3) @(posedge clk);
        if (errors == 0 && checked == N) $display("PASS requant: %0d/%0d mẫu khớp golden", checked, N);
        else $display("FAIL requant: %0d lỗi, %0d/%0d mẫu đã kiểm", errors, checked, N);
        $finish;
    end
endmodule
