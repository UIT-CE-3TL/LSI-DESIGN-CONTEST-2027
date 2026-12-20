// wrom36: ROM trọng số ĐÓNG GÓI của money_core (20/12). 2 cổng đọc đồng bộ, trễ 1 chu kỳ, mỗi dòng 36 bit.
// Nạp từ weights/all_w36.mem của export.py ($readmemh, mỗi dòng 9 chữ số hex). Vivado/yosys suy ra RAMB36E1 ở chế độ
// 1024×36 hai cổng; M16 w4f8 có 9.032 dòng nên DEPTH mặc định 9216 = 9 khối RAMB36.
// Định dạng dòng (xem money_core.v): tầng int4 1 dòng = 9 trọng số × 4 bit; tầng int8 1 từ = 2 dòng (chẵn: bit 35..0, lẻ: bit 71..36).
module wrom36 #(
    parameter DEPTH     = 9216,
    parameter AW        = 14,
    parameter INIT_FILE = "all_w36.mem"
) (
    input  wire          clk,
    input  wire [AW-1:0] addr_a,
    input  wire [AW-1:0] addr_b,
    output reg  [35:0]   q_a,
    output reg  [35:0]   q_b
);
    reg [35:0] mem [0:DEPTH-1];
    initial $readmemh(INIT_FILE, mem);
    always @(posedge clk) begin
        q_a <= mem[addr_a];
        q_b <= mem[addr_b];
    end
endmodule
