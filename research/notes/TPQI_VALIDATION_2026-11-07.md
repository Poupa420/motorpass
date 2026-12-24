# TPQI validation — 2026-11-07

Deviations D-199 (TPQI v2) and D-200 (loss-split bug). Code: `app/tpqi_v2.py`. Evidence scripts: `scripts/validate_tpqi_v2.py` (independent, no app imports) and `scripts/tpqi_v2_operating_characteristic.py`.

## 1. Bottom line

- **TPQI v1 (the report's index) cannot be validated.** Its only promised test (Spearman ρ with the Polarisation Index > 0.70) cannot run on rewound motors. Its targets, kernels and weights have no source. It does not respond to the defects a bad rewind actually causes.
- **TPQI v2 measures what the repair standard defines as rewind quality.** That definition is equivalence to the original winding: the same resistance and no added losses. v2 compares a rewound motor against a reference for *that* motor and decides against a sourced loss tolerance (15 %).
- **What is proven today:**
  - v2's physical input (no-load core + friction + windage loss) reproduces within 0.7–3.1 % across independent runs on all three motors.
  - With this rig's measured noise, v2 detects defects larger than the tolerance 96–99 % of the time and never wrongly calls an acceptable rewind degraded.
  - v1 stays at 70/MED for any amount of thinner wire and for core damage up to +50 %.
- **What is not yet proven** is criterion validity on real rewinds. That needs physical tests with known ground truth: seeded faults, before/after pairs and reference twins (§7).
- **None of the three tested motors can get a v2 verdict yet.** Their reference (pre-rewind state, a new twin, or OEM data) was never recorded. v2 says so (NOT ASSESSABLE) instead of guessing.

## 2. What was promised, and why v1 cannot be defended

| # | Finding | Evidence |
|---|---|---|
| 1 | The promised validation is impossible | Report §8.1 / §11 / p. 23: "Spearman correlation coefficient above 0.70 between TPQI and PI". Every rewound winding saturates the megger: #1 and #2 read ≥ 2000 MΩ (meter maximum) at 1 and 3 min, as does archived 24072026#1. #3 has no 10-min reading. A ratio of clipped readings is undefined. AR100-2025 §4.2.2: PI "may not apply to random winding machines"; if IR1min > 5000 MΩ, PI "may not be meaningful". |
| 2 | Two different TPQIs exist | Report Eq 4.20–4.22: I* threshold 0.55, PF threshold 0.72, stepped scores, veto. Code: targets 0.35 and 0.22, triangular kernels, no veto. |
| 3 | The targets have no source and the data contradicts them | No published single-phase I_NL/I_FL band was found; the sources range from about 25 % to nearly 100 %. Two GAMAK 1.5 kW 2-pole windings with 0.98 mm and 0.70 mm wire both draw 0.89·I_FL at no load. That is the design, not the rewind, yet v1 scores it 0. |
| 4 | The sub-scores are pinned at their extremes | #1 (100, 0, 100); #2 (100, 0, 40); #3 (0, 100, 0). S_Ra = 100 on #1/#2 because R_nominal *is* the R_meas reading (D-190). #3's R_nominal is a per-kW lookup with a recorded spread of about 30 % between makers. |
| 5 | v1 is blind to rewind defects | §5.3: under shop practice v1 stays 70/MED for any wire-area cut and for core damage up to +50 %. |
| 6 | The weights were never justified | 0.4/0.3/0.3. The report's own risk R15 warned about post-hoc weighting. |

## 3. Research (only documents actually opened are cited)

| Source (opened) | What it says that matters |
|---|---|
| **ANSI/EASA AR100-2025** *Recommended Practice for the Repair of Rotating Electrical Apparatus* (free PDF from easa.com) | §3.2 "The winding should maintain the same electrical characteristics as the original." §3.6 wire cross-section ≥ original. §3.1.1 core testing before burnout and after winding removal, results compared. §4.2 "Trends in results are often better condition indicators than the absolute values." §4.2.1 / Table 4-2: IR1min ≥ 5 MΩ for random-wound < 1 kV; Table 4-1: test at **500 V** for < 1000 V windings. §4.2.2: PI may not apply to random windings; 60/30 s ratio ≥ 1.5 (IEEE 1068) instead. §4.5: no-load run at rated V/f; speed compared with nameplate; no-load currents recorded, with no absolute limit. |
| **EASA/AEMT (2003)** *The Effect of Repair/Rewinding on Motor Efficiency* (the report's ref [12]) | The validated method is IEEE 112B efficiency **before and after** rewind on the same motor. Good practice keeps Δη within the ±0.2 % test accuracy. No-load test: P_in − I²R(T) = core + friction + windage. Separation uses a voltage sweep from 125 % V_N down, plotting against V², with the intercept as F&W (p. 1-14). "Impossible to set rigid rules for core test acceptance" in W/lb; compare before/after (p. 1-16). Minimum efficiency corresponds to a **loss difference of 20 % (NEMA) and 10 or 15 % (IEC)**, allowing for motor-to-motor variation (p. 1-5). Over-greasing raises friction loss. |
| **OECD/JRC (2008)** *Handbook on Constructing Composite Indicators*, ISBN 978-92-64-04345-9 | A composite must be decomposable ("back to the real data") and linked to the measurable outcome it should predict (§1.9, Step 9), with weights and robustness tested by uncertainty and sensitivity analysis (Step 7). |

**Searched but not opened** (secondary search summaries only, not cited as evidence):
- IEEE 43-2013 §12.2.2 wording.
- IEC 60034-30-1 efficiency tables.
- Lu, Habetler & Harley (2006), the IEEE TIA survey of in-service efficiency estimation.

IEC 60034-1 itself was not opened. The τ value is therefore labelled SECONDARY_SOURCE: EASA quoting IEC and NEMA.

**Conclusion of the research:** a validated method already exists for exactly this question. It is before/after loss and efficiency comparison on the same motor (EASA/AEMT), with acceptance defined as equivalence to the original (AR100). No standard publishes absolute no-load current, PF or core-loss bands for an arbitrary motor. Any absolute-band index, which v1 was, cannot be validated by construction.

## 4. Ground truth chosen and the v2 design

**Ground truth: losses relative to the same motor's original state.** This is the strongest honest claim the equipment allows:
- the PZEM measures input power directly;
- the multimeter gives R;
- the probes give temperature;
- the variac wizard (`app/noload_sweep.py`) gives the IEEE 114 §7.3.3 voltage sweep.

**TPQI v2** (`app/tpqi_v2.py`):

1. **Gates**
   - Insulation: IR1min ≥ 5 MΩ (AR100 Table 4-2).
   - No-load speed: n_rated < n0 ≤ n_sync (AR100 §4.5.1). This catches a wrong connection or pole count.
2. **Resistance referred to 20 °C** from the temperature it was read at (EQ-39).
3. **No-load loss** P_cfw = P_in − I²R(T_hot), using the D-200-corrected cold reference temperature, with the mean and Type A spread over the no-load and long uncoupled runs.
4. **Rewind loss increase** vs a motor-specific reference (EQ-40):
   `RLI = [I_FL²·(R20 − R20,ref)·k_T + (P_cfw − P_cfw,ref)] / L_ref`.
   L_ref = P_N(1/η_ref − 1) when η_ref is known. Otherwise it is the lower bound P_cfw,ref + I_FL²R_ref,hot, which can only push RLI up.
5. **Decision** from the 95 % interval of RLI against **τ = 15 %**:

   | Verdict | Condition |
   |---|---|
   | EQUIVALENT | 95 % upper bound ≤ τ |
   | DEGRADED | 95 % lower bound > τ |
   | INCONCLUSIVE | the interval contains τ |
   | NOT ASSESSABLE | no reference |
   | FAIL | a gate failed |

**Accepted references** (recorded with `scripts/set_tpqi_reference.py`):
- `pre_rewind_same_unit`: the gold standard, matching the EASA design.
- `new_same_model_unit`: a twin. It adds a unit-to-unit uncertainty of τ/√3, so a twin can only demonstrate large defects.
- `oem_datasheet`.

A generic per-kW table is **refused** as a reference.

**What v1 becomes:** still computed, stored as "LEGACY — not validated" and kept for continuity (R7). Its inputs (I_NL, PF) remain recorded measurements, but they no longer form a verdict.

## 5. Proof

### 5.1 Verification (R9)
- EQ-39 (R20 referral) and EQ-40 (RLI and decision rule) pass dimensional, limiting-case and hand checks.
- The register totals 40/40 passing.
- Unit tests: `tests/test_d199_tpqi_v2.py` (15), `tests/test_d200_rhot_cold_reference.py` (4). The full suite has **1075 passing**.

### 5.2 Reliability on the existing raw data (independent script, no app imports)

| Motor | P_cfw per independent run (W) | Mean | CV | Minimal detectable change (95 %) | τ·L_ref (W) |
|---|---|---|---|---|---|
| 24102026#1 | no-load 239.1 · uncoupled 242.4 · cycling tails 239.9 | 240.5 | 0.7 % | 4.8 W | ≈ 70 |
| 24102026#2 | 467.7 · 479.4 · 477.0 | 474.7 | 1.3 % | 17.1 W | ≈ 107 |
| 24102026#3 | 205.4 (uncoupled) · 196.7 (cycling tails) | 201.1 | 3.1 % | 17.0 W | ≈ 47 |

The measurement noise is 3–15× smaller than the tolerance it must resolve, so the loss channel can support the decision. The resistance channel is the weak one: the DT-830's 0.1 Ω display resolution is about 4.5 % of a 2.2 Ω winding.

The natural mains variation during the runs was only 0.2–3 V, so a P_cfw–V² regression has r² ≈ 0. Core loss and F&W **cannot** be separated without the variac sweep.

### 5.3 Operating characteristic: known defects, rig's measured noise (400 trials per cell, 25 cells per motor)

| Motor | v2: DEGRADED when true RLI > 20 % | v2: false DEGRADED when RLI < 10 % | v2: EQUIVALENT when RLI < 10 % | v1 score range, shop R_nominal (same reading) | v1 score range, ideal independent R_nominal |
|---|---|---|---|---|---|
| #1 | 98.9 % | 0.0 % | 98.7 % | 58–70 (always MED) | 18–70 |
| #2 | 98.1 % | 0.0 % | 97.8 % | 40–49 | 0–49 |
| #3 | 96.2 % | 0.0 % | 83.0 % | 56–70 | 16–70 |

Detail for #1 (wire-area cut a, core-loss increase c):
- v1 stays at **70** for every a with c ≤ 50 %.
- With an ideal reference, v1 is still ≈ 69 at c = 50 %. It never sees core damage.
- v2 gives DEGRADED 99.5 % at (a = 0, c = 50 %) and 100 % at (a = 40 %, c = 0).
- A 25 % wire-area cut alone (true RLI 16.6 %) is **INCONCLUSIVE**, because multimeter resolution is the limit.

This is a resolution proof of the decision rule under real noise, not a physical validation.

### 5.4 Old vs new for every motor

| Motor | v1 TPQI (legacy) | v2 verdict | Gates | R20 | P_cfw ± u | Specific no-load loss (fleet rank, R4) | Why |
|---|---|---|---|---|---|---|---|
| 24102026#1 (GAMAK 1.5 kW) | 70.0 MED | **NOT ASSESSABLE** | insulation PASS (≥ 2000 MΩ) · speed NOT ASSESSED (no tacho) | 2.078 Ω (2.2 Ω @ 35 °C) | 241.1 ± 5.6 W | 160.7 W/kW (1st, lowest) | no motor-specific reference |
| 24102026#2 (1.5 kW, 4-pole) | 52.0 MED | **NOT ASSESSABLE** | insulation PASS · speed NOT ASSESSED | 2.228 Ω | 477.6 ± 11.1 W | 318.4 W/kW (3rd) | no reference |
| 24102026#3 (KAILSEN 0.74 kW) | 30.0 LOW | **NOT ASSESSABLE** | insulation PASS (363 MΩ) · speed NOT ASSESSED | 4.992 Ω | 204.9 ± 0.7 W | 276.9 W/kW (2nd) | no reference; the 2.85 Ω "nominal" is a generic lookup |

The archived pre-2026-10-24 motors are not rescored. They ran on firmware and code with known faults (D-172), with uncalibrated CT data (N = 8, a = 1).

## 6. What changed

**Code:**
- `app/tpqi_v2.py` (new).
- `app/power_analysis.py` (D-200 `r_cold_temp_c`).
- `app/ui/test_screen.py`: writes `tpqi_v2.json` and `summary["tpqi_v2"]`, labels v1 as legacy, and parses CSV strings (D-200).
- `app/ui/review.py`: v2 verdict in the title; CSV columns.
- `app/config.py`: τ and the reference file name.
- `app/equation_register.py`: EQ-39, EQ-40.

**Scripts:** `validate_tpqi_v2.py`, `tpqi_v2_operating_characteristic.py`, `recompute_d199.py`, `set_tpqi_reference.py`.

**Data:**
- 24102026#1–#3 loss files recomputed and `tpqi_v2.json` written, with `*.pre_d199.json` and a folder snapshot in `TPQI_Data/backups/pre_d199_*` (R7).
- Corrected no-load P_cfw: #1 227.5 → 239.1 W; #2 459.6 → 467.7 W; #3 204.7 → 205.1 W.

**Docs:** DEVIATIONS_LOG D-199 and D-200; EQUATION_REGISTER.md; CLAUDE.md.

## 7. Remaining validation plan — needs physical tests

The semester end is assumed to be mid-January 2027; shift the weeks if the calendar differs. Each step has a pre-registered acceptance criterion, so the outcome cannot be tuned afterwards (the report's R15 risk).

| Week | Dates | Physical work | Acceptance criterion |
|---|---|---|---|
| 1 | 9–15 Nov | Redo the CT calibration (expired, more than 7 days old). Record the clamp meter model and accuracy. Tachometer on #1–#3 (clears PROVISIONAL and the speed gate). Megger at **500 V** (AR100 Table 4-1) with 30 s and 60 s readings, for the 60/30 s ratio (AR100 §4.2.2). Build a 4-wire DC resistance setup: 12 V battery, known shunt, two meters (V/I method). | Calibration ≥ 3 points, residual ≤ 2 %. 4-wire R repeatability ≤ 0.5 % (5 repeats). |
| 2 | 16–22 Nov | Repeatability study: one healthy motor, 5 complete no-load tests on 3 different days. | P_cfw CV ≤ 3 % and R20 CV ≤ 0.5 %. Sets the Type A uncertainty used by v2. |
| 3 | 23–29 Nov | **Seeded fault A (thinner wire / longer turns):** known series power resistor (+5/+10/+20/+40 % of R, ≥ 50 W rating) in the main-winding lead of a reference motor, against the same motor without it. | ΔR20 recovered within its 95 % CI. P_cfw unchanged within the MDC (loss-split closure). v2 verdict matches the true RLI vs τ in ≥ 90 % of trials (≥ 20 trials), with ≤ 5 % false DEGRADED. |
| 4 | 30 Nov–6 Dec | **Seeded fault B (fewer turns, higher flux):** variac sweep 60–125 % V_N with the existing wizard. V/N ∝ flux, so +10 % V ≈ −10 % turns. | Linear (P−I²R) vs V² in the lower range (wizard refuses spans < 20 %). F&W intercept with 95 % CI. RLI rises monotonically with V. Verdict matches truth ≥ 90 %. |
| 5 | 7–13 Dec | **Seeded fault C (friction):** over-greased or worn bearing swapped in (EASA: over-greasing raises friction). Capacitor −30 % (diagnostics only, not RLI). | F&W intercept rises. v2 detects when ΔP > τ·L_ref. Capacitor flagged by the diagnostic engine. |
| 6–8 | 14 Dec–3 Jan | **Before/after (gold standard):** every incoming motor that still runs (bearing jobs, partial faults, D-19 "runs-but-noisy") gets a full no-load test before stripping, recorded as `pre_rewind_same_unit`, and is retested after rewind. For burnt motors, record the original winding data (turns/coil, wire Ø, strands, MLT) at stripping and compute R_original with EQ-02 Pouillet plus its u. Borrow 2–3 new units of the commonest models from supplier stock as twins. | ≥ 6 before/after pairs. ≥ 3 twins. Twin spread within τ (tests the τ assumption). No EQUIVALENT verdict on a motor with a documented defect. |
| 9 | 4–10 Jan | Analysis: sensitivity and specificity of v2 vs known truth, with Wilson 95 % CIs. Agreement with the blind expert grade, weighted Cohen κ (secondary, not ground truth). OECD Step 7 sensitivity: verdicts at τ = 10 % vs 15 %. | Sensitivity ≥ 0.90 and specificity ≥ 0.95, both with lower CI bound reported. |
| 10 | 11–17 Jan | Write-up and freeze; update the report's §8 and §11 (PI correlation replaced by the before/after and seeded-fault design). | — |

**Equipment needed:**
- variac (the wizard assumes one; confirm it is available);
- 12 V battery and shunt, or a milliohm meter;
- 50 W power resistors (0.1–1 Ω);
- spare bearing and grease;
- capacitor set.

All other tests use the existing rig.

## 8. Limitations (stated honestly)

1. **No real-motor criterion validity yet.** The operating characteristic proves the decision rule's resolution under measured noise. It assumes the loss model (rotor I²R and stray unchanged by a stator rewind; stator current ≈ I_FL at rated load).
2. **τ = 15 % is SECONDARY_SOURCE** (EASA quoting IEC/NEMA). IEC 60034-1 itself was not opened. NEMA's 20 % and IEC's 10 % are both plausible alternatives; the plan includes the sensitivity check.
3. **L_ref lower bound.** Without η_ref, L_ref omits rotor and stray losses. RLI is then overstated, which is conservative toward DEGRADED and INCONCLUSIVE.
4. **Twins carry manufacturing spread** of up to τ. A twin reference can only prove large defects; same-unit before/after is required for subtle ones.
5. **Resistance resolution.** The DT-830 (0.1 Ω display, ±0.5 % + 0.05 Ω) makes a 25 % wire-area cut alone INCONCLUSIVE until 4-wire DC measurement is used.
6. **Core loss and F&W are lumped** until the variac sweep is run.
7. **Housing probes stand in for the winding temperature**, so the hot copper loss is a lower bound.
8. **The current calibration has expired.** The stored results use the capture-time calibration, as D-116 allows.
9. **None of the three motors has a v2 verdict.** Their references were never recorded, and they remain PROVISIONAL (tacho missing).
10. **The insulation test voltage was 1000 V**, while AR100 Table 4-1 gives 500 V for windings below 1000 V. The pass is still a pass, but future tests should use 500 V.
