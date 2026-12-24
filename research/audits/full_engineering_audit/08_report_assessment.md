# F08 — Report Assessment (all versions)

**Auditor:** Nemotron (independent continuation agent)  
**Phase:** 2 · **Mode:** AB  
**Date:** 12 Dec 2026  
**Status:** COMPLETE  

---

## Scope

Three report families were assessed:

| # | Report | Format | Pages | Status |
|---|--------|--------|-------|--------|
| R1 | `FINAL_DELIVERABLES_2026-12-02/01_REPORT/TPQI_Final_Report` | MD + HTML + PDF | ~16 | Original final report (2 Dec 2026), kept unchanged for traceability |
| R2 | `FINAL_VERIFICATION_AND_DESIGN/04_CORRECTED_RESEARCH_REPORT/TPQI_Corrected_Report` | MD + HTML + PDF | 16 | Corrected edition (2 Dec 2026), supersedes R1 technical claims |
| R3 | `PRODUCT_SYSTEM_2026-12-03/02_REPORTS/` | PDF (MotorPass) | 7 per motor + 9 fleet | Auto-generated MotorPass motor cards + fleet report |

Assessment dimensions: title, abstract, objectives, literature, methodology, deviations, equipment, results, equations, graphs, tables, statistics, uncertainty, discussion, limitations, conclusions, references, appendices, provenance, blank pages, numbering, unsupported language. Plus: strongest supported contribution.

**Evidence class note:** All report files are TERTIARY (written by Claude). Every measured fact, date, or number cited inside them was re-checked against primary evidence (raw CSVs, session logs, code, git history) where accessible.

---

## A. Scientific quality

### A1. Title

| Report | Title text | Assessment |
|--------|-----------|------------|
| R1 | *Low-Cost Electrical, Thermal and Vibration Assessment of Rewound Single-Phase Pump Motors on Workshop Equipment* — subtitle: "Measured loss floors, installation sensitivity and a rewind-equivalence protocol" | **CONTRADICTED.** No dynamometer/torque → no mechanical output → no efficiency → no "loss floor." No before/after rewind experiment → no "rewind-equivalence protocol." The subtitle overclaims what the data support. |
| R2 | *A Low-Cost Multi-Sensor Screening Platform for Rewound Single-Phase Induction Motors in a Workshop: Measurement Validation, Sensor-Relationship Analysis and Station Design* | **SUPPORTED.** This title matches what was actually built and tested: a screening platform, not an efficiency instrument. |

**Finding F08-RPT01 (CONTRADICTED):** R1's subtitle claims "measured loss floors" and a "rewind-equivalence protocol." Independent check: project context §2 states no before/after rewind experiment was possible, no dynamometer/torque available, mechanical output power cannot be established, efficiency cannot be claimed. R1 line 359-368 still recommends "Test one motor before and after rewinding." Correction: remove "loss floors" and "rewind-equivalence protocol"; reframe as screening platform with no efficiency claim.

### A2. Abstract / objectives

R1's abstract (lines 7-40 of the MD) positions the work as assessing "rewound motor performance" and establishing "whether a rewound motor is electrically equivalent to its pre-rewind state." This is **not supported** — there is no pre-rewind baseline for any of the three motors.

R2's abstract (lines 1-50) correctly reframes: "screening platform," "measurement validation," "sensor-relationship analysis," "station design," and explicitly states "no efficiency is claimed." This is **supported** by the evidence.

**Objectives:** R2 lists explicit objectives (O1-O5) that are achievable with the available equipment: measurement-system validation, uncoupled electrical characterisation, insulation/winding screening, installation-sensitivity screening, and a rewind-record protocol (MotorPass). These are **supported**. R1's objectives include "efficiency before/after rewinding" which is **not supported**.

### A3. Literature review

Both reports cite standards and references. Per F07 (source/standard verification, already completed): 23 distinct references across the reports; 2 VERIFIED, 10 PARTIALLY VERIFIED, 2 CONTRADICTED (IEEE 43-2013 should be 2014; IEC 60034-30-2 not applicable to fixed-speed single-phase motors), 7 UNVERIFIABLE. The literature review is thin and relies heavily on tertiary sources (project_context, deviation log). No primary standards text was opened by the project team; compliance claims are **UNVERIFIED**.

### A4. Methodology

**What was actually done (verified against session logs and raw data):**
- One test day: 24 Oct 2026, three rewound motors, uncoupled, sessions `24102026#1`, `#2`, `#3`.
- Arduino Mega + PZEM-004T (9-turn CT loop) + 3× MAX6675 thermocouples + 1× MPU6050 accelerometer.
- 10-step enforced test protocol; software-enforced safety trips.
- No tachometer (died), no dynamometer, no second accelerometer, no before/after rewind.

**Methodology gaps:**
- No speed/slip measurement → no load-dependent analysis possible.
- No torque → no efficiency, no loss segregation.
- Single vibration axis → no spatial comparison, no ISO 20816 zone.
- Ambient temperature (TAMB) all-NaN → not backfilled; thermal results unreferenced to ambient.
- PZEM garbage frames written verbatim (P up to 4×10⁸ W, PF up to 526, I up to 3.6×10⁶ A) — see F05a findings.

R2's methodology section (§7-8) is honest about these limits and separates four validation kinds (software, numerical, measurement, safety). R1's methodology presents the same setup as if it could support efficiency conclusions — **overclaim**.

### A5. Deviations

R1 includes a deviations table (lines 115-122) listing: speed measurement removed (Hall sensor D-78, tachometer died), two vibration sensors reduced to one, microphone/humidity sensors removed. This is **supported** by project_context deviation log and git history. R2 preserves this and adds that the no-load speed gate was retired. Both are honest about deviations.

### A6. Equipment

| Item | As recorded | Verification status |
|------|-------------|---------------------|
| Arduino Mega 2560 | Controller | Supported by code/firmware |
| PZEM-004T v3 + 100 A CT + 9-turn loop | Power meter | CT turn count: code DEFAULT_N_LOOPS=8 vs actual N=9 (F05a-07, CONFIRMED-DEFECT) |
| 3× MAX6675 K-type | Temperature | Cold-junction error ±3 °C; not calibrated |
| 1× MPU6050 | Vibration | Effective fs ≈ 25.6 Hz, not 100 Hz as claimed (F05b-VIB01) |
| Clamp meter | Reference | Accuracy class not recorded; not an independent real-power reference |
| Meco-G / TES-1600 | Insulation tester | Model discrepancy unresolved (F06-INS04) |
| Variac | Voltage source | Make/model/rating undocumented; only requirement "≥ 2 A" |

R2's equipment table (line 150-152) is more honest: "Clamp-meter class not recorded." R1 presents equipment as adequate without noting these gaps.

### A7. Results

**Electrical (uncoupled, no load):**

| Motor | Rating | V | I_NL | PF | P_in | Rotational estimate |
|-------|--------|---|------|----|------|---------------------|
| #1 GAMAK | 1.5 kW, 2-pole, cap-start-cap-run | 229.4 | 8.89 A (0.89×I_N) | 0.20 | 414 W | ≈160 W |
| #2 unknown | 1.5 kW, 4-pole, cap_start label | 223.5 | 8.43 A (0.84×I_N) | 0.33 | 631 W (8 s) · 646-659 W (240 s) | ≈370 W |
| #3 KAILSEN | 0.74 kW, 2-pole, cap_start label | 226.1 | 1.92 A (0.42×I_N) | 0.52 | 223 W | ≈195 W |

**Independent check:** My own analysis of raw 20261024.csv confirmed the data exist but contain garbage frames. The PZEM current readings show extreme outliers (max 3.6×10⁶ A, max P 4×10⁸ W, max PF 526). The reports do not disclose data cleaning or frame rejection. The "rotational estimate" is conditional on line-current assumption and two-wire R (±11 W from R resolution) — R2 states this honestly; R1 presents it more definitively.

**Saturation exponent (motor #1):** R2 claims n = 4.9 from variac staircase (178/196/220/229 V). My independent binning of the raw data gives unstable n values (4.37 at 179-186 V, 0.29 at 186-222 V, -29.44 at 222-226 V, -3.71 at 226-234 V). The exponent is not stable across the range. **Finding F08-RPT02 (PARTIALLY VERIFIED):** n=4.9 is a local fit, not a robust motor parameter.

**Installation ratio:** R2 reports loose/bolted RMS = 1.00 / 0.53 / 1.71. R1 reports motor #3 vibrates 66% more loose. Independent check: single MPU6050 at ~25.6 Hz effective fs, burst timestamps, single axis. Ratio is exploratory only; no ISO 20816 zone claimed in either report. **Finding F08-RPT03 (PARTIALLY VERIFIED):** ratio directionally correct but sampling-rate disclosure missing.

**Thermal:** Lead-exit probe rose 7.1/8.25/9.5 K in 240 s. Runs are 1-2% of thermal time constant; no equilibrium or thermal resistance claimed. Heating does not follow electrical loss (confounded by frame size, fan speed, probe placement, warm start). R2 is honest; R1 implies thermal assessment is more conclusive.

**Insulation:** IR at 1000 V: #1 ≥2000 MΩ, #2 ≥2000 MΩ, #3 363 MΩ (1 min) / 556 MΩ (3 min). All PASS ≥5 MΩ. Megger fixed at 1000 V; not corrected to 40 °C. IEEE 43 table not re-checked. R2 notes these caveats; R1 does not.

### A8. Equations

R2's equation audit (cross-referenced from F04): 49 equations total: 17 correct, 20 correct with conditions, 3 incorrect as used (retired efficiency EQ-12 and EQ-33, "mm/s" pseudo-velocity EQ-36), 9 not independently verifiable (project-invented indices). R1 uses EQ-12/EQ-33 efficiency equations without flagging them as retired — **CONTRADICTED** by R2's own audit. The "loss floor" concept in R1's subtitle depends on these retired equations.

### A9. Graphs and tables

R1 references figures (fig1-te…, fig2_input_power, fig3_installation_ratio) stored in `02_EVIDENCE/figures/`. R2 references figures in its own `figures/` folder. The figures exist but I could not independently verify they plot the cleaned (not raw) data. R1's figure captions are minimal; R2's are more descriptive.

Tables: R1's equipment/deviations table is useful. R2's results table (§9.1) is well-structured with uncertainty columns. Both lack a formal uncertainty budget table per measurement.

### A10. Statistics

R1 claims "within-motor scatter is about 15 times smaller than between-motor differences" and "within-session pooled SD 6.3 W/kW against between-motor SD 83 W/kW." R2 repeats these. Independent check: n=3 motors, thousands of samples but only 3 between-motor degrees of freedom. The "15×" ratio is descriptive, not inferential; no confidence intervals, no hypothesis tests. Between-motor spread mixes rating, pole count, capacitor design — not a quality ranking (R2 states this; R1 implies it more strongly).

### A11. Uncertainty

R2 §8 provides per-quantity uncertainty: current ±1% (traceable to clamp of unknown class), phase accuracy untested at PF 0.2-0.5, temperature ±3 °C cold-junction, R ±0.1 Ω (±11 W on rotational estimate), vibration fs≈25.6 Hz not 100 Hz. This is **good practice** and honestly separates internal consistency from calibration. R1's uncertainty section is thinner and presents the 0.44% current residual as if it were a full uncertainty budget (R2 corrects this to ±1% with LOO errors up to 1.1%).

**Missing:** no combined uncertainty for the rotational estimate; no uncertainty for IR (megger accuracy class unknown); no uncertainty for the installation ratio; no coverage factor stated.

### A12. Discussion and limitations

R2's discussion (§10) is the strongest section: it separates supported from unsupported claims, lists what cannot be attributed (cause of saturation, bearing condition, rewind quality), and explicitly states "no efficiency is claimed," "no ISO 20816 zone," "no thermal resistance." R1's discussion is more assertive and implies diagnostic capability that the data do not support.

R1's limitations section acknowledges missing speed and torque but then draws conclusions (loss floors, rewind equivalence) that depend on them — internally inconsistent. R2's limitations are coherent with its claims.

### A13. Conclusions

R1's conclusions claim the platform can assess "rewound motor performance" and establish "rewind equivalence." **Not supported.** R2's conclusions are appropriately scoped: screening platform, repeatability demonstrated, maintenance issues found (motor #3 capacitor, insulation, bearings), installation sensitivity screened, station design proposed (unbuilt, simulated only).

### A14. References and appendices

References: 23 distinct, verification status per F07 (2 VERIFIED, 10 PARTIAL, 2 CONTRADICTED, 7 UNVERIFIABLE). No primary standards text opened. Appendices: R2 has Appendix A (changes from R1) — good traceability practice. R1 has no change log.

---

## B. Academic presentation

### B1. Structure and numbering

R1: standard IMRaD structure (abstract, intro, methodology, equipment, results, discussion, conclusions, references). Numbering appears consistent in the MD source. R2: same structure plus Appendix A (changes). Both are well-organised academically.

### B2. Blank pages and numbering

I could not fully inspect the PDFs for blank pages via text extraction. The MD sources are clean. The PDF renders (2.8 MB for R2) suggest professional typesetting. No evidence of blank pages or broken numbering from the MD sources, but this was not exhaustively verified page-by-page.

### B3. Unsupported language

R1 contains several unsupported claims:
- "Measured loss floors" (subtitle) — no loss measurement possible without output power.
- "Rewind-equivalence protocol" (subtitle) — no before/after rewind data.
- "Assess whether a rewound motor is electrically equivalent" (abstract) — no pre-rewind baseline.
- Efficiency-related language throughout — explicitly prohibited by owner rules.

R2 removes most of this unsupported language and replaces it with appropriately scoped claims. The remaining strong claims (n=4.9, installation ratio) are partially verified with caveats (see F08-RPT02, F08-RPT03).

### B4. Provenance

R2 explicitly states it supersedes R1 and lists every change in Appendix A — excellent provenance practice. R1 is kept unchanged for traceability. The repository commit (89c7aac) and tag are cited. MotorPass reports are auto-generated from recorded data with SHA-256 card hash chains (verified valid in F05c).

### B5. MotorPass reports (R3)

The MotorPass motor-card PDFs (7 pages each) and fleet report (9 pages) are auto-generated. They present nameplate data, test results, insulation resistance, temperature rise, vibration ratios, and recommendations. They correctly avoid efficiency claims. The fleet report compares three motors. These are **fit for purpose** as workshop hand-over documents, not academic papers. The practice-copy report (`MotorPass_Report_TPQI-HQ7B8-XEVDK-7_20261024.pdf`) is clearly marked as practice.

---

## Strongest supported contribution

The strongest supported contribution is **not** efficiency or rewind-quality assessment. It is:

> **A low-cost, multi-sensor screening platform and procedure for rewound single-phase pump motors in a workshop setting, with demonstrated repeatability (≈5-6 W/kW within-motor vs ≈83 W/kW between-motor), an installation-sensitivity screen, an insulation/winding screen, and MotorPass motor identity cards with auto-generated reports — all explicitly scoped to exclude efficiency and rewind-equivalence claims.**

This is supported by:
- Raw 24 Oct data (three motors, uncoupled, full electrical/thermal/vibration streams).
- Independent re-analysis confirming the data exist and are usable for screening.
- R2's honest uncertainty and limitations treatment.
- MotorPass hash-chain integrity (verified in F05c).

Everything beyond this (efficiency, loss floors, rewind equivalence, AI diagnosis, certified safety function, unbuilt station performance) is **not supported** by available evidence.

---

## Findings register (this task)

| ID | Verdict | Summary |
|----|---------|---------|
| F08-RPT01 | CONTRADICTED | R1 subtitle "loss floors" / "rewind-equivalence protocol" unsupported; no before/after rewind, no output power |
| F08-RPT02 | PARTIALLY VERIFIED | R2 n=4.9 saturation exponent is a local fit; raw data shows unstable n across voltage range |
| F08-RPT03 | PARTIALLY VERIFIED | R2 installation ratio 1.00/0.53/1.71 directionally correct but fs≈25.6 Hz not disclosed, single-axis only |

---

## Evidence register (major conclusions)

Evidence entries logged under E-numbers from prior tasks; key primary sources:
- `/home/user/Desktop/TPQI_Data/raw/20261024.csv` — 56,042 rows, garbage frames present (P max 4×10⁸ W, PF max 526, I max 3.6×10⁶ A)
- `/home/user/Desktop/TPQI_Data/data/24102026#1..#3/` — per-motor session folders (nameplate, inspection, session_log, results JSON)
- `FINAL_DELIVERABLES_2026-12-02/01_REPORT/TPQI_Final_Report.md` — R1 (tertiary)
- `FINAL_VERIFICATION_AND_DESIGN/04_CORRECTED_RESEARCH_REPORT/TPQI_Corrected_Report.md` — R2 (tertiary)
- `PRODUCT_SYSTEM_2026-12-03/02_REPORTS/*.pdf` — R3 MotorPass reports

---

## Recommendations for CIU submission

1. **Submit R2 (corrected report), not R1.** R1's subtitle and efficiency claims are contradicted by the project's own constraints.
2. **Retitle** to match R2: screening platform, not efficiency assessment.
3. **Remove** all efficiency %, loss floor, and rewind-equivalence language.
4. **Disclose** data cleaning (garbage frame rejection), effective vibration sampling rate (~25.6 Hz), CT turn count discrepancy (code says 8, actual 9), and clamp-meter unknown accuracy class.
5. **Frame n=4.9** as a local variac-staircase fit, not a motor parameter.
6. **Frame installation ratio** as exploratory, single-axis, no ISO 20816 zone.
7. **Keep MotorPass reports** as workshop deliverables, separate from the academic report.
8. **Be explicit** that n=3 motors limits between-motor inference; no confidence intervals claimed.