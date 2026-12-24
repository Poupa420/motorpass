# N06 — MotorPass PDF report audit (11 questions)

**Scope:** `PRODUCT_SYSTEM_2026-12-03/02_REPORTS/*.pdf` (fleet report + 3 motor reports), figures/, DATA_INVENTORY.csv, features.json; plus `tpqi_bench/tpqi_reports/` (inventory.py, analysis.py, figures.py, pdf.py), raw PZEM/vibration CSVs, calibration JSONs, and session logs. Blind phase 1: conclusions formed from code, raw data, PDFs and first principles only. Every statement is labelled OBSERVATION / CALCULATION / INTERPRETATION / HYPOTHESIS.

---

## Answer to the 11 questions

### (1) Why is page 3 'Data inventory and quality' blank?

**INTERPRETATION — it is blank by construction in single-motor reports.**

In `tpqi_bench/tpqi_reports/pdf.py` lines 258-261, section 2 ("Data inventory and quality") renders only a heading unless `inventory_rows` is non-empty:

```python
s += [_p("2  Data inventory and quality", "h1")]
if inventory_rows:
    s += [_table(inventory_rows, ...)]
s += [_fig_block(f) for f in figs if f.id == "Q"]
```

Single-motor reports pass no per-motor inventory rows, so section 2 is a lone heading followed by a `PageBreak` → page 3 is empty. **OBSERVATION:** rendered page 3 of each single-motor PDF (`MotorPass_Report_24102026-1/2/3`) is blank; the fleet report page 3 is NOT blank (it holds the fleet inventory table + Figure Q). **CONFIRMED-DEFECT.**

**Proposed correction:** populate single-motor page 3 with that motor's rows from `DATA_INVENTORY.csv` (filtered to the motor), or remove the blank page / merge section 2 into section 1.

---

### (2) Why do figure numbers skip?

**INTERPRETATION — F2, F3 and F8 were never implemented; the gaps are unexplained.**

**OBSERVATION:** figures directory contains `F1_vi_steps_*`, `F4_run_to_run_*`, `F5_repeatability`, `F6_vib_envelope_*`, `F7_vib_spectrum_*`, `F9_temperatures_*`, `Q_quality_timeline`. No `F2`, `F3` or `F8` files exist, and `figures.py`/`pdf.py` never define or reference F2/F3/F8. `figures.py` lines 3-4 list *rejected* graphs (efficiency, cost, loss-floor, TPQI score, coast-down, SPL, correlation maps, mm/s velocity, bearing frequencies at 99 Hz) but do not account for the skipped numbers. **CONFIRMED-DEFECT.**

**Proposed correction:** renumber figures sequentially (F1…F7) or explicitly state which numbers were reserved/omitted and why; never leave unexplained gaps in a technical report.

---

### (3) Do the ± values represent measurement uncertainty or run-to-run spread?

**CALCULATION / OBSERVATION — run-to-run spread (SD between same-day runs, k=1), NOT measurement uncertainty.**

**OBSERVATION:** Report section 1 (all four PDFs): "The ± figure is the standard deviation between runs on the same day (k = 1)." `features.json` method strings repeat "u = SD between runs (same day only)". Example motor #1: supply voltage 229 ± 0.079 V, input power 417.4611 ± 1.5941 W, current 8.8841 ± 0.0131 A, PF 0.2 ± 0.0052.

**INTERPRETATION:** This is intra-day repeatability/spread only. It omits PZEM accuracy, CT gain error, clamp-meter reference error, thermocouple error, and the ±3 V voltage grouping tolerance. It is therefore not a measurement uncertainty in the GUM sense. **CONFIRMED-DEFECT.**

**Proposed correction:** relabel ± as "run-to-run SD (same day, k=1), repeatability only — not measurement uncertainty"; add a separate instrument-uncertainty note or state that total uncertainty is not quantified.

---

### (4) Does the current calibration validate active power?

**OBSERVATION — No. It validates current scaling only.**

`calibration/ct_20261024_155437.json` (the in-use file per session log line 5) contains only `n_loops=9`, gain `a=1.019524`, offset `b=0`, derived from clamp-meter vs `pzem_a/9` comparisons — a **current-only** comparison. Active power `P = V × I × PF` additionally requires voltage accuracy and PF accuracy, neither of which is calibrated here.

**OBSERVATION:** Two calibrations exist for the same day (`ct_20261024_145428`: a=1.028703, b=-0.060683; `ct_20261024_155437`: a=1.019524, b=0). Session log line 4 shows the earlier calibration was REFUSED (no PZEM unit label, predates D-116, old burned-out unit) and line 5 shows the swap at 14:54:28. It is not documented which calibration applies to which motor or which runs. **CONFIRMED-DEFECT.**

**Proposed correction:** state calibration validates current scaling only; active-power uncertainty is unquantified; document which calibration file applies to each motor and why two were used in one day.

---

### (5) Is PF resolution represented?

**CALCULATION — No. PF resolution is 0.01 and is not represented; reported sub-resolution uncertainty is not meaningful.**

**CALCULATION:** From `raw/20261024_pzem.csv`, unique PF values are quantized in 0.01 steps (42 unique values: 0.19, 0.20, 0.21, …). Minimum positive difference = 0.01. The report quotes PF uncertainty u = 0.0052 for motor #1 (`features.json`), which is **below the 0.01 instrument resolution** and therefore not representable. The report never states PF resolution anywhere. **CONFIRMED-DEFECT.**

**Proposed correction:** state PZEM PF resolution = 0.01; round reported PF uncertainty to at least the resolution; do not report sub-resolution uncertainty.

---

### (6) Should 2000 MOhm be '>= 2000'?

**OBSERVATION — Yes. It should be reported as ≥ 2000 MΩ (meter over-range), not exactly 2000.**

**OBSERVATION:** `session_log.txt` lines 7-8: "PI: R@1min = 2000.00 MΩ" then "Both R@1min and R@10min at meter over-range (≥ 2000 MΩ)". The true insulation resistance is at or above the meter ceiling; reporting exactly 2000 understates it and implies a precision the meter cannot give. `analysis.py` line 285 already carries the note "at or above meter range" but the PDF table shows "2000" without the over-range qualifier. **CONFIRMED-DEFECT.**

**Proposed correction:** report IR as "≥ 2000 MΩ (meter over-range)" everywhere; never imply the value is exactly 2000.

---

### (7) Is the folded-100 Hz interpretation supportable?

**CALCULATION — No. It is not supportable from the recorded data.**

**CALCULATION:** From `raw/20261024_vib.csv`, unique timestamps give an effective sample rate of ≈ 25.64 Hz (median dt = 39 ms over 65,313 unique timestamps), NOT the nominal 100 Hz. A 100 Hz signal sampled at 25.64 Hz aliases to |100 − 4×25.64| ≈ 2.44 Hz (or 23.2 Hz), not the reported 1.42 Hz. If sampled at exactly 100 Hz, a 100 Hz line aliases to 0 Hz (DC). The firmware DLPF fix (`tpqi_rig.ino` lines 80-87, 44 Hz bandwidth for the 100 Hz stream) would attenuate 100 Hz before sampling.

**OBSERVATION:** `features.json` `vib_em_share` method cites "Welch power from −1.0 to +1.6 Hz around the folded 100 Hz line (1.42 Hz)". This cannot be derived from the data as recorded. **CONFIRMED-DEFECT (critical).**

**Proposed correction:** withdraw the 'folded 100 Hz' claim; report the observed low-frequency vibration peak without assigning it to the 100 Hz electrical line unless sampling rate and DLPF setting are proven for each dataset.

---

### (8) Does n=4.94 support 'saturation' or only a nonlinear V-I?

**CALCULATION — Only a nonlinear V-I; 'saturation' is not established.**

**OBSERVATION:** `features.json` `sat_exponent` = 4.9372 ± 0.0852 for motor #1 only (motors #2/#3 have no variac steps). Method: "d ln I / d ln V over 5 voltage points".

**CALCULATION:** My independent fit of steady plateaus from raw PZEM gives n ≈ 3.50; fitting all running points gives n ≈ 4.48. The value depends strongly on which points are included, and at low voltage the current is near the CT/clamp noise floor (e.g. at V≈178 V the raw `I_pzem`≈22.5 → actual ≈2.55 A after ÷9×gain, close to clamp resolution). A high exponent indicates strong nonlinearity; magnetic 'saturation' is a specific physical mechanism not demonstrated here. **CONFIRMED-DEFECT.**

**Proposed correction:** relabel as "nonlinear V-I exponent (empirical)"; remove the 'saturation' claim; report sensitivity to point selection and low-voltage noise.

---

### (9) Was 1000 V DC IR appropriate for 230 V motors (capacitors/electronics disconnected)?

**OBSERVATION / INTERPRETATION — Not justified; capacitor disconnect not stated.**

**OBSERVATION:** `session_log.txt` line 7 records a PI/IR test (implied 1000 V from context). `nameplate.json` shows a 40 µF run capacitor (`run_cap_uf_nameplate=40`, measured 37.7). For motors in the ≤1 kV class (230 V), common practice (IEEE 43 / IEC 60034-inspired) is typically 500 V DC, not 1000 V. Applying 1000 V DC to a 40 µF run capacitor is hazardous, and the report never states that capacitors/electronics were disconnected and discharged before testing. **CONFIRMED-DEFECT.**

**Proposed correction:** justify the test voltage per the applicable standard (typically 500 V for the 230 V class), explicitly confirm capacitor/electronics disconnected and discharged, or retest at the correct voltage and state it.

---

### (10) Is the ±3 V comparison gate justified or an internal choice?

**INTERPRETATION — Internal choice, not a justified metrological criterion.**

**OBSERVATION:** Report section 1: values are medians "over steady runs at the same supply voltage (within 3 V)". `analysis.py` groups runs within `SAME_V_TOL = 3 V` (~1.3% of 230 V). No standard or uncertainty basis is cited for 3 V; it is an internal operational grouping tolerance presented as a validity condition. **CONFIRMED-DEFECT.**

**Proposed correction:** label ±3 V as an internal grouping tolerance (not a standard); state its effect on reported values or test sensitivity to a tighter/looser band.

---

### (11) Does every graph/number trace to raw data?

**OBSERVATION — Mostly yes for electrical values, but not cleanly or with quantified uncertainty for several items.**

- Electrical values (V, I, P, PF) trace to `raw/20261024_pzem.csv` via `features.json` (median of N steady runs at the same voltage). ✓ traceable.
- `vib_em_share` uses an "audit method" (Welch around a folded 100 Hz line) that is not the firmware method and is not supportable (see F07). ✗ not traceable/supportable.
- `sat_exponent` mixes variac plateaus and steady runs; value is selection-sensitive (my independent fits give 3.50–4.48, not 4.94). ✗ weakly traceable.
- IR reported as exactly 2000 (should be ≥2000). ✗ misreported.
- PF uncertainty sub-resolution (0.0052 vs 0.01 resolution). ✗ not meaningful.
- Calibration applicability per motor unclear (two calibrations same day). ✗ unclear traceability.
- ±3 V gate and 'steady' definition are internal, not standard-based. ✗ not externally justified.

**CONFIRMED-DEFECT.**

**Proposed correction:** add a traceability column to the data table naming the raw file and calibration for each number; quantify or bound uncertainty for vibration, exponent, and IR; resolve which calibration applies to which motor.

---

## Summary of findings

| ID | Area | Severity | Verdict |
|---|---|---|---|
| N06-F01 | Page 3 blank (single-motor reports) | major | CONFIRMED-DEFECT |
| N06-F02 | Figure numbers skip (F2/F3/F8) | minor | CONFIRMED-DEFECT |
| N06-F03 | ± = run-to-run spread, not uncertainty | major | CONFIRMED-DEFECT |
| N06-F04 | Current calibration does not validate active power | major | CONFIRMED-DEFECT |
| N06-F05 | PF resolution (0.01) not represented; sub-resolution u | major | CONFIRMED-DEFECT |
| N06-F06 | IR should be ≥ 2000 MΩ, not 2000 | major | CONFIRMED-DEFECT |
| N06-F07 | Folded-100 Hz vibration claim not supportable | critical | CONFIRMED-DEFECT |
| N06-F08 | n=4.94 = nonlinear V-I, not saturation | major | CONFIRMED-DEFECT |
| N06-F09 | 1000 V IR not justified; capacitor disconnect unstated | major | CONFIRMED-DEFECT |
| N06-F10 | ±3 V gate is an internal choice | major | CONFIRMED-DEFECT |
| N06-F11 | Not every number cleanly traces to raw data | major | CONFIRMED-DEFECT |

---

## Proposed corrections (consolidated)

1. **Page 3:** populate single-motor inventory rows or remove the blank page.
2. **Figure numbering:** renumber sequentially or explain omitted numbers.
3. **± values:** relabel as same-day run-to-run SD (k=1), repeatability only; state measurement uncertainty is not quantified.
4. **Calibration:** state current-only validation; active power unquantified; document per-motor calibration applicability.
5. **PF:** state resolution = 0.01; round uncertainty to resolution.
6. **IR:** report as ≥ 2000 MΩ (meter over-range).
7. **Vibration:** withdraw folded-100 Hz claim; report observed peak without electrical-line assignment.
8. **Exponent:** relabel as empirical nonlinear V-I exponent; remove 'saturation'; report sensitivity.
9. **IR test voltage:** justify per standard (typically 500 V for 230 V class); confirm capacitor disconnect/discharge.
10. **±3 V gate:** label as internal tolerance; sensitivity-test it.
11. **Traceability:** add raw-file/calibration column; bound uncertainty for vibration, exponent, IR.

---

## Independent checks performed (CALCULATION)

- PZEM PF unique values quantized to 0.01 (42 values); min diff = 0.01; compared to reported u = 0.0052.
- Vibration effective sample rate = 25.64 Hz from unique timestamps (not 100 Hz); alias math shows 1.42 Hz inconsistent with a 100 Hz line.
- Steady-plateau log-log fit of I vs V: n ≈ 3.50; all running points: n ≈ 4.48 (vs report 4.94).
- At V ≈ 235.6 V: actual current = I_pzem/9 × 1.0195 ≈ 10.18 A ≈ nameplate 10 A (ratio 1.018).
- Two calibration JSONs compared; session log lines 4-5 show mid-day swap with refused earlier calibration.

---

**End of N06 report.** Findings also recorded via `log_finding` (N06-F01 … N06-F11).