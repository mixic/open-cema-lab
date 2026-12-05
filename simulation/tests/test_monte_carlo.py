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

"""Focused tests for determinism, twin alarms, and strategy extension."""

from __future__ import annotations

import unittest

from simulation.digital_twin import SpectralDigitalTwin
from simulation.model import MonteCarloConfig, Observation, ScenarioConfig
from simulation.runner import run_monte_carlo
from simulation.strategies import (
    DigitalTwinAvoidanceStrategy,
    FixedChannelStrategy,
    MinimumMeasuredNoiseStrategy,
)


def small_config(trials: int = 4) -> MonteCarloConfig:
    return MonteCarloConfig(
        trials=trials,
        seed=17,
        scenario=ScenarioConfig(
            channel_snr_db=(8.0, 8.0, 8.0),
            interference_probability=0.5,
            interference_noise_ratio=20.0,
            calibration_frames=4,
            evaluation_frames=6,
            bits_per_frame=16,
            monitor_samples=32,
        ),
    )


class DigitalTwinTests(unittest.TestCase):
    def test_calibrated_twin_flags_a_power_spike_without_learning_it(self) -> None:
        twin = SpectralDigitalTwin(threshold_z=3.0, learning_rate=0.5)
        twin.calibrate([[1.0, 2.0]] * 8, monitor_sample_count=128)

        first = twin.observe((1.0, 100.0))
        second = twin.observe((1.0, 100.0))

        self.assertEqual(first.anomaly_flags, (False, True))
        self.assertEqual(second.anomaly_flags, (False, True))
        self.assertEqual(second.predicted_noise_power[1], 2.0)

    def test_invalid_calibration_is_reported(self) -> None:
        twin = SpectralDigitalTwin()
        with self.assertRaises(ValueError):
            twin.calibrate([[1.0]], monitor_sample_count=16)

    def test_fractional_monitor_sample_count_is_rejected(self) -> None:
        twin = SpectralDigitalTwin()
        with self.assertRaises(ValueError):
            twin.calibrate([[1.0, 1.0], [1.0, 1.0]], monitor_sample_count=16.5)


class StrategyTests(unittest.TestCase):
    def test_digital_twin_strategy_avoids_flagged_channel(self) -> None:
        observation = Observation(
            measured_noise_power=(0.2, 0.1, 0.3),
            predicted_noise_power=(0.1, 0.2, 0.3),
            residual_z_scores=(4.0, -1.0, 0.0),
            anomaly_flags=(True, False, False),
        )

        self.assertEqual(DigitalTwinAvoidanceStrategy().choose_channel(observation), 1)


class MonteCarloTests(unittest.TestCase):
    def test_fractional_trial_and_frame_counts_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            MonteCarloConfig(trials=1.5)
        with self.assertRaises(ValueError):
            ScenarioConfig(evaluation_frames=2.5)

    def test_fixed_seed_is_reproducible(self) -> None:
        first = run_monte_carlo(small_config())
        second = run_monte_carlo(small_config())

        self.assertEqual(first.to_dict(), second.to_dict())

    def test_results_are_independent_of_strategy_order(self) -> None:
        strategies = (
            FixedChannelStrategy,
            MinimumMeasuredNoiseStrategy,
            DigitalTwinAvoidanceStrategy,
        )
        forward = run_monte_carlo(small_config(), strategies)
        reverse = run_monte_carlo(small_config(), tuple(reversed(strategies)))

        self.assertEqual(
            {result.strategy: result for result in forward.strategy_results},
            {result.strategy: result for result in reverse.strategy_results},
        )

    def test_custom_strategy_factory_creates_trial_isolated_instances(self) -> None:
        instances: list[object] = []

        class CustomStrategy:
            name = "custom-always-zero"

            def choose_channel(self, observation: Observation) -> int:
                return 0

        def factory() -> CustomStrategy:
            strategy = CustomStrategy()
            instances.append(strategy)
            return strategy

        result = run_monte_carlo(small_config(trials=3), (factory,))

        self.assertEqual(len(instances), 3)
        self.assertEqual(result.strategy_results[0].strategy, "custom-always-zero")

    def test_invalid_strategy_channel_is_reported(self) -> None:
        class InvalidStrategy:
            name = "invalid"

            def choose_channel(self, observation: Observation) -> int:
                return len(observation.measured_noise_power)

        with self.assertRaises(ValueError):
            run_monte_carlo(small_config(trials=1), (InvalidStrategy,))


if __name__ == "__main__":
    unittest.main()
