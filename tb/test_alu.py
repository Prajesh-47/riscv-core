import random
import cocotb
from cocotb.triggers import Timer

def to_signed(val):
    val &= 0xFFFFFFFF
    return val - 0x100000000 if (val & 0x80000000) else val

def alu_ref(a, b, op):
    a &= 0xFFFFFFFF
    b &= 0xFFFFFFFF
    shamt = b & 0x1F  # Lower 5 bits (b[4:0])

    if op == 0b0000:   # ADD
        return (a + b) & 0xFFFFFFFF
    elif op == 0b0001: # SUB
        return (a - b) & 0xFFFFFFFF
    elif op == 0b0010: # SLL
        return (a << shamt) & 0xFFFFFFFF
    elif op == 0b0011: # SLT (signed)
        return 1 if to_signed(a) < to_signed(b) else 0
    elif op == 0b0100: # SLTU (unsigned)
        return 1 if a < b else 0
    elif op == 0b0101: # XOR
        return a ^ b
    elif op == 0b0110: # SRL
        return (a >> shamt) & 0xFFFFFFFF
    elif op == 0b0111: # SRA
        return (to_signed(a) >> shamt) & 0xFFFFFFFF
    elif op == 0b1000: # AND
        return a & b
    elif op == 0b1001: # OR
        return a | b
    return 0           # default (1010 - 1111)

@cocotb.test()
async def test_alu_edge_and_random(dut):
    """Test ALU with directed edge cases and random values."""
    edge_values = [0, 1, 15, 16, 31, 32, 33, 0x7FFFFFFF, 0x80000000, 0xFFFFFFFF]
    ops = list(range(16))  # Includes default cases (10-15)

    # 1. Directed edge cases
    for op in ops:
        for a in edge_values:
            for b in edge_values:
                dut.a.value = a
                dut.b.value = b
                dut.op.value = op
                await Timer(1, units="ns")

                expected = alu_ref(a, b, op)
                got = int(dut.result.value)
                assert got == expected, (
                    f"FAIL (edge) op={op:04b} a={hex(a)} b={hex(b)}: "
                    f"expected {hex(expected)}, got {hex(got)}"
                )

    # 2. Random tests
    for _ in range(3000):
        a = random.randint(0, 0xFFFFFFFF)
        b = random.randint(0, 0xFFFFFFFF)
        op = random.choice(ops)

        dut.a.value = a
        dut.b.value = b
        dut.op.value = op
        await Timer(1, units="ns")

        expected = alu_ref(a, b, op)
        got = int(dut.result.value)
        assert got == expected, (
            f"FAIL (rand) op={op:04b} a={hex(a)} b={hex(b)}: "
            f"expected {hex(expected)}, got {hex(got)}"
        )