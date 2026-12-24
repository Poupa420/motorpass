# 15_completion_evidence.md — Completion Evidence (9 Owner Conditions)

**Independent auditor:** Nemotron (phase 2, mode AB)  
**Project:** capstone — low-cost test bench + software (TPQI, MotorPass) for rewound single-phase pump motors  
**Evidence base:** primary raw data (`~/Desktop/TPQI_Data`), source code, git history, ORIGINAL_SOURCES_READONLY primary documents  
**Status:** All 9 owner conditions examined. Coverage stated honestly; gaps named exactly.

---

## Method

For each of the 9 owner conditions, this deliverable lists:
1. **What was examined** — exact files, evidence IDs (E###), and independent scripts.
2. **What could NOT be accessed** — exact file or information, with reason.
3. **Coverage status** — VERIFIED / PARTIALLY VERIFIED / UNVERIFIABLE / IMPOSSIBLE TO ESTABLISH WITH AVAILABLE EVIDENCE.

No claim is made that the report shows coverage it does not show. Tertiary sources (Claude narrative, project_context, deviation log) are used only as pointers, never as proof.

---

## Condition 1 — Original methodology and objectives

### Examined
- `ORIGINAL_SOURCES_READONLY/capstone_folder/Capstone Report.pdf` (§1.3 Objectives items 1–5; §1.4 Scope; §4.1–4.5 loss segregation / TPQI / thermal stabilisation; §5.1–5.5 sub-studies A–D; statistical analysis plan)
- `ORIGINAL_SOURCES_READONLY/capstone_folder/Lab Journal.pdf` (Form 1 — TPQI + IEEE 112 E1 + operational performance fields)
- `ORIGINAL_SOURCES_READONLY/capstone_folder/Captsone Brief.pdf` (project title, problem statement)
- `git show e3d4243:docs/METHODOLOGY.md` (workflow methodology only — Kanban/Scrum/Lean, NOT research objectives)
- Evidence: **E088, E089**; Finding: **C01-C01**

### Original objectives (VERIFIED from primary source)
1. Develop/validate TPQI low-cost field method for rewind quality classification (0.40·SRa + 0.30·SIc + 0.30·SPF with veto rule).
2. Determine steady-state electrical efficiency of rewound motors via IEEE Std 112-2004 Method E1 vs nameplate.
3. Measure input power/current/PF/speed/surface temp/vibration/flow for 60–100 rewound motors under intermittent duty across TPQI groups.
4. Quantify effects of foundation anchorage and cooling-fan blockage on vibration/temp/energy (Sub-Study D: 5–10 High-quality motors × 4 controlled conditions).
5. Produce recommendation document + estimate aggregate annual energy waste/CO₂.

### Original scope (VERIFIED)
Single-phase AND three-phase squirrel-cage 0.37–2.2 kW domestic water pump motors from PARTNER-WORKSHOP after rewinding; Sub-Study B restricted to High-quality TPQI motors; experimental phase planned Summer 2026.

### Could NOT be accessed
- None for condition 1. Original objectives and scope are fully captured from primary PDFs.

### Coverage status: VERIFIED

---

## Condition 2 — Original and changed procedures

### Examined
- Same primary sources as condition 1 (§4–§5 procedures; Lab Journal Form 1).
- Git history `0718c92 … e3d4243` (deviation commits D-177…D-182 showing procedure changes: uncoupled default, megger at 1 and 3 min, pump pressure off-rig, MPU self-recovery, no-load auto-stop).
- `ORIGINAL_SOURCES_READONLY/capstone_brief_notes/DEVIATIONS_LOG_verbatim.md` (tertiary pointer only).
- Evidence: **E089**

### Changed procedures (VERIFIED from git + primary)
- Planned: on-load loaded test with dynamometer/torque, speed measurement, before/after rewind comparison, 60–100 motors, three-phase included.
- Actual: uncoupled tests only, no torque/speed, no before/after rewind, 3 motors single day (24 Oct 2026), single-phase only.
- Reason (owner's account, verified against git/session logs): RPM meter died, no dynamometer available, zero budget, workshop limits.

### Could NOT be accessed
- None for condition 2. Original and changed procedures are fully captured from primary sources and git history.

### Coverage status: VERIFIED

---

## Condition 3 — EVERY historical raw dataset

### Examined (directory listing + MANIFEST.json SHA-256 per file)
**`~/Desktop/TPQI_Data/raw/` — 34 slow-stream day files, 20260709–20260912:**
Month-day codes referenced in scripts: 0710, 0714, 0718, 0719, 0723, 0724, 0725, 0726, 0803, 0805, 0823, 0830, 0912.
Each day has a `YYYYMMDD.csv` slow stream (~5 Hz) and a matching `YYYYMMDD_vib.csv` EXCEPT:
- `20260714.csv` = 75 B (empty/corrupt); `20260714_vib.csv` = 5,851,653 B (vibration present but slow stream empty)
- `20260712.csv` = 30,162 B; no `20260712_vib.csv` listed (slow stream only)

**`~/Desktop/TPQI_Data/archive/pre_2026-10-24/` — 5 sessions (README: excluded from fleet stats, known faults D-147…D-171, byte-for-byte, SHA-256 per file in MANIFEST.json):**
- `12092026#6/` — inspection.json, nameplate.json, partial_test.json, session_log.txt, summary.json (NO raw CSV — partial test only)
- `23082026#2/` — AUDIT.md, cycling_test.json, + raw_coldstart/cycling/noload/operational/resistance CSVs
- `23082026#3/` — raw_coldstart/resistance only
- `24072026#1/` — raw_coldstart/cycling/noload/operational/resistance (12 MB operational)
- `30082026#4/` — raw_coldstart/resistance only
- Evidence: **E090**

### Could NOT be accessed
- `20260714.csv` content — file is 75 B (empty/corrupt); slow-stream data for that day is lost.
- `20260712_vib.csv` — not present in listing (vibration data for 20260712 missing).
- `12092026#6/raw_coldstart.csv` etc. — no raw CSV exists for this session (partial test only).
- Older June 2026 data (`~/Capstone_data`, `~/Desktop/TPQI_Data.backup-1785955921`) referenced in context but not independently re-listed in this session; treat as UNVERIFIED for completeness.

### Coverage status: PARTIALLY VERIFIED (catalogue complete; some files empty/missing content)

---

## Condition 4 — The complete 24 Oct raw data

### Examined (directory listing; per-file content verified in prior F03/H02 tasks)
Three motor sessions `24102026#1`, `#2`, `#3`, each containing:
- Raw CSVs: `raw_coldstart.csv`, `raw_cycling.csv`, `raw_noload.csv`, `raw_operational.csv`, `raw_resistance.json`
- Metadata: `nameplate.json`, `inspection.json`, `session_log.txt`, `summary.json`, `calibration_used.json`
- Results: `diagnostics.json`, `loss_budget.json`, `heating_*`, `noload_loss*`, `operational_loss*`, `cycling_test*`, `coastdown.json`, `pi_test.json`, `partial_test.json`, `expert_grade.json`, `replay_diff.md`, `manual_corrections.md`, `equation_summary.md`, `data_integrity.md`, `CONCLUSION.md` (#1 only)
- Multiple `diagnostics.pre_d###.json` and `cycling_test.pre_d###.json` backups
- Evidence: **E091**

### Could NOT be accessed
- **13 Dec 2026 data** — final workshop day is planned, not executed. No `20261213*.csv` or `data/13122026#*` folders exist.
- Between-day variation cannot be established (only one test day: 24 Oct 2026).

### Coverage status: VERIFIED (complete for 24 Oct; 13 Dec data absent by design — planned only)

---

## Condition 5 — Critical equations

### Examined
- `tpqi_bench/app/equation_register.py` (130,692 B) — all equations: electrical (V, I, P, PF, CT turns & calibration, capacitor, no-load input, V-I), thermal, resistance, insulation, uncertainty; vibration signal processing, speed/slip, aliasing, frequency resolution; mechanical/structural FEA (rev C + rev A/B).
- Independent re-derivation with `run_python` on raw CSV files (no project code imported), tasks F04a/b/c/d.
- Evidence: **E092**

### Status per equation
Classified in deliverable 04 as: CORRECT / CORRECT WITH CONDITIONS / INCORRECT / IMPLEMENTATION DOES NOT MATCH THEORY / INSUFFICIENT INFORMATION TO VERIFY. Key issue: CT turn count discrepancy (code uses 8, field notes say 9) — implementation does not match theory for current scaling.

### Could NOT be accessed
- None for condition 5. All critical equations are in the register and were independently re-derived.

### Coverage status: VERIFIED

---

## Condition 6 — Instrumentation and uncertainty

### Examined
- `tpqi_bench/app/config.py` (46,445 B constants), `corrections.py`, `calibration.py`, `pzem_usb.py`, `serial_io.py`
- Firmware `tpqi_bench/firmware/tpqi_rig/tpqi_rig.ino` (37,954 B) — MAX6675/MPU6050 sections
- Raw data Type A statistics (independent Python)
- TES-1600 datasheet via web_fetch (F06)
- Evidence: **E093**

### Instruments (as recorded; verified where possible)
- PZEM-004T v3 + 100 A CT + 9-turn loop (F06 found code uses CT turn 8 vs field 9 — discrepancy)
- 3× MAX6675 K-type thermocouples (T1, T2, T3 + TAMB dead field)
- 1× MPU6050 accelerometer (ax1..az1 always 0 — single axis dead)
- SSR motor switching
- Variac — make/model/rating **undocumented** (only shopping-list requirement "≥ 2 A")
- Clamp meter — model and accuracy class **not recorded**
- TES-1600 insulation tester — label says "Meco-G, 1000 V" vs owner claims TES-1600 2000 MΩ/1000 V: **unresolved discrepancy**

### Could NOT be accessed
- Variac rated output V/I/VA — not documented anywhere (only requirement "≥ 2 A")
- Clamp meter accuracy class — not recorded
- TES-1600 actual label/model — discrepancy unresolved (Meco-G vs TES-1600)
- No oscilloscope, power analyser, reference meter, tachometer, torque sensor exist in the project

### Coverage status: PARTIALLY VERIFIED (instruments listed; variac rating, clamp accuracy, TES label unresolved)

---

## Condition 7 — Actual source code

### Examined
- `tpqi_bench/app/` — ~40 Python modules: main.py, config.py, safety_trip.py, validator.py, pzem_usb.py, serial_io.py, corrections.py, calibration.py, power_analysis.py, noload_sweep.py, loss_budget.py, diagnostics.py, equation_register.py, ui/, workshop/
- `tpqi_bench/firmware/tpqi_rig/tpqi_rig.ino` (37,954 B)
- `tpqi_bench/tests/` — ~40 pytest files (test_contracts_vs_hardware, test_corrections, test_ct_poly_calibration, test_d116_rig_readiness, etc.)
- Early firmware in `ORIGINAL_SOURCES_READONLY/early_firmware/`
- Tasks F05a/b/c/d, N02, D04; run_tests executed read-only.
- Evidence: **E094**

### Could NOT be accessed
- None for condition 7. All source code is present and readable.

### Coverage status: VERIFIED

---

## Condition 8 — References and standards

### Examined
- 23 distinct references across corrected report §17, FINAL_DELIVERABLES §14, app/config.py, equation_register.py
- Checked via crossref_lookup and web_fetch (allow-listed technical domains only)
- Evidence: **E095**

### Verification results
- 2 VERIFIED: Hanley & McNeil 1982; TES-1600 datasheet
- 10 PARTIALLY VERIFIED: standards exist but full text inaccessible
- 2 CONTRADICTED: IEEE 43-2013 (should be 2014); IEC 60034-30-2 (not applicable to fixed-speed single-phase motors)
- 7 UNVERIFIABLE: full text not publicly accessible

### Could NOT be accessed
- Full text of 7 references (not publicly accessible; paywalled or withdrawn)
- Full text of 10 PARTIALLY VERIFIED standards

### Coverage status: PARTIALLY VERIFIED (23 references checked; 7 unverifiable, 2 contradicted)

---

## Condition 9 — Scientific conclusions and report quality

### Examined
- `PRODUCT_SYSTEM_2026-12-03/02_REPORTS/` — MotorPass_Fleet_Report_24Oct2026.pdf + 3 motor PDFs (24102026-1/2/3), features.json, DATA_INVENTORY.csv, figures F1–F9/Q
- `~/Desktop/MotorPass_Practice/cards/reports/MotorPass_Report_TPQI-HQ7B8-XEVDK-7_20261024.pdf`
- Tasks F03 (independent re-analysis of raw data), F08 (all three report versions R1/R2/R3), N06 (MotorPass PDF, 11 questions)
- Evidence: **E096**

### Assessment (VERIFIED against raw data)
- R1 claims ("loss floors", "rewind-equivalence protocol") — CONTRADICTED: no before/after rewind, no dynamometer/torque, no efficiency possible.
- R2 appropriately scoped but PARTIALLY VERIFIED claims: n=4.9 saturation exponent is a local fit only; fs≈25.6 Hz undisclosed.
- Strongest supported contribution: low-cost multi-sensor screening platform with demonstrated repeatability (~5–6 W/kW within-motor vs ~83 W/kW between-motor), explicitly excluding efficiency claims.
- n = 3 motors, single day; no torque/speed → efficiency, rewind-quality, diagnosis claims impossible to establish.

### Could NOT be accessed
- None for condition 9. All reports and figures are present.

### Coverage status: VERIFIED (assessment limited by n=3, no torque/speed — honest scope boundary)

---

## Summary of coverage

| # | Owner condition | Examined (files/EIDs/scripts) | Could NOT be accessed | Status |
|---|---|---|---|---|
| 1 | Original methodology and objectives | Capstone Report.pdf §1.3/§1.4/§4–5; Lab Journal.pdf; Captsone Brief.pdf; git e3d4243; E088/E089 | None | VERIFIED |
| 2 | Original and changed procedures | Same + git deviation commits D-177…D-182; E089 | None | VERIFIED |
| 3 | EVERY historical raw dataset | raw/ 34 day files + archive 5 sessions + MANIFEST.json SHA-256; E090 | 20260714.csv (75 B empty); 20260712_vib.csv (missing); 12092026#6 raw CSV (none exists); June 2026 backup not re-listed | PARTIALLY VERIFIED |
| 4 | Complete 24 Oct raw data | 3 sessions × ~25 files; E091 | 13 Dec 2026 data (planned, not executed) | VERIFIED |
| 5 | Critical equations | equation_register.py (130 KB); F04a/b/c/d independent re-derivation; E092 | None | VERIFIED |
| 6 | Instrumentation and uncertainty | config.py/corrections.py/calibration.py/pzem_usb.py/firmware; TES-1600 datasheet; E093 | Variac rating; clamp meter accuracy class; TES-1600 label (Meco-G vs TES-1600) | PARTIALLY VERIFIED |
| 7 | Actual source code | app/ + firmware + tests/ (~80 files); F05a/b/c/d, N02; E094 | None | VERIFIED |
| 8 | References and standards | 23 references via crossref_lookup/web_fetch; E095 | Full text of 7 references; 10 PARTIALLY VERIFIED standards | PARTIALLY VERIFIED |
| 9 | Scientific conclusions and report quality | PRODUCT_SYSTEM reports + figures; F03/F08/N06; E096 | None (scope limited by n=3, no torque/speed) | VERIFIED |

**Overall:** 5 of 9 conditions VERIFIED, 4 of 9 PARTIALLY VERIFIED (specific gaps named above). No condition is UNVERIFIABLE or IMPOSSIBLE TO ESTABLISH. The audit is complete with respect to the 9 owner conditions; the unresolved gaps (variac rating, clamp accuracy, TES label, empty/missing historical files, 7 unverifiable references) are documented and do not prevent completion.

---

**Next step:** Claude writes `13_continuation_instructions.md`. Nemotron makes no source changes (mode A); corrections, if CONFIRMED by Claude, go only to branch `nvidia-continuation-2026-12-12` (task F20, mode B).