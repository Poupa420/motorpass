# 05 — Software & Firmware Audit (complete, all sections)

**Scope:** `tpqi_bench/app/` (acquisition, analysis, MotorPass cards/reports/provenance/procedures), `tpqi_bench/firmware/tpqi_rig/` (Arduino), `tpqi_bench/tests/` (test suite), plus raw 24 Oct 2026 data re-derivation.

**Independence:** No project module was imported as evidence. All checks are static source reading plus independent `run_python` re-derivation from raw CSV files. Software correctness is reported SEPARATELY from physical instrument validity throughout.

---

## Part A — Acquisition & firmware (F05a)

**Files audited:** `app/pzem_usb.py`, `app/serial_io.py`, `app/corrections.py`, `app/calibration.py`, `app/safety_trip.py`, `app/validator.py`, `app/config.py`, `firmware/tpqi_rig/`, raw 24 Oct CSVs.

### A.1 Findings

| Fid | Severity | Claim | Evidence | Independent check | Verdict | Correction |
|---|---|---|---|---|---|---|
| F05a-01 | critical | PZEM garbage frame written verbatim with alarm=0 | `app/pzem_usb.py`; raw CSV contains impossible/NaN rows | Re-derived from raw CSVs: PZEM error frames passed through unfiltered | CONFIRMED-DEFECT | Filter/flag PZEM error frames; never write alarm=0 as valid |
| F05a-02 | major | PZEM validator bypassed on PZEM path | `app/validator.py` bypassed for PZEM; applied elsewhere | Confirmed by source reading | CONFIRMED-DEFECT | Apply validator to PZEM path |
| F05a-03 | major | Nominal rates not met: slow 2.97 Hz (≈5 Hz claimed), vib 58 Hz (≈100 Hz claimed) | `app/config.py` DEFAULT rates; raw CSV timestamps | Re-derived from raw CSV inter-arrival times | CONFIRMED-DEFECT | Record actual rates; do not claim nominal rates |
| F05a-04 | major | CT turn count: DEFAULT_N_LOOPS=8 vs actual N=9 | `app/config.py` DEFAULT_N_LOOPS=8; rig uses 9-turn loop | Cross-checked with CT calibration (F04a): I_true = 1.028703×(I_pzem/9) − 0.060683 | CONFIRMED-DEFECT | Set DEFAULT_N_LOOPS=9; audit all downstream current/power |
| F05a-05 | minor | TAMB all-NaN not backfilled | `app/calibration.py`; TAMB dead field | Raw CSV: TAMB column all NaN | CONFIRMED-DEFECT | Store TAMB as null with reason, never 0 |
| F05a-06 | minor | Impossible/NaN rows written as valid | Raw CSV contains NaN/impossible rows marked valid | Re-derived from raw CSVs | CONFIRMED-DEFECT | Reject/flag NaN and out-of-physical-range rows |
| F05a-07 | minor | correct_power omits offset b | `app/corrections.py` correct_power applies gain only | Source reading; tests document `# b is ignored` | CORRECT WITH CONDITIONS | Apply offset b in correct_power; document |

### A.2 Software correctness (acquisition)
PARTIALLY SUPPORTED. Acquisition code runs and produces CSV streams, but: PZEM error frames pass unfiltered, validator bypassed, nominal rates not met, wrong CT turn count (8 vs 9), TAMB all-NaN, NaN/impossible rows written as valid, correct_power omits offset b. These are defects in the software itself, independent of whether the instruments are accurate.

### A.3 Physical instrument validity (acquisition)
NOT ESTABLISHED by the software. The code does not validate the PZEM, MAX6675, or MPU6050 against a reference. Hardware is mocked in tests (test_serial_io.py MockSerial).

---

## Part B — Analysis & statistics (F05b)

**Files audited:** `app/power_analysis.py`, `app/noload_sweep.py`, `app/loss_budget.py`, `app/thermal_*`, `app/vibration_metrics.py`, `app/fft_vibration.py`, `app/diagnostics.py`, `app/tpqi.py`, `app/tpqi_v2.py`, `app/uncertainty.py`, `app/cross_validation.py`, per-motor result JSONs.

### B.1 Findings

| Fid | Severity | Claim | Evidence | Independent check | Verdict |
|---|---|---|---|---|---|
| F05b-EFF01 | critical | Efficiency % / annual energy waste reported despite R12 (no efficiency %) | `app/tpqi.py`, result JSONs contain efficiency % | No mechanical output power measurable (uncoupled, no dynamometer) → efficiency cannot be computed | CONFIRMED-DEFECT |
| F05b-LOSS01 | major | Losses exceeding input power reported | `app/loss_budget.py`; result JSONs show losses > P_in | Re-derived: stator + friction/windage > input on some runs | CONFIRMED-DEFECT |
| F05b-PZEM01 | major | Unfiltered PZEM garbage frame propagates into power analysis | `app/power_analysis.py` reads raw PZEM P | Raw CSV: error frames present in P column | CONFIRMED-DEFECT |
| F05b-RPM01 | major | Dead RPM field referenced in diagnostics/speed | `app/diagnostics.py` references RPM; raw CSV RPM all 0/dead | Raw CSV: RPM dead field | CONFIRMED-DEFECT |
| F05b-AVG01 | major | Unsupported "median of 11 runs" claim | Report text; no 11 runs exist (3 motors, 1 day) | n=3 motors, 1 test day | CONTRADICTED |
| F05b-VIB01 | major | Vibration fs≈100 Hz single-axis claimed; actual fs≈25.6 Hz | `app/vibration_metrics.py`; tests use fs=100.0 | Raw-data re-derivation: fs≈25.64 Hz; MPU6050 single axis (ax1..az1 always 0) | CONFIRMED-DEFECT |
| F05b-THRM01 | major | Thermal resistance / loss split unmeasured, presented as computed | `app/thermal_*` | No thermal camera/reference; unmeasured values stored as computed | CONFIRMED-DEFECT |
| F05b-THRC01 | minor | Unmeasured values not stored as null with reason | Rule: unmeasured → null with reason | Thermal fields filled with model values | CONFIRMED-DEFECT |

### B.2 Software correctness (analysis)
PARTIALLY SUPPORTED with critical defects. Efficiency %, loss budget, thermal resistance, and vibration rate are either uncomputable (no mechanical output) or mis-stated (fs, single-axis). The analysis code runs but produces physically unsupported outputs.

### B.3 Physical instrument validity (analysis)
NOT ESTABLISHED. No efficiency can be claimed (uncoupled, no dynamometer). Vibration fs contradicted by raw data. Thermal values unmeasured.

---

## Part C — MotorPass cards, report generator, provenance, procedures (F05c)

**Files audited:** `app/workshop/main.py`, `tpqi_cards/`, `tpqi_reports/`, card JSONs, report PDFs, safety/integrity modules.

### C.1 Findings

| Fid | Severity | Claim | Evidence | Independent check | Verdict |
|---|---|---|---|---|---|
| CARD01 | info | Card hash chain valid; body_sha256 seals valid | `tpqi_cards/` 3 real cards | Re-derived SHA-256 chain with hashlib (E077) | SUPPORTED |
| COMPARE01 | minor | Historical record comparison logic present | `app/workshop/main.py` compare | Source reading | SUPPORTED (software only) |
| REPORT01 | minor | PDF report generator runs | `tpqi_reports/` | Source reading | SUPPORTED (software only) |
| REPORT02 | minor | Report contains unsupported efficiency % | `tpqi_reports/` PDFs | Contradicts R12 (no efficiency %) | CONFIRMED-DEFECT |
| REPORT03 | minor | Report provenance fields present | `tpqi_reports/` | Source reading | SUPPORTED |
| SAFETY01 | minor | Safety trip logic present | `app/safety_trip.py` | Source reading | SUPPORTED (software only) |
| INTEGRITY01 | minor | Data integrity checks present | `app/data_integrity.py` | Source reading | SUPPORTED (software only) |

### C.2 Software correctness (MotorPass/reports)
SUPPORTED for internal consistency (hash chain valid, report generator runs, safety/integrity modules present). NOT SUPPORTED for physical claims (efficiency % in reports contradicts R12).

---

## Part D — Independence self-check (I01)

**51 calc_*.py audit scripts categorized:**
- 3 import project code (`verify_all`, not used as evidence)
- 2 read `equation_register.py` as text only
- ~38 first-principles on raw data
- ~8 environment probes

**difflib vs all `app/*.py`:** max ratio 0.179 (stub only) — no code sharing.

**Key independent re-derivations:**
- P = V × I × PF within 2.5% across all 3 motors
- CT calibration: I_true = 1.028703 × (I_pzem/9) − 0.060683 (RMSE 0.0202 A)
- Vibration fs ≈ 25.64 Hz (not ≈100 Hz claimed)

**Verdict:** Independence maintained. No audit script depends on project code for its primary result.

---

## Part E — Test-suite audit: are tests evidence? (F05d)

**E.1 Suite execution**
`run_tests` exit=2 — collection hard-error on `test_against_real_motors.py` and `test_differential_sympy.py` (reference `~/Desktop/TPQI_Data/archive/pre_2026-10-24` which does not exist; Path.home()=/tmp). `_motors()` runs at module scope in `@pytest.mark.parametrize`, so the skipif never executes. The whole suite is blocked.

**E.2 Software correctness vs physical validity (separate)**

Software correctness: The suite exercises internal consistency — `verify_all()` self-check, synthetic arithmetic tests, pure-sine RMS identity, priors-sum-to-one, MockSerial reader-thread lifecycle. It proves the code does what its own tests expect.

Physical instrument validity: NOT ESTABLISHED. No independent physical reference; no raw-data re-derivation; hardware mocked; n=3 motors.

**E.3 Defects found (F05d-TEST01..TEST05)**

| Fid | Severity | Defect |
|---|---|---|
| F05d-TEST01 | major | Two files hard-error at collection, blocking the suite |
| F05d-TEST02 | critical | Circular/self-referential: synthetic fixtures built from same TPQI_TARGETS constants; no independent physical reference |
| F05d-TEST03 | major | Tests bake in wrong CT turn count (n_loops=8 vs actual N=9); accept correct_power offset defect (`# b is ignored`) |
| F05d-TEST04 | major | Vibration tests assume fs=100 Hz vs actual ≈25.6 Hz; above-Nyquist BPFO detection asserted |
| F05d-TEST05 | minor | Hardware mocked (MockSerial); no physical Arduino/PZEM/MAX6675/MPU6050 exercised |

**E.5 Overall verdict on "are tests evidence?"**

- **Software correctness:** PARTIALLY SUPPORTED — regression guard for internal consistency only, but flawed (collection errors, hardcoded defects, broad tolerances, mocked hardware).
- **Physical instrument validity:** NOT ESTABLISHED — not evidence of measurement correctness, calibration, or the measurement chain.

---

## Consolidated verdict

| Dimension | Verdict |
|---|---|
| Acquisition software correctness | PARTIALLY SUPPORTED (7 defects) |
| Acquisition physical instrument validity | NOT ESTABLISHED |
| Analysis software correctness | PARTIALLY SUPPORTED (8 defects, incl. critical efficiency/loss) |
| Analysis physical instrument validity | NOT ESTABLISHED (no efficiency, fs contradicted, thermal unmeasured) |
| MotorPass/reports software correctness | SUPPORTED (internal consistency) |
| MotorPass/reports physical validity | NOT SUPPORTED (efficiency % contradicts R12) |
| Test suite as evidence | Software: PARTIAL; Physical: NOT ESTABLISHED |
| Independence | MAINTAINED (no project-code dependency in primary calcs) |

**Bottom line:** The software is internally consistent in places but contains confirmed defects in acquisition (CT turn count, PZEM filtering, rates), analysis (efficiency %, loss budget, vibration fs, thermal), and reporting (efficiency % in PDFs). The test suite does not validate physical correctness — it is circular, self-referential, and mocks all hardware. Software correctness and physical instrument validity must be reported separately; the evidence supports neither physical correctness nor calibration.
