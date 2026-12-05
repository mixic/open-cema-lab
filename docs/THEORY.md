# Signal-Processing Theory

This note defines the signal model and evaluation principles for Open CEMA Lab. It is a research framework for reproducible simulation and authorized, shielded or conducted laboratory validation—not an operational guide for transmitting interference.

## 1. Discrete-time model

For a complex-baseband receiver, use

$$
x[k] = (s*h_c)[k] + i[k] + w[k],
$$

where \(s[k]\) is the intended waveform, \(h_c[k]\) is the channel impulse response, \(i[k]\) is a scenario-controlled impairment, and \(w[k]\) is receiver noise. The model may additionally include timing and carrier-frequency offsets, phase noise, quantization, and multipath. Keep the clean-signal, channel, impairment, and receiver-noise terms separately observable so each experiment can be reproduced and ablated.

Sampling and rate conversion are part of the model, not bookkeeping: a sampled signal represents only the band admitted by the analog front end and anti-alias filter. Decimation by \(D\) must be preceded by adequate low-pass filtering; otherwise out-of-band energy folds into the retained band and can be mistaken for an in-band event [1, 2].

## 2. Receiver processing and detection

A useful reference chain is:

1. **Digital down-conversion (DDC):** multiply by a numerically controlled complex sinusoid to translate the selected channel to baseband.
2. **Channel selection and rate conversion:** low-pass filtering followed by decimation; account for filter passband, stopband, group delay, and alias rejection.
3. **Synchronization and demodulation:** estimate timing/carrier parameters, apply the selected detector or equalizer, then decode.
4. **Feature extraction and decision:** compute link-quality and spectral features, compare observations with a calibrated baseline, and report a decision with its evidence.

For a known finite-energy template \(q[k]\) in additive white Gaussian noise, the matched filter \(q^*[-k]\) maximizes output signal-to-noise ratio at the sampling instant. This result is conditional on the assumed signal and noise model; timing error, channel mismatch, colored noise, and unknown parameters require corresponding estimation or whitening and must be represented in evaluation [2, 3].

Frame threat detection as a statistical decision. For example, \(H_0\) denotes the nominal modeled environment and \(H_1\) a modeled deviation. A detector maps observations to a statistic \(T(x)\) and compares it with a threshold. Report the resulting receiver-operating characteristic—probability of detection \(P_D\) against probability of false alarm \(P_{FA}\)—rather than claiming a universal threshold. Energy, spectral flatness, correlation, and cyclostationary features are complementary measurements, not labels of intent; cyclostationarity can expose periodic structure in modulated signals but does not by itself identify a cause [4].

The Spectral Digital Twin (SDT) can be expressed as a prediction and innovation:

$$
\hat{x}[k] = f_\theta(z_k), \qquad e[k] = x[k] - \hat{x}[k],
$$

where \(z_k\) is the modeled operating context and \(e[k]\) is the residual. Calibrate residual statistics on held-out nominal scenarios and measure false alarms under legitimate drift. A residual is evidence of model mismatch, not proof of an adversary; the explanation and action layers must preserve that distinction.

## 3. Metrics and experimental controls

- **BER:** erroneous decoded bits divided by compared bits. State coding, frame selection, and whether undecodable frames count as errors.
- **EVM:** \(\sqrt{\sum_k |y_k-y_k^{ref}|^2 / \sum_k |y_k^{ref}|^2}\), with synchronization, normalization, and reference-symbol conventions stated.
- **Detection:** report \(P_D\), \(P_{FA}\), ROC or precision-recall curves, and the decision threshold selected on validation data.
- **Latency:** measure from a defined input event (such as the first affected sample) to a timestamped detector output or mitigation command. Separate algorithmic, buffering, transfer, and actuation delay.
- **Throughput:** valid samples or decoded payload delivered per unit time, with sample rate, packetization, and dropped samples reported.

For every comparison, hold waveform, channel, scenario parameters, random seeds, input data, and metric definitions constant. Compare software and FPGA paths at equivalent algorithms and precision; report quantization effects and include host/accelerator transfer overhead. An FPGA may improve deterministic latency or sustained throughput, but it is not inherently faster for every workload. Report measured results rather than infer them from device specifications.

## 4. Selected references

1. A. V. Oppenheim and R. W. Schafer, *Discrete-Time Signal Processing*, 3rd ed., Pearson, 2010. Sampling, discrete-time systems, FIR design, and multirate processing.
2. MIT OpenCourseWare, [6.341 Discrete-Time Signal Processing](https://ocw.mit.edu/courses/6-341-discrete-time-signal-processing-fall-2005/). University lecture notes on sampling, decimation, interpolation, FIR/IIR design, and multirate methods.
3. S. M. Kay, *Fundamentals of Statistical Signal Processing, Volume II: Detection Theory*, Prentice Hall, 1998.
4. W. A. Gardner, “Exploitation of Spectral Redundancy in Cyclostationary Signals,” *IEEE Signal Processing Magazine*, vol. 8, no. 2, pp. 14–36, 1991, [doi:10.1109/79.81007](https://doi.org/10.1109/79.81007).
5. Stanford University, [EE 261: The Fourier Transform and Its Applications](https://web.stanford.edu/class/ee261/EE_261.html), course materials.
6. GNU Radio, [3.10 manual and API reference](https://www.gnuradio.org/doc/doxygen/), for the software receiver and flowgraph context.

This is a selected bibliography, not an exhaustive survey. The project should add domain-specific papers as scenarios and implementations are experimentally established.
