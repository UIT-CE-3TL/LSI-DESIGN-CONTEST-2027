// Testbench money_top (H4, 20/12): giả lập Raspberry Pi làm SPI master (chế độ 0, SCLK 4 MHz) đúng như pi/spi_link.py.
// Với mỗi ảnh kiểm thử: gửi lệnh RUN + 12.288 byte ảnh theo hàng (R, G, B xen kẽ), hỏi STATUS tới khi xong,
// đọc RESULT (lớp, margin, số chu kỳ) và LOGITS (10 logit), so với golden (testvec/imgXX_result.mem, imgXX_fc.mem).
// Chạy (trong class2_money/): bash tb/chay_tb.sh, hoặc riêng bài này:
//   $ verilator --binary --timing -Wno-fatal -Wno-lint -Wno-style --top-module tb_money_top -Mdir tb/build/vtop
//         rtl/*.v tb/tb_money_top.v && tb/build/vtop/Vtb_money_top +n=3
`timescale 1ns / 1ps
module tb_money_top;
    parameter DIR = "model/exports/export_M16_64c_ck5_s2_w4f8/";
    parameter S = 64;
    localparam NB = S * S * 3;
    localparam HALF = 125;                         // nửa chu kỳ SCLK (ns): 4 MHz

    reg clk = 1'b0;
    always #25 clk = ~clk;                         // 20 MHz
    reg sclk = 1'b0, mosi = 1'b0, cs_n = 1'b1;
    wire miso, led_busy, led_done;

    money_top #(.W_PREFIX({DIR, "weights/all_w36"}), .B_FILE({DIR, "weights/all_b.mem"}), .D_FILE({DIR, "layers.mem"})) dut (
        .clk(clk), .spi_sclk(sclk), .spi_mosi(mosi), .spi_cs_n(cs_n), .spi_miso(miso), .led_busy(led_busy), .led_done(led_done));

    reg [7:0]  img [0:65535];
    reg [31:0] lexp [0:15];
    reg [31:0] rexp [0:1];
    reg [8*256-1:0] fname;
    reg [7:0]  rxb [0:63];                          // các byte MISO nhận được trong giao dịch gần nhất
    integer n_img, im, i, p, c, errors, bad, polls;
    reg [31:0] margin, cyc, lg;
    reg [7:0]  cls;

    task xbyte(input [7:0] b, output [7:0] r);      // gửi 1 byte, nhận 1 byte (chế độ 0, bit cao trước)
        integer k;
        begin
            r = 8'd0;
            for (k = 7; k >= 0; k = k - 1) begin
                mosi = b[k];
                #HALF sclk = 1'b1; r[k] = miso;
                #HALF sclk = 1'b0;
            end
        end
    endtask

    task short_cmd(input [7:0] cmd, input integer nbytes);   // giao dịch ngắn: cmd rồi (nbytes-1) byte 0
        integer k;
        reg [7:0] r;
        begin
            cs_n = 1'b0; #(2 * HALF);
            xbyte(cmd, r); rxb[0] = r;
            for (k = 1; k < nbytes; k = k + 1) begin xbyte(8'h00, r); rxb[k] = r; end
            #(2 * HALF) cs_n = 1'b1; #(4 * HALF);
        end
    endtask

    reg [7:0] dummy;
    // 20 MHz, ~129 ms/ảnh. Dừng cả khi một giao dịch bị treo.
    initial begin
        #1;
        if (n_img < 1 || n_img > 20) $fatal(1, "n outside 1..20");
        repeat (n_img) #500000000;
        $fatal(1, "money_top timeout");
    end
    initial begin
        if (!$value$plusargs("n=%d", n_img)) n_img = 3;
        bad = 0;
        #2000;                                       // chờ reset khi bật nguồn
        for (im = 0; im < n_img; im = im + 1) begin
            $sformat(fname, "%0stestvec/img%02d_input.mem", DIR, im);   $readmemh(fname, img);
            $sformat(fname, "%0stestvec/img%02d_fc.mem", DIR, im);      $readmemh(fname, lexp);
            $sformat(fname, "%0stestvec/img%02d_result.mem", DIR, im);  $readmemh(fname, rexp);
            // RUN: ảnh theo hàng, mỗi điểm R, G, B (file input.mem lưu theo kênh, hàng, cột)
            cs_n = 1'b0; #(2 * HALF);
            xbyte(8'h10, dummy);
            for (p = 0; p < S * S; p = p + 1)
                for (c = 0; c < 3; c = c + 1) xbyte(img[c * S * S + p], dummy);
            #(2 * HALF) cs_n = 1'b1; #(4 * HALF);
            // STATUS cho tới khi xong
            polls = 0;
            short_cmd(8'h02, 2);
            if (rxb[1] !== 8'h00) $fatal(1, "RUN did not clear STATUS");
            while (rxb[1] === 8'h00) begin #100000; short_cmd(8'h02, 2); polls = polls + 1; end
            if (rxb[1] !== 8'h01) $fatal(1, "Invalid STATUS");
            // RESULT
            short_cmd(8'h03, 11);
            cls    = rxb[2];
            margin = {rxb[3], rxb[4], rxb[5], rxb[6]};
            cyc    = {rxb[7], rxb[8], rxb[9], rxb[10]};
            errors = 0;
            if (cls !== rexp[0][7:0] || margin !== rexp[1]) begin
                errors = errors + 1;
                $display("  ảnh %0d: lớp %0d margin %0d, mong đợi lớp %0d margin %0d", im, cls, margin, rexp[0], rexp[1]);
            end
            // LOGITS
            short_cmd(8'h04, 42);
            for (i = 0; i < 10; i = i + 1) begin
                lg = {rxb[2 + 4 * i], rxb[3 + 4 * i], rxb[4 + 4 * i], rxb[5 + 4 * i]};
                if (lg !== lexp[i]) begin
                    errors = errors + 1;
                    if (errors <= 3) $display("  ảnh %0d logit %0d: %0d, mong đợi %0d", im, i, $signed(lg), $signed(lexp[i]));
                end
            end
            if (errors == 0) $display("PASS ảnh %0d qua SPI: lớp %0d, margin %0d, 10/10 logit khớp golden, FPGA báo %0d chu kỳ (%0d lần hỏi STATUS)",
                                      im, cls, margin, cyc, polls + 1);
            else begin bad = bad + 1; $display("FAIL ảnh %0d qua SPI", im); end
            if (im == 0) begin
                // Bitstream H4 giữ kết quả trước đến khi nhận đủ ảnh mới.
                // Gửi RUN thiếu dữ liệu. Driver phải từ chối STATUS=1 ngay.
                short_cmd(8'h10, 4);
                short_cmd(8'h02, 2);
                if (rxb[1] !== 8'h01) $fatal(1, "Unexpected H4 STATUS after partial RUN");
                short_cmd(8'h03, 11);
                if ({rxb[2],rxb[3],rxb[4],rxb[5],rxb[6]} !== {cls,margin})
                    $fatal(1, "Unexpected H4 result after partial RUN");
                $display("PASS H4 partial RUN exposes old result: host must reject immediate DONE");
            end
        end
        if (bad == 0) $display("PASS money_top: %0d/%0d ảnh qua SPI khớp golden", n_img, n_img);
        else $fatal(1, "FAIL money_top: %0d/%0d ảnh sai", bad, n_img);
        $finish;
    end
endmodule
