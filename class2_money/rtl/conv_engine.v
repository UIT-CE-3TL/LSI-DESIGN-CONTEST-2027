// conv_engine: chạy MỘT tầng conv 3x3 (+ ReLU + bão hòa uint8, + MaxPool 2x2 nếu có) với PAR làn kênh ra song song.
// Bản H2a (documentation/14 mục 4): ưu tiên ĐÚNG TỪNG BIT với model/chung/golden_int.py; cửa sổ 3x3 đọc tuần tự 9 byte
// (khoảng 10 chu kỳ mỗi cửa sổ). Bản H2b thay phần đọc cửa sổ bằng 9 ngân hàng nhớ (1 chu kỳ mỗi cửa sổ).
//
// Định dạng số (giống golden_int.py):
//   x     : uint8, thang 2^-f_in         (ảnh vào: pixel, f_in = 8)
//   w     : số có dấu WBITS bit, 2^-fw   (9 trọng số của bộ lọc (o, c) ghép thành 1 từ 9*WBITS bit, w[ky*3+kx] ở bit thấp)
//   bias  : int32, thang 2^-(f_in+fw)
//   acc   : int32 = bias + Σ_c Σ_k x·w ;  y = clamp((acc + 2^(shift-1)) >>> shift, 0, 255) ; pool: max 2x2
// Bộ nhớ ngoài (đọc đồng bộ, trễ 1 chu kỳ; cộng thanh ghi địa chỉ của module này = dữ liệu về sau 2 chu kỳ kể từ lúc FSM
// quyết định địa chỉ, nên các cờ "dữ liệu hợp lệ" ld_v / rd_pend đi qua 2 tầng trễ):
//   fin   : feature map vào, byte, địa chỉ c*S*S + h*S + w
//   wrom  : trọng số, từ 9*WBITS bit, địa chỉ w_word + o*c_in + c          (w_word = w_base/9 trong layers.mem)
//   brom  : bias int32, địa chỉ b_base + o
//   fout  : feature map ra, byte, địa chỉ o*So*So + h*So + w (So = S/2 nếu pool, = S nếu không)
// Thứ tự tính: nhóm PAR kênh ra -> (nạp trọng số + bias của nhóm) -> từng điểm ra (nếu pool: 4 điểm của ô 2x2) -> từng kênh vào.
// Địa chỉ tính bằng BỘ ĐẾM và phép cộng, không dùng phép nhân (13/12, H3): bản đầu dùng c*S*S, h*S, o*So*So... tốn 7 DSP48 chỉ để
// tính địa chỉ, làm cả lõi vượt 80 DSP của XC7S25. S*S tính bằng cộng dồn S lần lúc bắt đầu tầng (≤ 96 chu kỳ).
module conv_engine #(
    parameter PAR   = 8,        // số làn = số kênh ra tính song song
    parameter WBITS = 8,
    parameter CMAX  = 64        // số kênh vào lớn nhất (độ sâu RAM trọng số mỗi làn)
) (
    input  wire                   clk,
    input  wire                   rst_n,
    input  wire                   start,          // xung 1 chu kỳ: bắt đầu tầng (tham số phải giữ nguyên tới khi done)
    input  wire [7:0]             c_in,
    input  wire [7:0]             c_out,
    input  wire [7:0]             size,           // cạnh S của feature map vào
    input  wire                   pool,
    input  wire [4:0]             shift,
    input  wire [15:0]            w_word,
    input  wire [15:0]            b_base,
    output reg                    done,           // xung 1 chu kỳ khi ghi xong điểm ra cuối
    // bộ nhớ
    output reg  [16:0]            fin_addr,
    input  wire [7:0]             fin_data,
    output reg  [15:0]            w_addr,
    input  wire [9*WBITS-1:0]     w_data,
    output reg  [15:0]            b_addr,
    input  wire signed [31:0]     b_data,
    output reg                    fout_we,
    output reg  [16:0]            fout_addr,
    output reg  [7:0]             fout_data
);
    // ---------------- trạng thái ----------------
    localparam S_IDLE = 4'd0, S_SQ = 4'd6, S_LOADW = 4'd1, S_PIX = 4'd2, S_FETCH = 4'd3, S_MAC = 4'd4, S_DRAIN = 4'd5,
               S_WRITE = 4'd7, S_NEXT = 4'd8;
    reg [3:0] st;

    reg [7:0]  og;              // chỉ số nhóm kênh ra (kênh ra đầu nhóm = og*PAR)
    reg [7:0]  cc;              // kênh vào đang tính
    reg [7:0]  ph, pw;          // điểm ra (sau pool nếu pool)
    reg [1:0]  sub;             // điểm con trong ô 2x2 (chỉ dùng khi pool)
    reg [3:0]  k;               // bước đọc cửa sổ 0..9
    reg [3:0]  ld_p;            // làn đang nạp trọng số
    reg [7:0]  ld_c;            // kênh đang nạp
    reg        ld_v, ld_v2;     // ld_v2 = 1: dữ liệu ROM về ở chu kỳ này là của (ld_p_d2, ld_c_d2)
    reg [3:0]  ld_p_d, ld_p_d2;
    reg [7:0]  ld_c_d, ld_c_d2;
    reg [3:0]  wr_p;            // làn đang ghi ra
    reg [2:0]  drain;
    // ---- các thanh ghi địa chỉ (thay cho phép nhân) ----
    reg [16:0] ss;              // S*S (diện tích một kênh vào)
    reg [7:0]  sq_n;            // bộ đếm khi cộng dồn S*S
    reg [16:0] wcnt;            // địa chỉ từ trọng số kế tiếp khi nạp (tăng liên tục qua các nhóm)
    reg [16:0] cbase;           // cc*S*S
    reg [16:0] rowa;            // (pool ? 2*ph : ph) * S  (hàng trên của ô 2x2, hoặc hàng ph)
    reg [16:0] prow;            // ph * So
    reg [16:0] gbase;           // obase * So*So (kênh ra đầu nhóm)
    reg [16:0] lbase;           // o_wr * So*So khi ghi từng làn

    wire [7:0] s_out = pool ? {1'b0, size[7:1]} : size;
    wire [15:0] obase = og * PAR;                          // kênh ra đầu nhóm
    wire [15:0] o_ld  = obase + {12'd0, ld_p_d2};          // kênh ra của trọng số đang về
    wire [15:0] o_rq  = obase + {12'd0, ld_p};             // kênh ra của trọng số đang xin
    wire [16:0] so2   = pool ? {2'b0, ss[16:2]} : ss;      // So*So (S chẵn khi pool)
    wire [16:0] sz17  = {9'd0, size};
    wire [15:0] o_wr  = obase + {12'd0, wr_p};             // kênh ra đang ghi
    wire [7:0] h_cur = pool ? {ph[6:0], 1'b0} + {7'd0, sub[1]} : ph;
    wire [7:0] w_cur = pool ? {pw[6:0], 1'b0} + {7'd0, sub[0]} : pw;

    // ---------------- RAM trọng số + bias của từng làn ----------------
    reg [9*WBITS-1:0] wram [0:PAR*CMAX-1];
    reg signed [31:0] bias_r [0:PAR-1];
    reg [9*WBITS-1:0] wsel [0:PAR-1];       // trọng số kênh cc của từng làn (đọc trước 1 chu kỳ)

    // ---------------- cửa sổ 3x3 ----------------
    reg [7:0]  win [0:8];
    reg        rd_v, rd_v2;     // byte về là điểm TRONG ảnh (ngoài ảnh thì thay bằng 0)
    reg [3:0]  rd_k, rd_k2;     // vị trí của byte đó trong cửa sổ
    reg        rd_pend, rd_pend2;  // rd_pend2 = 1: byte về ở chu kỳ này
    wire [1:0]  ky = (k >= 4'd6) ? 2'd2 : ((k >= 4'd3) ? 2'd1 : 2'd0);          // hàng trong cửa sổ (k = ky*3 + kx)
    wire [1:0]  kx = (k == 4'd0 || k == 4'd3 || k == 4'd6) ? 2'd0 : ((k == 4'd1 || k == 4'd4 || k == 4'd7) ? 2'd1 : 2'd2);
    wire signed [9:0] hh = $signed({2'b0, h_cur}) + $signed({8'd0, ky}) - 10'sd1;
    wire signed [9:0] ww = $signed({2'b0, w_cur}) + $signed({8'd0, kx}) - 10'sd1;
    wire [16:0] kyS = (ky == 2'd2) ? {sz17[15:0], 1'b0} : ((ky == 2'd1) ? sz17 : 17'd0);   // ky*S
    wire        in_img = (hh >= 0) && (hh < $signed({2'b0, size})) && (ww >= 0) && (ww < $signed({2'b0, size}));

    // ---------------- các làn ----------------
    reg               mac_v, mac_first, mac_last;
    wire [71:0]       xwin = {win[8], win[7], win[6], win[5], win[4], win[3], win[2], win[1], win[0]};
    wire [PAR-1:0]    acc_v;
    wire signed [31:0] acc [0:PAR-1];
    /* verilator lint_off UNUSEDSIGNAL */
    wire [PAR-1:0]    rq_v;                 // mọi làn cùng nhịp: chỉ dùng rq_v[0]
    /* verilator lint_on UNUSEDSIGNAL */
    wire [7:0]        rq_y [0:PAR-1];
    reg  [7:0]        ymax [0:PAR-1];
    genvar g;
    generate
        for (g = 0; g < PAR; g = g + 1) begin : lane
            mac9 #(.WBITS(WBITS)) u_mac (.clk(clk), .rst_n(rst_n), .in_valid(mac_v), .in_first(mac_first),
                .in_last(mac_last), .x(xwin), .w(wsel[g]), .bias(bias_r[g]), .out_valid(acc_v[g]), .acc_out(acc[g]));
            requant u_rq (.clk(clk), .rst_n(rst_n), .in_valid(acc_v[g]), .acc(acc[g]), .shift(shift),
                .out_valid(rq_v[g]), .y(rq_y[g]));
        end
    endgenerate

    integer i;
    always @(posedge clk) begin
        if (!rst_n) begin
            st <= S_IDLE; done <= 1'b0; fout_we <= 1'b0; mac_v <= 1'b0; ld_v <= 1'b0; rd_pend <= 1'b0;
            og <= 0; cc <= 0; ph <= 0; pw <= 0; sub <= 0; k <= 0; ld_p <= 0; ld_c <= 0; wr_p <= 0; drain <= 0;
            fin_addr <= 0; w_addr <= 0; b_addr <= 0; fout_addr <= 0; fout_data <= 0; rd_v <= 1'b0; rd_k <= 0;
            ld_p_d <= 0; ld_c_d <= 0; mac_first <= 1'b0; mac_last <= 1'b0;
            ld_v2 <= 1'b0; ld_p_d2 <= 0; ld_c_d2 <= 0; rd_pend2 <= 1'b0; rd_v2 <= 1'b0; rd_k2 <= 0;
            ss <= 0; sq_n <= 0; wcnt <= 0; cbase <= 0; rowa <= 0; prow <= 0; gbase <= 0; lbase <= 0;
            for (i = 0; i < PAR; i = i + 1) begin bias_r[i] <= 0; ymax[i] <= 0; wsel[i] <= 0; end
        end else begin
            done <= 1'b0; fout_we <= 1'b0; mac_v <= 1'b0;
            // dữ liệu ROM trọng số / bias về (trễ 1 chu kỳ)
            ld_v2 <= ld_v; ld_p_d2 <= ld_p_d; ld_c_d2 <= ld_c_d;
            if (ld_v2) begin
                wram[ld_p_d2 * CMAX + ld_c_d2] <= (o_ld < {8'd0, c_out}) ? w_data : {9*WBITS{1'b0}};
                /* verilator lint_off WIDTHTRUNC */
                if (ld_c_d2 == 0) bias_r[ld_p_d2] <= (o_ld < {8'd0, c_out}) ? b_data : 32'sd0;
                /* verilator lint_on WIDTHTRUNC */
            end
            ld_v <= 1'b0;
            // byte feature map về (2 chu kỳ sau khi FSM chọn địa chỉ)
            rd_pend2 <= rd_pend; rd_v2 <= rd_v; rd_k2 <= rd_k;
            if (rd_pend2) win[rd_k2] <= rd_v2 ? fin_data : 8'd0;
            rd_pend <= 1'b0;
            // kết quả requant về: lấy max (pool) hoặc giữ nguyên
            if (rq_v[0])
                for (i = 0; i < PAR; i = i + 1)
                    ymax[i] <= (!pool || sub == 2'd0 || rq_y[i] > ymax[i]) ? rq_y[i] : ymax[i];

            case (st)
            S_IDLE: if (start) begin
                og <= 0; ld_p <= 0; ld_c <= 0; ss <= 0; sq_n <= 0; st <= S_SQ;
                wcnt <= {1'b0, w_word}; gbase <= 0;
            end

            S_SQ: begin                          // ss = S*S bằng cộng dồn
                if (sq_n == size) st <= S_LOADW;
                else begin ss <= ss + sz17; sq_n <= sq_n + 1; end
            end

            S_LOADW: begin                       // nạp c_in × PAR bộ lọc của nhóm og
                w_addr <= wcnt[15:0]; wcnt <= wcnt + 1;          // = w_word + o_rq*c_in + ld_c (liên tục)
                b_addr <= b_base + o_rq;
                ld_v <= 1'b1; ld_p_d <= ld_p; ld_c_d <= ld_c;
                if (ld_c == c_in - 1) begin
                    ld_c <= 0;
                    if (ld_p == PAR - 1) begin
                        ld_p <= 0; ph <= 0; pw <= 0; sub <= 0; cc <= 0; cbase <= 0; rowa <= 0; prow <= 0; st <= S_PIX;
                    end
                    else ld_p <= ld_p + 1;
                end else ld_c <= ld_c + 1;
            end

            S_PIX: begin                         // chuẩn bị một kênh vào của điểm đang tính
                for (i = 0; i < PAR; i = i + 1) wsel[i] <= wram[i * CMAX + {24'd0, cc}];
                k <= 0; st <= S_FETCH;
            end

            S_FETCH: begin                       // phát 9 địa chỉ, byte về chu kỳ sau
                if (k < 4'd9) begin
                    // = cc*S*S + hh*S + ww, với hh*S = rowa + (sub[1] ? S : 0) + ky*S - S (chỉ phép cộng)
                    fin_addr <= in_img ? (cbase + rowa + ((pool && sub[1]) ? sz17 : 17'd0) + kyS + {9'd0, ww[7:0]} - sz17)
                                       : cbase;
                    rd_pend <= 1'b1; rd_v <= in_img; rd_k <= k;
                    k <= k + 1;
                end else if (k == 4'd9) k <= 4'd10;   // chờ byte cuối (phát ở k = 8) về
                else st <= S_MAC;                     // k = 10: byte cuối đã ghi vào win
            end

            S_MAC: begin                         // một nhịp cho PAR làn
                mac_v <= 1'b1; mac_first <= (cc == 0); mac_last <= (cc == c_in - 1);
                if (cc == c_in - 1) begin cc <= 0; cbase <= 0; drain <= 0; st <= S_DRAIN; end
                else begin cc <= cc + 1; cbase <= cbase + ss; st <= S_PIX; end
            end

            S_DRAIN: begin                       // chờ mac9 (2) + requant (1) + cập nhật max (1)
                drain <= drain + 1;
                if (drain == 3'd4) begin
                    if (pool && sub != 2'd3) begin sub <= sub + 1; st <= S_PIX; end
                    else begin wr_p <= 0; lbase <= gbase; st <= S_WRITE; end
                end
            end

            S_WRITE: begin                       // ghi PAR kênh ra của điểm (ph, pw)
                if (o_wr < {8'd0, c_out}) begin
                    fout_we <= 1'b1;
                    fout_addr <= lbase + prow + {9'd0, pw};      // = o_wr*So*So + ph*So + pw
                    /* verilator lint_off WIDTHTRUNC */
                    fout_data <= ymax[wr_p];
                    /* verilator lint_on WIDTHTRUNC */
                end
                lbase <= lbase + so2;
                if (wr_p == PAR - 1) st <= S_NEXT; else wr_p <= wr_p + 1;
            end

            S_NEXT: begin                        // điểm kế tiếp / nhóm kênh ra kế tiếp
                sub <= 0;
                if (pw == s_out - 1) begin
                    pw <= 0;
                    if (ph == s_out - 1) begin
                        ph <= 0;
                        if (({1'b0, og} + 1) * PAR >= c_out) begin done <= 1'b1; st <= S_IDLE; end
                        else begin
                            og <= og + 1; ld_p <= 0; ld_c <= 0; st <= S_LOADW;
                            gbase <= gbase + so2 * PAR;                // + PAR*So*So (nhân hằng lũy thừa 2 = dịch bit)
                        end
                    end else begin
                        ph <= ph + 1; st <= S_PIX;
                        rowa <= rowa + (pool ? {sz17[15:0], 1'b0} : sz17);
                        prow <= prow + {9'd0, s_out};
                    end
                end else begin pw <= pw + 1; st <= S_PIX; end
            end
            default: st <= S_IDLE;
            endcase
        end
    end
endmodule
