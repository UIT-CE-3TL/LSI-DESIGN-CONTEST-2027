// rom_sync: ROM một cổng, đọc đồng bộ (trễ 1 chu kỳ), nạp bằng $readmemh (H4, 20/12).
// money_top dùng cho ROM bias (all_b.mem, int32) và ROM bảng mô tả tầng (layers.mem, 16 bit).
module rom_sync #(
    parameter W         = 32,
    parameter DEPTH     = 256,
    parameter AW        = 8,
    parameter INIT_FILE = "all_b.mem"
) (
    input  wire          clk,
    input  wire [AW-1:0] addr,
    output reg  [W-1:0]  q
);
    reg [W-1:0] mem [0:DEPTH-1];
    initial $readmemh(INIT_FILE, mem);
    always @(posedge clk) q <= mem[addr];
endmodule
