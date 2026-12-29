// SPI mode 0, clock lõi 20 MHz. Chạy bằng Icarus với -g2012.
// S=4 cho test nhanh. Dùng -Ptb_spi_slave.S=64 để thử toàn bộ ảnh M16.
`timescale 1ns/1ps
module tb_spi_slave #(parameter integer S = 4);
    localparam integer PIX = S*S, NB = PIX*3;
    reg clk=0, rst_n=0, sclk=0, mosi=0, cs_n=1, done_flag=0;
    wire miso, miso_oe, img_we, start;
    wire [14:0] img_addr;
    wire [7:0] img_data;
    wire [3:0] logit_sel;
    reg [31:0] logit_q;
    always #25 clk = ~clk;
    always @(posedge clk) logit_q <= 32'h8000ff00 + logit_sel;
    spi_slave #(.S(S), .LOG2SS($clog2(PIX))) dut (
        .clk(clk), .rst_n(rst_n), .sclk(sclk), .mosi(mosi), .cs_n(cs_n),
        .miso(miso), .miso_oe(miso_oe), .img_we(img_we), .img_addr(img_addr),
        .img_data(img_data), .start(start), .done_flag(done_flag), .res_cls(4'd9),
        .res_margin(32'hfedc1234), .res_cycles(32'h00123456),
        .logit_sel(logit_sel), .logit_q(logit_q));

    integer half_ns=125, writes=0, starts=0, seed=0, phase_offset=0;
    reg [7:0] rx [0:41];
    reg [7:0] dummy;
    integer i;
    // So sánh từng lần ghi RGB xen kẽ với địa chỉ bộ nhớ CHW.
    always @(negedge clk) if (rst_n) begin
        if (img_we) begin
            if (writes >= NB || img_addr !== (writes%3)*PIX + writes/3 ||
                img_data !== ((writes+seed) & 255))
                $fatal(1, "bad write %0d: addr=%0d data=%h", writes,img_addr,img_data);
            writes = writes+1;
        end
        if (start) begin
            if (!img_we || writes != NB || starts != 0) $fatal(1, "bad start");
            starts = starts+1;
        end
    end

    task select_spi;
        begin
            @(negedge clk); #1; #(phase_offset);
            writes=0; starts=0; cs_n=0; #(2*half_ns);
            if (miso_oe !== 1) $fatal(1,"MISO not driven");
        end
    endtask
    task deselect_spi;
        begin
            #(2*half_ns); cs_n=1; #(4*half_ns);
            if (miso_oe !== 0) $fatal(1,"MISO not released");
        end
    endtask
    task xfer(input [7:0] b, output [7:0] r);
        integer k;
        begin
            for (k=7;k>=0;k=k-1) begin
                mosi=b[k]; #(half_ns); sclk=1; r[k]=miso; #(half_ns); sclk=0;
            end
        end
    endtask
    task send_image(input integer n);
        integer j;
        begin
            seed=(seed+37)%256;
            select_spi;
            xfer(8'h10,dummy);
            for (j=0;j<n;j=j+1) xfer(j+seed,dummy);
            deselect_spi;
            if (writes != (n>NB ? NB : n) || starts != (n>=NB ? 1 : 0))
                $fatal(1,"n=%0d writes=%0d starts=%0d",n,writes,starts);
        end
    endtask
    task command(input [7:0] cmd, input integer n);
        integer j;
        begin
            select_spi;
            xfer(cmd,dummy);
            for (j=1;j<n;j=j+1) xfer(0,rx[j]);
            deselect_spi;
            if (writes || starts) $fatal(1,"non-RUN caused a write/start");
        end
    endtask
    task check_read;
        integer j;
        begin
            command(8'h02,2);
            if (rx[1] !== {7'd0,done_flag}) $fatal(1,"STATUS");
            command(8'h03,11);
            if ({rx[2],rx[3],rx[4],rx[5],rx[6],rx[7],rx[8],rx[9],rx[10]}
                !== 72'h09_fedc1234_00123456) $fatal(1,"RESULT");
            command(8'h04,42);
            for (j=2;j<42;j=j+4)
                if ({rx[j],rx[j+1],rx[j+2],rx[j+3]} !== 32'h8000ff00+(j-2)/4)
                    $fatal(1,"LOGITS byte %0d",j);
        end
    endtask

    initial #2000000000 $fatal(1,"timeout");
    initial begin
        if ($test$plusargs("vcd")) begin
            $dumpfile("spi_slave.vcd"); $dumpvars(0,tb_spi_slave);
        end
        #300; rst_n=1; done_flag=1;
        half_ns=500; send_image(NB); check_read; $display("PASS TC01 1 MHz");
        half_ns=250; send_image(NB); check_read; $display("PASS TC02 2 MHz");
        half_ns=125; send_image(NB); check_read; $display("PASS TC03 4 MHz");
        select_spi; xfer(8'h10,dummy);
        repeat(5) begin #125 sclk=1; #125 sclk=0; end
        deselect_spi;
        if (writes || starts) $fatal(1,"partial byte");
        send_image(NB); $display("PASS TC04 aborted byte + recovery");
        send_image(NB-1); send_image(NB+1); $display("PASS TC05 short/long");
        command(8'hff,12);
        for (i=1;i<12;i=i+1) if (rx[i] !== 0) $fatal(1,"unknown command");
        $display("PASS TC06 unknown command");
        send_image(NB); send_image(NB); $display("PASS TC07 consecutive frames");
        select_spi; xfer(8'h10,dummy); xfer(seed,dummy);
        #250; rst_n=0; #250;
        if ({miso_oe,img_we,start} !== 3'b000) $fatal(1,"reset");
        cs_n=1; #250; rst_n=1; send_image(NB); $display("PASS TC08 reset + recovery");
        done_flag=0; check_read; // H4: dữ liệu vẫn có trên MISO, bên Pi phải bỏ qua.
        $display("PASS TC09 early read, STATUS=0");
        done_flag=1;
        for (i=0;i<5;i=i+1) begin phase_offset=10*i; send_image(NB); check_read; end
        $display("PASS TC10 five phase offsets, S=%0d",S);
        $finish;
    end
endmodule
