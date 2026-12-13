// fc_engine: tầng Linear cuối (logit) – MỘT bộ nhân, mỗi chu kỳ một tích x[i]·W[k][i], tính lần lượt từng logit.
// Bản H3 (documentation/14 mục 4). Tầng fc chỉ có 10 × 1024 phép nhân (E8, M16), khoảng 10,3 nghìn chu kỳ – rất nhỏ so với
// khoảng 1 triệu chu kỳ của các tầng conv – nên dùng 1 bộ nhân (1 DSP48) thay vì một làn mac9 (9 DSP48): cả lõi phải vừa 80 DSP.
//
// Định dạng số (giống golden_int.py, tầng fc):
//   x      : uint8; vector trải phẳng (kênh, hàng, cột), địa chỉ i = c*S*S + h*S + w (đúng thứ tự conv_engine ghi ra)
//   w      : số có dấu WBITS bit; ROM từ 9*WBITS bit, w[j] (j = 0..8) ở bit WBITS*j. Hàng W[k] chiếm NCH = ceil(n_in/9) từ liên tiếp
//            (export.py đệm 0 mỗi hàng cho đủ bội số của 9), các hàng nối tiếp nhau -> địa chỉ từ chỉ cần TĂNG DẦN từ w_word.
//   bias   : int32
//   logit  : int32 = bias[k] + Σ_i x[i]·W[k][i]   (không ReLU, không dịch; tràn số quấn vòng như int32 của golden)
// Bộ nhớ ngoài đọc đồng bộ trễ 1 chu kỳ; cộng thanh ghi địa chỉ ở đây -> dữ liệu về 2 chu kỳ sau khi FSM chọn địa chỉ.
// Đầu ra: logit_valid một chu kỳ cho mỗi logit, k = 0..n_out-1; logit_first = 1 ở k = 0 (nối thẳng vào argmax_margin).
module fc_engine #(
    parameter WBITS = 8
) (
    input  wire                   clk,
    input  wire                   rst_n,
    input  wire                   start,          // xung 1 chu kỳ; tham số giữ nguyên tới khi done
    input  wire [15:0]            n_in,           // số đầu vào (ví dụ 1024)
    input  wire [7:0]             n_out,          // số logit (10)
    input  wire [15:0]            w_word,         // w_base/9
    input  wire [15:0]            b_base,
    output reg                    done,
    output reg  [16:0]            x_addr,
    input  wire [7:0]             x_data,
    output reg  [15:0]            w_addr,
    input  wire [9*WBITS-1:0]     w_data,
    output reg  [15:0]            b_addr,
    input  wire signed [31:0]     b_data,
    output reg                    logit_valid,
    output reg                    logit_first,
    output reg  signed [31:0]     logit
);
    localparam S_IDLE = 2'd0, S_ISSUE = 2'd1, S_WAIT = 2'd2, S_NEXT = 2'd3;
    reg [1:0]  st;
    reg [7:0]  o;               // logit đang tính
    reg [16:0] j9;              // 9*j: chỉ số đầu vào đầu tiên của từ trọng số đang đọc
    reg [3:0]  k;               // vị trí trong từ (0..8)
    reg [15:0] wcnt;            // địa chỉ từ trọng số kế tiếp (tăng liên tục qua mọi hàng)
    reg [2:0]  wt;

    wire [16:0] xi    = j9 + {13'd0, k};
    wire        x_in  = (xi < {1'b0, n_in});            // phần đệm cuối hàng -> x = 0
    wire        lastw = (j9 + 17'd9 >= {1'b0, n_in});    // từ cuối của hàng

    // ---- đường dữ liệu: các cờ đi qua 2 tầng trễ cùng dữ liệu bộ nhớ ----
    reg        v1, v2;          // có một tích về ở chu kỳ này (v2)
    reg        in1, in2;        // phần tử thật (không phải đệm)
    reg [3:0]  k1, k2;
    reg        f1, f2;          // phần tử đầu của hàng (lấy bias)
    reg        l1, l2;          // phần tử cuối của hàng
    reg        nw1, nw2;        // từ trọng số mới về ở chu kỳ này
    reg [9*WBITS-1:0] wcur;
    reg signed [31:0] acc;

    wire [9*WBITS-1:0] wnow = nw2 ? w_data : wcur;
    wire signed [WBITS-1:0] wk = wnow[WBITS*k2 +: WBITS];
    wire signed [WBITS+8:0] prod = $signed({1'b0, (in2 ? x_data : 8'd0)}) * wk;     // uint8 × int (WBITS+9 bit)
    wire signed [31:0] prod32 = {{(32-WBITS-9){prod[WBITS+8]}}, prod};
    wire signed [31:0] acc_n  = (f2 ? b_data : acc) + prod32;

    always @(posedge clk) begin
        if (!rst_n) begin
            st <= S_IDLE; done <= 1'b0; o <= 0; j9 <= 0; k <= 0; wcnt <= 0; wt <= 0;
            x_addr <= 0; w_addr <= 0; b_addr <= 0;
            v1 <= 1'b0; v2 <= 1'b0; in1 <= 1'b0; in2 <= 1'b0; k1 <= 0; k2 <= 0; f1 <= 1'b0; f2 <= 1'b0;
            l1 <= 1'b0; l2 <= 1'b0; nw1 <= 1'b0; nw2 <= 1'b0; wcur <= 0; acc <= 0;
            logit_valid <= 1'b0; logit_first <= 1'b0; logit <= 0;
        end else begin
            done <= 1'b0; logit_valid <= 1'b0;
            // tầng trễ 2 -> cộng dồn
            v2 <= v1; in2 <= in1; k2 <= k1; f2 <= f1; l2 <= l1; nw2 <= nw1;
            v1 <= 1'b0; nw1 <= 1'b0; f1 <= 1'b0; l1 <= 1'b0;
            if (nw2) wcur <= w_data;
            if (v2) begin
                acc <= acc_n;
                if (l2) begin logit_valid <= 1'b1; logit_first <= (o == 0); logit <= acc_n; end
            end

            case (st)
            S_IDLE: if (start) begin o <= 0; j9 <= 0; k <= 0; wcnt <= w_word; st <= S_ISSUE; end

            S_ISSUE: begin                        // mỗi chu kỳ một phần tử (x[j9+k], W[o][j9+k])
                x_addr <= x_in ? xi : 17'd0;
                v1 <= 1'b1; in1 <= x_in; k1 <= k;
                f1 <= (j9 == 0) && (k == 0);
                l1 <= lastw && (k == 4'd8);
                if (k == 4'd0) begin
                    w_addr <= wcnt; wcnt <= wcnt + 1; nw1 <= 1'b1;
                    if (j9 == 0) b_addr <= b_base + {8'd0, o};
                end
                if (k == 4'd8) begin
                    k <= 0;
                    if (lastw) begin j9 <= 0; wt <= 0; st <= S_WAIT; end
                    else j9 <= j9 + 17'd9;
                end else k <= k + 1;
            end

            S_WAIT: begin                         // chờ phần tử cuối đi hết 2 tầng trễ và logit ra
                wt <= wt + 1;
                if (wt == 3'd3) st <= S_NEXT;
            end

            S_NEXT: begin
                if (o == n_out - 1) begin done <= 1'b1; st <= S_IDLE; end
                else begin o <= o + 1; st <= S_ISSUE; end
            end
            endcase
        end
    end
endmodule
