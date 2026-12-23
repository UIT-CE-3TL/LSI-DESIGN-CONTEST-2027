// money_core: chạy CẢ MẠNG phân loại (H3, documentation/14 mục 4) theo bảng mô tả tầng layers.mem của export.py.
//
// Gồm: hai bộ đệm feature map A/B (ping-pong, mỗi bộ 2^ABITS byte), conv_engine (tầng type 0), fc_engine (tầng type 1),
// argmax_margin (lớp + margin). Ảnh vào được ghi vào bộ đệm A qua cổng img_* (thứ tự kênh, hàng, cột: c*S*S + h*S + w).
// Tầng thứ i đọc bộ đệm (i chẵn: A, i lẻ: B) và ghi sang bộ đệm còn lại. Tầng fc đọc trực tiếp bộ đệm của nó (vector đã trải
// phẳng sẵn theo (kênh, hàng, cột) vì conv_engine ghi đúng thứ tự đó).
//
// Định dạng số: như golden_int.py (uint8 activation, trọng số WBITS bit, bias/tích lũy/logit int32, margin 32 bit không dấu).
// Bộ nhớ ngoài (ROM trọng số, ROM bias, ROM bảng mô tả tầng): đọc đồng bộ, trễ 1 chu kỳ.
//   desc: 9 từ 16 bit mỗi tầng: type, in_ch, out_ch, in_size, pool, shift, wbits, w_base, b_base (export.py, layers.mem)
//
// ROM trọng số ĐÓNG GÓI (20/12, weights/all_w36.mem của export.py): mỗi dòng 36 bit = độ rộng một cổng RAMB36, đọc 2 cổng
// (A, B) cùng lúc. Một "từ" = 9 trọng số của một bộ lọc 3×3 (hoặc 9 trọng số liền nhau của một hàng fc).
//   tầng int4 (wbits = 4): 1 từ = 1 dòng, trọng số j ở bit 4j..4j+3. Chỉ dùng cổng A.
//   tầng int8 (wbits = 8): 1 từ = 2 dòng liền nhau, dòng chẵn (cổng A) = bit 35..0, dòng lẻ (cổng B) = bit 71..36.
// conv_engine/fc_engine vẫn làm việc với từ 9×8 bit: khối "giải nén" bên dưới mở rộng dấu int4 thành 8 bit (bit-exact vì
// int4 ∈ −7..7 nằm gọn trong int8). Địa chỉ từ của bộ tính (w_word + độ lệch) được đổi sang số dòng vật lý:
//   dòng = pbase + (int8 ? 2·lệch : lệch),   lệch = địa chỉ từ − w_base/9 của tầng,
//   pbase(tầng i+1) = pbase(i) + (int8 ? 2 : 1)·(w_base(i+1) − w_base(i))/9   (cộng dồn khi chuyển tầng, không cần nhân).
// M16 w4f8: 9.032 dòng × 36 bit = 325.152 bit (khoảng 9 RAMB36), so với 564.768 bit nếu lưu mọi trọng số 8 bit.
module money_core #(
    parameter PAR    = 8,
    parameter WBITS  = 8,          // độ rộng trọng số bên trong bộ tính (giữ 8; int4 được mở rộng dấu khi đọc ROM)
    parameter CMAX   = 64,
    parameter ABITS  = 15          // bộ đệm 32 KB mỗi bộ (đủ cho ảnh 3×64×64 và conv1 16×32×32 của M16)
) (
    input  wire                   clk,
    input  wire                   rst_n,
    // nạp ảnh vào bộ đệm A
    input  wire                   img_we,
    input  wire [ABITS-1:0]       img_addr,
    input  wire [7:0]             img_data,
    // điều khiển
    input  wire                   start,
    input  wire [3:0]             n_layers,       // số tầng trong layers.mem (E8: 6)
    output reg                    busy,
    output reg                    done,           // xung 1 chu kỳ khi có kết quả (res_cls, res_margin giữ tới lần chạy sau)
    // kết quả
    output reg  [3:0]             res_cls,
    output reg  [31:0]            res_margin,
    output wire                   logit_valid,    // 10 logit (để kiểm thử / bộ tìm tờ)
    output wire signed [31:0]     logit,
    // ROM ngoài
    output reg  [7:0]             desc_addr,
    input  wire [15:0]            desc_data,
    output wire [15:0]            w_addr_a,       // ROM trọng số đóng gói 36 bit, cổng A (dòng chẵn / dòng int4)
    output wire [15:0]            w_addr_b,       // cổng B (dòng lẻ của từ int8)
    input  wire [35:0]            w_q_a,
    input  wire [35:0]            w_q_b,
    output wire [15:0]            b_addr,
    input  wire signed [31:0]     b_data
);
    // ---------------- đọc bảng mô tả tầng ----------------
    localparam S_IDLE = 3'd0, S_DESC = 3'd1, S_RUN = 3'd2, S_WAIT = 3'd3, S_NEXT = 3'd4, S_RES = 3'd5, S_W9 = 3'd6;
    reg [2:0]  st;
    reg [3:0]  li;                      // tầng đang chạy
    reg [3:0]  dk;                      // bước đọc mô tả 0..10
    reg [15:0] f [0:8];                 // 9 trường mô tả của tầng li
    reg        dpend, dpend2;
    reg [3:0]  dk_d, dk_d2;

    wire is_conv = (f[0] == 16'd0);
    wire use_b   = li[0];               // tầng lẻ đọc B, ghi A

    // ---------------- hai bộ đệm (đọc đồng bộ, trễ 1 chu kỳ) ----------------
    (* ram_style = "block" *) reg [7:0] buf_a [0:(1<<ABITS)-1];
    (* ram_style = "block" *) reg [7:0] buf_b [0:(1<<ABITS)-1];
    reg [7:0] qa, qb;
    /* verilator lint_off UNUSEDSIGNAL */            // bộ đệm chỉ dùng ABITS bit thấp của địa chỉ 17 bit
    wire [16:0] cv_raddr, fc_raddr, cv_waddr;
    /* verilator lint_on UNUSEDSIGNAL */
    wire        cv_we;
    wire [7:0]  cv_wdata;
    wire [ABITS-1:0] raddr = is_conv ? cv_raddr[ABITS-1:0] : fc_raddr[ABITS-1:0];
    // Mỗi bộ đệm đúng 1 cổng ghi + 1 cổng đọc đồng bộ để Vivado đặt vào BRAM (21/12: bản cũ ghi buf_a từ 2 nhánh
    // if/else-if với 2 địa chỉ khác nhau, Vivado coi là 2 cổng ghi và chuyển sang LUTRAM, vượt 5.000 ô của XC7S25).
    wire             wa_img  = img_we && !busy;
    wire             wa_en   = wa_img || (cv_we && use_b);
    wire [ABITS-1:0] wa_addr = wa_img ? img_addr : cv_waddr[ABITS-1:0];
    wire [7:0]       wa_data = wa_img ? img_data : cv_wdata;
    wire             wb_en   = cv_we && !use_b;
    always @(posedge clk) begin
        if (wa_en) buf_a[wa_addr] <= wa_data;
        qa <= buf_a[raddr];
    end
    always @(posedge clk) begin
        if (wb_en) buf_b[cv_waddr[ABITS-1:0]] <= cv_wdata;
        qb <= buf_b[raddr];
    end
    wire [7:0] rdata = use_b ? qb : qa;

    // ---------------- hai bộ tính ----------------
    reg  [15:0] wbase9;                               // w_base/9 (w_base luôn chia hết cho 9, export.py), tính bằng trừ dần
    reg  [15:0] wrem;
    reg         cv_start, fc_start;
    reg  [15:0] pbase;                                // dòng vật lý đầu tiên của tầng li trong ROM đóng gói
    reg  [15:0] prev_wbase9;                          // w_base/9 của tầng trước (để cộng dồn pbase)
    reg         prev_w8;                              // tầng trước là int8?
    wire        w8 = (f[6][3:0] != 4'd4);             // tầng này int8 (mọi giá trị khác 4 coi là 8)
    wire [15:0] w_addr;                               // địa chỉ TỪ do bộ tính phát ra
    wire [9*WBITS-1:0] w_data;                        // từ 9 trọng số 8 bit đưa vào bộ tính
    wire        cv_done, fc_done;
    wire [15:0] cv_waddr16, fc_waddr16, cv_baddr, fc_baddr;
    wire        fc_lv, fc_lf;
    wire signed [31:0] fc_logit;
    conv_engine #(.PAR(PAR), .WBITS(WBITS), .CMAX(CMAX)) u_conv (
        .clk(clk), .rst_n(rst_n), .start(cv_start), .c_in(f[1][7:0]), .c_out(f[2][7:0]), .size(f[3][7:0]), .pool(f[4][0]),
        .shift(f[5][4:0]), .w_word(wbase9), .b_base(f[8]), .done(cv_done),
        .fin_addr(cv_raddr), .fin_data(rdata), .w_addr(cv_waddr16), .w_data(w_data), .b_addr(cv_baddr), .b_data(b_data),
        .fout_we(cv_we), .fout_addr(cv_waddr), .fout_data(cv_wdata));
    fc_engine #(.WBITS(WBITS)) u_fc (
        .clk(clk), .rst_n(rst_n), .start(fc_start), .n_in(f[1]), .n_out(f[2][7:0]), .w_word(wbase9), .b_base(f[8]),
        .done(fc_done), .x_addr(fc_raddr), .x_data(rdata), .w_addr(fc_waddr16), .w_data(w_data), .b_addr(fc_baddr),
        .b_data(b_data), .logit_valid(fc_lv), .logit_first(fc_lf), .logit(fc_logit));
    assign w_addr = is_conv ? cv_waddr16 : fc_waddr16;

    // ---------------- đổi địa chỉ từ -> dòng vật lý, giải nén int4 ----------------
    wire [15:0] w_off = w_addr - wbase9;
    assign w_addr_a = pbase + (w8 ? {w_off[14:0], 1'b0} : w_off);
    assign w_addr_b = w_addr_a + 16'd1;
    wire [71:0] w72 = {w_q_b, w_q_a};
    genvar gj;
    generate
        for (gj = 0; gj < 9; gj = gj + 1) begin : g_unpack
            wire [3:0] nib = w_q_a[4*gj +: 4];
            assign w_data[8*gj +: 8] = w8 ? w72[8*gj +: 8] : {{4{nib[3]}}, nib};
        end
    endgenerate
    assign b_addr = is_conv ? cv_baddr : fc_baddr;
    assign logit_valid = fc_lv;
    assign logit = fc_logit;

    wire        a_valid;
    wire [3:0]  a_cls;
    wire [31:0] a_margin;
    reg         got;                                  // đã có kết quả của lần chạy này
    argmax_margin #(.N_CLASS(10)) u_arg (.clk(clk), .rst_n(rst_n), .in_valid(fc_lv), .in_first(fc_lf), .logit(fc_logit),
        .out_valid(a_valid), .cls(a_cls), .margin(a_margin));

    // ---------------- điều khiển tầng ----------------
    integer i;
    always @(posedge clk) begin
        if (!rst_n) begin
            st <= S_IDLE; busy <= 1'b0; done <= 1'b0; li <= 0; dk <= 0; desc_addr <= 0;
            dpend <= 1'b0; dpend2 <= 1'b0; dk_d <= 0; dk_d2 <= 0; cv_start <= 1'b0; fc_start <= 1'b0;
            got <= 1'b0; res_cls <= 4'd0; res_margin <= 32'd0; wbase9 <= 16'd0; wrem <= 16'd0;
            pbase <= 16'd0; prev_wbase9 <= 16'd0; prev_w8 <= 1'b0;
            for (i = 0; i < 9; i = i + 1) f[i] <= 16'd0;
        end else begin
            done <= 1'b0; cv_start <= 1'b0; fc_start <= 1'b0;
            dpend2 <= dpend; dk_d2 <= dk_d; dpend <= 1'b0;
            if (dpend2) f[dk_d2] <= desc_data;
            if (a_valid) begin res_cls <= a_cls; res_margin <= a_margin; got <= 1'b1; end
            case (st)
            S_IDLE: if (start) begin busy <= 1'b1; got <= 1'b0; li <= 0; dk <= 0; st <= S_DESC; end

            S_DESC: begin                       // đọc 9 trường của tầng li (dữ liệu về sau 2 chu kỳ)
                if (dk < 4'd9) begin
                    /* verilator lint_off WIDTHTRUNC */
                    desc_addr <= {4'd0, li} * 8'd9 + {4'd0, dk};
                    /* verilator lint_on WIDTHTRUNC */
                    dpend <= 1'b1; dk_d <= dk; dk <= dk + 1;
                end else if (dk < 4'd11) dk <= dk + 1;   // chờ 2 trường cuối về
                else begin wbase9 <= 16'd0; wrem <= f[7]; st <= S_W9; end
            end

            S_W9: begin                         // w_base/9 không cần bộ chia: trừ 9 mỗi chu kỳ (≤ khoảng 4 nghìn chu kỳ/tầng)
                if (wrem >= 16'd9) begin wrem <= wrem - 16'd9; wbase9 <= wbase9 + 16'd1; end
                else begin                      // xong w_base/9: cộng dồn dòng vật lý đầu tầng
                    if (li == 4'd0) pbase <= 16'd0;
                    else pbase <= pbase + (prev_w8 ? {wbase9[14:0] - prev_wbase9[14:0], 1'b0} : wbase9 - prev_wbase9);
                    prev_wbase9 <= wbase9; prev_w8 <= w8;
                    st <= S_RUN;
                end
            end

            S_RUN: begin
                if (is_conv) cv_start <= 1'b1; else fc_start <= 1'b1;
                st <= S_WAIT;
            end

            S_WAIT: if (cv_done || fc_done) st <= S_NEXT;

            S_NEXT: begin
                if (li == n_layers - 1) st <= S_RES;
                else begin li <= li + 1; dk <= 0; st <= S_DESC; end
            end

            S_RES: if (got) begin done <= 1'b1; busy <= 1'b0; st <= S_IDLE; end
            default: st <= S_IDLE;
            endcase
        end
    end
endmodule
