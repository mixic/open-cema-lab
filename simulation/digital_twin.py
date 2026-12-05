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

"""A calibration-based, per-channel noise-power digital twin."""

from __future__ import annotations

from math import isfinite, sqrt
from statistics import fmean, variance
from typing import Sequence

from simulation.model import Observation


class SpectralDigitalTwin:
    """Predict nominal per-channel residual power and flag upward deviations.

    Calibration observations must be generated from the nominal environment.
    Online baseline updates use only observations not flagged as anomalous.
    """

    def __init__(
        self,
        threshold_z: float = 3.0,
        learning_rate: float = 0.02,
    ) -> None:
        if not isfinite(threshold_z) or threshold_z <= 0.0:
            raise ValueError("threshold_z must be finite and positive")
        if not isfinite(learning_rate) or not 0.0 < learning_rate <= 1.0:
            raise ValueError("learning_rate must be in (0, 1]")
        self._threshold_z = threshold_z
        self._learning_rate = learning_rate
        self._means: list[float] = []
        self._variances: list[float] = []
        self._variance_floor = 1e-15

    def calibrate(
        self,
        clean_power_samples: Sequence[Sequence[float]],
        monitor_sample_count: int,
    ) -> None:
        """Fit nominal means and measurement variance from clean observations."""
        if (
            not isinstance(monitor_sample_count, int)
            or isinstance(monitor_sample_count, bool)
            or monitor_sample_count < 2
        ):
            raise ValueError("monitor_sample_count must be at least 2")
        if len(clean_power_samples) < 2:
            raise ValueError("at least two calibration frames are required")

        channel_count = len(clean_power_samples[0])
        if channel_count < 1 or any(len(row) != channel_count for row in clean_power_samples):
            raise ValueError("calibration observations must have consistent channel counts")
        if any(not isfinite(value) or value < 0.0 for row in clean_power_samples for value in row):
            raise ValueError("calibration powers must be finite and non-negative")

        means: list[float] = []
        variances: list[float] = []
        for channel in range(channel_count):
            samples = [row[channel] for row in clean_power_samples]
            mean = fmean(samples)
            # The sample-mean power estimator has variance approximately 2*mean^2/M
            # for real Gaussian noise. This floor avoids zero variance in short runs.
            theoretical_floor = 2.0 * mean * mean / monitor_sample_count
            measured_variance = variance(samples)
            means.append(mean)
            variances.append(max(measured_variance, theoretical_floor, self._variance_floor))

        self._means = means
        self._variances = variances

    def observe(self, measured_power: Sequence[float]) -> Observation:
        """Score one frame, then update only channels not flagged by the model."""
        if not self._means:
            raise RuntimeError("calibrate the digital twin before observing")
        if len(measured_power) != len(self._means):
            raise ValueError("measured_power channel count does not match calibration")
        if any(not isfinite(value) or value < 0.0 for value in measured_power):
            raise ValueError("measured powers must be finite and non-negative")

        predicted = tuple(self._means)
        residuals: list[float] = []
        flags: list[bool] = []
        for index, value in enumerate(measured_power):
            residual = value - self._means[index]
            standard_deviation = sqrt(self._variances[index])
            z_score = residual / standard_deviation
            anomalous = residual > self._threshold_z * standard_deviation
            residuals.append(z_score)
            flags.append(anomalous)

        for index, value in enumerate(measured_power):
            if flags[index]:
                continue
            residual = value - self._means[index]
            alpha = self._learning_rate
            self._means[index] += alpha * residual
            self._variances[index] = max(
                (1.0 - alpha) * (self._variances[index] + alpha * residual * residual),
                self._variance_floor,
            )

        return Observation(
            measured_noise_power=tuple(measured_power),
            predicted_noise_power=predicted,
            residual_z_scores=tuple(residuals),
            anomaly_flags=tuple(flags),
        )
