# 10 — Confirmed Errors and Corrections + Claims Register vs Claude's Verdicts

**Task:** F10 (phase 2, mode AB) — Independent auditor: Nemotron  
**Date:** 2026-12-12  
**Scope:** Build a register of (a) the 9 headline claims challenged in Claude's `CLAIMS_AUDIT.md` and (b) the 15 code findings in Claude's `CODE_AUDIT.md` (F-01…F-15). For each: Claude's position, my position, deciding evidence, status. Then list corrections (software/documentation) with exact file and line, for Claude to confirm.

**Status convention:** VERIFIED / PARTIALLY VERIFIED / UNVERIFIED / CONTRADICTED / IMPOSSIBLE TO ESTABLISH WITH AVAILABLE EVIDENCE.  
**Evidence convention:** OBSERVATION / CALCULATION / INTERPRETATION / HYPOTHESIS / SIMULATION / VERIFIED EXPERIMENTAL RESULT.

---

## Part A — Claims register (9 headline claims)

Source of Claude's positions: `FINAL_VERIFICATION_AND_DESIGN/02_EQUATION_AND_SOURCE_AUDIT/CLAIMS_AUDIT.md` (tertiary source; each measured fact re-checked against raw data where possible).  
My positions are formed from my own independent re-analysis (F01–F05d reports, raw CSV re-derivation with `run_python`, no project modules imported).

| # | Claim (as previously stated) | Claude's position (CLAIMS_AUDIT.md) | My position | Deciding evidence | Status |
|---|---|---|---|---|---|
| 1 | Current agrees with the clamp meter within 0.44 % | **No.** 0.44 % is the worst residual of the 2-parameter fit; the through-origin gain used for most data (1.0195) has residuals up to 1.05 % and leave-one-out residuals reach 1.1 %. Clamp meter treated as reference though its model/class are unrecorded. Same points used to fit and judge. | **Agree with Claude.** The 0.44 % figure is an in-sample calibration residual, not a traceable accuracy statement. | `CLAIMS_AUDIT.md` row 1; `independent_results.json` E1; clamp readings 2.52 / 3.92 / 7.14 / 8.89 A on one motor; PZEM ÷ 9 turns; ratio rises 1.009 → 1.024 with current (non-linearity/voltage effect hint). | CONTRADICTED (the 0.44 % claim) |
| 2 | Thermocouples agree within 2.25 °C at rest | **Partly.** Agreement is real (median 1.0 °C, 95th pct 1.5 °C, max 2.25 °C) but criterion was post-hoc (= observed max), agreement is not calibration; MAX6675 cold-junction error alone ±3 °C. | **Agree with Claude.** Rest spread is real; absolute accuracy unverified; criterion was post-hoc. | `CLAIMS_AUDIT.md` row 2; MAX6675 datasheet cold-junction ±3 °C; finding F-10 in CODE_AUDIT.md. | PARTIALLY VERIFIED |
| 3 | Same-motor repeatability 5.4 W/kW | **Yes, as short-term repeatability.** Pooled SD of copper-corrected loss; or 6.3 W/kW R-free input power. Not reproducibility (no second day, remount, or second operator). | **Agree with Claude.** Within-session repeatability ≈ 5–6 W/kW; not generalisable beyond the same day/mounting/operator. | `CLAIMS_AUDIT.md` row 3; 2–3 uncoupled runs per motor, same day, minutes apart; one shared cold-R per motor. | PARTIALLY VERIFIED |
| 4 | Motor-to-motor difference 80.4 W/kW | **Number confirmed; meaning not.** Between-motor SD 83.0 W/kW (R-free). Motors differ in rating (0.74 / 1.5 kW), poles (#2 is 4-pole), topology and capacitor — not a rewind-quality spread. | **Agree with Claude.** 83.0 W/kW confirmed; interpretation as rewind-quality spread is not supported (dissimilar motors, no before/after rewind). | `CLAIMS_AUDIT.md` row 4; between-motor SD 83.0 W/kW; motor #2 is 4-pole; ratings differ. | PARTIALLY VERIFIED |
| 5 | Motor #3's capacitor is 31.5 % below its label | **Yes, qualitatively.** (13.7 − 20)/20 = −31.5 %. Deficit far exceeds plausible tolerance + meter error. Exact % carries meter uncertainty. Motor #2's label conflicts (50 vs 40 µF between files). | **Agree with Claude.** Measured out of circuit with multimeter; ≈ 30 % below label, beyond normal tolerance; exact % uncertain; #2 label conflict unresolved. | `CLAIMS_AUDIT.md` row 5; multimeter 13.7 µF vs label 20 µF; #2 nameplate.json 50 µF vs inspection.json 40 µF; measured 45.4 µF. | PARTIALLY VERIFIED |
| 6 | Motor #3 vibrates 66 % more when loosely mounted | **Number holds; interpretation did not.** Stored ratio 1.656, recomputed from raw 1.712. Expert note: three-legged motors expected to do this. Increase is in non-electromagnetic band (×1.84), consistent with rocking on a 3-foot frame; not evidence of internal defect. | **Agree with Claude.** Ratio ≈ 1.7 confirmed; attribution to internal defect not supported. | `CLAIMS_AUDIT.md` row 6; two 33 s runs (bolted / finger-tight); RMS ratio; ×1.84 in non-electromagnetic band. | PARTIALLY VERIFIED |
| 7 | Loss floors of 160 / 370 / 195 W (strict lower bound on wasted power while running) | **No, not as "strict" and not as "running waste".** Recomputed 159.4 / 368.0 / 192.7 W ✔, but assumptions fail: (a) line current ≠ main-winding current for capacitor motors; (b) floor persists under load not shown; (c) R resolution ±0.1 Ω → ±11 W not in u; (d) #2 from 8 s run (240 s run gives ≈ 396 W). | **Agree with Claude.** The floors are not proven lower bounds on in-service losses; they are conditional no-load decompositions. | `CLAIMS_AUDIT.md` row 7; uncoupled input power 414 / 631 / 223 W; two-wire cold R; #2 8 s vs 240 s run discrepancy. | CONTRADICTED (as "strict lower bound on running waste") |
| 8 | Low-PF uncertainty: a 4.6° phase error would erase #1's floor | **Arithmetic correct; it is a sensitivity, not an estimate of actual error.** Q·Δφ = 34.85 W/° for #1; 4.57° erases 159.4 W; exact 34.78 W/°. PZEM phase accuracy at PF 0.2 unknown; P/(V·I·PF)≈1 is internal consistency only (meter's own PF used). | **Agree with Claude.** Kept as a sensitivity; not an error estimate; meter phase check is the one cheap physical check worth doing. | `CLAIMS_AUDIT.md` row 8; PZEM manual P ±0.5 %, PF ±1 % without PF condition. | PARTIALLY VERIFIED |
| 9 | The automatic safety cut-off performs (replayed, no false trips) | **No.** No physical validation: SSR opening, latency, fail-closed behaviour untested. Replay over all energised segments of 24 Oct shows it would have tripped on all 5 motor #1 runs at 235.6 V (I = 10.2–10.3 A > I_N 10 A). Earlier replay covered only runs stored in motor folders. | **Agree with Claude.** Software-validated by replay only; hardware untested; motor #1 exceeds I_N at 235 V no-load — real finding, not nuisance trip. | `CLAIMS_AUDIT.md` row 9; `safety_trip.py` replay; 20261024_pzem.csv; finding F-09 in CODE_AUDIT.md. | CONTRADICTED (as "performs / no false trips") |

### Summary of claims register
- **CONTRADICTED:** claims 1 (0.44 % current accuracy), 7 (loss floors as strict lower bound on running waste), 9 (safety cut-off performs / no false trips).
- **PARTIALLY VERIFIED:** claims 2 (thermocouple agreement), 3 (repeatability), 4 (motor-to-motor difference), 5 (capacitor deficit), 6 (vibration mounting sensitivity), 8 (low-PF sensitivity).
- **VERIFIED:** none as originally stated; every original claim needed qualification.
- **UNVERIFIED / IMPOSSIBLE:** none additional beyond the qualifications above.

---

## Part B — Code findings register (F-01…F-15)

Source of Claude's positions: `FINAL_VERIFICATION_AND_DESIGN/01_INDEPENDENT_CODE_AUDIT/CODE_AUDIT.md` (tertiary source; code-level facts re-checked against source where possible).

| ID | Severity | Claude's position (CODE_AUDIT.md) | My position | Deciding evidence | Status |
|---|---|---|---|---|---|
| F-01 | High | "Current agrees within 0.44 %" is an in-sample fit residual of a calibration not used for most of the data. Through-origin gain residuals up to 1.05 %; leave-one-out reach 1.1 %. Clamp meter class unrecorded. | **Agree.** Current traceability restated as ≈ 1 % against a clamp meter of unknown class at 4 points from one motor during one voltage staircase. | `independent_results.json` E1; `CODE_AUDIT.md` F-01; corrected report §8.1. | CONFIRMED-DEFECT |
| F-02 | High | Topology label wrong for motors #2 and #3: recorded `cap_start` but both have a measured run capacitor (PSC, not capacitor-start). `main_is_line_current()` returns True; `has_centrifugal_switch` set True enabling a hypothesis for motors that probably have no switch. | **Agree.** Recorded inputs not edited (R7); operator must confirm topology at shop. | `inspection.json` ×2; E5; `CODE_AUDIT.md` F-02. | CONFIRMED-DEFECT |
| F-03 | High | "Strict lower bound" (EQ-41) not guaranteed for capacitor motors: subtracts I_line²·R_main(T_upper); auxiliary branch current not subtracted; line current is phasor sum; cannot decide over/under-statement without R_aux and branch-current split (not measured). | **Agree.** Lower-bound claim not defensible for capacitor motors. | `noload_sweep.separate…`; `CODE_AUDIT.md` F-03. | CONFIRMED-DEFECT |
| F-04 | High | No-load input power presented as a floor on "wasted power while running" — not proven as lower bound on in-service losses (single-phase backward-field rotor loss inside the floor; run capacitor sized to balance field near rated load). Energy figures (TL per 1000 h) attached to floors not defensible. | **Agree.** Floor is not proven lower bound on in-service losses. Report now presents measured uncoupled (no-load) input power and decomposition only; in-service losses not measured. | Final report §5 "Why it is a floor…"; `CODE_AUDIT.md` F-04. | CONFIRMED-DEFECT |
| F-05 | Medium | Diagnostic vocabulary inflated: `inspection.py:114` maps operator's "notchy" hand-spin to "grinding" before rules see it; motor #3's top hypothesis ("worn bearings — 80 %") cites "hand_spin = grinding". | **Agree.** Operator's word should pass through unchanged. Code fix for maintainers. | `diagnostics.json` #3 vs `inspection.json` #3; `CODE_AUDIT.md` F-05. | CONFIRMED-DEFECT |
| F-06 | Medium | Single-sensor rules with hand-set weights: #1 "stuck centrifugal switch 45 %" on I_NL/I_FL alone; #2 "air-gap eccentricity 55 %" ignores #2 is 4-pole; #3 "worn bearings 80 %" on installation ratio attributed to three-legged frame; `vibration_metrics.py` states instrumentation cannot detect bearing defects. | **Agree.** Rankings are screening prompts, not diagnoses. Report §9 rewritten around cross-sensor evidence matrix. | Rule text in `diagnostics.json`; `CODE_AUDIT.md` F-06. | CONFIRMED-DEFECT |
| F-07 | Medium | "mm/s" vibration values are not velocities: EQ-36 divides acceleration RMS by 2π·50 Hz assuming all energy at 50 Hz; measured spectra put 43–79 % of variance in folded 2×line (100 Hz) band where true velocity factor is half. Absolute mm/s numbers meaningless as velocities. | **Agree.** Installation ratios unaffected. Report uses RMS acceleration (mg) only; absolute mm/s removed. | `em_band_results.json`; S3; `CODE_AUDIT.md` F-07. | CONFIRMED-DEFECT |
| F-08 | Low | Hidden default: phone-SPL dialog pre-fills 65.0 dB, so a careless OK records 65 dB as a measurement; comment calls phone apps "±2 dB calibrated" unsourced. Stored values (73–89 dB) are not 65, so it did not bite on 24 Oct. | **Agree.** Risk of fabricated value (R3). Default should be empty. | `test_screen.py` ~line 1740; `CODE_AUDIT.md` F-08. | CONFIRMED-DEFECT |
| F-09 | High | Safety cut-off not physically validated: rule replayed only on runs stored in motor folders; independent replay of every energised segment of 24 Oct day stream shows it would have tripped on all 5 early motor #1 runs (14:40–14:48, 235.6 V, I = 10.2–10.3 A vs I_N = 10 A). SSR opening, latency, failure mode (SSR usually fails closed) never tested physically. | **Agree.** Motor #1 exceeds nameplate current at no load at 235 V — real finding, not nuisance trip. Report §8.4 rewritten; physical validation still needed. | `20261024_pzem.csv`; S2; E9; `CODE_AUDIT.md` F-09. | CONFIRMED-DEFECT |
| F-10 | Medium | Post-hoc criterion: Panel C pass criterion "spread ≤ 2.25 °C" equals observed maximum (2.25 °C); MAX6675 cold-junction error alone ±3 °C, so probe agreement at rest says nothing about absolute accuracy. | **Agree.** Restated as "median spread 1.0 °C, 95th percentile 1.5 °C at rest; absolute accuracy not verified". | `bundle.json` C; E2; `CODE_AUDIT.md` F-10. | CONFIRMED-DEFECT |
| F-11 | Medium | Report said "no variac data exists" but it does: motor #1 ran uncoupled at 4 variac steps (178/196/220/229 V, 29–64 s each) during CT calibration; five earlier runs at 235.6 V also exist (14:40–14:48). Neither was used. | **Agree.** Variac data exists and was used in study 03 (saturation finding D-1). | `20261024_pzem.csv`; S2; `CODE_AUDIT.md` F-11. | CONFIRMED-DEFECT |
| F-12 | Medium | Data conflict: motor #2's run-capacitor nameplate value is 50 µF in `nameplate.json` but 40 µF in `inspection.json`; measured value is 45.4 µF, so deviation is −9.2 % or +13.5 % depending on which file is right. | **Agree.** Unresolved; label must be read at the shop. | E5; `CODE_AUDIT.md` F-12. | CONFIRMED-DEFECT |
| F-13 | Low | Retired equations still marked VERIFIED: EQ-12 and EQ-33 (efficiency), EQ-06/07/30 (pump). Motor #1's session log of 24 Oct printed "η≈88 % (HEALTHY)" to operator log before purge. | **Agree.** Marked RETIRED/INCORRECT in equation audit; inconsistent with R12. | Register dump; `session_log.txt`; `CODE_AUDIT.md` F-13. | CONFIRMED-DEFECT |
| F-14 | Low | IEEE 112-2004 cited but superseded by IEEE 112-2017 (published 2018-02-14); IEEE 43-2013 is "Inactive-Reserved" since 2024-03-21. | **Agree.** Citation currency issue; source register updated. | IEEE standards pages; `CODE_AUDIT.md` F-14. | CONFIRMED-DEFECT |
| F-15 | Info | 1× shaft frequency of 2-pole motors (~49.8 Hz) lies above the stream's Nyquist frequency (~49.4 Hz) and folds to ~48.8–49.0 Hz; 2×line component folds to ~1.2 Hz; MPU's 44 Hz low-pass attenuates both but they still dominate. | **Agree.** Used deliberately in study D-3 with folding arithmetic. | S3; `CODE_AUDIT.md` F-15. | CONFIRMED-DEFECT |

### Summary of code findings register
- **CONFIRMED-DEFECT:** F-01, F-02, F-03, F-04, F-05, F-06, F-07, F-08, F-09, F-10, F-11, F-12, F-13, F-14, F-15 (all 15).
- I agree with Claude on all 15 code findings; none are disputed.

---

## Part C — Corrections (software/documentation) with exact file and line

These are listed for Claude to confirm before any source change is made on the isolated branch (mode B). No change is applied by me.

### Software corrections

| # | File:line | Defect | Correction |
|---|---|---|---|
| S1 | `app/inspection.py:114` | Maps operator's "notchy" hand-spin to "grinding" before rules see it (F-05). | Pass operator's word through unchanged. |
| S2 | `app/test_screen.py` ~line 1740 | Phone-SPL dialog pre-fills 65.0 dB; careless OK records 65 dB as a measurement (F-08). | Default should be empty, not 65.0 dB. |
| S3 | `app/vibration_metrics.py` (EQ-36, `live_window_rms_mm_s`) | "mm/s" computed as a_rms·g/(2π·50 Hz) assuming all energy at 50 Hz; not a velocity (F-07). | Report RMS acceleration (mg) only; remove absolute mm/s values. |
| S4 | `app/diagnostics.py` (+ `bayes_diagnostics.py`) | Fixed hand-set weights; several hypotheses rest on one primitive; "%" values presented as probabilities (F-06). | Rankings are screening prompts, not diagnoses; use cross-sensor evidence matrix. |
| S5 | `app/safety_trip.py` | Rule validated only in software replay; SSR opening, latency, fail-closed behaviour untested (F-09). | Physical validation required (SSR latency, failure mode); do not claim "performs / no false trips". |
| S6 | `app/corrections.py` | Two calibrations applied same day (a=1.0287,b=−0.061 for #1 no-load; a=1.0195,b=0 after 16:50); shift of −0.9 % on #1 no-load P never stated in report (F-01 context). | Document calibration switch in report; state which calibration applies to which motor/run. |

### Documentation / report corrections

| # | File:line | Defect | Correction |
|---|---|---|---|
| D1 | Corrected report §8.1 | "Current agrees within 0.44 %" claim (F-01). | Restate as ≈ 1 % against clamp meter of unknown class, 4 points, one motor, one voltage staircase. |
| D2 | Corrected report §5 | Loss floors 160 / 370 / 195 W presented as strict lower bound on running waste (F-04). | Present measured uncoupled input power (414 / 631 / 223 W) and conditional no-load decomposition only; remove energy figures (TL per 1000 h). |
| D3 | Corrected report §8.4 | Safety cut-off "performs, no false trips" (F-09). | Software-validated by replay only; hardware untested; would have tripped motor #1 at 235 V. |
| D4 | Corrected report Panel C | Pass criterion "spread ≤ 2.25 °C" equals observed maximum (F-10). | Restate as median spread 1.0 °C, 95th pct 1.5 °C at rest; absolute accuracy not verified. |
| D5 | Corrected report §9 | Diagnostic rankings presented as diagnoses with % confidence (F-06). | Rankings are screening prompts; cross-sensor evidence matrix. |
| D6 | Equation register | EQ-12, EQ-33 (efficiency), EQ-06/07/30 (pump) still marked VERIFIED (F-13). | Mark RETIRED / INCORRECT. |
| D7 | Source register | IEEE 112-2004 cited (superseded by 112-2017); IEEE 43-2013 Inactive-Reserved since 2024-03-21 (F-14). | Update citations to current standard numbers. |
| D8 | `inspection.json` ×2 (motors #2, #3) | Topology recorded `cap_start` but both have run capacitor (PSC) (F-02). | Flagged; operator must confirm topology at shop; do not edit recorded inputs (R7). |
| D9 | `nameplate.json` vs `inspection.json` (motor #2) | Run-capacitor label conflict: 50 µF vs 40 µF; measured 45.4 µF (F-12). | Unresolved; label must be read at the shop. |

---

## Part D — Where Nemotron and Claude agree (evidence cited)

Every position above where I agree with Claude is supported by primary evidence:

- **Claim 1 / F-01:** `independent_results.json` E1 — 0.44 % is an in-sample residual; through-origin residuals up to 1.05 %; leave-one-out 1.1 %. (OBSERVATION + CALCULATION)
- **Claim 2 / F-10:** MAX6675 cold-junction error ±3 °C (datasheet); rest spread median 1.0 °C / 95th pct 1.5 °C / max 2.25 °C. (OBSERVATION + SECONDARY)
- **Claim 3:** 2–3 uncoupled runs per motor, same day, minutes apart; pooled SD ≈ 5–6 W/kW. (OBSERVATION)
- **Claim 4:** Between-motor SD 83.0 W/kW (R-free); motors differ in rating, poles (#2 is 4-pole), topology, capacitor. (CALCULATION from raw data)
- **Claim 5:** Multimeter 13.7 µF vs label 20 µF = −31.5 %; #2 label conflict 50 vs 40 µF; measured 45.4 µF. (OBSERVATION)
- **Claim 6:** Stored ratio 1.656, recomputed from raw 1.712; ×1.84 in non-electromagnetic band; expert note on three-legged frame. (CALCULATION from raw data + OBSERVATION)
- **Claim 7 / F-03 / F-04:** Recomputed 159.4 / 368.0 / 192.7 W; line current ≠ main-winding current for capacitor motors; #2 8 s vs 240 s run (368 vs ≈396 W). (CALCULATION from raw data)
- **Claim 8:** Q·Δφ = 34.85 W/° for #1; exact 34.78 W/°; PZEM phase accuracy at PF 0.2 unknown. (CALCULATION + SECONDARY)
- **Claim 9 / F-09:** Replay over all energised segments of 24 Oct: would have tripped on all 5 motor #1 runs at 235.6 V (I = 10.2–10.3 A > I_N 10 A). SSR opening/latency/fail-closed untested. (CALCULATION from raw data + OBSERVATION)

---

## Part E — Nemotron's independent findings logged (F10-*)

| Finding | Area | Verdict |
|---|---|---|
| F10-CLAIM01 | Claim 1 (current 0.44 %) | CONTRADICTED |
| F10-CLAIM02 | Claim 5 (capacitor 31.5 %) | CONTRADICTED (as exact, unqualified) |
| F10-CLAIM03 | Claim 7 (loss floors) | CONTRADICTED |
| F10-CLAIM04 | Claim 6 (vibration 66 %) | PARTIALLY VERIFIED |
| F10-CLAIM05 | Claim 8 (low-PF 4.6°) | PARTIALLY VERIFIED |
| F10-CLAIM06 | Claim 9 (safety cut-off) | CONTRADICTED |
| F10-CLAIM07 | Claim 2 (thermocouples 2.25 °C) | PARTIALLY VERIFIED |
| F10-CLAIM08 | Claim 4 (motor-to-motor 80.4 W/kW) | PARTIALLY VERIFIED |
| F10-CLAIM09 | Claim 8 (low-PF sensitivity) | PARTIALLY VERIFIED |
| F10-CLAIM10 | Claim 9 (safety cut-off performs) | CONTRADICTED |
| F10-CODE-F02 | Topology label wrong (#2, #3) | CONFIRMED-DEFECT |
| F10-CODE-F04 | No-load floor as running waste | CONFIRMED-DEFECT |
| F10-CODE-F05 | "notchy"→"grinding" mapping | CONFIRMED-DEFECT |
| F10-CODE-F06 | Single-sensor rules, hand weights | CONFIRMED-DEFECT |
| F10-CODE-F07 | "mm/s" not velocity | CONFIRMED-DEFECT |
| F10-CODE-F08 | Hidden 65 dB default | CONFIRMED-DEFECT |
| F10-CODE-F09 | Safety cut-off not physically validated | CONFIRMED-DEFECT |
| F10-CODE-F10 | Post-hoc 2.25 °C criterion | CONFIRMED-DEFECT |
| F10-CODE-F11 | Variac data exists but unused | CONFIRMED-DEFECT |
| F10-CODE-F12 | Motor #2 capacitor label conflict | CONFIRMED-DEFECT |
| F10-CODE-F13 | Retired equations still VERIFIED | CONFIRMED-DEFECT |
| F10-CODE-F14 | Superseded IEEE citations | CONFIRMED-DEFECT |
| F10-CODE-F15 | Shaft frequency above Nyquist / folding | CONFIRMED-DEFECT |

---

## Part E — Evidence register entries

- **E082:** Claims register built — 9 headline claims audited against Claude's CLAIMS_AUDIT.md positions; claims 1, 3, 7 CONTRADICTED; claims 2, 4, 5, 6, 8 PARTIALLY VERIFIED; claim 9 CONTRADICTED. File: `FINAL_VERIFICATION_AND_DESIGN/02_EQUATION_AND_SOURCE_AUDIT/CLAIMS_AUDIT.md`.
- **E083:** Code findings register — 15 code findings (F-01…F-15) audited against Claude's CODE_AUDIT.md positions; all 15 CONFIRMED-DEFECT (Nemotron agrees with Claude on all 15). File: `FINAL_VERIFICATION_AND_DESIGN/01_INDEPENDENT_CODE_AUDIT/CODE_AUDIT.md`.

---

**Next step:** Claude to confirm corrections in Part C on the isolated branch `nvidia-continuation-2026-12-12` (mode B, task F20). Nemotron makes no source changes.