# Monte Carlo Strategy Evaluation

## Run the baseline

The baseline uses only the Python standard library (Python 3.10+):

```powershell
python -m simulation.monte_carlo --trials 1000 --seed 20261205 --output results/monte_carlo_baseline.json
```

Omit `--output` to print the JSON report to the terminal. The report records the seed, Python version, scenario parameters, per-strategy trial means, approximate 95% confidence intervals, and the digital-twin detector's pooled confusion counts and rates.

The twin's \(P_D\) and \(P_{FA}\) are computed over channel-frame observations, not over whole episodes.

The included [1,000-trial report](../../results/monte_carlo_baseline.json) is illustrative, not a general performance claim.

The default comparison is:

1. `fixed-channel-0`: non-adaptive reference policy.
2. `minimum-measured-noise`: reactive selection using the current residual-power estimates.
3. `digital-twin-avoidance`: avoid channels flagged by the calibrated twin, then prefer the lowest nominal predicted noise.

The environmental event sequence, monitoring observations, and BPSK bit/noise streams are generated independently of strategy order and shared across strategies (common random numbers). Each trial gets a fresh strategy instance. The confidence interval is a normal approximation over independent trial-level metric values; increase the trial count and inspect the distribution before making scientific claims.

Each frame's monitoring observation is generated before the strategy chooses a channel for that same frame's payload. This is an optimistic, zero-latency, same-frame sensing assumption; there is no detection or actuation delay, and it allows reactive policies to avoid a currently impaired channel. The near-perfect adaptive results in the example therefore demonstrate behavior under this model assumption, not operational performance. Add temporal event persistence, sensing/action delay, and measurement uncertainty before using the framework to assess time-critical defenses.

## Add a defense strategy

Implement `choose_channel()` over the strategy-visible `Observation`, give the class a stable unique `name`, then pass the class as a factory:

```python
from simulation.model import MonteCarloConfig, Observation
from simulation.runner import run_monte_carlo
from simulation.strategies import DEFAULT_STRATEGIES


class MyStrategy:
    name = "my-strategy"

    def choose_channel(self, observation: Observation) -> int:
        # Return a valid channel index using observations, not hidden truth.
        return min(
            range(len(observation.residual_z_scores)),
            key=observation.residual_z_scores.__getitem__,
        )


result = run_monte_carlo(
    MonteCarloConfig(trials=1000, seed=7),
    (*DEFAULT_STRATEGIES, MyStrategy),
)
```

A factory (class or zero-argument callable) is invoked once per trial so a stateful policy cannot leak state between Monte Carlo replicates. The policy receives measured noise-power estimates and twin outputs; it does not receive the true interference label.

## Model boundary

This is a signal-level **baseline**, not an RF propagation or hardware simulator. It uses unit-energy BPSK, per-channel AWGN derived from configured \(E_b/N_0\), an idealized residual-power monitor, and an event that adds Gaussian noise to one randomly selected channel. The monitor observes all candidate channels each frame, an explicit wideband-observation assumption. It does not model fading, multipath, coding, protocol stacks, antenna patterns, RF emissions, drone behavior, or TEMPEST leakage.

The twin is a one-feature prototype: it calibrates a nominal noise-power mean/variance from clean frames, scores upward standardized residuals, and updates only unflagged observations. Its threshold is not a universal detector setting. Treat its measured \(P_D\)/\(P_{FA}\) as results only for this simulation and scenario; validate richer models against held-out data before drawing deployment conclusions.
