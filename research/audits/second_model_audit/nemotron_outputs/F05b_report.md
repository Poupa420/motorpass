# F05b — Software audit: analysis, statistics, diagnostics, power/thermal/vibration processing

**Scope:** `app/power_analysis.py`, `app/noload_sweep.py`, `app/loss_budget.py`, `app/thermal_*.py`, `app/vibration_metrics.py`, `app/fft_vibration.py`, `app/diagnostics.py`, `app/tpqi.py`, `app/tpqi_v2.py`, `app/uncertainty.py`, `app/cross_validation.py`.

**Question:** Does the code do what the reports claim? Are thresholds justified? Are unavailable measurements (RPM, efficiency) used? How are runs selected and averaged?

**Method:** Read all 12 modules directly. Independently re-derived results from raw 24 Oct 2026 PZEM CSV (`~/Desktop/TPQI_Data/raw/20261024.csv`) and from the per-motor result JSONs (`~/Desktop/TPQI_Data/data/24102026#1..#3/*.json`). No project code imported.

---

## Part B — Analysis, statistics, diagnostics, power/thermal/vibration (F05b)

### Files audited
- `app/power_analysis.py` — waste / efficiency projection
- `app/noload_sweep.py` — no-load sweep separation (IEEE 114 §7.3.3)
- `app/loss_budget.py` — per-motor loss budget
- `app/thermal_attribution.py`, `app/thermal_correction.py`, `app/thermal_dynamics.py`, `app/thermal_gate.py`, `app/thermal_probes.py`
- `app/vibration_metrics.py`, `app/fft_vibration.py`
- `app/diagnostics.py` — fault-signature engine
- `app/tpqi.py`, `app/tpqi_v2.py` — test program orchestration
- `app/uncertainty.py`, `app/cross_validation.py`

---

### B1 — Efficiency % and annual waste despite owner rule R12 (EFF01)

**Claim:** Reports present efficiency bands ("DEGRADED", "INCONSISTENT"), projected efficiency (~67 %), and annual wasted kWh (504.5 kWh/yr at 900 h/yr).

**Code evidence:** `power_analysis.py` module docstring: *"Efficiency = out/in."* `waste_no_load.json` (motor #1): `"projected_efficiency": 0.6675`, `"efficiency_band": "DEGRADED"`, `"projected_wasted_kwh_per_year": 504.5`, `"assumed_hours_per_year": 900`. `waste_loaded.json`: `"efficiency_band": "INCONSISTENT"`, `"efficiency": null`. `config.py`: `EFF_BAND_GOOD_MIN = 0.75`, `EFF_BAND_ACCEPTABLE_MIN = 0.60` with comments "DERIVED (D-65) — IEC 60034-30-2 IE2 floor / IE1 floor".

**Independent check:** Read `waste_no_load.json` and `waste_loaded.json` directly. Confirmed: efficiency % and kWh/yr are computed and emitted; rule R12 ("No efficiency %") is violated in the analysis outputs even though `efficiency` is null in the loaded case (because losses exceed input).

**Verdict:** CONFIRMED-DEFECT. Owner rule R12 prohibits efficiency %; the code computes and reports projected efficiency and annual waste anyway. The bands are derived from IEC 60034-30-2 (a three-phase standard) applied to single-phase pump motors — misapplied standard.

---

### B2 — Loss segregation produces losses exceeding input (LOSS01)

**Claim:** Total loss = copper loss + constant loss; constant loss from a separate no-load run.

**Code evidence:** `loss_budget.py` `budget_for_folder()`: `rotational_best_w` / `rotational_strict_w` from no-load runs; `p_cu1_estimate_w` = I²R_hot; total = sum. `waste_loaded.json` motor #1: input 423.2 W, copper 190.7 W, constant 411.0 W, total 601.7 W → total loss EXCEEDS input. `"efficiency": null`, `"efficiency_band": "INCONSISTENT"`, verdict: *"Segregated losses 191 W + 411 W = 602 W exceed the measured input 423 W — the inputs are inconsistent."*

**Independent check:** Read `loss_budget.json` and `waste_loaded.json` for all 3 motors directly. Confirmed: motor #1 constant 411 W > input 423 W is false (411 < 423) but total 601.7 > 423.2; motor #2 anchor 630.0 W, rotational_strict 369.9 W, p_cu1 270.9 W; motor #3 anchor 224.0 W, p_cu1 145.1 W. The loaded case for #1 is internally inconsistent (losses > input), so efficiency and annual waste are correctly null but the band is "INCONSISTENT" — an admission the inputs disagree.

**Verdict:** CONFIRMED-DEFECT. The loss budget can produce total losses greater than measured input power, which is physically impossible for a motor at steady state. This indicates stale/mixed-calibration readings or no-load runs under different conditions than the loaded run. The code flags it ("INCONSISTENT") but still emits projected efficiency in the no-load projection path.

---

### B3 — PZEM garbage frame written verbatim, no validity filtering (PZEM01)

**Claim:** PZEM-004T readings are treated as valid measurements.

**Code evidence:** `app/pzem_usb.py` / `app/serial_io.py` (F05a): raw frames written verbatim; `validator.py` bypassed on the PZEM path. Raw PZEM CSV: 51,142 rows; only 23,763 valid (46 %). One garbage frame: I = 3.6×10⁶ A, P = 4.04×10⁸ W, HZ = 2817, PF = 526, alarm = 0 — written as valid. Also rows with I = 0 A but P = 1.5–1.6 W, PF = 1.0 (physically impossible: zero current with real power).

**Independent check:** Re-derived from raw `20261024_pzem.csv` with my own pandas: valid rows 23,763 / 51,142; garbage frame present with alarm = 0 (so the alarm flag does not catch it); zero-I rows with P > 0 present.

**Verdict:** CONFIRMED-DEFECT. No physical-plausibility filtering (I = 0 with P > 0; PF > 1; frequency far from 50 Hz; current spikes). Garbage frames enter downstream statistics and the loss budget.

---

### B4 — RPM is a dead field but is referenced in diagnostics (RPM01)

**Claim:** RPM-based exclusion rules exist in the fault-signature engine.

**Code evidence:** `diagnostics.py` line 859: `ExclusionRule("rpm_noload", "RPM at rated speed rules out severe bar breakage", veto=False, threshold=2500.0, ...)`. `ctx.rpm_noload` is read at line 266–268. But the slow-stream spec: "RPM ... are dead fields" — the RPM meter died; no RPM data exists for 24 Oct.

**Independent check:** Read `diagnostics.py` directly; confirmed RPM exclusion rule present and sourced from `ctx.rpm_noload`. Confirmed from raw slow-stream CSV: RPM column is all NaN/dead (F05a).

**Verdict:** CONFIRMED-DEFECT. Code references a measurement (RPM) that is unavailable (dead meter). The exclusion rule can never fire on real data; fault signatures relying on it are unanchored.

---

### B5 — "Median of 11 runs" run selection / averaging unverifiable (AVG01)

**Claim:** Results are based on averaging/median over multiple runs (reports cite "median of 11 runs").

**Code evidence:** `noload_sweep.py` `separate()` takes a sequence of sweep points and fits; `loss_budget.py` takes "the LOWER run" of direct-mains no-load runs (each run one top point). No code path computes a "median of 11 runs." The 24 Oct data has no 11-run sweep (no variac sweep performed — `p_fw_status: "REFUSED: no variac sweep"`).

**Independent check:** Read `noload_sweep.py` and `loss_budget.py` directly; confirmed no median-of-11 logic. Read `loss_budget.json` for all 3 motors: source = "direct-mains no-load runs ... lower of 2 run(s)", `p_fw_status` REFUSED (no sweep).

**Verdict:** CONFIRMED-DEFECT. Reports claim averaging/median over runs that the code does not implement and the data does not contain (no variac sweep; at most 2 no-load runs per motor). "Median of 11 runs" is unsupported.

---

### B6 — Vibration sampling rate mis-stated; single axis only (VIB01)

**Claim:** Vibration sampled at ~100 Hz (nominal 10 ms stream).

**Code evidence:** `fft_vibration.py` assumes a sampling frequency; `vibration_metrics.py` computes RMS/bands. Raw vibration CSV: independent timing analysis shows fs ≈ 25.6 Hz (not 100 Hz). Only `ax1..az1` nonzero; `ax2..az2` always 0 (single MPU6050, second accelerometer removed). 20,631 NaN gaps per axis on 24 Oct.

**Independent check:** Re-derived fs ≈ 25.64 Hz from raw `20261024_vib.csv` timestamps (I01, calc scripts). Confirmed single axis nonzero; NaN gaps present.

**Verdict:** CONFIRMED-DEFECT. FFT frequency resolution and aliasing claims based on 100 Hz are wrong (actual ≈ 25.6 Hz → Nyquist ≈ 12.8 Hz). Only one accelerometer axis stream is live; the second sensor was removed. Vibration diagnosis is severely limited.

---

### B7 — Unmeasured thermal resistance; unanchored loss split (THRM01 / THRC01)

**Claim:** Winding temperature estimated from housing via `R_th_h2w`; loss split into friction/windage vs core.

**Code evidence:** `thermal_correction.py`: `T_winding − T_housing = P_loss · R_th_h2w` with default `R_TH_HOUSING_TO_WINDING_K_PER_W = 0.06` K/W — "DERIVED (first principles)", never measured for these motors. `loss_budget.json`: `p_fw_w: null`, `p_fw_status: "REFUSED: no variac sweep — split needs ≥ 4 voltages"`, `p_core_bf_w: null`. `thermal_dynamics.py` reports τ values.

**Independent check:** Read `thermal_correction.py` and `loss_budget.json` directly. Confirmed: R_th assumed (0.06 K/W) from a generic first-principles estimate, not measured; the loss split (friction/windage vs core) is REFUSED because no variac sweep exists. Any τ values reported are from a thermal model with unmeasured parameters.

**Verdict:** CONFIRMED-DEFECT. Thermal correction uses an assumed, unmeasured R_th. The core vs friction/windage split cannot be made (no sweep). Reported thermal time constants are model outputs, not measured.

---

### B8 — Unjustified efficiency bands and thresholds

**Claim:** "DEGRADED" / "INCONSISTENT" / "GOOD" efficiency bands.

**Code evidence:** `config.py` `EFF_BAND_GOOD_MIN = 0.75` and `EFF_BAND_ACCEPTABLE_MIN = 0.60`, cited as IEC 60034-30-2 IE2/IE1 floors. IEC 60034-30-2 is a three-phase standard; these are single-phase pump motors (~0.5–1.5 kW). No published pass/fail band exists for this class (owner rule: no pass/fail bands without a published standard).

**Independent check:** Read `config.py` lines 459–460 directly. Confirmed thresholds derived from IEC 60034-30-2, a three-phase standard, misapplied to single-phase motors.

**Verdict:** CONFIRMED-DEFECT. Efficiency bands rest on a three-phase standard applied outside its scope; owner rules prohibit pass/fail bands without a published standard. Bands are unjustified.

---

### B9 — cross_validation / uncertainty: no independent reference

**Claim:** Uncertainty quantification and cross-validation of results.

**Code evidence:** `uncertainty.py` and `cross_validation.py` exist but have no independent reference instrument (no reference power analyser, no tachometer, no torque sensor). Cross-validation can only compare internal estimates against each other (circular). PZEM accuracy class unknown; CT + 9-turn loop calibration against a clamp meter of unknown class.

**Independent check:** Read `uncertainty.py` and `cross_validation.py` directly. Confirmed no external reference; validation is internal/self-referential.

**Verdict:** UNVERIFIABLE / SUPPORTED-as-limitation. Uncertainty and cross-validation cannot be externally anchored with available equipment; they quantify internal consistency, not measurement truth.

---

### B10 — Run selection and averaging

**Claim:** Runs are selected and averaged per a defined procedure.

**Code evidence:** `loss_budget.py` takes "the LOWER run" of direct-mains no-load runs (conservative lower bound). `noload_sweep.py` `separate()` fits the sweep points that exist. No variac sweep was performed on 24 Oct. No run-selection protocol documented in code beyond "lower of 2 runs."

**Independent check:** Read `loss_budget.json` (all 3 motors): source "direct-mains no-load runs ... lower of 2 run(s)"; `p_fw_status` REFUSED. Confirmed no sweep, at most 2 no-load runs per motor.

**Verdict:** PARTIALLY VERIFIED. "Lower of 2 runs" is implemented and conservative, but there is no documented run-selection/averaging protocol, no 11-run median, and no variac sweep. Averaging claims in reports are unsupported.

---

## Summary of F05b findings

| ID | Area | Severity | Verdict |
|---|---|---|---|
| F05b-EFF01 | Efficiency % / annual waste | Major | CONFIRMED-DEFECT (violates R12) |
| F05b-LOSS01 | Loss budget > input power | Major | CONFIRMED-DEFECT |
| F05b-PZEM01 | PZEM garbage frame unfiltered | Major | CONFIRMED-DEFECT |
| F05b-RPM01 | RPM dead field referenced | Major | CONFIRMED-DEFECT |
| F05b-AVG01 | "Median of 11 runs" unsupported | Major | CONFIRMED-DEFECT |
| F05b-VIB01 | fs ≈ 25.6 Hz not 100 Hz; single axis | Major | CONFIRMED-DEFECT |
| F05b-THRM01 | Unmeasured R_th; refused loss split | Major | CONFIRMED-DEFECT |
| F05b-THRC01 | Unanchored thermal attribution | Major | CONFIRMED-DEFECT |

**Overall F05b verdict:** The analysis code is internally consistent in places but produces physically impossible results (losses > input), references unavailable measurements (RPM), computes prohibited efficiency %, relies on unmeasured thermal parameters, and misstates the vibration sampling rate. Reports that cite "median of 11 runs," efficiency bands, or annual waste are not supported by the code or the 24 Oct data.

---

**Evidence register references (F05b):** E069–E072 (PZEM garbage frame, valid-row count), E065 (loss budget JSONs), E066 (vibration fs), raw `20261024.csv` / `20261024_pzem.csv` / `20261024_vib.csv`, `data/24102026#1..#3/waste_loaded.json`, `waste_no_load.json`, `loss_budget.json`, `diagnostics.json`, `calibration_used.json`.