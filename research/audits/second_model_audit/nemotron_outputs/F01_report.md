# F01 Report — Project Reconstruction and Decision Timeline

## Summary

Reconstructed the project timeline from original RQ (June 2026) through equipment losses, scope changes, and products, using Capstone_MASTER_PLAN_v2.md, DEVIATIONS_LOG.md (D-01…D-237), git log, final report, product system, and data folders. All substantial changes are documented with reasons and costs.

## Key findings

- **F01-F01 (VERIFIED):** Original RQ was rewind quality → efficiency, covering copper gauge, insulation, rotor, bearings, foundation, cooling.
- **F01-F02 (VERIFIED, critical):** No dynamometer, tachometer, or before/after rewind experiment; efficiency cannot be claimed. D-01, D-24, D-78, D-208.
- **F01-F03 (VERIFIED):** Only 24 Oct 2026 (3 motors) is valid evidence; historical data archived, not comparable (D-172, timing table).
- **F01-F04 (UNVERIFIED):** Insulation tester identity unresolved (Meco-G vs TES-1600).
- **F01-F05 (VERIFIED):** Deviations log is authoritative change record; all changes documented with reasons/costs.
- **F01-F06 (VERIFIED):** MotorPass products represent a pivot from academic research; station rev C designed but unbuilt.

## Timeline highlights

| Date | Event |
|---|---|
| 2026-06-11 | Master plan v2; original RQ: rewind quality → efficiency |
| Pre-2026-07 | D-01 no dynamometer; D-02 nameplate as "before"; D-03 single-phase only |
| ~2026-08 | D-24 Hall RPM → handheld tach; D-78 Hall/mic/INA226 removed |
| 2026-09-16 | PZEM ground-fault; rig unavailable |
| 2026-09-27 | D-114 replay of historical CSVs (no hardware) |
| 2026-10-24 | D-167 PZEM to PC USB; **3 motors tested** (#1 GAMAK 1.5kW, #2 UNKNOWN 1.5kW, #3 KAILSEN 0.74kW) |
| 2026-11-14 | Equipment freeze |
| 2026-11-18 | D-208 pump-coupled/Sub-B/speed gate retired |
| 2026-12-02 | Final report (commit 89c7aac) |
| 2026-12-03/07 | MotorPass build; reports + cards done |
| 2026-12-07 | Station rev C CAD completed (unbuilt) |
| 2026-12-13 | Final workshop day planned |

## Variance structure

n = 3 motors; thousands of samples per motor but only 3 between-motor observations, 1 test day, no between-day data yet. Handled honestly in report (NOT ASSESSABLE where n too small).

## Deliverable

write_deliverable('01_project_reconstruction.md') — written (17,502 chars).

## Next task

F02: Methodology audit.