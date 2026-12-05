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

"""Built-in policies and extension protocol for defensive channel selection."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Protocol

from simulation.model import Observation


class DefenseStrategy(Protocol):
    """A strategy chooses one simulated channel from observable features."""

    @property
    def name(self) -> str: ...

    def choose_channel(self, observation: Observation) -> int: ...


StrategyFactory = Callable[[], DefenseStrategy]


@dataclass(frozen=True)
class FixedChannelStrategy:
    """No-adaptation baseline that remains on one configured channel."""

    channel: int = 0

    @property
    def name(self) -> str:
        return f"fixed-channel-{self.channel}"

    def choose_channel(self, observation: Observation) -> int:
        return self.channel


class MinimumMeasuredNoiseStrategy:
    """Reactive baseline selecting the channel with the lowest current estimate."""

    @property
    def name(self) -> str:
        return "minimum-measured-noise"

    def choose_channel(self, observation: Observation) -> int:
        return min(
            range(len(observation.measured_noise_power)),
            key=observation.measured_noise_power.__getitem__,
        )


class DigitalTwinAvoidanceStrategy:
    """Avoid twin-flagged channels, preferring the cleanest nominal channel."""

    @property
    def name(self) -> str:
        return "digital-twin-avoidance"

    def choose_channel(self, observation: Observation) -> int:
        candidates = [
            index for index, flagged in enumerate(observation.anomaly_flags) if not flagged
        ]
        if not candidates:
            candidates = list(range(len(observation.measured_noise_power)))
            return min(candidates, key=observation.measured_noise_power.__getitem__)
        return min(
            candidates,
            key=lambda index: (
                observation.predicted_noise_power[index],
                observation.measured_noise_power[index],
            ),
        )


DEFAULT_STRATEGIES: tuple[StrategyFactory, ...] = (
    FixedChannelStrategy,
    MinimumMeasuredNoiseStrategy,
    DigitalTwinAvoidanceStrategy,
)
