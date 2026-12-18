`timescale 1ns / 1ps
module alu_tb;
reg [31:0] a;
reg [31:0] b;
reg [3:0] op;
wire [31:0] result;
alu dut (
    .a(a),
    .b(b),
    .op(op),
    .result(result)
);
initial begin
    $dumpfile("dump.vcd");
    $dumpvars(0, alu_tb);
    // Test Addition
    a = 32'd5; b = 32'd3; op = 4'b0000; #10;
    $finish;
end    
endmodule