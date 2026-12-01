<!---

This file is used to generate your project datasheet. Please fill in the information below and delete any unused
sections.

You can also include images in this folder and reference them in the markdown. Each image must be less than
512 kb in size, and the combined size of all images must be less than 1 MB.
-->

## How it works

This project implements a 4-bit synchronous up-counter with asynchronous active-low reset, count enable, synchronous parallel load and a terminal-count flag, built for the Tiny Tapeout SKY130 platform.

The design uses the fixed Tiny Tapeout top-level interface. The dedicated inputs are:

- `ui_in[0]` = `en`: count enable, active high.
- `ui_in[1]` = `load`: synchronous load enable; it has priority over counting.
- `ui_in[5:2]` = `din[3:0]`: parallel load data (`ui_in[2]` is `din[0]`).

The dedicated outputs are:

- `uo_out[3:0]` = `dout[3:0]`: the current counter value.
- `uo_out[4]` = `tc`: terminal-count flag, high when `dout == 4'hF` and `en` is high.
- `uo_out[7:5]` are unused and tied to 0. The bidirectional I/O pins (`uio_*`) are unused.

On the rising clock edge the 4-bit register updates as follows: when `rst_n` is low it asynchronously resets to 0; otherwise, if `load` is high it loads `din`; else if `en` is high it increments by one; otherwise it holds its value. The `tc` flag is combinational (`assign tc = (dout == 4'hF) && en;`), so it asserts immediately at count 15 while enabled.

The RTL was synthesized with Yosys to the SkyWater SKY130 HD standard-cell library, placed and routed with OpenROAD/OpenLane, and verified with Magic DRC, KLayout checks and Netgen LVS (the final LVS result is "Circuits match uniquely").

## How to test

1. Open the Tiny Tapeout board / web test interface and connect the clock and reset.
2. Pulse `rst_n` low and release it: `uo_out[3:0]` should read `0000` and `uo_out[4]` (`tc`) should be 0.
3. Set `en = 1` (`ui_in[0] = 1`) and `load = 0` (`ui_in[1] = 0`): on each rising clock edge the counter increments 0, 1, ..., 15. At count 15 the `tc` output (`uo_out[4]`) goes high; on the next edge the value wraps to 0 and `tc` returns low.
4. Set `load = 1` and drive `din[3:0]` on `ui_in[5:2]` (for example `4'hA`): on the next clock edge `dout` loads `0xA`. Release `load` while keeping `en = 1` and the counter continues from the loaded value (`0xA` then `0xB`, ...).
5. Set `en = 0` and `load = 0`: the counter holds its current value across clock edges.

The same behavior is covered by a cocotb testbench (`test/test.py`) with four self-checking tests: `test_reset`, `test_count_and_tc`, `test_load` and `test_hold`. All four pass in both RTL simulation and gate-level simulation after place-and-route.

## External hardware

None. The design uses only the on-board clock, reset and dedicated UI/UO pins of the Tiny Tapeout board; no external components are required.
