// money_top: khối top trên ZERO7 (XC7S25) cho thiết bị đọc tiền (H4, 20/12).
//
//   Pi 5 --SPI0--> spi_slave --(ảnh)--> money_core <--- wrom36 (trọng số đóng gói), rom bias, rom bảng tầng
//                     ^                      |
//                     +---(lớp, margin, số chu kỳ, 10 logit)---+
//
// Chân (docs/hardware.md, file vivado/constraints/money_top.xdc): clk 20 MHz ở B13; SPI0 của Pi: MOSI A6, MISO A7, SCLK A8,
// CE0 D9; LED D3 xanh dương (A10) sáng khi đang tính, LED D9 xanh lá (B10) sáng khi có kết quả (bank 15, 3,3 V).
// Khởi động: clock nội bộ clk_g bị giữ 512 chu kỳ sau khi FPGA cấu hình xong (bảo vệ ROM trong BRAM), rồi mạch tự reset 16 chu kỳ,
// rst_n đồng bộ, tích cực mức thấp.
// Định dạng số: như money_core (uint8 activation, trọng số int4/int8 đóng gói, bias/logit int32, margin 32 bit không dấu).
// ROM nạp từ các file .mem của export.py (mặc định mô hình chốt M16_64c_ck5_s2_w4f8, bản sao trong rtl/rom/).
module money_top #(
    parameter S          = 64,
    parameter LOG2SS     = 12,
    parameter N_LAYERS   = 5,
    parameter W_NBANK    = 9,             // số bank ROM trọng số (rtl/rom/MO_HINH.txt)
    parameter W_AW       = 14,
    parameter W_PREFIX   = "all_w36",     // file all_w36_b0.mem … all_w36_b<W_NBANK-1>.mem
    parameter B_FILE     = "all_b.mem",
    parameter D_FILE     = "layers.mem"
) (
    input  wire clk,          // 20 MHz
    input  wire spi_sclk,
    input  wire spi_mosi,
    input  wire spi_cs_n,
    output wire spi_miso,
    output wire led_busy,
    output wire led_done
);
    localparam ABITS = 15;

    // ---------------- khởi động an toàn (29/12) ----------------
    // Đo trên board: cùng một bitstream, 3/6 lần nạp có vài dòng ROM trọng số bị hỏng nội dung (logit lệch, lớp vẫn đúng).
    // Lúc FPGA vừa cấu hình xong, clock chạy tự do và địa chỉ BRAM còn đang chuyển, vi phạm setup/hold của BRAM; theo AMD việc
    // này có thể làm hỏng nội dung BRAM kể cả khi không ghi. Cách sửa: giữ clk_g ĐỨNG YÊN 512 chu kỳ đầu (25,6 us), khi mọi
    // thanh ghi và địa chỉ đã ổn định mới cho clock tới BRAM và toàn bộ mạch. Chỉ bộ đếm wake dùng clock gốc.
    reg [9:0] wake = 10'd0;
    always @(posedge clk) if (!wake[9]) wake <= wake + 10'd1;
    wire clk_g;
`ifdef SYNTHESIS
    BUFGCE u_bufgce (.I(clk), .CE(wake[9]), .O(clk_g));
`else
    reg ce_l = 1'b0;                                 // mô hình BUFGCE: CE chỉ đổi khi clk ở mức thấp (không có xung hụt)
    always @(negedge clk) ce_l <= wake[9];
    assign clk_g = clk & ce_l;
`endif

    // ---------------- reset khi bật nguồn ----------------
    reg [4:0] por = 5'd0;
    always @(posedge clk_g) if (!por[4]) por <= por + 5'd1;
    wire rst_n = por[4];

    // ---------------- SPI ----------------
    wire             img_we, start, miso_r, miso_oe;
    wire [ABITS-1:0] img_addr;
    wire [7:0]       img_data;
    wire [3:0]       logit_sel;
    reg  [31:0]      logit_q;
    reg              done_flag;
    reg  [31:0]      cycles;
    wire             busy, done, logit_valid;
    wire [3:0]       res_cls;
    wire [31:0]      res_margin;
    wire signed [31:0] logit;
    spi_slave #(.S(S), .LOG2SS(LOG2SS), .ABITS(ABITS)) u_spi (
        .clk(clk_g), .rst_n(rst_n), .sclk(spi_sclk), .mosi(spi_mosi), .cs_n(spi_cs_n), .miso(miso_r), .miso_oe(miso_oe),
        .img_we(img_we), .img_addr(img_addr), .img_data(img_data), .start(start),
        .done_flag(done_flag), .res_cls(res_cls), .res_margin(res_margin), .res_cycles(cycles),
        .logit_sel(logit_sel), .logit_q(logit_q));
    assign spi_miso = miso_oe ? miso_r : 1'bz;       // nhả đường MISO khi Pi không chọn FPGA

    // ---------------- ROM ----------------
    /* verilator lint_off UNUSEDSIGNAL */            // ROM chỉ dùng các bit thấp của địa chỉ 16 bit
    wire [7:0]  desc_addr;
    wire [15:0] w_addr_a, w_addr_b, b_addr;
    /* verilator lint_on UNUSEDSIGNAL */
    wire [15:0] desc_q;
    wire [35:0] w_qa, w_qb;
    wire [31:0] b_q;
    wrom36 #(.NBANK(W_NBANK), .AW(W_AW), .PREFIX(W_PREFIX)) u_wrom (
        .clk(clk_g), .addr_a(w_addr_a[W_AW-1:0]), .addr_b(w_addr_b[W_AW-1:0]), .q_a(w_qa), .q_b(w_qb));
    rom_sync #(.W(32), .DEPTH(256), .AW(8), .INIT_FILE(B_FILE)) u_brom (.clk(clk_g), .addr(b_addr[7:0]), .q(b_q));
    rom_sync #(.W(16), .DEPTH(64), .AW(6), .INIT_FILE(D_FILE)) u_drom (.clk(clk_g), .addr(desc_addr[5:0]), .q(desc_q));

    // ---------------- lõi tính ----------------
    money_core #(.PAR(8), .WBITS(8), .CMAX(64), .ABITS(ABITS)) u_core (
        .clk(clk_g), .rst_n(rst_n), .img_we(img_we), .img_addr(img_addr), .img_data(img_data),
        .start(start), .n_layers(N_LAYERS[3:0]), .busy(busy), .done(done), .res_cls(res_cls), .res_margin(res_margin),
        .logit_valid(logit_valid), .logit(logit),
        .desc_addr(desc_addr), .desc_data(desc_q), .w_addr_a(w_addr_a), .w_addr_b(w_addr_b), .w_q_a(w_qa), .w_q_b(w_qb),
        .b_addr(b_addr), .b_data(b_q));

    // ---------------- 10 logit, số chu kỳ, cờ xong ----------------
    reg [31:0] lg [0:9];
    reg [3:0]  nl;
    integer i;
    always @(posedge clk_g) begin
        if (!rst_n) begin
            nl <= 4'd0; cycles <= 32'd0; done_flag <= 1'b0; logit_q <= 32'd0;
            for (i = 0; i < 10; i = i + 1) lg[i] <= 32'd0;
        end else begin
            if (start) begin nl <= 4'd0; cycles <= 32'd0; done_flag <= 1'b0; end
            else if (busy) cycles <= cycles + 32'd1;
            if (logit_valid && nl < 4'd10) begin lg[nl] <= logit; nl <= nl + 4'd1; end
            if (done) done_flag <= 1'b1;
            logit_q <= (logit_sel < 4'd10) ? lg[logit_sel] : 32'd0;
        end
    end

    assign led_busy = busy;
    assign led_done = done_flag;
endmodule
