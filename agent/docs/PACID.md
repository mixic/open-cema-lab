# PACID — Probabilistic Anomaly-Centric Interference Detection

**A dual-regime, residual-based anomaly detection system for electromagnetic espionage and drone defense.**

| Field | Value |
|---|---|
| Document ID | `PACID` |
| Version | `0.1.0` |
| Status | Draft — pending review |
| Parent specification | [`SDT.md`](SDT.md) |
| Implements concepts | C-2 (SDT), C-3 (THG), C-5 (RDR), C-8 (Adversarial Curriculum), C-9 (EDT) |
| Scope | Defensive electromagnetic resilience research |
| Document license | CC-BY-4.0 |
| Code license (referenced) | Apache-2.0 |
| Normative language | RFC 2119 (`MUST`, `MUST NOT`, `SHOULD`, `MAY`) |

---

## 1. Purpose and Scope

This document specifies **PACID**, the perception core of AEGIS-CEMA. PACID is the inference engine that turns raw spectral observations into calibrated anomaly probabilities, which then condition the Threat Hypothesis Graph and drive escalation through the Reflex–Deliberate–Reflect loop.

PACID is **not** a new agent. It is a component of `agent/deliberate/twin/` that replaces the earlier placeholder SDT implementation with a concrete, testable architecture.

### 1.1 Scope boundary

PACID is **defensive only**.

- It detects anomalies in the operator's own electromagnetic environment.
- It MUST NOT be used to locate, fingerprint, or interfere with systems the operator does not own or is not explicitly authorized to observe.
- All evaluation MUST occur in simulation, in a shielded enclosure, or in a conducted (cabled, attenuated) laboratory setup, consistent with the project's [Responsible Use](../../README.md#responsible-use) guidance.
- Regime A (espionage detection) MUST be evaluated only against the operator's own protected equipment, using the operator's own authorized emulation.

---

## 2. The Core Conceptual Shift

### 2.1 What existing systems do

Current drone-detection and anti-jamming systems are predominantly **taxonomic**: they classify signals into known categories — drone model, jamming type, legitimate protocol. Open-set extensions add rejection of unknown classes, but the unit of reasoning remains the *class*.

This works until the threat is novel, and then the entire detection pipeline becomes unreliable at the exact moment it matters most.

### 2.2 What PACID does instead

PACID inverts the logic:

> **Detection is not classification. Detection is the measurement of how far the observed spectrum deviates from a continuously updated, probabilistically characterized model of "the normal electromagnetic self."** Classification is an optional, downstream annotation — never a prerequisite for defense.

This is a shift from **signature matching** to **self-model residual detection**, applied simultaneously to two threat classes that existing work treats as disjoint problems.

### 2.3 The two threat regimes

| Regime | Threat | What PACID models as "normal" | What constitutes an anomaly |
|---|---|---|---|
| **A — Inward** | Electromagnetic espionage | The unintended emission baseline of protected equipment (TEMPEST envelope) | A new, persistent spectral correlation consistent with information-bearing leakage or with active observation of that leakage |
| **B — Outward** | Drone intrusion | The ambient RF occupancy and protocol mix of the protected airspace | A structured emitter whose temporal-spectral trajectory is probabilistically improbable under every known benign class |

### 2.4 Why unification matters

The two regimes share three structural properties that justify a single engine:

1. **The null hypothesis is empirical, not declarative.** In both regimes, "normal" is learned from observation, not specified by a signature database.
2. **The anomaly signal is a residual, not a match.** In both regimes, the quantity of interest is the deviation between prediction and observation.
3. **The decision output is a calibrated probability, not a label.** In both regimes, downstream escalation depends on confidence, not on category.

The shared structure enables a single probabilistic engine. The differing physics — very weak residuals in Regime A, much stronger and more structured residuals in Regime B — motivates the architecture decision in §4.

---

## 3. Scientific Claim

PACID's central claim is falsifiable and is tested in §9.

> **A single probabilistic residual engine, fed by a dual-head temporal-spectral attention encoder with a shared spectral head and separate temporal heads, and hardened by LLM-generated adversarial curricula, can detect both inbound electromagnetic espionage and outbound drone intrusion by modeling two different null hypotheses — without requiring prior threat signatures for either.**

**Falsification condition:** If, on held-out drone models and held-out espionage emulations, PACID fails to achieve a detection probability competitive with supervised baselines at a false-alarm rate below 1 %, the claim is not supported.

---

## 4. Architecture Decision Record — ADR-PACID-001

**Status:** Accepted<br>
**Date:** 2026-12-05<br>
**Decision:** Shared spectral head, separate temporal heads.

### 4.1 Context

PACID must process two regimes whose residuals differ by orders of magnitude in signal strength:

- **Regime A** residuals are extremely weak, buried in the equipment's own operational variation.
- **Regime B** residuals are strong and temporally structured (bursts, hops, cross-band correlation).

Three options were considered:

| Option | Description | Advantages | Disadvantages |
|---|---|---|---|
| **O1 — Fully shared encoder** | One encoder, one set of weights for both regimes | Fewest parameters; forces a unified notion of "spectral abnormality"; simplest to train jointly | Negative transfer risk: the strong Regime B gradients can swamp the weak Regime A residuals; Regime A may never learn |
| **O2 — Fully separate encoders** | Two independent encoders | Maximum specialization; each regime optimized independently | Duplicates attention machinery; weakens the "single engine" claim; roughly doubles parameter count |
| **O3 — Shared spectral head, separate temporal heads** | Common spectral-attention block; regime-specific temporal-attention blocks; shared fusion and scoring | Preserves unified spectral representation; respects the physics of each regime's temporal dynamics; parameter-efficient | Requires careful training scheduling to prevent the shared head from being dominated by Regime B |

### 4.2 Decision

**Adopt O3.**

### 4.3 Rationale

- **The spectral statistics of "unexpected energy" are structurally similar across regimes.** Both regimes ask: *is this energy distribution inconsistent with the modeled environment at this frequency?* A shared spectral head learns this once.
- **The temporal dynamics are fundamentally different.** An espionage probing pattern is slow, persistent, and low-amplitude. A drone signature is bursty, hopping, and cross-band. Sharing a temporal head would force one of them into a representation unsuited to its physics.
- **Parameter efficiency matters for latency.** The proposed deliberate tier operates under a 1 ms – 5 s budget. Fewer parameters may reduce inference cost, but latency MUST be measured on the target implementation rather than inferred from parameter count alone.
- **The "single engine" claim survives.** The shared spectral head and the shared fusion/scoring layer constitute the unified engine. Only the temporal interpretation is regime-specific, and this is a physics-driven split, not a conceptual one.

### 4.4 Consequences

- **Training scheduling MUST prevent spectral-head domination.** Regime B batches SHOULD be down-weighted during early training so that the shared spectral head learns Regime A's weak statistics first. The specific schedule is an open question (§11, Q-2).
- **Ablation A-PACID-2 (§9.3) MUST test O1 against O3.** If O1 performs comparably, the separate temporal heads are unnecessary complexity and SHOULD be reconsidered.
- **The shared spectral head MUST be evaluated for negative transfer** by measuring Regime A detection performance with and without joint training.

---

## 5. Architecture

### 5.1 Signal flow

```mermaid
flowchart TD
    IN[Wideband IQ / Spectrogram] --> PRE[Preprocessing<br/>STFT / normalization]

    PRE --> SH["Shared Spectral Head<br/>(spectral attention)"]

    SH --> THA["Temporal Head A<br/>(slow, persistent)"]
    SH --> THB["Temporal Head B<br/>(bursty, hopping)"]

    THA --> FUS[Shared Fusion Layer]
    THB --> FUS

    FUS --> RES["Latent Residual Vector<br/>(not a class label)"]

    RES --> BS["Bayesian Residual Scoring<br/>under SDT predictive distribution"]

    BS --> PROB["Calibrated Anomaly Probability<br/>p ∈ [0,1]"]

    PROB --> BANDS{Probability bands}
    BANDS -->|p < θ1| N[Normal<br/>reflex: no action]
    BANDS -->|θ1 ≤ p < θ2| D[Deliberate<br/>THG hypotheses,<br/>observe-only actions]
    BANDS -->|p ≥ θ2| H[High confidence<br/>reflex safe action,<br/>EDT entry, human escalation]

    RES --> EDT[Explainable Defense Trace<br/>residual vector + attention attribution]
    PROB --> EDT
```

### 5.2 Component contracts

| Component | Input | Output | MUST / SHOULD |
|---|---|---|---|
| **Preprocessor** | Wideband IQ or spectrogram | Normalized time-frequency representation | MUST be deterministic; MUST record STFT parameters in the experiment manifest |
| **Shared spectral head** | Normalized T-F representation | Spectral attention features | MUST be shared across both regimes |
| **Temporal head A** | Spectral features | Slow-persistence embedding | MUST be trained on Regime A data only |
| **Temporal head B** | Spectral features | Burst/hop embedding | MUST be trained on Regime B data only |
| **Fusion layer** | Regime-specific embedding | Latent residual vector | MUST output a vector, never a class label |
| **Bayesian scorer** | Residual vector + SDT predictive distribution | Calibrated probability | MUST be calibrated; MUST expose calibration diagnostics |
| **Band classifier** | Probability | RDR band assignment | Thresholds MUST be configurable and recorded per run |
| **EDT writer** | Residual + attention attribution + probability | Trace entry | MUST link every entry to its evidence |

### 5.3 Critical constraint

**The fusion layer MUST NOT output a class label.** This is the architectural expression of the core conceptual shift (§2.2). A class label anywhere in the detection path reintroduces the taxonomic assumption that PACID is designed to escape. Downstream components MAY assign labels to hypotheses, but the detector itself never does.

---

## 6. Regime A — Electromagnetic Espionage Detection

### 6.1 Threat model

The protected equipment emits unintended electromagnetic radiation. This radiation is information-bearing: TEMPEST-class research has long established that video interfaces, I/O circuits, and keyboards produce distinctive spectral signatures observable with SDR hardware.

PACID models two related but distinct concerns:

1. **Leakage presence.** The equipment emits more than its established baseline — possible component degradation or configuration change.
2. **Observation of leakage.** An external receiver is positioned to capture the leakage. This alters the local electromagnetic environment in subtle ways, and the residual engine is designed to detect these alterations.

### 6.2 Null model construction

The Regime A null model MUST be constructed under explicitly controlled conditions:

1. Equipment in known-clean configuration (known workloads, known peripherals, no external observers).
2. Long observation window sufficient to characterize operational variation (MUST exceed the slowest operational cycle of the equipment).
3. Baseline recorded with the same SDR front-end, gain settings, and antenna position used in operation.
4. Baseline MUST be versioned and dated; it MUST NOT be silently updated.

The null model is a **predictive distribution**, not a fixed spectrum. It characterizes how the emission varies, not what it is.

### 6.3 Residual definition

The residual for Regime A is the deviation between the predicted emission spectrum (conditioned on current operational state) and the observed spectrum. Because the signal is weak, the residual MUST be computed with:

- Narrowband analysis around established emission lines, not full-band,
- Coherent averaging over a window longer than the operational cycle,
- Explicit control for SDR gain drift (see §11, Q-3).

### 6.4 Anomaly interpretation

A high Regime A probability is evidence of **either** increased leakage **or** active observation. PACID MUST NOT distinguish between these two within the detector; distinction is the responsibility of the Threat Hypothesis Graph, which considers additional evidence such as the spatial pattern of the residual and the persistence of the anomaly across the operator's own probes.

---

## 7. Regime B — Drone Intrusion Detection

### 7.1 Threat model

An unauthorized aerial emitter enters the protected airspace. The emitter may be a known commercial drone model, an unknown model, a modified platform, or a custom emitter. Signature-based detection fails on the unknown cases, which is exactly the case that matters.

### 7.2 Null model construction

The Regime B null model characterizes the **ambient RF occupancy of the protected airspace**:

- The set of protocols present (Wi-Fi, Bluetooth, cellular, ISM devices),
- Their occupancy patterns over time,
- Their typical burst structure and channel usage,
- Their cross-band correlation structure.

The null model MUST be **continuously updated**, because the ambient environment is non-stationary (see [SDT.md](SDT.md) and its related-work discussion). Updates MUST be versioned and evaluated so adaptation does not silently absorb anomalous observations.

### 7.3 Behavioral discriminators

PACID does not classify drone modulation. It measures the probabilistic improbability of the observed temporal-spectral trajectory under the benign ambient model. The discriminators are behavioral:

| Discriminator | What it captures | Why benign classes fail to produce it |
|---|---|---|
| **Burst periodicity** | Control-link polling intervals | Consumer protocols have well-characterized periodicity; drone control loops often differ |
| **Frequency-hopping entropy** | Hop pattern unpredictability | Wi-Fi and Bluetooth have structured hopping; drone links often have different entropy profiles |
| **Power-vs-distance dynamics** | Signal strength changing with platform motion | Stationary infrastructure does not exhibit this dynamic |
| **Cross-band correlation** | Simultaneous control link and video downlink | A 2.4 GHz + 5.8 GHz joint appearance is a strong drone signature in dense ISM environments |
| **Trajectory coherence** | Consistency of the emitter's spectral behavior over time | Benign emitters are either stationary or follow predictable patterns |

### 7.4 Open-set by construction

Because the detector models the benign distribution rather than a set of threat signatures, **any** emitter whose behavior diverges from the benign distribution produces a residual — including unknown drone models, modified platforms, and custom emitters. This is the structural reason PACID generalizes to unseen threats, and it is the key difference from open-set classification frameworks that add rejection as a layer on top of a closed-set classifier.

---

## 8. Probabilistic Scoring and Calibration

### 8.1 The scoring layer

The Bayesian residual scorer converts the latent residual vector into a probability that the observation is inconsistent with the null model:

$$
p(\text{anomaly} \mid \text{residual}) = \frac{p(\text{residual} \mid \text{anomaly}) \, p(\text{anomaly})}{p(\text{residual})}
$$

In practice, the residual distribution under the null model is estimated from the SDT's predictive distribution, and the anomaly-conditional distribution is estimated from synthetic anomalies generated by the adversarial curriculum (C-8). Both estimates MUST be versioned and recorded.

### 8.2 Calibration is mandatory

A probability that is not calibrated is not a probability. The scorer MUST be calibrated on held-out data using standard methods (temperature scaling, isotonic regression, or Platt scaling) and MUST report calibration diagnostics (reliability diagram, Expected Calibration Error) alongside every benchmark result.

**Rationale:** The RDR escalation logic (§8.4) depends on the probability being meaningful. A miscalibrated detector will either over-escalate (wasting human attention) or under-escalate (missing threats).

### 8.3 Threshold selection

Thresholds θ₁ and θ₂ MUST be:

- Selected per deployment environment, not globally,
- Recorded in the experiment manifest,
- Justified by an explicit cost model (false-alarm cost vs. missed-detection cost),
- Reviewed whenever the null model is updated.

### 8.4 Mapping to the RDR loop

| Band | Condition | Reflex tier | Deliberate tier | Reflect tier |
|---|---|---|---|---|
| **Normal** | p < θ₁ | No action | No action | Logging only |
| **Elevated** | θ₁ ≤ p < θ₂ | No action | THG generates hypotheses; Countermeasure Genome proposes *observe-only* actions | Optional |
| **High** | p ≥ θ₂ | Pre-authorized safe action | Confirms or vetoes via THG | EDT entry; human escalation if severity exceeds threshold |

**Critical constraint:** observation-only actions are the default in the Elevated band. The agent MUST NOT execute mitigation on the basis of an unconfirmed anomaly.

---

## 9. Evaluation

### 9.1 Metrics

| Metric | Definition | Target |
|---|---|---|
| **Detection probability** (Regime B) | Fraction of drone-emitter episodes flagged at p ≥ θ₂ | ≥ 0.90 at FPR < 1 % |
| **Detection probability** (Regime A) | Fraction of espionage-emulation episodes flagged at p ≥ θ₂ | ≥ 0.80 at FPR < 1 % |
| **False-alarm rate** | Fraction of benign episodes flagged at p ≥ θ₂ | < 1 % |
| **Open-set generalization** | Detection probability on held-out drone models | ≥ 70 % of in-distribution performance |
| **Calibration error** | Expected Calibration Error over the full probability range | < 0.05 |
| **Detection latency** | Anomaly onset → first flag at p ≥ θ₁ | Reported; no target (tier-dependent) |
| **Cross-regime interference** | Regime A performance degradation when trained jointly with Regime B | < 10 % relative |
| **Adversarial robustness** | Detection probability under LLM-generated camouflage | ≥ 70 % of clean performance |

### 9.2 Baselines

PACID MUST be compared against:

1. **B-Energy:** classical energy-threshold detection with fixed thresholds.
2. **B-Sig:** signature-based drone RF detection using a commercial drone-signature database.
3. **B-CNN:** supervised CNN classifier on spectrograms, trained on known drone models.
4. **B-OSS:** open-set classifier with Mahalanobis rejection (representing the current state of the art in unknown-drone rejection).
5. **B-Oracle:** supervised classifier with access to the held-out threat classes (upper bound, not a fair comparison, reported for context).

### 9.3 Ablations

| Ablation | Removes | Tests |
|---|---|---|
| **A-PACID-1** | Bayesian scoring (replace with deterministic threshold) | Contribution of probabilistic calibration |
| **A-PACID-2** | Separate temporal heads (use O1 from ADR) | Justification of ADR-PACID-001 |
| **A-PACID-3** | Adversarial curriculum hardening | Contribution of C-8 to robustness |
| **A-PACID-4** | Regime A (train on Regime B only) | Cross-regime transfer; justification of unification |
| **A-PACID-5** | SDT continuous update (freeze null model) | Contribution of adaptation to non-stationarity |

### 9.4 Test protocol

- **Data splits MUST be held out at the threat-class level**, not the sample level. A drone model used in training MUST NOT appear in evaluation.
- **All experiments MUST record:** scenario files, seeds, null-model versions, calibration parameters, thresholds, and hardware isolation status.
- **Results MUST be reported for both regimes separately**, even when the engine is trained jointly.

---

## 10. Integration into AEGIS-CEMA

### 10.1 Module layout

```text
agent/deliberate/twin/pacid/
├── encoder/
│   ├── spectral_head.py       # Shared across regimes
│   ├── temporal_head_a.py     # Regime A only
│   └── temporal_head_b.py     # Regime B only
├── residual/
│   ├── bayesian_scorer.py
│   └── calibration/
├── regime_a/
│   ├── null_model.py          # TEMPEST baseline
│   └── residual.py
├── regime_b/
│   ├── null_model.py          # Ambient RF baseline
│   └── residual.py
├── hardening/
│   └── curriculum_interface.py  # Consumes C-8 LLM-generated scenarios
├── edt/
│   └── attribution.py         # Attention attribution for EDT evidence
└── tests/
```

### 10.2 Interface mapping

| PACID output | Consumed by | Purpose |
|---|---|---|
| Calibrated probability `p` | RDR band classifier | Escalation decision |
| Latent residual vector | THG (`hypothesis_engine/`) | Conditions hypothesis generation |
| Attention attribution | EDT (`explainer/`) | Evidence for every trace entry |
| Calibration diagnostics | Evaluation (`eval/`) | Reported with every benchmark |
| Null-model version | Experiment manifest | Reproducibility |

### 10.3 Fourth implementation path

PACID experiments MUST report their implementation path as `agent` and MUST state the hardware isolation status of the host.

---

## 11. Open Questions

These are unresolved and SHOULD be tracked as issues.

| ID | Question | Impact |
|---|---|---|
| **Q-1** | Can the shared spectral head learn Regime A's weak statistics without being dominated by Regime B? | Determines whether O3 is viable |
| **Q-2** | What training schedule prevents spectral-head domination? | Directly affects ADR-PACID-001 consequences |
| **Q-3** | How should SDR gain drift be controlled in Regime A residual computation? | Affects Regime A false-alarm rate |
| **Q-4** | Is the Bayesian scorer's calibration stable across environments, or must it be recalibrated per deployment? | Affects operational usability |
| **Q-5** | Does LLM-generated camouflage actually produce meaningful adversarial pressure, or does it produce trivially detectable artifacts? | Affects the value of C-8 hardening |
| **Q-6** | Can the two regimes be evaluated in a single physical testbed, or do they require separate measurement campaigns? | Affects evaluation cost |
| **Q-7** | What is the minimum null-model observation window for each regime? | Affects deployment procedure |

---

## 12. Safety and Governance

PACID follows the project's [Responsible Use](../../README.md#responsible-use) guidance and adds:

1. **Regime A scope.** Espionage detection MUST be evaluated only against the operator's own protected equipment, using the operator's own authorized emulation.
2. **Regime B scope.** Drone emulation MUST be conducted in a shielded or conducted setup, with the emulator under the operator's control.
3. **No third-party fingerprinting.** PACID MUST NOT be used to build emitter signatures for systems the operator does not own.
4. **Probability honesty.** If calibration fails, the detector MUST fail *safe* — reporting low confidence rather than overconfident probabilities.
5. **Null-model integrity.** The null model is a security artifact. It MUST be integrity-protected against tampering and every update MUST be versioned.
6. **Trace completeness.** Every high-band anomaly MUST produce an EDT entry with attention attribution, even if the anomaly is later determined to be benign.

---

## 13. References

### 13.1 Cited — verification status

> **Citation hygiene:** The literature-derived figures below are reported as they appeared in the source survey for this specification. Each MUST be verified against the primary source before this document is cited in a publication. Numbers marked ⚠ are **unverified pending confirmation**.

| Contribution | Source | Status |
|---|---|---|
| Transformer-based passive RF threat detection, ⚠ 0.93 detection probability at ⚠ 29 ms latency | *Survey reference — pending* | ⚠ Verify |
| Attention-based RF fingerprinting, ⚠ 99.70 % drone classification accuracy | *Survey reference — pending* | ⚠ Verify |
| Open-set drone recognition via dual-branch Transformer + Mahalanobis rejection | *Survey reference — pending* | ⚠ Verify |
| Dual-probability attention (DPAM), Bayesian jamming detection, ⚠ 60 % false-alarm reduction | *Survey reference — pending* | ⚠ Verify |
| Attention-residual spectrum anomaly detection, ⚠ +47 % AUC under adversarial samples | *Survey reference — pending* | ⚠ Verify |
| TEMPEST side-channel spectral signatures observable via SDR | *Survey reference — pending* | ⚠ Verify |
| SDR-based drone RF detection in 2.4/5.8 GHz ISM with deep learning | *Survey reference — pending* | ⚠ Verify |
| YOLOv5 spectrogram detection, ⚠ 90.82 % accuracy, ⚠ 27 FPS | *Survey reference — pending* | ⚠ Verify |

**TODO (blocking for any publication):** Replace every `⚠ Verify` entry with a full bibliographic record (authors, title, venue, year, DOI/URL) and confirm the numeric claim against the primary source. Keep these markers intact until each item is verified.

### 13.2 Related work — spectral digital twins

Digital-twin terminology in wireless spectrum research varies, including *digital twin channel*, *radio environment digital twin*, and *electromagnetic digital twin*. These works inform PACID's model-residual and belief-state design; they do not establish PACID's dual-regime claim.

1. A. Schösser, F. Burmeister, P. Schulz, and G. Fettweis, “Leveraging the Digital Twin Channel for Spectrum Anomaly Detection: An Experimental Study,” *2025 IEEE 5th International Symposium on Joint Communications & Sensing (JC&S)*, pp. 1–6, 2025. [doi:10.1109/JCS64661.2025.10880629](https://doi.org/10.1109/JCS64661.2025.10880629). The authors compare measured and twin-predicted channel frequency responses and report missed-detection results at a stated false-positive rate on workshop measurements; those figures are setup-specific and are not PACID results.
2. T. E. Bogale, W. Edmonson, and A. Eroglu, “Digital Twin Integrated Cooperative Spectrum Sensing,” *Proceedings of the ACM Workshop on Digital Twins over NextG Wireless Networks*, pp. 35–40, 2026. [doi:10.1145/3842434.3844966](https://doi.org/10.1145/3842434.3844966). The authors describe posterior occupancy beliefs, node-trust estimates, and adaptive sensing in a cooperative sensing framework.
3. Z. An, L. Shangguan, J. Kaewell, P. Pietraski, and K. Jamieson, “RadioTwin: A Digital Building Material Twin for Wideband, Cross-link, Cross-band Wireless Channel Prediction,” *IEEE International Symposium on Dynamic Spectrum Access Networks (DySPAN)*, pp. 1–10, 2025. [doi:10.1109/DYSPAN64764.2025.11115919](https://doi.org/10.1109/DYSPAN64764.2025.11115919).

The project-specific contribution remains a hypothesis: integrating residual evidence with PACID's temporal reasoning and the RDR defense loop may improve detection and response. This must be tested against declared baselines and held-out scenarios.

### 13.3 Methodological background

- GNU Radio Project. *GNU Radio Manual and Wiki.* https://wiki.gnuradio.org/
- cocotb — Coroutine-based cosimulation testbench environment. https://www.cocotb.org/
- PyO3 — Rust bindings for Python. https://pyo3.rs/

---

## 14. Roadmap

| Phase | Milestone | Exit criterion |
|---|---|---|
| **P-PACID-0** | ADR review | ADR-PACID-001 accepted or revised |
| **P-PACID-1** | Encoder implementation | Shared spectral head + separate temporal heads implemented and unit-tested |
| **P-PACID-2** | Regime B null model | Ambient RF baseline constructed on simulation scenarios |
| **P-PACID-3** | Regime A null model | TEMPEST baseline constructed on controlled equipment |
| **P-PACID-4** | Bayesian scorer + calibration | Calibration ECE < 0.05 on held-out data |
| **P-PACID-5** | Baseline comparison | PACID vs B-Energy, B-Sig, B-CNN, B-OSS |
| **P-PACID-6** | Ablation study | A-PACID-1 through A-PACID-5 reported |
| **P-PACID-7** | Adversarial hardening | Robustness under LLM-generated camouflage measured |
| **P-PACID-8** | Publication | Full benchmark report in `results/agent/pacid/` |

---

## 15. Changelog

| Version | Date | Change |
|---|---|---|
| `0.1.0` | 2026-12-05 | Initial specification. Defines the core conceptual shift, two regimes, ADR-PACID-001 (shared spectral head, separate temporal heads), scoring and calibration, evaluation protocol, integration, open questions, and citation-hygiene policy. |

---

> *PACID — detect the deviation, not the label. Observe, do not disturb.*