import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer

@cocotb.test()
async def test_regfile(dut):
    """Test RV32I register file (with sync reset, read-first behavior)."""

    # Start a 10 ns period clock (100 MHz)
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())

    # Initialize inputs and pulse reset
    dut.rst.value = 1
    dut.we.value = 0
    dut.rs1_addr.value = 0
    dut.rs2_addr.value = 0
    dut.rd_addr.value = 0
    dut.rd_data.value = 0
    await RisingEdge(dut.clk)
    dut.rst.value = 0
    await Timer(1, units="ns")

    # 1. Write to x1..x31, then read back
    for i in range(1, 32):
        val = 0x10000000 + (i * 0x1111)
        dut.we.value = 1
        dut.rd_addr.value = i
        dut.rd_data.value = val
        await RisingEdge(dut.clk)
        dut.we.value = 0

        dut.rs1_addr.value = i
        await Timer(1, units="ns")
        got = int(dut.rs1_data.value)
        assert got == val, f"FAIL write/read x{i}: expected {hex(val)}, got {hex(got)}"

    # 2. Write to x0, verify it remains 0
    dut.we.value = 1
    dut.rd_addr.value = 0
    dut.rd_data.value = 0xDEADBEEF
    await RisingEdge(dut.clk)
    dut.we.value = 0

    dut.rs1_addr.value = 0
    dut.rs2_addr.value = 0
    await Timer(1, units="ns")
    assert int(dut.rs1_data.value) == 0, "FAIL: x0 was overwritten on rs1!"
    assert int(dut.rs2_data.value) == 0, "FAIL: x0 was overwritten on rs2!"

    # 3. Two reads in the same cycle (x5 and x10)
    dut.rs1_addr.value = 5
    dut.rs2_addr.value = 10
    await Timer(1, units="ns")
    exp5 = 0x10000000 + (5 * 0x1111)
    exp10 = 0x10000000 + (10 * 0x1111)
    assert int(dut.rs1_data.value) == exp5, f"FAIL dual read rs1 (x5): got {hex(int(dut.rs1_data.value))}"
    assert int(dut.rs2_data.value) == exp10, f"FAIL dual read rs2 (x10): got {hex(int(dut.rs2_data.value))}"

    # 4. Simultaneous read and write of the same register (x7) — Read-first
    old_val = 0x10000000 + (7 * 0x1111)
    new_val = 0xCAFEBABE
    dut.rs1_addr.value = 7
    dut.rd_addr.value = 7
    dut.rd_data.value = new_val
    dut.we.value = 1
    await Timer(1, units="ns")

    # Before the rising edge: must still see OLD value
    got_before = int(dut.rs1_data.value)
    assert got_before == old_val, (
        f"FAIL read-first (before clk): expected {hex(old_val)}, got {hex(got_before)}"
    )

    # Tick clock: now must see NEW value
    await RisingEdge(dut.clk)
    dut.we.value = 0
    await Timer(1, units="ns")
    got_after = int(dut.rs1_data.value)
    assert got_after == new_val, (
        f"FAIL read-first (after clk): expected {hex(new_val)}, got {hex(got_after)}"
    )

    # 5. Verify synchronous reset clears registers back to 0
    dut.rst.value = 1
    await RisingEdge(dut.clk)
    dut.rst.value = 0
    dut.rs1_addr.value = 7
    await Timer(1, units="ns")
    assert int(dut.rs1_data.value) == 0, f"FAIL reset: expected 0, got {hex(int(dut.rs1_data.value))}"  