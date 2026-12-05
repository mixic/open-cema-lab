# open-cema-lab
# Copyright (C) 2026 MILAN NIKOLIC
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

"""Bit-exact streaming tests for the four-tap signed FIR."""

from __future__ import annotations

import random

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, RisingEdge, Timer

DATA_WIDTH = 16
OUTPUT_WIDTH = DATA_WIDTH + 8 + 2
COEFFICIENTS = (1, 2, 2, 1)
INPUT_MASK = (1 << DATA_WIDTH) - 1


def signed_output(dut) -> int:
    return dut.sample_out.value.to_signed()


async def apply_sample(dut, valid: bool, sample: int, history: list[int]) -> None:
    await FallingEdge(dut.clk)
    previous_output = signed_output(dut)
    dut.sample_valid.value = int(valid)
    dut.sample_in.value = sample & INPUT_MASK
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert int(dut.sample_out_valid.value) == int(valid)
    if valid:
        expected = sum(
            coefficient * value
            for coefficient, value in zip(COEFFICIENTS, (sample, *history))
        )
        assert signed_output(dut) == expected
        history[:] = [sample, history[0], history[1]]
    else:
        assert signed_output(dut) == previous_output


@cocotb.test()
async def matches_integer_fir_and_honors_valid_and_reset(dut) -> None:
    dut.clk.value = 0
    dut.reset.value = 1
    dut.sample_valid.value = 0
    dut.sample_in.value = 0
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")
    assert int(dut.sample_out_valid.value) == 0
    assert signed_output(dut) == 0

    history = [0, 0, 0]
    await FallingEdge(dut.clk)
    dut.reset.value = 0

    vectors = [
        (True, 1),
        (False, 1234),
        (True, 0),
        (True, -1),
        (True, (1 << (DATA_WIDTH - 1)) - 1),
        (True, -(1 << (DATA_WIDTH - 1))),
        (False, -999),
    ]
    rng = random.Random(20261205)
    vectors.extend(
        (rng.random() >= 0.2, rng.randint(-(1 << 15), (1 << 15) - 1))
        for _ in range(128)
    )

    for valid, sample in vectors:
        await apply_sample(dut, valid, sample, history)

    await FallingEdge(dut.clk)
    dut.reset.value = 1
    dut.sample_valid.value = 0
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")
    assert int(dut.sample_out_valid.value) == 0
    assert signed_output(dut) == 0

    history[:] = [0, 0, 0]
    await FallingEdge(dut.clk)
    dut.reset.value = 0
    await apply_sample(dut, True, 7, history)
