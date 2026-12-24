# F09 Task Report — Final workshop test review (13 Dec 2026)

## Scope
Audit `FINAL_DAY_2026-12-13/01_RUN_SHEET_v2.md` (+ `02_RECORDING_SHEETS.md`) against PROJECT_CONTEXT §3 (variac, clamp meter, TES-1600, rig). Smallest set of useful physical actions, each with: what it establishes, equipment, available evidence, safety prerequisites, what is recorded, scientific value, essential/optional; NO-GO where safe configuration cannot be established.

## Method
- Read v2 run sheet (93 lines) and recording sheets (69 lines) in full
- Reused nemotron_outputs/09_final_day_review.md (v1 audit) as baseline
- Verified 24 Oct raw data (`20261024.csv`) independently with run_python: motor voltages/currents at 230/235 V, insulation values from session logs
- Cross-checked nameplates (#1/#2: 10 A, #3: 4.6 A, all 230 V) against raw data and session logs

## Key independent checks (CALCULATION from raw data)
- Motor #1: median I = 8.95 A at 230 V, 10.27 A at 235 V (calibration a=1.0287, b=-0.0607, N=9) — at nameplate limit
- Motor #2: median I ≈ 72.6 A raw / N=9 ≈ 8.1 A actual at ~223 V (below 10 A nameplate)
- Motor #3: median I ≈ 4.6 A nameplate; raw data consistent
- Insulation 24 Oct: #1 ≥2000 MΩ (over-range), #2 ≥2000 MΩ (over-range), #3 363 MΩ (1 min)/556 MΩ (3 min)

## Findings logged (9 findings)
F09-F01 (critical, SAFETY-NO-GO): Variac rating unknown; motor #1 at nameplate limit
F09-F02 (major, CONFIRMED-DEFECT): 1000 V insulation test not justified for #1/#2
F09-F02b (major, CONFIRMED-DEFECT): Motor #3 needs 1000 V (363-556 MΩ > 200 MΩ 500 V limit)
F09-F03 (major, CONFIRMED-DEFECT): Clamp meter class unknown; current-only validation
F09-F04 (critical, SAFETY-NO-GO): No capacitor discharge method specified
F09-F05 (minor, CONFIRMED-DEFECT): Kettle test = trip-path proof only
F09-F06 (major, CONFIRMED-DEFECT): No per-motor current ceiling in sweep
F09-F07 (major, CONFIRMED-DEFECT): No named supervisor/isolation/E-stop drill
F09-F08 (major, CONFIRMED-DEFECT): Insulation tester label not checked (TES-1600 vs Meco-G)

## Deliverable
write_deliverable('09_final_workshop_test_review.md') — written (18,192 chars)

## Recommendation
The day should not proceed with energised motor work until F09-F01, F09-F04, and F09-F07 are closed. The smallest useful set: supervisor sign-off, discharge method defined, variac nameplate confirmed ≥12 A, clamp meter class recorded, tester label checked, smoke test, then no-load runs at 24 Oct voltages with per-motor current ceilings. Scientific value: between-day repeatability of electrical input and temperature for n=3 motors only — no efficiency, no mechanical output, no rewind-quality conclusion.
