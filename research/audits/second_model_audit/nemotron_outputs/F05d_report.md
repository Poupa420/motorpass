# F05d — Test-suite audit (are tests evidence?)

**Scope:** `tpqi_bench/tests/` — run_tests once; sample tests per physics module; check tautological expected values, missing independent references, broad tolerances, mocked hardware, uncovered failure cases. Report software correctness SEPARATELY from physical instrument validity.

**Independence:** All checks are static source readings plus one `run_tests` execution. No project module was imported as evidence.

---

## 1. Suite execution (run_tests once)

| Result | Detail |
|---|---|
| `run_tests` (all files) | **exit=2** — collection hard-error |
| Failing-at-collection files | `test_against_real_motors.py`, `test_differential_sympy.py` |
| Error | `FileNotFoundError: /tmp/Desktop/TPQI_Data/archive/pre_2026-10-24` (Path.home() = /tmp in sandbox) |
| Root cause | `_motors()` runs at module scope inside `@pytest.mark.parametrize` (line ~199). The `pytestmark = pytest.mark.skipif(...)` never executes because parametrize is evaluated at import time. |
| Consequence | The whole suite is blocked by two files; no clean pass/fail picture is obtainable without excluding them. |

**Verdict (F05d-TEST01, CONFIRMED-DEFECT):** The suite does not run cleanly. Two tests hard-error at collection because they reference a data path that does not exist in this environment. The skipif guard is ineffective against module-scope parametrize.

---

## 2. Software correctness vs physical instrument validity (kept separate)

### 2.1 What the tests actually establish (software correctness, limited)

The suite exercises internal consistency of the Python modules:
- `test_equation_register.py` calls the project's own `verify_all()` — circular self-check.
- `test_corrections.py`, `test_corrections_fit.py`, `test_ct_poly_calibration.py` assert the code's own arithmetic on synthetic inputs with known answers.
- `test_noload_sweep.py` fits synthetic `P_meas` built from a known slope/intercept and checks recovery.
- `test_vibration_metrics.py` builds a pure sine at `fs=100.0` and checks `RMS = A/√2`.
- `test_bayes_diagnostics.py` checks priors sum to one and empty evidence returns priors.
- `test_serial_io.py` exercises the reader-thread lifecycle with a `MockSerial` shim.

These are **unit-level software correctness** checks. They pass or fail based on whether the code does what its own tests expect. Per the audit rules, a passing test suite proves only that the code does what its tests expect — it does not prove the engineering is valid.

### 2.2 What the tests do NOT establish (physical instrument validity)

| Physical quantity | Independent physical reference in tests? | Status |
|---|---|---|
| CT current (9-turn loop, clamp cross-check) | No — tests use `n_loops=8`, synthetic clamp readings | NOT ESTABLISHED |
| PZEM real power (V·I·PF vs DSP P) | No — synthetic inputs only | NOT ESTABLISHED |
| Temperature (MAX6675, cold junction) | No hardware exercised | NOT ESTABLISHED |
| Vibration (MPU6050, fs≈25.6 Hz) | Tests assume fs=100 Hz, contradict raw data | CONTRADICTED |
| Serial/Arduino/PZEM/MAX6675/MPU6050 | Mocked (`MockSerial`, no physical port) | NOT ESTABLISHED |

**Verdict (F05d-TEST02, CONFIRMED-DEFECT):** The suite is circular and self-referential. `synthetic_motors.py` contains an explicit CIRCULARITY DISCLOSURE: ground-truth bands are constructed from the same `TPQI_TARGETS` constants the scorer evaluates, so it proves fixture-scorer consistency, not that TPQI predicts motor condition. Real-motor evidence is n=3 (and motor #4 has insufficient_data due to a dead PZEM). No test re-derives a reported quantity from raw 24 Oct CSV with independent pandas (no project import) and compares to module output.

---

## 3. Sampled physics-module tests — defects found

### 3.1 CT turn count hardcoded wrong (n_loops=8 vs actual N=9)

`test_corrections_fit.py` and `test_corrections.py` use `n_loops=8`; `test_corrections_fit.py` line ~55 comments `# b is ignored`, documenting that `correct_power` omits the offset `b`. The actual rig uses **N=9 turns** (F05a-04: `DEFAULT_N_LOOPS=8` vs actual N=9). The tests pass because they assert the code's own (wrong) behaviour — they encode the defect as expected.

**Verdict (F05d-TEST03, CONFIRMED-DEFECT):** Tests bake in the wrong CT turn count and accept the `correct_power` offset defect. Update to `n_loops=9`; add a test asserting `correct_power` applies offset `b`.

### 3.2 Vibration sampling rate wrong (fs=100 Hz vs actual ≈25.6 Hz)

`test_vibration_metrics.py` line 17 uses `fs=100.0`. `test_fft_vibration.py` lines 17-19 admit BPFO≈145 Hz is above Nyquist (50 Hz) at fs=100 Hz, yet `test_detects_synthetic_bpfo_peak` still asserts detection of a synthetic BPFO peak. Independent raw-data analysis (I01/F04c) established the rig samples at **fs≈25.64 Hz**, not 100 Hz.

**Verdict (F05d-TEST04, CONFIRMED-DEFECT):** Vibration tests assume fs=100 Hz while the rig runs ≈25.6 Hz; the above-Nyquist BPFO detection assertion is physically impossible at the assumed rate and contradicted by the actual rate. Parameterise fs from the acquisition config and restrict bearing-fault claims to below Nyquist.

### 3.3 Broad tolerances

`test_noload_sweep.py` `test_noisy_data_regression_slope_close_to_true` uses ±5% tolerance on a recovered slope — a broad tolerance that masks systematic error. `test_ct_poly_calibration.py` `test_noisy_data_regression_slope_close_to_true` similarly uses loose tolerances on polynomial fits with only 5 points for a cubic (4 coefficients) — an underdetermined fit presented as verified.

### 3.4 Mocked hardware

`test_serial_io.py` lines 9-11: `MockSerial` in-memory shim, `monkeypatch` on `serial.Serial`, "No physical Arduino required — CI-safe." No physical Arduino, PZEM, MAX6675, or MPU6050 is exercised.

**Verdict (F05d-TEST05, CONFIRMED-DEFECT):** Hardware is mocked; tests cover software paths only, not instrument behaviour. Keep mocked hardware for CI but label clearly as software-only; add a separate, clearly-marked hardware-in-the-loop procedure for the physical rig (not a pytest assertion).

---

## 4. Uncovered failure cases

| Failure case | Covered? | Evidence |
|---|---|---|
| PZEM garbage frame (alarm=0 written verbatim) | No | F05a-01 |
| PZEM validator bypassed | No | F05a-02 |
| Nominal rates not met (2.97 Hz slow / 58 Hz vib) | No | F05a-03 |
| TAMB all-NaN not backfilled | No | F05a-05 |
| Impossible/NaN rows written as valid | No | F05a-06 |
| correct_power omits offset b | Documented as accepted (`# b is ignored`) | F05a-07 |
| n_loops=8 vs actual N=9 | Encoded as expected | F05d-TEST03 |
| fs=100 Hz vs actual ≈25.6 Hz | Encoded as expected | F05d-TEST04 |
| Collection errors blocking suite | No | F05d-TEST01 |
| Real-motor cross-validation (independent reference) | No (n=3, #4 insufficient_data) | F05d-TEST02 |

---

## 5. Overall verdict on "are tests evidence?"

**Software correctness:** PARTIALLY SUPPORTED — the suite exercises internal consistency of many modules, but it does not run cleanly (collection errors), hardcodes known defects (n_loops=8, fs=100 Hz, offset b ignored), uses broad tolerances, and mocks all hardware. It is evidence that the code does what its own (flawed) tests expect, not that the code is correct.

**Physical instrument validity:** NOT ESTABLISHED — no independent physical reference, no raw-data re-derivation, no clamp-meter cross-check, no NIST-traceable source, hardware mocked. The tests are not evidence of measurement correctness.

**Recommendation:** Treat the test suite as a regression guard for internal consistency only. Do not cite it as validation of the measurement chain, calibration, or physical correctness. Add (a) a collection-safe suite, (b) at least one independent raw-data re-derivation test per physics module, (c) correct n_loops=9 and fs≈25.6 Hz, (d) a test asserting `correct_power` applies offset `b`.

---

## Evidence register

- **E078** — Test-suite circularity and defects (static source reading of `tpqi_bench/tests/`; cross-referenced with F05a findings and I01/F04c raw-data fs≈25.64 Hz). Conclusion: software correctness is separable from physical instrument validity; the suite supports neither physical correctness nor calibration. Confidence HIGH. Limitations: run_tests could not complete cleanly (collection errors); n=3 motors limits real-data validation.
