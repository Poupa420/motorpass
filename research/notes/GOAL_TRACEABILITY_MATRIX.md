# Goal → Code Traceability Matrix

Every goal from the Session 2 brief mapped to the file(s), config
constant(s), test file(s), and DEVIATIONS_LOG entries that carry the
implementation. On defense day, any question routes here first.

---

## GOAL 1 — Pass the thesis defense (indefensible → defensible turnaround on 20 hostile findings + PART G paranoia)

| Concern | Code / Doc | Config | Tests | Deviation |
|---|---|---|---|---|
| Provisional-classifier honesty | `app/ui/welcome.py` banner | `CLASSIFIER_MODE`, `CLASSIFIER_MODE_AUTOFLIP_N` | — | D-41 #1 |
| Hard veto retired | `app/tpqi.py` `compute_tpqi`, `_build_advisories` | `VETO_ADVISORY_THRESHOLD`, `VETO_ADVISORY_RED_THRESHOLD` | `tests/test_tpqi_d42_advisory.py` | **D-42** |
| Weight derivation | `app/config.py` W_RA/W_IC/W_PF | `W_RA`, `W_IC`, `W_PF` | `tests/test_tpqi.py` | **D-45** |
| PART G paranoia sweep | `project_context/PART_G_PARANOIA_SWEEP.md` | (top-15 ranked) | `tests/test_partG_d51_d55.py`, `test_partG_d58_d64.py` | **D-51 – D-65** |
| Zero UNSOURCED constants | `app/config.py` audit | every constant now DERIVED / SOURCED / SECONDARY-SOURCED | `tests/test_unsourced_ci.py` | **D-65**, D-41 #14 |
| Regression harness | `tests/test_regression_replay.py` | `~/Desktop/TPQI_Data/.audit_baseline/` | (test itself) | D-41 phase-3 |

---

## GOAL 2 — Real, honest TPQI on real motors (not a fit-to-n=1)

| Concern | Code / Doc | Config | Tests | Deviation |
|---|---|---|---|---|
| Triangular sub-score | `app/tpqi.py` `_triangular_score` | `TPQI_TARGETS`, `R_ratio_tol` etc. | `tests/test_tpqi.py` | D-30, D-34, D-46 |
| Refit rule at N=30 | inline comment in `W_RA` / `W_IC` / `W_PF` | `CLASSIFIER_MODE_AUTOFLIP_N` | — | D-45 |
| Tolerance halving (provisional) | `TPQI_TARGETS` | `R_ratio_tol=0.075`, `I_ratio_tol=0.10`, `PF_tol=0.05` | (existing tests) | **D-46** |
| Advisory panel | `app/tpqi.py` `_build_advisories` | `_SUB_SCORE_META` | `tests/test_tpqi_d42_advisory.py` | D-42 |
| Diagnostic-engine alignment | `app/diagnostics.py` | (rule library) | `tests/test_diagnostics.py`, `test_tpqi_d42_advisory.py` | D-37, D-38, D-39, D-40, D-42 |
| GUM uncertainty display | `app/uncertainty.py` `propagate_tpqi_uncertainty` | instrument u fns | `tests/test_uncertainty.py` | **D-44** |
| Regression pipeline | `tests/test_regression_replay.py` | baseline in `.audit_baseline/` | (test) | D-41 phase-3 |

---

## GOAL 3 — Link every reading to the KKTC waste + neighbor-noise endorsement angle

| Concern | Code / Doc | Config | Tests | Deviation |
|---|---|---|---|---|
| Five plain numbers rollup | `app/residential_impact.py` | `KIBTEK_TARIFF_TIERS_TL_PER_KWH`, `DEFAULT_NEIGHBOUR_DIST_M`, `DEFAULT_WALL_TL_DB`, `ENDORSE_*` | `tests/test_residential_impact.py` | **D-43** |
| Annual wasted kWh | `residential_impact.compute_residential_impact.annual_wasted_kwh` | `DEFAULT_ANNUAL_HOURS_KKTC_RESIDENTIAL=1050` | (in test file) | D-43 |
| dBA @ neighbour (15 m + wall) | `residential_impact.dba_at_neighbour` | `DEFAULT_WALL_TL_DB=30`, `DEFAULT_NEIGHBOUR_DIST_M=15` | `test_free_field_doubling_gives_6db_drop` | D-43 |
| Cost TL/yr | `compute_residential_impact.annual_cost_tl` | `KIBTEK_MARGINAL_TL_PER_KWH_DEFAULT=12.092` | (in test file) | D-43 |
| Endorsement flag | `compute_residential_impact.endorsement` | `ENDORSE_EFFICIENCY_MIN=0.60`, `ENDORSE_DBA_NEIGHBOUR_MAX=30` | `test_low_efficiency_disqualifies`, `test_loud_neighbour_disqualifies` | D-43 |

---

## GOAL 4 — Pre-loaded defensible ranges/weights/targets

| Concern | Code / Doc | Config | Tests | Deviation |
|---|---|---|---|---|
| R_nominal per topology×kW×poles | `app/motor_class_lookups.py` `SP_R_NOMINAL_LOOKUP`, `r_nominal()` | (each cell tagged DERIVED / SECONDARY-SOURCED) | `tests/test_motor_class_lookups_filled.py` | **D-50** |
| I_NL/I_FL typical per topology | `SP_I_RATIO_TYPICAL`, `i_ratio_typical()` | (per-topology DERIVED via magnetising-branch physics) | (same test) | D-50 |
| PF_NL typical per topology | `SP_PF_TYPICAL`, `pf_typical()` | (per-topology DERIVED, cross-checked D-34 example) | (same test) | D-50 |
| Physics fallbacks | `r_nominal_fallback_ohm`, `i_ratio_fallback`, `pf_fallback` | (constants inline) | (same test) | D-50 |
| TPQI target defaults | `app/config.py` `TPQI_TARGETS` | D-34 sourced | `tests/test_tpqi.py` | D-34, D-46 |
| Cycling / installation / vibration bands | `installation_test.py`, `config.py` cycling constants | `INSTALLATION_STABLE_RATIO_MAX`, `CYCLING_DRIFT_*`, `VIB_BAND_*` | (existing tests) | **D-49** |
| Housing→winding thermal | `app/thermal_correction.py` | `R_TH_HOUSING_TO_WINDING_REF_K_PER_W` | `tests/test_thermal_correction.py` | **D-47** |
| CT polynomial calibration | `app/corrections.py` `fit_clamp_poly` | (numpy.polyfit) | `tests/test_ct_poly_calibration.py` | **D-48** |

---

## GOAL 5 — Zero UNSOURCED numbers anywhere

| Concern | Code / Doc | Config | Tests | Deviation |
|---|---|---|---|---|
| CI scan of UNSOURCED / TO_SOURCE tags | `tests/test_unsourced_ci.py` | `FAIL_ON_UNSOURCED`, `UNSOURCED_BUDGET` | (test itself) | D-41 #14 |
| Structural guard on D-41 modules | `tests/test_unsourced_ci.py::test_no_untagged_magic_numbers_in_new_files` | (checks residential_impact + uncertainty for D-41 marker) | (test itself) | D-41 #14 |
| Every lookup cell filled | `tests/test_motor_class_lookups_filled.py::test_no_to_source_cells_remain` | — | (test itself) | D-50 |
| Every config constant sourced | `app/config.py` audit + DEVIATIONS_LOG entries | (all) | — | D-30, D-49, D-65 |

---

## Cross-cutting deviations map

| Deviation | Scope |
|---|---|
| D-01…D-19 | Original report deviations (see DEVIATIONS_LOG.md) |
| D-20…D-40 | Firmware, calibration, motor #1 backfill, diagnostic engine + 3-round self-contradiction audits |
| D-41 | Hostile-audit fix series (13 fixes: firmware sentinels, ref temp, poly CT, RANGE tighten, resume mocks, PZEM warming marker, AX range, module cross-refs, POOR verdict, COWORK doc drift, P recompute, locked_rotor rename, module docstrings) |
| **D-42** | Hard veto retired → pure composite + advisory panel |
| **D-43** | Residential-impact rollup (5 plain numbers) |
| **D-44** | GUM uncertainty propagation |
| **D-45** | Weights 0.40/0.30/0.30 derived (Doebelin §1.4) |
| **D-46** | Tolerance halving (provisional) |
| **D-47** | Housing→winding thermal correction |
| **D-48** | Polynomial CT calibration |
| **D-49** | Cycling+installation+vibration bands derived |
| **D-50** | 65 TO_SOURCE cells closed to zero (first-principles fill) |
| **D-51…D-55** | PART G first batch (nameplate bounds, decimal comma, atomic write, cal expiry, thermal NaN) |
| **D-58…D-65** | PART G second batch + UNSOURCED cleanup (firmware log routing, schema drift, capture window, division safety, queue drop, all-constants cleanup) |
| **D-66** | FFT vibration analysis (informational) |
| **D-67…D-69** | Session 3 PART G finishers: no-motor guard test + INA cross-check docs (D-67, G-14); advisory-on-resume verification (D-68, G-15); serial reconnect (D-69, G-8) |
| **D-70** | Certification-gate helpers (G-11 + G-12): pure-python `evaluate_certification()`; UI hookup pending Session 4 |
| **D-71** | Bearing-part-number library (SKF 6202/6203/6204/6205/6206/6302/6303); `fft_vibration.bearing_fault_freqs(bearing="6205")` |
| **D-72** | Expert 0–100 grade slider on ReviewScreen; persists to `<motor>/expert_grade.json` — feeds D-45 refit dataset at N=30 |
| **D-73** | 500 ms cold-start transient + 1 kHz vibration burst: READY-TO-FLASH design doc, `project_context/READY_TO_FLASH_FIRMWARE_D73.md`. Firmware code deferred pending Option A vs Option B decision (bandwidth math in doc). |
| **D-74** | Bayesian parallel diagnostic engine (`app/bayes_diagnostics.py`); ranks same 10 faults as rule engine using log-domain Bayes; priors from D-19, likelihoods from D-37/38/39/40 rule weights |
| **D-75** | Logistic-regression readiness harness (`app/ml_readiness.py`); gated behind N=30; produces (X, y, feature_names) for sklearn when the fleet is ready |
