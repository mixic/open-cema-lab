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
