# Spectral Digital Twin (SDT)

## Purpose and terminology

The **Spectral Digital Twin** is Open CEMA Lab's working name for a versioned, uncertainty-aware model of an authorized radio environment. The terminology is not standardized: related work uses terms such as *digital twin channel*, *radio environment digital twin*, *spectrum digital twin*, and *electromagnetic digital twin*. The concept is established in adjacent research; this project does not claim to invent it.

The project's research question is narrower: can a predictive environmental model supply calibrated residual evidence to a defensive, simulation-first system, and can that evidence improve decisions when integrated with temporal reasoning and mitigation evaluation? The proposed integration is a hypothesis to test, not an established result.

## Model and outputs

At time \(t\), let \(y_t\) be a measured feature vector (for example, channel frequency response, power spectral density, occupancy, or receiver residuals), and let \(z_t\) represent the twin's latent state: baseline, occupancy belief, operating context, and model uncertainty. The one-step prediction and innovation are

$$
\hat y_{t|t-1}=g(z_{t-1},u_t),\qquad e_t=y_t-\hat y_{t|t-1}.
$$

For a real-valued feature vector with predictive covariance \(\Sigma_t\), a normalized discrepancy is

$$
d_t=e_t^\mathsf{T}\Sigma_t^{-1}e_t.
$$

For complex-valued features, use the Hermitian form \(e_t^\mathsf{H}\Sigma_t^{-1}e_t\). Covariance regularization, missing features, and out-of-distribution observations must be handled explicitly. A high residual means the model did not predict the observation; it is **not** by itself proof of interference, a particular emitter, or intent.

The twin should expose more than a binary flag:

- predicted features, residuals, and uncertainty;
- anomaly score and calibration version;
- occupancy or hypothesis beliefs, where such a probabilistic model is implemented;
- provenance: sensor configuration, time window, model version, and scenario/seed in simulation.

The Threat Hypothesis Graph may consume this evidence, but detection and hypothesis classification should remain distinguishable.

## Update and validation principles

1. Construct the null model from authorized, labeled nominal data and preserve a held-out evaluation split.
2. Track model drift separately from anomaly evidence. Do not silently absorb a flagged observation into the baseline; version updates and evaluate adaptation against both abrupt changes and benign drift.
3. Calibrate thresholds on validation scenarios, then report \(P_D\), \(P_{FA}\), ROC curves, and uncertainty on held-out scenarios. A probability score is not calibrated merely because it lies in \([0,1]\).
4. Compare residual-based detection with fixed energy thresholds and other declared baselines under matched scenarios, seeds, and observation budgets.
5. Test sensitivity to sensor/gain drift, missing data, channel changes, model mismatch, and calibration duration. Report conditions under which the twin abstains or loses confidence.

## Scope of the first simulation prototype

The initial Monte Carlo prototype is deliberately simpler than a full radio-environment twin: it models per-channel nominal noise-power estimates, clean calibration frames, an online residual detector, and a small set of channel-selection policies. It is an algorithmic test harness, not a ray-traced environment, RF propagation model, drone detector, TEMPEST measurement, or hardware validation. These richer regimes require separately justified data and validated measurement models. See the [Monte Carlo tutorial](../../docs/TUTORIALS/MONTE_CARLO.md).

## Related work: digital twins in spectrum management

### Digital-twin channel residuals

Schösser, Burmeister, Schulz, and Fettweis compare measured channel frequency response (CFR) with a radio-environment digital twin's predicted CFR and use deviations as spectrum-anomaly evidence. Their abstract reports a missed-detection rate below 0.1% at 1% false-positive rate on workshop measurement data; adding a CFR non-smoothness feature is reported to reduce the miss rate to \(4\times10^{-5}\) at the same false-positive rate. These are the authors' reported results for their measurement setup, not results reproduced by Open CEMA Lab [1].

### Cooperative spectrum sensing and belief state

Bogale, Edmonson, and Eroglu describe a digital-twin-driven cooperative spectrum-sensing framework that assimilates soft sensing evidence into posterior occupancy beliefs and node-trust scores, predicts near-future occupancy, and adapts sensing thresholds, fusion weights, and scheduling. This is directly relevant to a future probabilistic SDT, while remaining distinct from the current single-feature residual prototype [2].

### Channel prediction and broader electromagnetic twins

RadioTwin studies a digital building-material twin for wideband, cross-link, cross-band wireless channel prediction [3]. Xidian University's Nan Cheng has also presented an electromagnetic-digital-twin vision for continuous electromagnetic-environment perception; this is a research perspective, not a quantitative validation of this project's detector [4].

These works establish active neighboring research directions, not proof that one model can detect every threat regime or improve defensive decisions. In particular, the proposed integration of SDT residuals with PACID's two regimes and the RDR decision loop remains an empirical question.

## References

1. A. Schösser, F. Burmeister, P. Schulz, and G. Fettweis, “Leveraging the Digital Twin Channel for Spectrum Anomaly Detection: An Experimental Study,” *2025 IEEE 5th International Symposium on Joint Communications & Sensing (JC&S)*, pp. 1–6, 2025. [doi:10.1109/JCS64661.2025.10880629](https://doi.org/10.1109/JCS64661.2025.10880629).
2. T. E. Bogale, W. Edmonson, and A. Eroglu, “Digital Twin Integrated Cooperative Spectrum Sensing,” *Proceedings of the ACM Workshop on Digital Twins over NextG Wireless Networks*, pp. 35–40, 2026. [doi:10.1145/3842434.3844966](https://doi.org/10.1145/3842434.3844966).
3. Z. An, L. Shangguan, J. Kaewell, P. Pietraski, and K. Jamieson, “RadioTwin: A Digital Building Material Twin for Wideband, Cross-link, Cross-band Wireless Channel Prediction,” *IEEE International Symposium on Dynamic Spectrum Access Networks (DySPAN)*, pp. 1–10, 2025. [doi:10.1109/DYSPAN64764.2025.11115919](https://doi.org/10.1109/DYSPAN64764.2025.11115919).
4. N. Cheng, “Intelligent Construction of Electromagnetic Digital Twin,” invited talk, IEEE ICCC 2025. [Speaker and talk abstract](https://iccc2025.ieee-iccc.org/prof-nan-cheng).
