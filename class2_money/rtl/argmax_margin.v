// argmax_margin: nhận lần lượt N_CLASS logit int32 (chỉ số 0, 1, 2, ...), trả lớp lớn nhất và margin = nhất − nhì.
//
// Đúng như golden_int.top2: bằng điểm lấy chỉ số NHỎ hơn (chỉ thay "nhất" khi lớn hơn HẲN); nếu hai logit lớn nhất
// bằng nhau thì margin = 0. Logit: int32 (thang 2^-f_logit). Margin: số không âm, 32 bit (logit lớn nhất − lớn nhì).
// Giao tiếp: in_valid mỗi chu kỳ một logit, in_first = 1 ở logit chỉ số 0; sau logit cuối (chỉ số N_CLASS−1)
// 1 chu kỳ thì out_valid = 1 cùng cls, margin.
module argmax_margin #(
    parameter N_CLASS = 10
) (
    input  wire               clk,
    input  wire               rst_n,
    input  wire               in_valid,
    input  wire               in_first,
    input  wire signed [31:0] logit,
    output reg                out_valid,
    output reg         [3:0]  cls,
    output reg         [31:0] margin
);
    reg signed [31:0] best, second;
    reg        [3:0]  best_i, idx;

    // Giá trị nhất/nhì nếu tính cả logit đang vào (dùng cho cả lúc ghi kết quả)
    wire signed [31:0] b_cur  = in_first ? 32'sh80000000 : best;
    wire signed [31:0] s_cur  = in_first ? 32'sh80000000 : second;
    wire        [3:0]  i_cur  = in_first ? 4'd0 : idx;
    wire               gt_b   = in_first || (logit > b_cur);
    wire signed [31:0] best_n = gt_b ? logit : b_cur;
    wire signed [31:0] sec_n  = gt_b ? b_cur : ((logit > s_cur) ? logit : s_cur);
    wire        [3:0]  bi_n   = gt_b ? i_cur : best_i;

    always @(posedge clk) begin
        if (!rst_n) begin
            best <= 32'sd0; second <= 32'sd0; best_i <= 4'd0; idx <= 4'd0;
            out_valid <= 1'b0; cls <= 4'd0; margin <= 32'd0;
        end else begin
            out_valid <= 1'b0;
            if (in_valid) begin
                best   <= best_n;
                second <= sec_n;
                best_i <= bi_n;
                idx    <= i_cur + 4'd1;
                if (i_cur == N_CLASS - 1) begin
                    out_valid <= 1'b1;
                    cls       <= bi_n;
                    margin    <= best_n - sec_n;
                end
            end
        end
    end
endmodule
