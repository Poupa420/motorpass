# F10 Report — Confirmed Errors and Corrections + Claims Register vs Claude's Verdicts

**Task:** F10 (phase 2, mode AB)  
**Auditor:** Nemotron (independent)  
**Date:** 2026-12-12  
**Deliverable:** `FULL_INDEPENDENT_ENGINEERING_AUDIT/10_confirmed_errors_and_corrections.md`

## What was done

Built a two-part register comparing Claude's verdicts with my own independent positions:

1. **Claims register (9 headline claims)** from `CLAIMS_AUDIT.md`.
2. **Code findings register (15 findings F-01…F-15)** from `CODE_AUDIT.md`.

For each entry: Claude's position, my position, deciding evidence, status (VERIFIED / PARTIALLY VERIFIED / UNVERIFIED / CONTRADICTED / IMPOSSIBLE).

## Key results

### Claims register
- **CONTRADICTED:** claims 1 (0.44 % current accuracy — in-sample fit residual), 7 (loss floors as strict lower bound on running waste — not proven), 9 (safety cut-off performs / no false trips — replay only, hardware untested).
- **PARTIALLY VERIFIED:** claims 2 (thermocouple agreement — real but post-hoc criterion, accuracy unverified), 3 (repeatability ≈5–6 W/kW within-session only), 4 (motor-to-motor 83.0 W/kW confirmed but not a rewind-quality spread — dissimilar motors), 5 (capacitor ≈30 % below label qualitatively, exact % uncertain), 6 (vibration mounting ratio ≈1.7 confirmed, internal-defect attribution not supported), 8 (low-PF sensitivity arithmetic correct, not an error estimate).

### Code findings register
- **All 15 findings CONFIRMED-DEFECT.** Nemotron agrees with Claude on every one (F-01 through F-15). No disputes.

## Corrections listed (for Claude to confirm on mode B branch)

12 software/documentation corrections (S1–S6, D1–D8) with exact file and line references:
- `app/inspection.py:114` — "notchy"→"grinding" mapping
- `app/test_screen.py` ~line 1740 — hidden 65 dB default
- `app/vibration_metrics.py` EQ-36 — "mm/s" not a velocity
- `app/diagnostics.py` — hand-set weights, rankings as diagnoses
- `app/safety_trip.py` — replay-only validation
- `app/corrections.py` — undocumented calibration switch
- Report §8.1, §5, §8.4, Panel C, §9; equation register; source register; `inspection.json` ×2; `nameplate.json` vs `inspection.json` conflict

Nemotron makes no source changes; corrections go to Claude for confirmation on `nvidia-continuation-2026-12-12` (task F20).

## Evidence logged

- **E082:** Claims register (9 claims) — CLAIMS_AUDIT.md cross-checked with independent reports F01–F05d.
- **E083:** Code findings register (15 findings) — CODE_AUDIT.md cross-checked with independent reports F05a–F05d.
- Findings F10-CLAIM01…F10-CLAIM10 and F10-CODE-F02…F10-CODE-F15 logged via `log_finding`.

## Status

Task F10 complete. Deliverable `10_confirmed_errors_and_corrections.md` written. Next: F11 (unresolved limitations).