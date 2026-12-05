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

"""Default controlled channel-selection scenario."""

from simulation.model import ScenarioConfig


def build_baseline_scenario() -> ScenarioConfig:
    """Return the documented BPSK/AWGN scenario configuration."""
    return ScenarioConfig()
