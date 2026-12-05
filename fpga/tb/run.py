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

"""Build and run the FIR cocotb test with GHDL."""

from pathlib import Path

from cocotb_tools.runner import get_runner

ROOT = Path(__file__).resolve().parents[2]
FPGA_DIR = ROOT / "fpga"
BUILD_DIR = ROOT / "build" / "fpga" / "fir4_stream"


def main() -> None:
    runner = get_runner("ghdl")
    runner.build(
        sources=[FPGA_DIR / "vhdl" / "fir4_stream.vhd"],
        hdl_toplevel="fir4_stream",
        build_dir=BUILD_DIR,
        build_args=["--std=08"],
        always=True,
    )
    runner.test(
        hdl_toplevel="fir4_stream",
        test_module="test_fir4_stream",
        test_dir=FPGA_DIR / "tb",
        build_dir=BUILD_DIR,
    )


if __name__ == "__main__":
    main()
