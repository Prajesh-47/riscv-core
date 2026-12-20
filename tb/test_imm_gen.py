import cocotb
from cocotb.triggers import Timer

VECTORS = [
    (0x00500093, 0x00000005, "addi 5"),
    (0xFFF00093, 0xFFFFFFFF, "addi -1"),
    (0x0020A423, 0x00000008, "sw 8"),
    (0xFE000EE3, 0xFFFFFFFC, "beq -4"),
    (0x123450B7, 0x12345000, "lui"),
    (0xFFDFF06F, 0xFFFFFFFC, "jal -4"),
]

@cocotb.test()
async def directed(dut):
    for inst, expected, name in VECTORS:
        dut.instruction.value = inst
        await Timer(1, unit="ns")
        got = int(dut.imm.value)
        assert got == expected, f"{name}: got {got:#010x}, expected {expected:#010x}"