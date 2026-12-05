# Open CEMA Lab

**A reproducible simulation framework for cyber-electromagnetic effects, SDR signal processing, and FPGA-based detection.**

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://www.apache.org/licenses/LICENSE-2.0)
[![HDL: CERN-OHL-S-2.0](https://img.shields.io/badge/HDL-CERN--OHL--S--2.0-lightgrey.svg)](https://ohwr.org/cern_ohl_s_v2.txt)
[![Docs: CC-BY-4.0](https://img.shields.io/badge/Docs-CC--BY--4.0-green.svg)](https://creativecommons.org/licenses/by/4.0/)
[![GNU Radio 3.10](https://img.shields.io/badge/GNU%20Radio-3.10-orange.svg)](https://www.gnuradio.org/)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Rust 1.75+](https://img.shields.io/badge/Rust-1.75%2B%20(optional)-b7410e.svg)](https://www.rust-lang.org/)
[![VHDL-2008](https://img.shields.io/badge/VHDL-2008-purple.svg)](https://www.eda-twiki.org/cgi-bin/view.cgi/P1076/WebHome)

![Python](https://img.shields.io/badge/Code-Python-3776AB?logo=python&logoColor=white)
![C++](https://img.shields.io/badge/Code-C%2B%2B-00599C?logo=cplusplus&logoColor=white)
![Rust](https://img.shields.io/badge/Code-Rust-000000?logo=rust&logoColor=white)

---

## Current Status

### Implemented

- Reproducible, standard-library [Monte Carlo runner](simulation/runner.py) and [CLI](simulation/monte_carlo.py), with [baseline strategies](simulation/strategies.py) and a residual-based [digital twin](simulation/digital_twin.py). The fixed-seed, 1,000-trial [run record](results/mc-20261205-seed-20261205/README.md) includes its results, manifest, and environment.
- Four-tap signed [FIR RTL](fpga/vhdl/fir4_stream.vhd) and [cocotb testbench](fpga/tb/test_fir4_stream.py). The interface and cycle-level contract are in the [FIR reference report](fpga/reports/fir4_reference.md). The cocotb test has not yet been run because GHDL is unavailable in the current environment; no target timing or resource measurements are claimed.

### Scaffolded

- AEGIS-CEMA design documents, including [PACID](agent/docs/PACID.md) and the [Spectral Digital Twin concept](agent/docs/SDT.md); no agent runtime is implemented.
- The [Rust directory](rust/) is a placeholder; no Rust reference baseline is implemented.

### Planned

- DDC and correlator RTL, board-specific constraints, synthesis and timing measurements.
- Rust software baseline and executable AEGIS-CEMA reflex, deliberate, and reflect tiers.

**Licensing:** software is Apache-2.0, HDL is CERN-OHL-S-2.0, and documentation is CC-BY-4.0, as indicated by the badges above.

---

## Overview

**Open CEMA Lab** is an open, reproducible framework for studying **Cyber-Electromagnetic Activities (CEMA)** in a controlled, simulated, and laboratory environment. It allows researchers, students, and engineers to:

- model wireless communication waveforms (ASK, FSK, QPSK, OFDM, spread spectrum),
- emulate electromagnetic interference and protocol-level threats in **simulation only**,
- analyze the effects on the receiver signal-processing chain,
- compare **software (GNU Radio / Python / Rust)** and **hardware (FPGA / VHDL)** implementations of detection and mitigation,
- evaluate resilience metrics such as BER, EVM, latency, and throughput.

The project is explicitly designed to answer the question that dominates modern SDR engineering:

> **Why do we need FPGAs in cyber-electromagnetic systems, and when does hardware acceleration actually matter?**

Open CEMA Lab is intended as a **research, teaching, and laboratory validation** platform. It is not a tool for interfering with real-world communication systems.

---

## Motivation

Modern communication, sensor, and navigation systems are increasingly exposed to electromagnetic interference, spoofing, and replay threats. Analyzing these effects requires more than a spectrum analyzer: it requires a **reproducible, observable, and instrumented signal chain**.

Two observations motivate this project:

1. **Simulation must be reproducible.** Results in CEMA research are often hard to compare because setup, waveforms, and metrics differ between publications. Open CEMA Lab defines a fixed experiment format, fixed metrics, and versioned scenarios.
2. **The FPGA is not optional.** High sample rates, low-latency detection, and deterministic mitigation demand hardware parallelism that general-purpose processors cannot provide. This project makes that trade-off measurable — and therefore needs a **fair software baseline** to compare against.

---

## Scientific Scope

### Research questions

1. How do different interference and spoofing strategies propagate through a complete receiver chain, and which processing stage is most affected?
2. What is the measurable difference in **latency** and **throughput** between a GPP-based and an FPGA-based detector for the same task?
3. Which anomaly-detection features (energy, spectral flatness, EVM, BER dynamics) remain robust under realistic channel conditions?
4. How quickly can an FPGA-based mitigation react to a detected threat compared to a software loop?

### In scope

- Simulation of waveforms, channels, and threats in GNU Radio and Python.
- A **Rust reference implementation** of the performance-critical software baseline, so that the FPGA comparison is not distorted by interpreter overhead.
- FPGA reference implementations of DDC, FIR filtering, and correlation in VHDL.
- Detection and mitigation logic, evaluated against defined metrics.
- Laboratory validation with SDR hardware in **shielded or conducted setups**.

### Out of scope

- Operation against real, third-party, or public communication systems.
- Any procedure intended to disrupt radio services.
- Operational parameters for real-world deployment.

See [Responsible Use](#responsible-use).

---

## Technology Stack and Language Strategy

Open CEMA Lab uses a **Python-first, Rust-optional** architecture. This is a deliberate scientific decision, not an accident of tooling.

### The decision

| Layer | Language | Rationale |
|---|---|---|
| Experiment orchestration (`simulation/scenarios/`, `simulation/analysis/`) | **Python** | Iteration speed, plotting, YAML, community familiarity |
| GNU Radio flowgraphs (`gnuradio/flowgraphs/`) | **Python** | Native GNU Radio application layer |
| Custom GNU Radio blocks (`gnuradio/python_blocks/`) | **Python / C++** | C++ only where GNU Radio itself requires it for performance |
| **Software baseline for FPGA comparison** (`rust/`) | **Rust** | Isolates hardware-acceleration benefit from interpreter overhead |
| HDL testbenches (`fpga/tb/`) | **Python (cocotb)** | Standard, mature, integrates with GHDL and Verilator |
| FPGA implementation (`fpga/vhdl/`) | **VHDL** | Required by the project and the reference job profile |

### Why Python is the default

- **GNU Radio is the ecosystem this project is built around, and it speaks Python.** GNU Radio's architecture is designed so that applications are written in Python while the performance-critical signal-processing path runs in C++ underneath. Choosing Python inherits the largest library of existing blocks, tutorials, and community support.
- **Python is the glue language of scientific computing.** Scenario orchestration, parameter sweeps (JSR, SNR, sample rate), YAML manifests, plotting, and results management are exactly what Python excels at.
- **The FPGA tooling assumes Python.** GHDL and Verilator integrate cleanly with Python via cocotb. Forcing orchestration into Rust would slow iteration for no scientific benefit.

### Why Rust is included — and where

- **Rust is 10–50× faster than Python for tight DSP loops.** A concrete SDR example: FM demodulation of 96,000 samples takes ~50–100 ms in Python (cannot keep up with real time) versus ~2–3 ms in Rust at ~5% CPU.
- **This matters for the science, not just for speed.** If the project compares a *Python* software path against an *FPGA* path, the result conflates two effects: interpreter overhead and missing hardware acceleration. A **Rust baseline removes the interpreter overhead**, so the measured FPGA benefit reflects the hardware itself. This is the strongest possible software reference point.
- **The Rust SDR ecosystem is real and growing:**
  - `rustradio` — a GNU-Radio-style block graph library in Rust ("easier to get right than C++", "faster than Python").
  - `rust-soapysdr` — SoapySDR bindings for RTL-SDR, HackRF, USRP, LimeSDR, BladeRF, Airspy.
  - `rtl-sdr-rs` and `seify` — pure-Rust and native SDR hardware interfaces.
  - `reticle` — a VHDL/Verilog compiler written in Rust, with synthesis, formal verification, and FPGA backends; its Rust co-simulation API allows HDL testbenches written as `#[test]`s.

### The honest trade-offs

- **GNU Radio is far more mature than any Rust DSP framework.** `rustradio` itself lists this as its main disadvantage. Rust is therefore used *selectively*, not as the framework language.
- **Custom GNU Radio blocks in Rust add friction.** GNU Radio's out-of-tree system is built around C++ and Python. If a block must live inside a GNU Radio flowgraph and needs native speed, **C++ is the path of least resistance**.
- **Rust is optional.** A contributor who only wants to run simulations or extend scenarios needs no Rust toolchain at all.

### Practical rule

> **Python for orchestration and flowgraphs. Rust for the performance-critical software baseline. VHDL for the FPGA. Cocotb for testbenches.** Extract a function into Rust (via PyO3) only when measurements show that the Python glue — not the DSP chain — is the bottleneck.

---

## Architecture

```mermaid
flowchart LR
    subgraph TX["Transmitter Model"]
        A1[Waveform Library<br/>ASK · FSK · QPSK · OFDM · DSSS]
    end

    subgraph CH["Channel & Threat Model"]
        B1[Channel Model<br/>AWGN · Multipath · Fading]
        B2[Threat Emulation<br/>Barrage · Spot · Replay · Protocol Fuzz]
        B3[Scenario Engine<br/>Python]
    end

    subgraph RX["Receiver Chain"]
        C1[SDR Frontend / ADC Model]
        C2[FPGA Path<br/>DDC · FIR · Correlator]
        C3[Software Path<br/>GNU Radio DSP / Rust baseline]
        C4[Demodulator & Decoder]
    end

    subgraph DET["Detection & Mitigation"]
        D1[Anomaly Detector<br/>Energy · Flatness · EVM · BER]
        D2[Mitigation Logic<br/>Notch · Hopping · Fallback]
    end

    subgraph EVAL["Evaluation"]
        E1[Metrics Engine<br/>BER · EVM · Latency · Throughput]
        E2[Reports & Plots]
    end

    A1 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> C1
    C1 --> C2
    C1 --> C3
    C2 --> C4
    C3 --> C4
    C4 --> D1
    D1 --> D2
    D2 --> C2
    D1 --> E1
    C2 --> E1
    C3 --> E1
    E1 --> E2
```

---

## Run the Monte Carlo Baseline

The first simulation compares a fixed-channel policy, reactive minimum-noise selection, and a residual-based digital-twin policy:

```powershell
python -m simulation.monte_carlo --trials 1000 --seed 20261205 --output results/monte_carlo_baseline.json
```

It uses Python's standard library and runs entirely in simulation. See the [Monte Carlo tutorial](docs/TUTORIALS/MONTE_CARLO.md) for the model assumptions, metrics, strategy extension API, and [example report](results/monte_carlo_baseline.json).

## Run the FIR testbench

With GHDL installed, install the cocotb test dependency and run the bit-exact FIR tests:

```powershell
python -m pip install -r fpga/requirements-test.txt
python fpga/tb/run.py
```

See the [FIR reference report](fpga/reports/fir4_reference.md) for the RTL contract and validation limits.

---

## Responsible Use

Use the simulation framework for research and education in controlled environments. Any hardware validation must use a shielded enclosure or conducted setup and comply with applicable regulations. Do not use the project to interfere with real, third-party, or public communication systems.
