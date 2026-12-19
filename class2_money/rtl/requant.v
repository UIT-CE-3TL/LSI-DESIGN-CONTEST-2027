// requant: đổi tổng tích lũy int32 của một tầng conv về activation uint8 (đúng công thức golden_int.requant_relu).
//
// Định dạng số:
//   acc   : int32, thang 2^-(f_in + fw)          (tổng tích lũy đã cộng bias)
//   shift : 0..31,  s = f_in + fw - f_out          (lấy từ bảng mô tả tầng, export.py)
//   y     : uint8,  thang 2^-f_out
// Công thức (giống hệt golden_int.py):
//   s > 0 : t = (acc + 2^(s-1)) >>> s   (dịch SỐ HỌC, làm tròn nửa lên)
//   s = 0 : t = acc
//   y     = min(max(t, 0), 255)          (ReLU + bão hòa 8 bit)
// Dùng 33 bit cho acc + 2^(s-1) để không tràn khi acc gần 2^31 - 1.
// Trễ 1 chu kỳ: in_valid -> out_valid.
module requant (
    input  wire               clk,
    input  wire               rst_n,       // reset đồng bộ, tích cực mức thấp
    input  wire               in_valid,
    input  wire signed [31:0] acc,
    input  wire        [4:0]  shift,
    output reg                out_valid,
    output reg         [7:0]  y
);
    wire signed [32:0] acc33   = {acc[31], acc};
    wire signed [32:0] half    = (shift == 5'd0) ? 33'sd0 : (33'sd1 <<< (shift - 5'd1));
    wire signed [32:0] rounded = acc33 + half;
    wire signed [32:0] t       = rounded >>> shift;

    always @(posedge clk) begin
        if (!rst_n) begin
            out_valid <= 1'b0;
            y         <= 8'd0;
        end else begin
            out_valid <= in_valid;
            if (in_valid) begin
                if (t < 0)
                    y <= 8'd0;
                else if (t > 33'sd255)
                    y <= 8'd255;
                else
                    y <= t[7:0];
            end
        end
    end
endmodule
