# Equation audit — all 49 registered equations (2 December 2026)

**Method.** Each equation went through up to four steps:
1. Taken from the register as found (`register_dump_as_found.json`).
2. Re-derived or checked against a textbook identity.
3. Its implementation called with known inputs and compared with an independent value (`equation_checks.json`, written by `../tools/equation_checks.py`).
4. Where it feeds a reported number, the number was recomputed from raw data without the app (`independent_results.json`).

**Report column:** where the equation appears in the 2 Dec final report (FR), with §.
- "—" means it is code-only, or retired from the output.
- "IMPL" means an implementation-vs-independent check was run and matched.

**Verdict key:**

| Verdict | Meaning |
|---|---|
| **C** | Correct |
| **CC** | Correct with conditions |
| **X** | Incorrect (as used) |
| **NV** | Not independently verifiable |
| **IM** | Implementation does not match theory |

## Summary

| Verdict | Count | Equations |
|---|---|---|
| C | 17 | EQ-01, 06, 07, 08, 11, 14, 15, 19, 25, 26, 27, 29, 31, 34, 38, 39, 45 |
| CC | 20 | EQ-02, 05, 09, 10, 13, 16, 20, 23, 28, 32, 35, 37, 40, 41, 42, 43, 44, 46, 48, 49 |
| X (as used) | 3 | EQ-12, EQ-33 (efficiency on uncoupled/no-load data, retired but still marked VERIFIED), EQ-36 ("mm/s" velocity) |
| NV | 9 | EQ-03, 04, 17, 18, 21, 22, 24, 30*, 47 |
| IM | 0 | Every implementation checked matched its own formula. The failures are in assumptions and labels, not arithmetic. |

\*EQ-30 is algebraically correct but rests on an unrecorded instrument; it is counted NV because no data or instrument exists for it.

## Table

| ID | Equation (short) | Code | FR | Independent check | Verdict | Required correction / condition |
|---|---|---|---|---|---|---|
| EQ-01 | R(T) = R₁(T+234.5)/(T₁+234.5) | `tpqi.r_correct_to_ref_temp` | §5 | IMPL; 234.5 K = 100 % IACS copper (IEEE 114 Eq 3) | C | — |
| EQ-02 | R = 4ρL/(πd²) | `tpqi.r_nominal_from_caliper` | — | Dimensions Ω·m·m/m² = Ω ✔ | CC | Needs turn count and mean turn length; neither is on record, so it is not usable for any motor here. |
| EQ-03 | Triangular sub-score | `tpqi._triangular_score` | App. (legacy) | — | NV | Project-invented kernel. Keep labelled LEGACY. |
| EQ-04 | TPQI v1 = 0.4S_Ra+0.3S_Ic+0.3S_PF | `tpqi.compute_tpqi` | §9.7 (legacy) | Recomputed equal (bundle F) | NV | Weights unsourced, never validated against outcomes. Not a quality measure. |
| EQ-05 | PI = R₁₀/R₁ | `pi_test.compute_pi` | §9.2 | Definition ✔ | CC | Not measurable: megger over-range on #1 and #2. IEEE 43 asks for IR corrected to 40 °C, which was not applied. #3 corrected to 40 °C is still ≫ 5 MΩ, so the gate is unaffected. |
| EQ-06 | P_hyd = ρgQH | `sub_b_efficiency` | — | Dimensions kg/m³·m/s²·m³/s·m = W ✔ | C | Retired from the bench. Reused only in the *proposed* enhanced station (06). |
| EQ-07 | h = p/(ρg) | `sub_b_efficiency._bar_to_head_m` | — | 10⁵/(999.97·9.80665) = 10.197 m/bar ✔ | C | — |
| EQ-08 | GUM Eq 10 | `uncertainty.propagate_tpqi_uncertainty` | §5 | Standard (JCGM 100 §5.1.2) | C | Assumes uncorrelated inputs. R and T share one probe reading, so a correlation term is ignored (small). |
| EQ-09 | R_hot from R_cold | `power_analysis.r_hot` | §9.3 | IMPL | CC | Uses **housing** temperature as winding temperature, which makes the "best estimate" too high. Stated. |
| EQ-10 | P_cu = I²R | `power_analysis`, `loss_budget.stator_cu_w` | §5 | IMPL | CC | **Valid only when line current = main-winding current.** That fails for run-capacitor motors, which all three appear to be (code audit F-02, F-03). |
| EQ-11 | S = VI, Q = √(S²−P²) | `power_analysis` | §5 | IMPL; S·sin φ identity | C | With distortion, Q includes distortion power (IEEE 1459). Acceptable here. |
| EQ-12 | η = (P_in−P_loss)/P_in under load | `power_analysis.analyse_loaded` | — | — | **X** | No output-power measurement exists. Marked RETIRED (R12, D-182); the register must not say VERIFIED. |
| EQ-13 | vib_ratio = vib_loose/vib_bolted | `installation_test._ratio` | §9.5 | Recomputed from raw: 1.004 / 0.531 / 1.712 vs stored 0.993 / 0.471 / 1.656 | CC | The cited ISO 20816-1 does **not** define this ratio (source mismatch). It is a project metric. Single 33 s window per condition; window choice moves it by up to 0.06. |
| EQ-14 | drift % = 100(max−min)/|mean| | `cycling_test._drift_pct` | — | IMPL | C | — |
| EQ-15 | DFT | `fft_vibration` | — | numpy/scipy | C | Requires uniform sampling. The stream is burst-timestamped and fs ≈ 98.8 Hz; 100 Hz content folds to ~1.2 Hz. |
| EQ-16 | Bearing defect frequencies | `fft_vibration.bearing_fault_freqs` | — | Kinematics ✔ | CC | **Not applicable here:** bearing geometry unknown and fs ≪ defect band. Must not be used for any verdict. |
| EQ-17 | T_wind = T_housing + I²R·R_th | `thermal_correction` | — | — | NV | R_th (housing to winding) unknown. |
| EQ-18 | Naive-Bayes log-sum-exp ranking | `bayes_diagnostics.rank_faults` | — | Algebra ✔ | NV | Correct math on **hand-set** priors and likelihoods, so its outputs are ordinal only. |
| EQ-19 | T(t) = T_amb + ΔT∞(1−e^(−t/τ)) | `thermal_dynamics.fit_probe` | §9.4 | IMPL: τ recovered on synthetic data | C | Correctly **refuses** when the run is much shorter than τ, which applies to all runs here. |
| EQ-20 | P = m·c·ΔT∞/τ | `thermal_dynamics.thermal_input_power` | — | Lumped-capacitance algebra ✔ | CC | Needs mass and specific heat (not recorded). Unused. |
| EQ-21 | θ thermal attribution | `thermal_attribution` | — | IMPL: components sum to 0 by construction | NV | Constructive index. It contains only probe differences, nothing more. |
| EQ-22 | Cooling-effectiveness index | `thermal_attribution` | — | — | NV | Unsourced index. |
| EQ-23 | P_in−I²R = P_fw + kV² | `noload_sweep.fit_sweep` | §5 | IMPL: intercept matches numpy | CC | Needs points in the linear (unsaturated) region. Motor #1's recorded steps (178–229 V) give an intercept of **−49 W**, which is not physical. |
| EQ-24 | Three-way loss decomposition | `cross_validation.three_way_loss` | — | — | NV | Needs P_fw, which does not exist. |
| EQ-25 | a_rms (DC removed) | `vibration_metrics.compute_metrics` | §8 | IMPL vs numpy | C | — |
| EQ-26 | Crest factor | same | — | IMPL vs numpy | C | — |
| EQ-27 | Kurtosis (Pearson) | same | — | IMPL vs scipy | C | Kurtosis at 100 Hz cannot see bearing impacts (kHz). Screening only. |
| EQ-28 | v = ∫a dt (trapezoid, 2 Hz HP) | `vibration_metrics._velocity_rms` | — | Standard | CC | Integrating folded 100 Hz content (now at ~1.2 Hz) is physically wrong. The code correctly forces None when the low-pass filter state is unknown. |
| EQ-29 | Kendall τ_b | `cross_validation.rank_correlation` | — | IMPL vs `scipy.stats.kendalltau` | C | n = 3 gives no inference. |
| EQ-30 | H_shutoff = p/(ρg) | `pump_condition` | — | = EQ-07 | NV | No pressure gauge exists on the bench (retired). |
| EQ-31 | Fit standard errors and t-intervals | `thermal_dynamics`, `noload_sweep` | — | curve_fit pcov ✔ | C | — |
| EQ-32 | u_stale = r·Δ/√3 | `uncertainty.u_pf_pzem` | — | GUM rectangular ✔ | CC | The bound Δ is the project's own choice. |
| EQ-33 | Projected η from no-load + nameplate | `power_analysis.analyse_no_load` | — | — | **X** | Assumes loaded losses = no-load input + I_FL²R. Not valid for single-phase capacitor motors (the backward field changes with load). It printed "η≈88 %" on 24 Oct. RETIRED; the register must say so. |
| EQ-34 | E = P·h/1000 | `power_analysis` | — | Arithmetic ✔ | C | — |
| EQ-35 | Uncoupled: P_loss = P_in; P_core+fw = P_in − I²R | `power_analysis.analyse_uncoupled` | §5, §9.3 | Arithmetic ✔ | CC | "All input is loss" is **correct**. The label "core+fw" is wrong: it also contains backward-field rotor loss and auxiliary-branch copper. The later code (EQ-41) relabels it; EQ-35's name still says core+fw. |
| EQ-36 | v = a_rms·g/(2π·50) | `vibration_metrics.live_window_rms_mm_s` | (JSON "mm/s") | IMPL ✔ (math) | **X** | **Not a velocity.** 43–79 % of variance is folded 100 Hz content. Report acceleration in mg; the ratio is unaffected. |
| EQ-37 | p/p₀ = 10^(L/20) | `installation_test.db_spl_to_pressure` | §9.5 | IMPL | CC | Correct level math. Phone-app readings are **uncalibrated** ("±2 dB" is unsourced); the dialog pre-fills 65 dB. |
| EQ-38 | Heating slope ΔT/Δt | `heating_reference._slope` | — | Definition ✔ | C | No band is sourced (stated). |
| EQ-39 | R₂₀ from R_T | `tpqi_v2.r_at_20c` | §9.7 | IMPL | C | — |
| EQ-40 | RLI = (ΔP_cu + ΔP_cfw)/L_ref, τ = 15 % | `tpqi_v2.compute_tpqi_v2` | §5, §9.7 | Structure ✔ | CC | Never evaluated (no reference exists). The 15 % comes from the IEC 60034-1 efficiency tolerance (−15 % of 1−η), cited **via** the EASA/AEMT study, which tested **large three-phase** motors. It inherits the line-equals-main assumption. |
| EQ-41 | P_LB = P_in − I²R(T_upper) − 2u | `noload_sweep.separate` | §5, §9.3 | IMPL; recomputed from raw: **159.4 / 368.0 / 192.7 W** (report: 160 / 370 / 195) | CC | **Not a strict bound for capacitor motors** (auxiliary branch). The 0.1 Ω resolution of the two-wire R reading moves #1 and #2 by **±11 W**, which is not in u. The meter's phase error at low PF is not covered. Renamed "no-load rotational-loss estimate". |
| EQ-42 | Sweep intercept, V ≤ 0.7 V_rated | `noload_sweep.separate` | §5 | IMPL (as EQ-23) | CC | Needs ≥ 4 points between 80 V (PZEM floor) and 161 V. None exist. |
| EQ-43 | P_cu1 = I_N²R₂₀(234.5+T_spec)/254.5 | `loss_budget.rated_copper_estimate` | §9.3 note | IMPL | CC | IEEE 112-**2004** is superseded (112-2017). The polyphase table is applied by analogy. The topology flag is wrong for #2 and #3. |
| EQ-44 | Budget = EQ-41 | `loss_budget.budget_for_folder` | §9.3 | — | CC | Inherits EQ-41. |
| EQ-45 | E = P·h/1000; C = E·tariff | `loss_budget.energy` | §9.8 | IMPL | C | Arithmetic is correct. **Its use with EQ-41 as an operating loss is withdrawn** (code audit F-04). |
| EQ-46 | R_th = ΔT∞/P_loss | `thermal_dynamics.thermal_resistance` | §9.4 | — | CC | Refused for all runs (correct). |
| EQ-47 | Coast-down from vibration envelope | `coastdown.coast_down` | §9.6 | — | NV | Unsourced. The envelope is dominated by **electromagnetic** 100 Hz vibration that stops at switch-off, so it measures field decay, not mechanical run-down. Also confounded by poles and inertia (#2 is 4-pole). |
| EQ-48 | Seeded-fault ΔP prediction | `loss_budget.seeded_fault_check` | — | Algebra ✔ | CC | The "½·P_rot ∝ V²" split is assumed. Never executed. |
| EQ-49 | |Δφ| bound from a run capacitor; ΔP ≈ Q·Δφ | `meter_check` | §5, §10.2 | IMPL; exact vs first-order for 1° on #1: **34.78 vs 34.84 W** | CC | tan δ_max = 0.002 is UNSOURCED. The test probes phase at the **capacitor's** current, not the motor's; CT phase error varies with current. It is still the right cheapest check. |

## What this changes

1. The arithmetic is sound. Every implementation tested reproduces an independent calculation.
2. The errors are in **physical assumptions and labels**:
   - topology (line current vs main current);
   - no-load vs operating loss;
   - "velocity";
   - efficiency equations still marked VERIFIED.
3. Three equations are re-classified as incorrect-as-used: EQ-12, EQ-33 and EQ-36. The headline EQ-41 is downgraded from "strict lower bound" to a conditional estimate.
