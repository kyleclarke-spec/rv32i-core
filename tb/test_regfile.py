# A clock. Clock(dut.clk, 10, "ns") makes a clock that toggles dut.clk every
# 5 ns, so a full cycle is every 10 ns

# await RisingEdge(dut.clk) waits for the clock to go 0 - 1
# await FallingEdge(dut.clk) waits for the clock to 1 - 0

# Falling edge (1-0): sets we = 1, rd_addr, rd_data
# Rising edge (0-1): waits while the hardware stores rd_data
# Next falling edge (1-0) sets we = 0

# test_regfile.py
# Checks the register file: writes land on clock edge,
# both read ports work, and x0 always reads zero.

import random

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, RisingEdge, Timer

async def setup(dut):
    """Start with a 10ns clock and put the inputs in a quiet state."""
    cocotb.start_soon(Clock(dut.clk, 10, "ns").start())
    dut.we.value = 0
    dut.rd_addr.value = 0
    dut.rd_data.value = 0
    dut.rs1_addr.value = 0
    dut.rs2_addr.value = 0
    await FallingEdge(dut.clk)

async def write_reg(dut, addr, value):  # addr is whatever locker the test chooses to write
    """Write one register. Inputs change on the falling
    edge so they are stable when the rising edge samples them."""
    dut.we.value = 1
    dut.rd_addr.value = addr
    dut.rd_data.value = value
    await RisingEdge(dut.clk)
    await FallingEdge(dut.clk)
    dut.we.value = 0

async def read_regs(dut, addr1, addr2):
    """Read both ports. Reads are combinational, so a tiny delay is enough."""
    dut.rs1_addr.value = addr1
    dut.rs2_addr.value = addr2
    await Timer(1, "ns")
    return int(dut.rs1_data.value), int(dut.rs2_data.value)

@cocotb.test()
async def test_write_then_read(dut):
    """Write every register (x1-x31), then read them all back"""
    await setup(dut)
    values = {}
    for addr in range(1, 32):
        values[addr] = random.getrandbits(32)
        await write_reg(dut, addr, values[addr])
    for addr in range(1, 32):
        r1, r2 = await read_regs(dut, addr, addr)
        assert r1 == values[addr], f"x{addr} port 1: expected {values[addr]:#x}, got {r1:#x}"
        assert r2 == values[addr], f"x{addr} port 2: expected {values[addr]:#x}, got {r2:#x}"

@cocotb.test()
async def test_x0_is_always_zero(dut):
    """Ensure that register 0 always contains 0 and does not change"""
    await setup(dut)
    await write_reg(dut, 0, 0xDEADBEEF)
    r1, r2 = await read_regs(dut, 0, 0)
    assert r1 == 0 and r2 == 0, f"x{0} read back {r1:#x} / {r2:#x}"

@cocotb.test()
async def test_write_needs_we(dut):
    """When we = 0, a write should never happen"""
    await setup(dut)
    await write_reg(dut, 5, 0x11111111)
    dut.we.value = 0
    dut.rd_addr.value = 5
    dut.rd_data.value = 0x22222222
    await RisingEdge(dut.clk)
    await FallingEdge(dut.clk)

    r1, r2 = await read_regs(dut, 5, 0)
    assert r1 == 0x11111111, f"x5 changed without we: {r1:#x}"

@cocotb.test()
async def test_write_happens_on_clock_edge(dut):
    """Ensure that the write only occurs on the rising edge"""
    await setup(dut)
    await write_reg(dut, 9, 0xAAAAAAAA)
    dut.we.value = 1
    dut.rd_addr.value = 9
    dut.rd_data.value = 0x55555555

    r1, r2 = await read_regs(dut, 9, 0)
    assert r1 == 0xAAAAAAAA, "Value changed before the clock edge"

    await RisingEdge(dut.clk)
    await Timer(1, "ns")

    r1, r2 = await read_regs(dut, 9, 0)
    assert r1 == 0x55555555, "Value did not change after the clock edge"

@cocotb.test()
async def test_random_traffic(dut):
    """Random writes and reads checked against a Python list"""
    await setup(dut)
    model = [0] * 32
    for addr in range(1, 32):
        await write_reg(dut, addr, 0)
    for _ in range(500):
        addr = random.randrange(32)
        value = random.getrandbits(32)
        await write_reg(dut, addr, value)
        if addr != 0:
            model[addr] = value

        a1 = random.randrange(32)
        a2 = random.randrange(32)
        r1, r2 = await read_regs(dut, a1, a2)
        assert r1 == model[a1], f"x{a1}: expected {model[a1]:#x}, got {r1:#x}"
        assert r2 == model[a2], f"x{a2}: expected {model[a2]:#x}, got {r2:#x}"












