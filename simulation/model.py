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

"""Validated configurations and immutable observations for link simulations."""

from __future__ import annotations

from dataclasses import dataclass, field
from math import isfinite


def _is_finite_real(value: object) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and isfinite(value)
    )


@dataclass(frozen=True)
class ScenarioConfig:
    """Parameters for an idealized BPSK link and residual-power monitor.

    Noise variances use unit-energy BPSK symbols. Interference is modeled only
    as additional Gaussian residual noise on one randomly selected channel.
    """

    channel_snr_db: tuple[float, ...] = (12.0, 10.0, 8.0, 6.0)
    interference_probability: float = 0.25
    interference_noise_ratio: float = 10.0
    calibration_frames: int = 24
    evaluation_frames: int = 32
    bits_per_frame: int = 128
    monitor_samples: int = 64
    twin_threshold_z: float = 3.0
    twin_learning_rate: float = 0.02

    def __post_init__(self) -> None:
        if not isinstance(self.channel_snr_db, tuple) or len(self.channel_snr_db) < 2:
            raise ValueError("channel_snr_db must describe at least two channels")
        if any(not _is_finite_real(snr) for snr in self.channel_snr_db):
            raise ValueError("channel_snr_db values must be finite")
        for snr in self.channel_snr_db:
            try:
                noise_variance = 1.0 / (2.0 * (10.0 ** (snr / 10.0)))
            except (OverflowError, ZeroDivisionError) as error:
                raise ValueError("channel_snr_db values are outside the numeric range") from error
            if not isfinite(noise_variance) or noise_variance <= 0.0:
                raise ValueError("channel_snr_db values must yield finite positive noise")

        if not _is_finite_real(self.interference_probability) or not (
            0.0 <= self.interference_probability <= 1.0
        ):
            raise ValueError("interference_probability must be between 0 and 1")
        if not _is_finite_real(self.interference_noise_ratio) or self.interference_noise_ratio < 0.0:
            raise ValueError("interference_noise_ratio must be finite and non-negative")
        if not _is_finite_real(self.twin_threshold_z) or self.twin_threshold_z <= 0.0:
            raise ValueError("twin_threshold_z must be finite and positive")
        if not _is_finite_real(self.twin_learning_rate) or not (
            0.0 < self.twin_learning_rate <= 1.0
        ):
            raise ValueError("twin_learning_rate must be in (0, 1]")
        integer_fields = (
            ("calibration_frames", self.calibration_frames),
            ("evaluation_frames", self.evaluation_frames),
            ("bits_per_frame", self.bits_per_frame),
            ("monitor_samples", self.monitor_samples),
        )
        for field_name, value in integer_fields:
            if not isinstance(value, int) or isinstance(value, bool):
                raise ValueError(f"{field_name} must be an integer")
        if self.calibration_frames < 2:
            raise ValueError("calibration_frames must be at least 2")
        if self.evaluation_frames < 1:
            raise ValueError("evaluation_frames must be positive")
        if self.bits_per_frame < 1:
            raise ValueError("bits_per_frame must be positive")
        if self.monitor_samples < 2:
            raise ValueError("monitor_samples must be at least 2")

    @property
    def channel_noise_variances(self) -> tuple[float, ...]:
        """Return real AWGN variances for unit-energy BPSK at the configured Eb/N0."""
        return tuple(1.0 / (2.0 * (10.0 ** (snr / 10.0))) for snr in self.channel_snr_db)


@dataclass(frozen=True)
class MonteCarloConfig:
    """Reproducibility controls and scenario for one experiment."""

    trials: int = 250
    seed: int = 20261205
    scenario: ScenarioConfig = field(default_factory=ScenarioConfig)

    def __post_init__(self) -> None:
        if not isinstance(self.trials, int) or isinstance(self.trials, bool):
            raise ValueError("trials must be an integer")
        if self.trials < 1:
            raise ValueError("trials must be positive")
        if not isinstance(self.seed, int) or isinstance(self.seed, bool):
            raise ValueError("seed must be an integer")
        if not isinstance(self.scenario, ScenarioConfig):
            raise ValueError("scenario must be a ScenarioConfig")


@dataclass(frozen=True)
class Observation:
    """Strategy-visible features for one evaluation frame; contains no truth labels."""

    measured_noise_power: tuple[float, ...]
    predicted_noise_power: tuple[float, ...]
    residual_z_scores: tuple[float, ...]
    anomaly_flags: tuple[bool, ...]
