# Monte Carlo run: `mc-20261205-seed-20261205`

Reproducible 1,000-trial run of the documented baseline scenario, using seed
`20261205`.

## Files

- [`results.json`](results.json): strategy metrics and pooled digital-twin detector metrics.
- [`manifest.json`](manifest.json): command, seed, trial count, source revision, and results checksum.
- [`environment.json`](environment.json): Python and operating-system details.

## Reproduce

Run from the repository root with Python 3.10 or later:

```powershell
python -m simulation.monte_carlo --trials 1000 --seed 20261205 --output results/mc-20261205-seed-20261205/results.json
```

The simulation uses the Python standard library. The source revision and output
SHA-256 are recorded in the manifest. This run was made from that revision
while license/documentation edits were pending; the simulation code changes
were license headers only.

## Interpretation limits

This is the project's simplified BPSK/AWGN baseline, not a radio propagation,
hardware, or operational test. The policies observe all candidate channels
and can react to measurements from the same frame; there is no sensing or
actuation delay. The near-perfect adaptive policy metrics in this scenario
must not be generalized beyond these assumptions. See the [Monte Carlo
tutorial](../../docs/TUTORIALS/MONTE_CARLO.md) for the model details.
