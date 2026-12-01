# SPDX-FileCopyrightText: © 2024 Tiny Tapeout
# SPDX-License-Identifier: Apache-2.0

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, Timer


async def reset(dut):
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 10)
    dut.rst_n.value = 1
    await Timer(1, "us")


@cocotb.test()
async def test_reset(dut):
    """After reset the counter must be 0 and tc low."""
    clock = Clock(dut.clk, 10, unit="us")
    cocotb.start_soon(clock.start())
    await reset(dut)
    assert dut.uo_out.value[3:0] == 0, f"dout={dut.uo_out.value[3:0]}"
    assert dut.uo_out.value[4] == 0, "tc should be 0 after reset"


@cocotb.test()
async def test_count_and_tc(dut):
    """Count 0..15; tc must pulse high at 15 while enabled."""
    clock = Clock(dut.clk, 10, unit="us")
    cocotb.start_soon(clock.start())
    await reset(dut)

    dut.ui_in.value = 0b00000001  # en=1, load=0, din=0
    await Timer(1, "us")
    for expected in range(16):
        got = int(dut.uo_out.value[3:0])
        assert got == expected, f"cycle {expected}: dout={got}"
        # terminal-count flag is combinational: high only at 15 while enabled
        if expected == 15:
            assert dut.uo_out.value[4] == 1, "tc should be 1 at count 15"
        else:
            assert dut.uo_out.value[4] == 0, f"tc should be 0 at count {expected}"
        await ClockCycles(dut.clk, 1)
        await Timer(1, "us")


@cocotb.test()
async def test_load(dut):
    """Synchronous load must set dout to din."""
    clock = Clock(dut.clk, 10, unit="us")
    cocotb.start_soon(clock.start())
    await reset(dut)

    # load=1, en=1, din=4'hA -> ui_in[5:2]=1010, ui_in[1]=1, ui_in[0]=1
    dut.ui_in.value = (0xA << 2) | 0b11
    await ClockCycles(dut.clk, 1)
    await Timer(1, "us")
    assert int(dut.uo_out.value[3:0]) == 0xA, f"load dout={dut.uo_out.value[3:0]}"

    # release load, keep enable, should increment from A
    dut.ui_in.value = 0b00000001
    await ClockCycles(dut.clk, 1)
    await Timer(1, "us")
    assert int(dut.uo_out.value[3:0]) == 0xB, f"after load dout={dut.uo_out.value[3:0]}"


@cocotb.test()
async def test_hold(dut):
    """With enable low the counter must hold its value."""
    clock = Clock(dut.clk, 10, unit="us")
    cocotb.start_soon(clock.start())
    await reset(dut)

    # load to 4'h5
    dut.ui_in.value = (0x5 << 2) | 0b11
    await ClockCycles(dut.clk, 1)
    await Timer(1, "us")
    # disable enable, clear load
    dut.ui_in.value = 0b00000000
    for _ in range(3):
        await ClockCycles(dut.clk, 1)
        await Timer(1, "us")
        assert int(dut.uo_out.value[3:0]) == 0x5, f"hold dout={dut.uo_out.value[3:0]}"
