# Changelog

## 2026-12-25 — all design versions on one page (D-257)

- `design/README.md`: versions A to F side by side, with the reason each one was replaced. Rev F is marked as the latest.
- Water-tank option of versions A to E described: it gives the efficiency of pump and motor together.
- Rev F redrawn in Blender with detailed motors, guards, panel and cables; front page rebuilt around Rev F.
- Final report: Chapter 8 rewritten around the six versions; format checked against the faculty rules.

## 2026-12-24 — Rev F, loaded efficiency test (D-256)

- Compact efficiency test machine designed in `design/rev_f/`.
- App: torque calibration, loaded test, efficiency with uncertainty, PDF report. Firmware D256: load cell, shaft-turn timing, stop-chain relay.
- 1198 tests passed (project environment).

## 2026-12-24 — release layout

- Station design Rev E added in `design/rev_e/` (CAD, drawings, renders, animations, analysis); revisions A to D removed.
- Public edition of the final report added in `docs/report/`.
- Repository reorganised: `research/` (study, deviation log, audits, notes), `design/` (current station design), `archive/` (superseded work), `docs/`. Code and data paths are unchanged.
- New README.
- Working material removed (listed in `WITHHELD.md`).
- Paths in comments and generated text updated to the new locations.
- `scripts/study_report.py` accepts a relative output folder.
- Clean-environment check of this layout: 1128 tests passed, 36 skipped (private raw archive absent); independent audit 46 checks, 0 failed (two not comparable); study report rebuilds with identical numbers.

## 2026-12-22 — complete research archive (D-245 … D-253)

**Added**
- Full public archive: methodology (original and corrected), deviation history D-01 … D-253, independent audits, final field-study report, MotorPass product-system design (CAD, drawings, BOM, renders, FEA decks), and the 24 Oct / 13 Dec 2026 datasets with every superseded derived file.
- `scripts/audit_independent.py` — standard-library recomputation of 46 headline numbers from the raw files.
- `scripts/study_report.py` — the final study report, generated from stored data only.
- `scripts/media_index.py` — timestamp-based indexing of shop photos into per-motor contact sheets.
- UNKNOWN-RATING mode: a motor with conflicting rating records is ranked under every candidate rating; any rank that depends on it is withheld.

**Corrected**
- D-250: thermocouple positions were moved on 13 Dec; readings are mapped to physical location by the day the data was taken (two false "fan/cooling deficient" flags removed).
- D-251: phone sound minimum recorded as the motor-off background (no verdict changes).
- D-252: installation verdicts — disagreeing vibration/sound channels give INCONCLUSIVE, sound-only verdicts are INDICATIVE; diagnostics carry evidence labels (CONTRADICTED / SINGLE-SIGNAL / MULTI-SIGNAL / NO SIGNAL); coast-down counted one switch-off twice on four motors (fixed).
- D-252a: no-load sweep saves the minimum-current warning and keeps later points out of the friction/windage fit; CT calibration refuses to run while a motor is loaded; probe placement keyed to the acquisition day.
- D-248 / D-249: sweep ceiling is measured mains (nameplate is a warning); minimum-current rise is a warning, the supervisor stops.

**Tests:** 1179 automated tests pass in the development environment; see the release notes of each snapshot for the clean-environment result.

## 2026-12-12 — first public snapshot (D-237)
Test-bench software, MotorPass cards and reports, README.
