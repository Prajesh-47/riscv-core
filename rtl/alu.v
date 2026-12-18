module alu (
    input [31:0] a,
    input [31:0] b,
    input [3:0] op,
    output reg [31:0] result
);
    always @(*) begin
        case (op)
            4'b0000: result = a + b; // Addition
            4'b0001: result = a - b; // Subtraction
            4'b0010: result = a << b[4:0]; // Logical left shift
            4'b0011: result = $signed(a) < $signed(b); // Signed Less Than
            4'b0100: result = a<b; // Unsigned Less Than
            4'b0101: result = a ^ b; // Bitwise XOR
            4'b0110: result = a >> b[4:0]; // Logical right shift
            4'b0111: result = $signed(a) >>> $signed(b[4:0]); // Arithmetic Shift Right
            4'b1000: result = a & b; // Bitwise AND
            4'b1001: result = a | b; // Bitwise OR
            default: result = 32'b0; // Default case
        endcase
    end
endmodule