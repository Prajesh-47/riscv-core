module regfile(
    input wire clk,
    input wire rst,
    input wire [4:0] rs1_addr, //register source address 1
    input wire [4:0] rs2_addr, //register source address 2
    input wire we, // write enable
    input wire [4:0] rd_addr, //register destination address
    input wire [31:0] rd_data, //data to be written to destination register
    output wire [31:0] rs1_data, //data read from source register
    output wire [31:0] rs2_data //data read from source register
);
// Note:- to self
// design choice here is read first then write, so that 
//if the same register is read and written in the same clock cycle, 
//the read data will be the old value before the write occurs. In case we need to implement write through , small changes are to be made 
reg [31:0] registers [31:0]; // 32 registers of 32 bits each and register 0 is hardwired to 0

// initialize registers to zero
integer i;
initial begin
    for (i = 0; i < 32; i = i + 1) begin
        registers[i] = 32'b0;
    end
end

always@(posedge clk) begin
    if (rst) begin
        // Reset all registers to zero
        for (i = 0; i < 32; i = i + 1) begin
            registers[i] <= 32'b0;
        end
    end else if (we && rd_addr != 5'b00000) begin
        // Write data to the destination register if write enable is high and destination register is not x0
        registers[rd_addr] <= rd_data;
    end
end
assign rs1_data = (rs1_addr == 5'b00000) ? 32'b0 : registers[rs1_addr]; // Read data from source register 1, return 0 if x0
assign rs2_data = (rs2_addr == 5'b00000) ? 32'b0 : registers[rs2_addr]; // Read data from source register 2, return
endmodule