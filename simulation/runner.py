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

"""Seeded Monte Carlo runner with common scenarios for all strategies."""

from __future__ import annotations

import random
import sys
from dataclasses import asdict, dataclass
from math import sqrt
from statistics import fmean, stdev
from typing import Sequence

from simulation.digital_twin import SpectralDigitalTwin
from simulation.model import MonteCarloConfig, Observation, ScenarioConfig
from simulation.strategies import (
    DEFAULT_STRATEGIES,
    DefenseStrategy,
    StrategyFactory,
)

_MASK_64 = (1 << 64) - 1


@dataclass(frozen=True)
class MetricEstimate:
    mean: float
    standard_error: float | None
    ci95_normal_approximation: tuple[float, float] | None


@dataclass(frozen=True)
class StrategySummary:
    strategy: str
    ber: MetricEstimate
    interference_free_frame_fraction: MetricEstimate


@dataclass(frozen=True)
class TwinDetectionSummary:
    true_positive: int
    false_positive: int
    true_negative: int
    false_negative: int
    probability_of_detection: float | None
    probability_of_false_alarm: float | None
    precision: float | None


@dataclass(frozen=True)
class ExperimentResult:
    schema_version: str
    seed: int
    trials: int
    python_version: str
    scenario: ScenarioConfig
    strategy_results: tuple[StrategySummary, ...]
    twin_detection: TwinDetectionSummary

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-serializable representation."""
        return asdict(self)


def _derive_seed(seed: int, *coordinates: int) -> int:
    """Derive deterministic independent streams without process-randomized hash()."""
    value = seed & _MASK_64
    for coordinate in coordinates:
        value ^= (coordinate + 0x9E3779B97F4A7C15) & _MASK_64
        value = (value * 0xBF58476D1CE4E5B9) & _MASK_64
        value ^= value >> 29
    return value


def _measure_power(rng: random.Random, variance: float, sample_count: int) -> float:
    sigma = sqrt(variance)
    return fmean(rng.gauss(0.0, sigma) ** 2 for _ in range(sample_count))


def _generate_trial(
    scenario: ScenarioConfig,
    trial_seed: int,
) -> tuple[list[Observation], list[tuple[bool, ...]], tuple[int, int, int, int]]:
    """Generate one exogenous episode and the twin's predictions."""
    channel_noise = scenario.channel_noise_variances
    channel_count = len(channel_noise)
    monitor_rng = random.Random(_derive_seed(trial_seed, 1))
    event_rng = random.Random(_derive_seed(trial_seed, 2))
    calibration_rng = random.Random(_derive_seed(trial_seed, 3))

    calibration = [
        tuple(
            _measure_power(calibration_rng, channel_noise[channel], scenario.monitor_samples)
            for channel in range(channel_count)
        )
        for _ in range(scenario.calibration_frames)
    ]
    twin = SpectralDigitalTwin(
        threshold_z=scenario.twin_threshold_z,
        learning_rate=scenario.twin_learning_rate,
    )
    twin.calibrate(calibration, scenario.monitor_samples)

    observations: list[Observation] = []
    event_labels: list[tuple[bool, ...]] = []
    true_positive = false_positive = true_negative = false_negative = 0

    for _ in range(scenario.evaluation_frames):
        interfered_channel: int | None = None
        if event_rng.random() < scenario.interference_probability:
            interfered_channel = event_rng.randrange(channel_count)

        measured_power = tuple(
            _measure_power(
                monitor_rng,
                channel_noise[channel]
                * (
                    1.0 + scenario.interference_noise_ratio
                    if channel == interfered_channel
                    else 1.0
                ),
                scenario.monitor_samples,
            )
            for channel in range(channel_count)
        )
        event_row = tuple(channel == interfered_channel for channel in range(channel_count))
        observation = twin.observe(measured_power)

        for truth, detected in zip(event_row, observation.anomaly_flags):
            if truth and detected:
                true_positive += 1
            elif truth:
                false_negative += 1
            elif detected:
                false_positive += 1
            else:
                true_negative += 1

        observations.append(observation)
        event_labels.append(event_row)

    return (
        observations,
        event_labels,
        (true_positive, false_positive, true_negative, false_negative),
    )


def _evaluate_strategy(
    strategy: DefenseStrategy,
    observations: Sequence[Observation],
    event_labels: Sequence[tuple[bool, ...]],
    scenario: ScenarioConfig,
    trial_seed: int,
) -> tuple[float, float]:
    bit_errors = 0
    bit_count = 0
    clean_frames = 0
    channel_noise = scenario.channel_noise_variances

    for frame_index, (observation, events) in enumerate(zip(observations, event_labels)):
        channel = strategy.choose_channel(observation)
        if not isinstance(channel, int) or isinstance(channel, bool):
            raise TypeError(f"{strategy.name} must return an integer channel index")
        if not 0 <= channel < len(channel_noise):
            raise ValueError(f"{strategy.name} returned out-of-range channel {channel}")

        interfered = events[channel]
        clean_frames += not interfered
        total_variance = channel_noise[channel] * (
            1.0 + scenario.interference_noise_ratio if interfered else 1.0
        )
        data_rng = random.Random(_derive_seed(trial_seed, 4, frame_index, channel))
        sigma = sqrt(total_variance)
        for _ in range(scenario.bits_per_frame):
            bit = 1.0 if data_rng.getrandbits(1) else -1.0
            received = bit + data_rng.gauss(0.0, sigma)
            bit_errors += received * bit <= 0.0
            bit_count += 1

    return bit_errors / bit_count, clean_frames / len(observations)


def _estimate(values: Sequence[float]) -> MetricEstimate:
    mean = fmean(values)
    if len(values) < 2:
        return MetricEstimate(mean, None, None)
    standard_error = stdev(values) / sqrt(len(values))
    margin = 1.96 * standard_error
    interval = (max(0.0, mean - margin), min(1.0, mean + margin))
    return MetricEstimate(mean, standard_error, interval)


def _detection_summary(counts: tuple[int, int, int, int]) -> TwinDetectionSummary:
    true_positive, false_positive, true_negative, false_negative = counts
    positive_count = true_positive + false_negative
    negative_count = false_positive + true_negative
    predicted_positive = true_positive + false_positive
    return TwinDetectionSummary(
        true_positive=true_positive,
        false_positive=false_positive,
        true_negative=true_negative,
        false_negative=false_negative,
        probability_of_detection=(
            true_positive / positive_count if positive_count else None
        ),
        probability_of_false_alarm=(
            false_positive / negative_count if negative_count else None
        ),
        precision=(
            true_positive / predicted_positive if predicted_positive else None
        ),
    )


def run_monte_carlo(
    config: MonteCarloConfig,
    strategy_factories: Sequence[StrategyFactory] = DEFAULT_STRATEGIES,
) -> ExperimentResult:
    """Compare strategy factories on identical seeded episodes.

    A fresh strategy instance is created for every trial. This permits
    stateful user strategies while preventing state leakage across trials.
    """
    if not strategy_factories:
        raise ValueError("at least one strategy factory is required")

    expected_names: tuple[str, ...] | None = None
    ber_by_strategy: list[list[float]] = [[] for _ in strategy_factories]
    clean_fraction_by_strategy: list[list[float]] = [[] for _ in strategy_factories]
    detection_counts = [0, 0, 0, 0]

    for trial_index in range(config.trials):
        trial_seed = _derive_seed(config.seed, trial_index)
        observations, event_labels, trial_counts = _generate_trial(
            config.scenario,
            trial_seed,
        )
        for index, count in enumerate(trial_counts):
            detection_counts[index] += count

        strategies = [factory() for factory in strategy_factories]
        names: list[str] = []
        for strategy in strategies:
            name = getattr(strategy, "name", None)
            chooser = getattr(strategy, "choose_channel", None)
            if not isinstance(name, str) or not name.strip() or not callable(chooser):
                raise TypeError("strategies must expose a non-empty name and choose_channel()")
            names.append(name)

        current_names = tuple(names)
        if expected_names is None:
            if len(set(current_names)) != len(current_names):
                raise ValueError("strategy names must be unique")
            expected_names = current_names
        elif current_names != expected_names:
            raise ValueError("strategy factories must return stable names across trials")

        for index, strategy in enumerate(strategies):
            ber, clean_fraction = _evaluate_strategy(
                strategy,
                observations,
                event_labels,
                config.scenario,
                trial_seed,
            )
            ber_by_strategy[index].append(ber)
            clean_fraction_by_strategy[index].append(clean_fraction)

    assert expected_names is not None
    summaries = tuple(
        StrategySummary(
            strategy=name,
            ber=_estimate(ber_by_strategy[index]),
            interference_free_frame_fraction=_estimate(
                clean_fraction_by_strategy[index]
            ),
        )
        for index, name in enumerate(expected_names)
    )
    return ExperimentResult(
        schema_version="1.0",
        seed=config.seed,
        trials=config.trials,
        python_version=sys.version.split()[0],
        scenario=config.scenario,
        strategy_results=summaries,
        twin_detection=_detection_summary(tuple(detection_counts)),
    )
