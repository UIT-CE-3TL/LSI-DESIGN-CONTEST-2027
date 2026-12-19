// mac9: một "làn" của lõi CNN – nhân 9 điểm ảnh của cửa sổ 3x3 với 9 trọng số rồi cộng dồn (documentation/14 mục 2).
//
// Định dạng số:
//   x[i]  : uint8  (activation hoặc pixel), 9 giá trị ghép thành 72 bit, x[0] ở bit thấp nhất
//   w[i]  : số có dấu WBITS bit (8: int8 -127..127; 4: int4 -7..7), 9 giá trị ghép thành 9*WBITS bit
//   bias  : int32, cùng thang với tổng tích lũy (f_in + fw)
//   acc   : int32 = bias + Σ (qua các lần vào) Σ_{i=0..8} x[i]·w[i]
// Một phép nhân uint8 × int8 vừa 17 bit có dấu; tổng 9 phép nhân vừa 21 bit; tích lũy 32 bit như golden.
// Giao tiếp: mỗi chu kỳ in_valid = 1 là một cửa sổ (một kênh vào). in_first = 1: bắt đầu điểm ảnh mới (acc = bias + tổng);
// in_last = 1: cửa sổ cuối của điểm ảnh -> 2 chu kỳ sau out_valid = 1 và acc_out là tổng xong.
// Đường ống 2 tầng: (1) 9 phép nhân vào thanh ghi; (2) cộng 9 tích + tích lũy.
module mac9 #(
    parameter WBITS = 8
) (
    input  wire                    clk,
    input  wire                    rst_n,
    input  wire                    in_valid,
    input  wire                    in_first,
    input  wire                    in_last,
    input  wire [9*8-1:0]          x,
    input  wire [9*WBITS-1:0]      w,
    input  wire signed [31:0]      bias,
    output reg                     out_valid,
    output reg  signed [31:0]      acc_out
);
    localparam PW = WBITS + 9;              // độ rộng một tích (uint8 coi là 9 bit có dấu)
    localparam SW = WBITS + 13;             // độ rộng tổng 9 tích (thêm 4 bit)

    // ---- tầng 1: 9 phép nhân ----
    reg signed [PW-1:0] prod [0:8];
    reg                    v1, first1, last1;
    reg signed [31:0]      bias1;
    integer i;
    always @(posedge clk) begin
        if (!rst_n) begin
            v1 <= 1'b0; first1 <= 1'b0; last1 <= 1'b0; bias1 <= 32'sd0;
            for (i = 0; i < 9; i = i + 1) prod[i] <= 0;
        end else begin
            v1 <= in_valid; first1 <= in_first; last1 <= in_last; bias1 <= bias;
            for (i = 0; i < 9; i = i + 1)
                prod[i] <= $signed({{(PW-9){1'b0}}, 1'b0, x[8*i +: 8]})
                         * $signed({{(PW-WBITS){w[WBITS*i+WBITS-1]}}, w[WBITS*i +: WBITS]});
        end
    end

    // ---- tầng 2: cộng 9 tích + tích lũy ----
    wire signed [SW-1:0] pe [0:8];          // mở rộng dấu từng tích lên SW bit trước khi cộng
    genvar g;
    generate
        for (g = 0; g < 9; g = g + 1) begin : g_ext
            assign pe[g] = {{(SW-PW){prod[g][PW-1]}}, prod[g]};
        end
    endgenerate
    wire signed [SW-1:0] sum9  = pe[0] + pe[1] + pe[2] + pe[3] + pe[4] + pe[5] + pe[6] + pe[7] + pe[8];
    wire signed [31:0]   sum32 = {{(32-SW){sum9[SW-1]}}, sum9};
    reg signed [31:0] acc;
    always @(posedge clk) begin
        if (!rst_n) begin
            acc <= 32'sd0; out_valid <= 1'b0; acc_out <= 32'sd0;
        end else begin
            out_valid <= 1'b0;
            if (v1) begin
                if (last1) begin
                    acc_out   <= (first1 ? bias1 : acc) + sum32;
                    out_valid <= 1'b1;
                end
                acc <= (first1 ? bias1 : acc) + sum32;
            end
        end
    end
endmodule
