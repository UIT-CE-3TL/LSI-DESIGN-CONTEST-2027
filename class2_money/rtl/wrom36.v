// wrom36: ROM trọng số ĐÓNG GÓI của money_core. 2 cổng đọc đồng bộ, trễ 1 chu kỳ, mỗi dòng 36 bit.
// Định dạng dòng (xem money_core.v): tầng int4 1 dòng = 9 trọng số × 4 bit; tầng int8 1 từ = 2 dòng (chẵn: bit 35..0, lẻ: bit 71..36).
//
// 21/12: chia thành NBANK bank, mỗi bank 1.024 dòng × 36 bit = đúng 1 khối RAMB36E1 ở chế độ 1K×36 hai cổng.
// Lý do: bản một mảng 9.216 dòng bị Vivado làm tròn độ sâu lên 16.384 và dùng 18 RAMB36. Chia bank cố định số khối là NBANK.
// Mỗi bank nạp từ file riêng <PREFIX>_b<k>.mem (export.py ghi ra; M16 w4f8: 9 bank, 9.032 dòng).
// Chọn bank = địa chỉ[13:10], được trễ 1 chu kỳ cho khớp dữ liệu ra của BRAM; bộ chọn đầu ra là mạch tổ hợp.
module wrom36 #(
    parameter NBANK  = 9,
    parameter AW     = 14,                 // địa chỉ dòng; bank = addr[AW-1:10]
    parameter PREFIX = "all_w36"
) (
    input  wire          clk,
    input  wire [AW-1:0] addr_a,
    input  wire [AW-1:0] addr_b,
    output wire [35:0]   q_a,
    output wire [35:0]   q_b
);
    localparam BW = AW - 10;
    wire [36*NBANK-1:0] qa_all, qb_all;
    reg  [BW-1:0] sel_a, sel_b;
    always @(posedge clk) begin
        sel_a <= addr_a[AW-1:10];
        sel_b <= addr_b[AW-1:10];
    end
    genvar k;
    generate
        for (k = 0; k < NBANK; k = k + 1) begin : g_bank
            localparam [7:0]     DIG = 8'd48 + k;                          // chữ số '0' + k
            localparam [8*7-1:0] SUF = {"_b", DIG, ".mem"};               // "_b0.mem" … "_b9.mem"
            (* ram_style = "block" *) reg [35:0] mem [0:1023];
            reg [35:0] ra, rb;
            initial $readmemh({PREFIX, SUF}, mem);
            always @(posedge clk) begin
                ra <= mem[addr_a[9:0]];
                rb <= mem[addr_b[9:0]];
            end
            assign qa_all[36*k +: 36] = ra;
            assign qb_all[36*k +: 36] = rb;
        end
    endgenerate
    /* verilator lint_off WIDTHEXPAND */
    assign q_a = (sel_a < NBANK) ? qa_all[36*sel_a +: 36] : 36'd0;
    assign q_b = (sel_b < NBANK) ? qb_all[36*sel_b +: 36] : 36'd0;
    /* verilator lint_on WIDTHEXPAND */
endmodule
