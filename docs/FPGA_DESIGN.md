# FPGA Design

This document defines a board-independent reference architecture for the FPGA path. It specifies design and measurement obligations, not achieved timing or resource results: no FPGA part, tool version, clock constraints, or synthesis reports are yet committed.

## 1. Reference datapath

```text
Complex ADC samples
  -> sample/valid interface
  -> phase accumulator and complex mixer (DDC)
  -> anti-alias decimator (CIC optional)
  -> compensation / channel FIR
  -> correlator
  -> timestamped detection features
```

The FPGA is appropriate when sustained sample throughput, bounded reaction latency, or cycle-level determinism cannot be met by the software path under the same workload. It does not replace the scenario engine or scientific evaluation, and it does not guarantee lower latency by itself. Buffering, host transfers, clock crossings, and downstream actuation belong in the end-to-end measurement.

### Current RTL prototype

The first implemented hardware block is a four-tap signed streaming FIR at
[`fpga/vhdl/fir4_stream.vhd`](../fpga/vhdl/fir4_stream.vhd), with a deterministic
cocotb reference test at
[`fpga/tb/test_fir4_stream.py`](../fpga/tb/test_fir4_stream.py). The interface,
default coefficients, bit widths, and limits of the current timing evidence are
recorded in the [FIR reference report](../fpga/reports/fir4_reference.md).
This block is a datapath prototype, not a complete DDC: it has no NCO, mixer,
decimator, board constraints, synthesis result, or measured clock frequency.

### DDC and rate conversion

A \(P\)-bit phase accumulator advances by tuning word \(K\):

$$
\phi[n+1] = (\phi[n]+K) \bmod 2^P,\qquad
f_{LO} = \frac{K}{2^P}f_s.
$$

The mixer forms \(u[n]=x[n]\exp(-j\phi[n])\). A channel-select FIR then suppresses frequencies that would alias before decimation by \(D\):

$$
y[m] = \sum_{r=0}^{N_h-1} h[r]\,u[mD-r].
$$

A cascaded-integrator-comb (CIC) decimator is an optional low-cost first stage for large integer rate changes. For \(N\) stages, rate \(R\), and differential delay \(M\), its DC gain is \((RM)^N\); its passband droop and growth in word width must be handled by design and verified. A compensation FIR may follow. CIC is not a substitute for checking stopband alias rejection.

### FIR and correlator

For a finite impulse response filter, specify tap count, coefficient quantization, passband/stopband edges, ripple/attenuation targets, symmetry, decimation factor, and expected group delay. A symmetric \(N_h\)-tap linear-phase FIR has delay \((N_h-1)/2\) input-sample periods.

For a known reference sequence \(q[k]\), the complex correlator is

$$
c[m] = \sum_{k=0}^{L-1} y[m-k]q^*[k].
$$

Document normalization, input alignment, valid-window behavior, and thresholding separately. The correlator output is a feature for a calibrated detector, not a standalone determination of intent.

## 2. Fixed-point and arithmetic contract

Every interface and state variable must state signedness, integer/fractional bits, rounding mode, and overflow behavior. For an \(N\)-tap FIR with signed input width \(W_x\) and coefficient width \(W_h\), a conservative full-precision accumulator width is

$$
W_{acc} \ge W_x + W_h + \lceil\log_2 N\rceil.
$$

Tighter bounds may use the coefficient \(L_1\) norm, but must be derived and tested. For an \(N\)-stage CIC, the nominal worst-case growth is approximately \(\lceil N\log_2(RM)\rceil\) bits beyond the input width. State where truncation occurs; use explicit rounding and saturation/wrap behavior rather than relying on implicit language or tool rules. Compare fixed-point RTL against a bit-accurate reference model, not only floating-point output.

## 3. Timing, interfaces, and reproducibility

Design separately for **throughput** (accepted samples per second) and **latency** (sample/event to result). A pipelined implementation may accept one sample per clock while returning a result several cycles later; report both. Convert cycles to time using the measured/declared clock, and include filter group delay and all buffering in system latency.

Use explicit valid/ready or equivalent flow control, deterministic reset behavior, and documented clock-domain crossings. Constrain every clock and I/O path for the selected board. Do not waive timing paths without a reviewed justification. Board pin assignments belong in a board-specific constraints file; none are portable across unspecified boards.

For each measured implementation, record:

| Category | Required record |
|---|---|
| Configuration | FPGA part/speed grade, board, tool/version, source revision, clock constraints |
| Signal path | Sample format/rate, NCO width, decimation, FIR coefficients/taps, correlator length |
| Arithmetic | Widths, rounding/saturation, coefficient quantization |
| Performance | Clock achieved, initiation interval, cycles and seconds of latency, sustained throughput |
| Resources | LUT/logic, registers, DSP blocks, block RAM; power only when measured with method stated |
| Correctness | Test vectors, reference model/version, numerical error, overflow and reset results |

No utilization, latency, throughput, or power numbers should be stated until produced by a reproducible synthesis/implementation or measurement run on a named target.

## 4. Verification plan

Use a software golden model with fixed test vectors and recorded parameters. The HDL testbench should cover impulse, constant, in-band and out-of-band tones, passband/stopband boundaries, decimation alias cases, maximum/minimum fixed-point values, reset, and backpressure. Check cycle alignment as well as numerical output. Randomized tests should use recorded seeds.

GHDL can analyze and simulate VHDL; cocotb can drive the simulator from Python and compare traces with the golden model. A successful simulation is not proof of timing closure, synthesis correctness, or board-level behavior; report these as separate validation stages.

## 5. Selected references

1. E. B. Hogenauer, “An Economical Class of Digital Filters for Decimation and Interpolation,” *IEEE Transactions on Acoustics, Speech, and Signal Processing*, vol. 29, no. 2, pp. 155–162, 1981, [doi:10.1109/TASSP.1981.1163535](https://doi.org/10.1109/TASSP.1981.1163535). Foundational CIC-filter analysis.
2. R. E. Crochiere and L. R. Rabiner, *Multirate Digital Signal Processing*, Prentice Hall, 1983.
3. AMD, [FIR Compiler Product Guide (PG149)](https://docs.amd.com/r/en-US/pg149-fir-compiler), implementation options and generated FIR IP behavior.
4. AMD, [UltraScale Architecture DSP Slice User Guide (UG579)](https://docs.amd.com/r/en-US/ug579-ultrascale-dsp), device-specific arithmetic resources.
5. AMD, [Vivado Design Methodology (UG949)](https://docs.amd.com/r/en-US/ug949-vivado-design-methodology), timing-driven implementation and design methodology.
6. IEEE, [Std 1076-2019: VHDL Language Reference Manual](https://standards.ieee.org/standard/1076-2019.html). The project currently targets VHDL-2008; use tool-supported standard modes consistently.
7. [GHDL documentation](https://ghdl.github.io/ghdl/) and [cocotb documentation](https://docs.cocotb.org/en/stable/) for open-source simulation and Python-based co-simulation.

Vendor guides describe particular architectures and tools; they are implementation references, not independent performance evidence. Report results for the selected device and toolchain.
