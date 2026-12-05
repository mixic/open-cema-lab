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

"""Command-line entry point for the baseline Monte Carlo experiment."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from simulation.model import MonteCarloConfig
from simulation.runner import run_monte_carlo
from simulation.scenarios.baseline import build_baseline_scenario


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", type=int, default=250)
    parser.add_argument("--seed", type=int, default=20261205)
    parser.add_argument(
        "--output",
        type=Path,
        help="optional JSON output path; writes to stdout when omitted",
    )
    args = parser.parse_args()

    result = run_monte_carlo(
        MonteCarloConfig(
            trials=args.trials,
            seed=args.seed,
            scenario=build_baseline_scenario(),
        )
    )
    payload = json.dumps(result.to_dict(), indent=2, sort_keys=True, allow_nan=False)
    if args.output is None:
        print(payload)
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload + "\n", encoding="utf-8")
        print(f"Wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
