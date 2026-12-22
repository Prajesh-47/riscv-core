import random
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer

RESET_VAL = 0x00000000
MASK = 0xFFFFFFFF


async def tick(dut):
    """Wait for a rising edge, then 1ns so outputs have settled.
    Reading right AT the edge gives the OLD value."""
    await RisingEdge(dut.clk)
    await Timer(1, "ns")


async def setup(dut):
    """Start clock, apply reset for two edges, leave rst asserted."""
    dut.next_pc.value = 0
    dut.rst.value = 1
    cocotb.start_soon(Clock(dut.clk, 10, "ns").start())
    await tick(dut)
    await tick(dut)


@cocotb.test()
async def reset_value(dut):
    """pc_out is 0 while rst is high, and next_pc is ignored."""
    await setup(dut)
    assert int(dut.pc_out.value) == RESET_VAL
    dut.next_pc.value = 0x1234
    await tick(dut)
    await tick(dut)
    assert int(dut.pc_out.value) == RESET_VAL, "pc_out changed during reset"


@cocotb.test()
async def loads_next_pc(dut):
    """After reset release, pc_out takes next_pc on the clock edge, not before."""
    await setup(dut)
    dut.rst.value = 0
    dut.next_pc.value = 0x00000040
    await Timer(1, "ns")
    assert int(dut.pc_out.value) == RESET_VAL, "pc_out changed before the clock edge"
    await tick(dut)
    assert int(dut.pc_out.value) == 0x40


@cocotb.test()
async def sequential_fetch(dut):
    """next_pc = pc + 4, like real sequential execution."""
    await setup(dut)
    dut.rst.value = 0
    expected = RESET_VAL
    for _ in range(50):
        dut.next_pc.value = (expected + 4) & MASK
        await tick(dut)
        expected = (expected + 4) & MASK
        assert int(dut.pc_out.value) == expected


@cocotb.test()
async def jumps_and_wraparound(dut):
    """Arbitrary jump targets, including the extremes of the address space."""
    await setup(dut)
    dut.rst.value = 0
    targets = [0xFFFFFFFC, 0x00000000, 0x80000000, 0x7FFFFFFC, 0x00000004]
    targets += [random.getrandbits(30) << 2 for _ in range(200)]  # word-aligned
    for t in targets:
        dut.next_pc.value = t
        await tick(dut)
        assert int(dut.pc_out.value) == t, \
            f"expected {t:#010x}, got {int(dut.pc_out.value):#010x}"


@cocotb.test()
async def sync_reset_mid_run(dut):
    """Reset is synchronous: pc_out clears on the NEXT clock edge, not instantly."""
    await setup(dut)
    dut.rst.value = 0
    dut.next_pc.value = 0xDEADBEEC
    await tick(dut)
    assert int(dut.pc_out.value) == 0xDEADBEEC

    dut.rst.value = 1
    await Timer(1, "ns")  # no clock edge yet
    assert int(dut.pc_out.value) == 0xDEADBEEC, "reset acted before the clock edge (async?)"
    await tick(dut)
    assert int(dut.pc_out.value) == RESET_VAL, "reset did not clear pc_out on the edge"

    dut.rst.value = 0
    await tick(dut)
    assert int(dut.pc_out.value) == 0xDEADBEEC, "pc_out didn't resume after reset"