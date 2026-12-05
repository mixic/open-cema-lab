# open-cema-lab
# Copyright 2026 Milan Nikolic
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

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
