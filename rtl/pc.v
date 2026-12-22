module pc(
    input wire clk,
    input wire rst,
    input wire [31:0] next_pc,
    output reg [31:0] pc_out
);
always@(posedge clk) begin
    if (rst) begin
        pc_out <= 32'b0; // Reset PC to 0 on reset
    end else begin
        pc_out <= next_pc; // Update PC with next_pc on clock edge
    end
end
endmodule