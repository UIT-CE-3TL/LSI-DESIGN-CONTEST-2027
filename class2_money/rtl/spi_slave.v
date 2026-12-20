// spi_slave: nhận lệnh từ Raspberry Pi 5 (SPI master, chế độ 0, bit cao trước) theo giao thức của pi/spi_link.py (H4, 20/12).
//
// Lệnh (mỗi lệnh là một giao dịch, cs_n giữ mức thấp suốt giao dịch):
//   0x10 RUN     Pi gửi 0x10 rồi S*S*3 byte ảnh theo hàng, mỗi điểm R, G, B. Khối này đổi thứ tự sang (kênh, hàng, cột)
//                của bộ đệm money_core: địa chỉ = kênh·S·S + chỉ số điểm. Nhận đủ byte cuối thì phát xung start.
//   0x02 STATUS  byte trả thứ 2 (chỉ số 1): bit0 = 1 nếu đã tính xong ảnh gần nhất (done_flag).
//   0x03 RESULT  từ byte chỉ số 2: 1 byte lớp, 4 byte margin, 4 byte số chu kỳ (big-endian).
//   0x04 LOGITS  từ byte chỉ số 2: 10 logit int32 big-endian (logit_sel chọn logit cho money_top).
//
// Đồng bộ: sclk, mosi, cs_n đi qua 2 flip-flop vào miền clk rồi dò cạnh (lấy mẫu quá mức). Cần clk ≥ khoảng 4 × tần số SCLK.
// MISO đổi bit ngay sau khi dò được cạnh LÊN (master đã lấy mẫu bit cũ ở chính cạnh đó), nên bit mới ổn định trước cạnh lên
// kế tiếp. Trễ dò cạnh khoảng 3 chu kỳ clk = 150 ns ở 20 MHz, nên SCLK nên ≤ 4 MHz (chu kỳ 250 ns, còn khoảng 100 ns dư).
// Định dạng số: ảnh uint8; margin 32 bit không dấu; logit int32 bù 2.
module spi_slave #(
    parameter S     = 64,            // cạnh ảnh
    parameter LOG2SS = 12,           // log2(S*S); S*S phải là lũy thừa của 2 (64×64 = 4096)
    parameter ABITS = 15
) (
    input  wire              clk,
    input  wire              rst_n,
    // chân SPI (bất đồng bộ với clk)
    input  wire              sclk,
    input  wire              mosi,
    input  wire              cs_n,
    output reg               miso,
    output wire              miso_oe,         // 1 khi đang được chọn (money_top dùng cho bộ đệm ba trạng thái)
    // ghi ảnh vào money_core
    output reg               img_we,
    output reg  [ABITS-1:0]  img_addr,
    output reg  [7:0]        img_data,
    output reg               start,           // xung 1 chu kỳ sau byte ảnh cuối
    // trạng thái / kết quả từ money_top
    input  wire              done_flag,
    input  wire [3:0]        res_cls,
    input  wire [31:0]       res_margin,
    input  wire [31:0]       res_cycles,
    output wire [3:0]        logit_sel,       // chỉ số logit cần gửi tiếp theo
    input  wire [31:0]       logit_q          // logit[logit_sel]
);
    localparam CMD_RUN = 8'h10, CMD_STATUS = 8'h02, CMD_RESULT = 8'h03, CMD_LOGITS = 8'h04;
    localparam [LOG2SS:0] NPIX = S * S;

    // ---------------- đồng bộ + dò cạnh ----------------
    reg [2:0] sclk_s, cs_s;
    reg [1:0] mosi_s;
    always @(posedge clk) begin
        if (!rst_n) begin sclk_s <= 3'b000; cs_s <= 3'b111; mosi_s <= 2'b00; end
        else begin sclk_s <= {sclk_s[1:0], sclk}; cs_s <= {cs_s[1:0], cs_n}; mosi_s <= {mosi_s[0], mosi}; end
    end
    wire sel      = ~cs_s[1];
    wire cs_fall  = cs_s[2] & ~cs_s[1];
    wire sclk_up  = ~sclk_s[2] & sclk_s[1];
    assign miso_oe = sel;

    // ---------------- thanh ghi giao dịch ----------------
    reg [2:0]  bitc;                  // số bit đã nhận trong byte hiện tại
    reg [6:0]  rx;                    // 7 bit đã nhận (bit thứ 8 lấy thẳng từ mosi_s[1])
    reg [7:0]  cmd;
    reg [15:0] idx;                   // chỉ số byte trong giao dịch (0 = byte lệnh)
    reg [7:0]  tx;                    // byte đang gửi; tx[7] đang nằm trên MISO
    reg [1:0]  ch;                    // kênh của byte ảnh kế tiếp (R, G, B)
    reg [LOG2SS-1:0] pix;             // chỉ số điểm ảnh
    reg [LOG2SS:0]   npix_done;       // số điểm đã nhận đủ 3 kênh

    wire [7:0]  rx_byte  = {rx, mosi_s[1]};
    wire [15:0] idx_next = idx + 16'd1;
    wire [7:0]  cmd_now  = (idx == 16'd0) ? rx_byte : cmd;    // byte vừa xong là byte lệnh thì dùng luôn

    // byte trả về ở vị trí k của lệnh c (k = chỉ số byte sẽ gửi tiếp theo)
    wire [15:0] k = idx_next;
    /* verilator lint_off UNUSEDSIGNAL */
    wire [15:0] kr = k - 16'd2;                               // vị trí trong phần dữ liệu (RESULT, LOGITS)
    /* verilator lint_on UNUSEDSIGNAL */
    assign logit_sel = kr[5:2];                               // logit thứ (k-2)/4
    reg  [7:0] nxt;
    always @(*) begin
        nxt = 8'h00;
        case (cmd_now)
        CMD_STATUS: if (k == 16'd1) nxt = {7'd0, done_flag};
        CMD_RESULT: case (k)
                    16'd2:  nxt = {4'd0, res_cls};
                    16'd3:  nxt = res_margin[31:24];
                    16'd4:  nxt = res_margin[23:16];
                    16'd5:  nxt = res_margin[15:8];
                    16'd6:  nxt = res_margin[7:0];
                    16'd7:  nxt = res_cycles[31:24];
                    16'd8:  nxt = res_cycles[23:16];
                    16'd9:  nxt = res_cycles[15:8];
                    16'd10: nxt = res_cycles[7:0];
                    default: nxt = 8'h00;
                    endcase
        CMD_LOGITS: if (k >= 16'd2 && k < 16'd42)
                        case (kr[1:0])
                        2'd0: nxt = logit_q[31:24];
                        2'd1: nxt = logit_q[23:16];
                        2'd2: nxt = logit_q[15:8];
                        default: nxt = logit_q[7:0];
                        endcase
        default: nxt = 8'h00;
        endcase
    end

    always @(posedge clk) begin
        if (!rst_n) begin
            bitc <= 3'd0; rx <= 7'd0; cmd <= 8'd0; idx <= 16'd0; tx <= 8'd0; miso <= 1'b0;
            img_we <= 1'b0; img_addr <= {ABITS{1'b0}}; img_data <= 8'd0; start <= 1'b0;
            ch <= 2'd0; pix <= {LOG2SS{1'b0}}; npix_done <= {(LOG2SS+1){1'b0}};
        end else begin
            img_we <= 1'b0; start <= 1'b0;
            if (cs_fall) begin                                // bắt đầu giao dịch
                bitc <= 3'd0; idx <= 16'd0; tx <= 8'd0; miso <= 1'b0;
                ch <= 2'd0; pix <= {LOG2SS{1'b0}}; npix_done <= {(LOG2SS+1){1'b0}};
            end else if (sel && sclk_up) begin
                if (bitc == 3'd7) begin                       // đủ 1 byte
                    bitc <= 3'd0;
                    if (idx == 16'd0) cmd <= rx_byte;
                    else if (cmd == CMD_RUN && npix_done != NPIX) begin
                        img_we   <= 1'b1;
                        img_data <= rx_byte;
                        /* verilator lint_off WIDTHEXPAND */
                        img_addr <= {ch, pix};                // kênh·S·S + điểm (S·S = 2^LOG2SS)
                        /* verilator lint_on WIDTHEXPAND */
                        if (ch == 2'd2) begin
                            ch <= 2'd0; pix <= pix + 1'b1; npix_done <= npix_done + 1'b1;
                            if (npix_done == NPIX - 1) start <= 1'b1;   // byte cuối của ảnh
                        end else ch <= ch + 2'd1;
                    end
                    idx <= idx_next;
                    tx <= {nxt[6:0], 1'b0};
                    miso <= nxt[7];
                end else begin
                    bitc <= bitc + 3'd1;
                    rx <= {rx[5:0], mosi_s[1]};
                    miso <= tx[7];
                    tx <= {tx[6:0], 1'b0};
                end
            end
        end
    end
endmodule
