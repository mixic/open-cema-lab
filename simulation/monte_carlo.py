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
