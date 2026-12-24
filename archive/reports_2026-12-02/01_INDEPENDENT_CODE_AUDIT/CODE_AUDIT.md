# Independent code audit — Capstone TPQI (2 December 2026)

**What this audit is:** a check by the same AI that wrote the software, done deliberately against its own work:
- It **re-derives** each result from the original files, using separate scripts that do **not import the application code**.
- It **calls the application's functions** with inputs whose correct answers were computed independently.
- It **reads the critical execution path**, from the serial line all the way to the PDF.

**What this audit is not:** an external review. Being the author is a conflict of interest. Everything below is reproducible so that a third party can check it.

**Scripts and outputs** (folder `../tools/`; results land in `../02_…/` and `../03_…/`):

| Script | Checks |
|---|---|
| `independent_verify.py` | The 9 challenged claims (E1–E9), plus the newly found variac data |
| `equation_checks.py` | The application's implementations against values from first principles, numpy or scipy |
| `sensor_study.py`, `em_band_analysis.py`, `modulation_analysis.py`, `slip_crosscheck.py` | The new data study |

**Repository state audited:** `tpqi_bench` master `11129c0` (tag `final-2026-12-02`). The suite gives **1138 passed, 0 skipped**, with **80 % line coverage** (`pytest --cov`, run today).

**Raw-data integrity:** before work began, 574 files under `~/Desktop/TPQI_Data` were hashed (`10_FINAL_HANDOVER/SHA256_TPQI_Data_at_start.txt`). They were hashed again at the end; see the handover.

---

## 1. Critical execution path (traced)

| Stage | Module | What it does | Verdict |
|---|---|---|---|
| PZEM acquisition | `pzem_usb.py` | Modbus register decode: V/10, I/1000, P/10, PF/100, Hz/10 | **Correct** register scaling, matching the PZEM-004T v3 manual (80–260 V; P ±0.5 %; PF ±1 %, 0.01 resolution). One garbage frame (I = 3.6 MA) slipped past the CRC in the day file. The PC drops it by its range check. Test coverage is **61 %**. |
| Merge onto 5 Hz rows | `serial_io.py`, `raw_logger.py` | The PZEM frame is matched to the slow row by PC arrival time, and the frame's age is written | Correct by design. **The first ~2 s of every run carry the pre-start frame**: a stale zero or the previous value. Steady-state selection excludes them. |
| Vibration stream | firmware → `raw_logger` | About 100 Hz, written in **bursts of ~10 rows sharing one `millis` value** (75 % of `millis` differences are 0) | **Timing per sample is not known.** Spectral analysis has to assume uniform spacing. The effective fs is 98.6–99.0 Hz inside a run, but only 57 Hz averaged over the whole day file, because of gaps. Any code that takes fs from a whole-file average is wrong. |
| CT correction | `corrections.py` | I = a·I_pzem/N + b, P = a·P_pzem/N | Formula correct. **Two calibrations were applied on the same day:** motor #1's no-load runs (15:21–15:36) used a = 1.0287 with b = −0.061 A, and everything after 16:50 used a = 1.0195 with b = 0. That shifts motor #1's no-load P by −0.9 % (about −3.7 W). It is documented in `calibration_used.json` but never stated in the report. |
| Steady-state and run selection | `power_analysis`, `loss_budget` | The loss budget takes the **lower** of the available runs | **Results depend on which run is selected.** Motor #2's "no-load" run lasted only **8 s** (630.9 W). Its 240 s run settles at 646–659 W. The floor is 368 W from the 8 s run and about 396 W from the 240 s run. |
| Copper subtraction | `loss_budget.stator_cu_w`, `noload_sweep.separate` | P_in − I_line²·R_main(T) | Implementation matches the formula (independent check MATCH). **The physical assumption fails for capacitor motors:** see finding F-03. |
| Topology input | `inspection.json` → `loss_budget.main_is_line_current`, `diagnostics.has_centrifugal_switch` | Topology is typed in by the operator | **Wrong for motors #2 and #3:** see F-02. |
| Diagnostics | `diagnostics.py` (+ `bayes_diagnostics.py`) | Rules on primitives give a ranked list with "confidence %" | It works from measured primitives. But the rules use **fixed hand-set weights**, several hypotheses rest on **one** primitive, and inputs are mis-mapped (F-05, F-06). The "%" values are ordinal, not probabilities, and the software itself says so. |
| Vibration "velocity" | `vibration_metrics.live_window_rms_mm_s` | v = a_rms·g/(2π·50 Hz) | **Not a velocity:** see F-07. The ratio between conditions is unaffected. |
| Installation sound | `test_screen` dialog → `installation_test.db_spl_to_pressure` | The operator types a phone-app dB value; **the dialog pre-fills 65.0 dB** | Hidden default (F-08). The stored values (73–89 dB) are not 65, so it did not bite on 24 Oct. |
| Safety trip | `safety_trip.py` | Latching rule: I > I_N after a 1 s blank, T > 120 °C, sweep rules | Rule logic has 100 % coverage. It has been **validated only in software replay**. The SSR opening, its latency and its failure mode (an SSR usually fails *closed*) have never been tested physically. See F-09. |
| Figures and reports | `scripts/final_figures.py`, `validation_bundle.py` | Read the motor folders | Traced. Panel C's pass criterion equals its own result (F-10). Panel A reports a fit that is not the calibration used for most of the data (F-01). |

---

## 2. Findings (most severe first)

| ID | Severity | Finding | Evidence | Consequence | Correction made |
|---|---|---|---|---|---|
| **F-01** | High | The **"current agrees with the clamp meter within 0.44 %" claim is an in-sample fit residual of a calibration not used for most of the data.** 0.44 % is the worst residual of the 2-parameter fit (a = 1.0287, b = −0.061). Motors #2 and #3 and motor #1's later runs use the through-origin gain a = 1.0195. Its in-sample residuals are **+1.05 / +0.74 / +0.38 / −0.48 %**, and **leave-one-out residuals reach 1.1 %**. The clamp/PZEM ratio rises steadily with current (1.009 → 1.024), which points to non-linearity or a voltage effect. The clamp meter's model and accuracy class are not recorded. | `independent_results.json` → E1 | The current traceability is **"≈ 1 % against a clamp meter of unknown class, at 4 points from one motor during one voltage staircase"**, not 0.44 %. | Restated in the corrected report §8.1 |
| **F-02** | High | **The topology label is wrong for motors #2 and #3.** Both are recorded as `cap_start`, yet both have a **measured run capacitor**, `start_capacitor_replaced = n_a` and `centrifugal_switch_click = n_a`. A capacitor-start motor has no run capacitor. The data fits **permanent-split-capacitor (PSC)** motors. | `inspection.json` ×2; E5 | `main_is_line_current()` returns True for both, so their copper estimates are labelled as the good case. `has_centrifugal_switch` is set True, which enables the "stuck centrifugal switch" hypothesis for motors that probably have no switch. | Flagged in the report. Recorded inputs are **not edited** (R7); the operator must confirm the topology at the shop. |
| **F-03** | High | **The "strict lower bound" (EQ-41) is not guaranteed for capacitor motors**, which on the evidence means all three. It subtracts I_line²·R_main(T_upper). In a running capacitor motor the auxiliary branch also carries current: its I²R is not subtracted, and the line current is the phasor sum of main and auxiliary currents. Whether the subtracted term over- or under-states the true stator copper loss cannot be decided without R_aux and a split of the branch currents, neither of which was measured. | Code `noload_sweep.separate`; `loss_budget` notes say this only for EQ-43 | "160/370/195 W **strict** lower bound" overstates certainty. | Renamed in the report to **"no-load rotational-loss estimate (main-winding copper removed at the class-limit temperature)"**, with this condition stated. |
| **F-04** | High | **No-load input power was presented as a floor on "wasted power while running".** The argument "core and friction persist under load" ignores the single-phase backward-field rotor loss, which is inside the floor. The run capacitor is sized to **balance** the field near rated load, so that component shrinks under load. The floor is therefore **not proven** to be a lower bound on in-service losses. | Final report §5 "Why it is a floor…" | The energy figures (TL per 1000 h) attached to the floors were not defensible. | Removed. The report now presents measured **uncoupled (no-load) input power and its decomposition**, and says that in-service losses were not measured. |
| **F-05** | Medium | **Diagnostic vocabulary is inflated.** `inspection.py:114` maps the operator's **"notchy"** hand-spin to **"grinding"** before the rules see it. Motor #3's top hypothesis ("worn bearings — 80 %") cites "hand_spin = grinding". | `diagnostics.json` #3 vs `inspection.json` #3 | The software states a harsher observation than the operator recorded. | Reported. The mapping should pass the operator's word through unchanged; listed as a code fix for the maintainers. |
| **F-06** | Medium | **Single-sensor rules with hand-set weights:** | Rule text in `diagnostics.json` | Rankings are screening prompts, not diagnoses. | Report §9 rewritten around the cross-sensor evidence matrix. |
| | | • #1 "stuck centrifugal switch 45 %" fires on I_NL/I_FL alone. | | | |
| | | • #2 "air-gap eccentricity 55 %" fires on a phone-SPL ratio and I_NL/I_FL; the rule ignores that #2 is **4-pole**, which naturally has higher magnetising current. | | | |
| | | • #3 "worn bearings 80 %" fires on the installation ratio, which the expert attributes to the **three-legged frame**. | | | |
| | | `vibration_metrics.py` itself states that "this instrumentation cannot detect bearing defects". | | | |
| **F-07** | Medium | **"mm/s" vibration values are not velocities.** EQ-36 divides acceleration RMS by 2π·50 Hz, assuming all energy is at 50 Hz. Measured spectra put **43–79 % of the variance in the folded 2×line (100 Hz) band**, where the true velocity factor is half. | `em_band_results.json`; S3 | The installation *ratios* are unaffected. The absolute "mm/s" numbers in the JSON files are meaningless as velocities. | The report uses RMS acceleration (mg) only. |
| **F-08** | Low | **Hidden default:** the phone-SPL dialog pre-fills 65.0 dB, so a careless OK records 65 dB as a measurement. The code comment calls phone apps "±2 dB calibrated", which is unsourced. | `test_screen.py` ~line 1740 | A risk of a fabricated value (R3). | Listed as a code fix: the default should be empty. |
| **F-09** | High (claim) | **The safety cut-off has not been physically validated.** The rule was replayed only on the runs stored in motor folders. An independent replay of **every energised segment of the 24 Oct day stream** shows the rule **would have tripped on all 5 early motor #1 runs** (14:40–14:48, 235.6 V mains, I = 10.2–10.3 A against I_N = 10 A for 109–352 consecutive frames). This is not a false trip: motor #1 exceeds its nameplate current *at no load* when mains is 235 V (see the saturation finding, D-1). | E9 | The earlier claim "no false trips on every recorded run" was incomplete. Physical latency and SSR failure mode are untested. | Report §8.4 rewritten. |
| **F-10** | Medium | **A post-hoc criterion:** Panel C's pass criterion "spread ≤ 2.25 °C" equals the observed maximum (2.25 °C). The MAX6675's cold-junction error alone is ±3 °C (datasheet), so probe agreement at rest says nothing about absolute accuracy. | `bundle.json` C; E2 | "PASS" carried no information. | Restated as "median spread 1.0 °C, 95th percentile 1.5 °C at rest; absolute accuracy not verified". |
| **F-11** | Medium | **The report said "no variac data exists", but it does.** While the CT was calibrated (14:50–14:53), motor #1 ran uncoupled at **4 variac steps of 29–64 s each (178 / 196 / 220 / 229 V)**. Five earlier runs at 235.6 V also exist (14:40–14:48). Neither was used. | `20261024_pzem.csv`; S2 | Unused evidence. | Analysed in study 03 (saturation finding D-1). |
| **F-12** | Medium | **A data conflict:** motor #2's run-capacitor nameplate value is **50 µF** in `nameplate.json` but **40 µF** in `inspection.json`. The measured value is 45.4 µF, so the deviation is −9.2 % or +13.5 % depending on which file is right. | E5 | The deviation sign is unknown. | Reported as unresolved; the label must be read at the shop. |
| **F-13** | Low | **Retired equations still marked VERIFIED:** EQ-12 and EQ-33 (efficiency), and EQ-06/07/30 (pump). Motor #1's session log of 24 Oct printed "η≈88 % (HEALTHY)" to the operator log before the purge. | Register dump; `session_log.txt` | Inconsistent with R12. | Marked RETIRED/INCORRECT in the equation audit. |
| **F-14** | Low | **IEEE 112-2004 is cited**, but it was superseded by **IEEE 112-2017** (published 2018-02-14). IEEE 43-2013 is "Inactive-Reserved" since 2024-03-21. | IEEE standards pages | Citation currency. | Source register. |
| **F-15** | Info | The 1× shaft frequency of the 2-pole motors (~49.8 Hz) lies **above** the stream's Nyquist frequency (~49.4 Hz) and folds to ~48.8–49.0 Hz. The 2×line component folds to ~1.2 Hz. The MPU's 44 Hz low-pass attenuates both, but they still dominate. | S3 | Any frequency-domain claim needs folding arithmetic. | Used deliberately in study D-3. |

---

## 3. Does the diagnostic software find problems from evidence, or display predefined rules?

**Both.** The inputs are measured (current ratio, power factor, temperature rises, vibration and sound ratios, capacitor deviation, insulation) or operator-observed (hand-spin, bearing sound). The mapping from inputs to faults, the weights and the "confidence" values, however, are **expert rules written by the project**. No labelled faulty-motor data was ever used to fit or validate them (`ml_readiness.py` reports this).

The software is therefore a **structured screening checklist driven by measurements**, not a validated diagnostic classifier. Section 03 tests each of its 24 Oct findings against independent sensors: two are contradicted, two are confounded, and one is supported (`03_…/SENSOR_RELATIONSHIP_STUDY.md` §5).

---

## 4. Test-suite audit (1138 tests)

| Question | Finding |
|---|---|
| Do they pass? | Yes: 1138 passed, 0 skipped, 72 s (2 Dec 2026). |
| Coverage of critical code | Physics modules are 88–100 % (`loss_budget` 97, `noload_sweep` 88, `safety_trip` 100, `corrections` 97, `power_analysis` 97). Acquisition is weaker: `pzem_usb` 61 %, `test_screen` 59 %, `main` 45 %, `diagnostics_tab` 27 %. |
| Circular tests? | **Partly.** Most physics tests compare against a formula **re-typed by the same author** (e.g. `4.6**2*5.1*(234.5+115)/(234.5+25.5)`). That proves the code matches the author's formula, not that the formula fits the motor. The equation register's "independent check" for EQ-41 is a hand recomputation of the same expression. Truly external references are few: scipy Kendall, numpy polyfit, IEEE copper constant. |
| Tests that encode a wrong input | `test_d211_loss_budget` asserts `main_is_line_current("cap_start") is True`. That is correct as a mapping, but the real motors labelled cap_start appear to be PSC (F-02). No test checks the label for consistency with the capacitor fields. |
| Real sensor data | 6 of 132 files read the real 24 Oct data (replay and regression). They check reproducibility of stored outputs, not correctness. |
| Mocks and skips | 30 files use monkeypatch or mocks (mostly UI and serial). There are 11 conditional skips, all for "real data absent"; none fired on this machine. |
| Permissive tolerances | Few. Loose ones are documented rounding tolerances (`abs=0.5`, `abs=0.2`, `abs=0.11`). |
| Missing-sensor and abnormal-data tests | Present: NaN MPU, frozen MPU, stale PZEM frames, refused calibration, missing nameplate current → refusal. |
| Independently justified thresholds | **Mostly not.** Many thresholds are UNSOURCED by the project's own labels (D-30): installation ratio bands, I_NL/I_FL tripwire 0.70, trip blank 1 s, ΔT bands. Tests confirm the code applies them, not that they are right. |

**The four kinds of validation, kept apart:**

| Kind | Status |
|---|---|
| **Software correctness** (code does what it says) | Strong. 1138 tests; implementation-vs-independent checks MATCH for 18 equations (`equation_checks.json`). |
| **Numerical correctness** (formulas right, units right) | Good, with the exceptions in the equation audit (EQ-36 "velocity", EQ-12/33 efficiency, EQ-41 assumption). |
| **Measurement validation** (instrument vs reference) | **Weak.** Current is checked against a clamp meter (~1 %, unknown class). Power, PF and phase accuracy are untested at low PF. Thermocouples are compared only with each other. Resistance is two-wire with 0.1 Ω resolution. Vibration is uncalibrated. |
| **Physical safety validation** | **Not done.** Software replay only. The SSR cut-off has never been tested on the rig. |
