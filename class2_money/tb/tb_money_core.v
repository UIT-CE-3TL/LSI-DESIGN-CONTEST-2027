// Testbench money_core (H3): chạy CẢ MẠNG cho N_IMG ảnh kiểm thử của một thư mục export, so 10 logit và (lớp, margin)
// với golden số nguyên (model/chung/golden_int.py qua export.py).
// Chạy (trong class2_money/):
//   iverilog -g2001 -o sim rtl/mac9.v rtl/requant.v rtl/argmax_margin.v rtl/conv_engine.v rtl/fc_engine.v rtl/money_core.v \
//            tb/tb_money_core.v && vvp sim +dir=model/exports/export_M16_64c_ck5_s2_w4f8/ +n=2
// Đọc: layers.mem, weights/all_w36.mem (ROM đóng gói 36 bit, 2 cổng), weights/all_b.mem, testvec/imgXX_input.mem, _fc.mem (10 logit), _result.mem (lớp, margin).
`timescale 1ns / 1ps
module tb_money_core;
    parameter PAR = 8, WBITS = 8, ABITS = 15;
    reg clk = 1'b0, rst_n = 1'b0, start = 1'b0;
    always #5 clk = ~clk;

    reg [15:0] desc [0:255];
    reg [35:0] wmem36 [0:65535];
    reg [31:0] bmem [0:4095];
    reg [7:0]  img [0:65535];
    reg [31:0] lexp [0:15];
    reg [31:0] rexp [0:1];
    reg [8*256-1:0] dir, fname;

    reg              img_we = 1'b0;
    reg [ABITS-1:0]  img_addr = 0;
    reg [7:0]        img_data = 0;
    wire [7:0]       desc_addr;
    reg  [15:0]      desc_q;
    wire [15:0]      w_addr_a, w_addr_b, b_addr;
    reg  [35:0]      w_qa, w_qb;
    reg  signed [31:0] b_q;
    wire busy, done, logit_valid;
    wire [3:0]  res_cls;
    wire [31:0] res_margin;
    wire signed [31:0] logit;

    integer n_img, n_layers, n_in, im, i, errors, bad_img, cycles, total_cycles;

    money_core #(.PAR(PAR), .WBITS(WBITS), .CMAX(64), .ABITS(ABITS)) dut (
        .clk(clk), .rst_n(rst_n), .img_we(img_we), .img_addr(img_addr), .img_data(img_data),
        .start(start), .n_layers(n_layers[3:0]), .busy(busy), .done(done), .res_cls(res_cls), .res_margin(res_margin),
        .logit_valid(logit_valid), .logit(logit),
        .desc_addr(desc_addr), .desc_data(desc_q), .w_addr_a(w_addr_a), .w_addr_b(w_addr_b), .w_q_a(w_qa), .w_q_b(w_qb), .b_addr(b_addr), .b_data(b_q));

    always @(posedge clk) begin                          // ROM đọc đồng bộ, trễ 1 chu kỳ (ROM trọng số 2 cổng)
        desc_q <= desc[desc_addr];
        w_qa <= wmem36[w_addr_a];
        w_qb <= wmem36[w_addr_b];
        b_q <= bmem[b_addr];
    end

    // gom logit ra để so
    reg [31:0] lgot [0:15];
    integer nl;
    always @(posedge clk) if (logit_valid) begin lgot[nl] <= logit; nl <= nl + 1; end

    initial begin
        if (!$value$plusargs("dir=%s", dir)) dir = "model/exports/export_M16_64c_ck5_s2_w4f8/";
        if (!$value$plusargs("n=%d", n_img)) n_img = 8;
        $sformat(fname, "%0slayers.mem", dir);         $readmemh(fname, desc);
        $sformat(fname, "%0sweights/all_w36.mem", dir); $readmemh(fname, wmem36);
        $sformat(fname, "%0sweights/all_b.mem", dir);  $readmemh(fname, bmem);
        n_layers = 0;                                    // đếm tầng: tầng cuối là tầng type 1 (fc)
        while (desc[n_layers * 9] == 16'd0) n_layers = n_layers + 1;
        n_layers = n_layers + 1;
        n_in = desc[1] * desc[3] * desc[3];               // in_ch × S × S của tầng đầu
        repeat (3) @(posedge clk);
        rst_n <= 1'b1;
        bad_img = 0; total_cycles = 0;
        for (im = 0; im < n_img; im = im + 1) begin
            $sformat(fname, "%0stestvec/img%02d_input.mem", dir, im);   $readmemh(fname, img);
            $sformat(fname, "%0stestvec/img%02d_fc.mem", dir, im);      $readmemh(fname, lexp);
            $sformat(fname, "%0stestvec/img%02d_result.mem", dir, im);  $readmemh(fname, rexp);
            for (i = 0; i < n_in; i = i + 1) begin         // nạp ảnh vào bộ đệm A
                @(posedge clk); img_we <= 1'b1; img_addr <= i[ABITS-1:0]; img_data <= img[i];
            end
            @(posedge clk); img_we <= 1'b0; nl = 0;
            @(posedge clk) start <= 1'b1;
            @(posedge clk) start <= 1'b0;
            cycles = 0;
            while (!done) begin @(posedge clk); cycles = cycles + 1; end
            total_cycles = total_cycles + cycles;
            errors = 0;
            for (i = 0; i < 10; i = i + 1)
                if (lgot[i] !== lexp[i]) begin
                    errors = errors + 1;
                    if (errors <= 3) $display("  ảnh %0d logit %0d: %0d, mong đợi %0d", im, i, $signed(lgot[i]), $signed(lexp[i]));
                end
            if (nl != 10) begin errors = errors + 1; $display("  ảnh %0d: nhận %0d logit (cần 10)", im, nl); end
            if (res_cls !== rexp[0][3:0] || res_margin !== rexp[1]) begin
                errors = errors + 1;
                $display("  ảnh %0d: lớp %0d margin %0d, mong đợi lớp %0d margin %0d", im, res_cls, res_margin, rexp[0], rexp[1]);
            end
            if (errors == 0) $display("PASS ảnh %0d: lớp %0d, margin %0d, 10/10 logit khớp golden, %0d chu kỳ", im, res_cls, res_margin, cycles);
            else begin bad_img = bad_img + 1; $display("FAIL ảnh %0d", im); end
        end
        if (bad_img == 0) $display("PASS money_core: %0d/%0d ảnh khớp golden (cả %0d tầng), trung bình %0d chu kỳ/ảnh",
                                   n_img, n_img, n_layers, total_cycles / n_img);
        else $display("FAIL money_core: %0d/%0d ảnh sai", bad_img, n_img);
        $finish;
    end
endmodule
