# F08 — Report Assessment (all versions)

## Summary of assessment

Three report families assessed: R1 (original final report, FINAL_DELIVERABLES_2026-12-02), R2 (corrected edition, FINAL_VERIFICATION_AND_DESIGN/04_CORRECTED_RESEARCH_REPORT), R3 (MotorPass PDFs, PRODUCT_SYSTEM_2026-12-03/02_REPORTS).

**Scientific quality:** R2 is substantially more honest and appropriately scoped than R1. R1's subtitle ("measured loss floors", "rewind-equivalence protocol") is contradicted by the project's own constraints (no before/after rewind, no dynamometer/torque, no efficiency). R2 removes these claims and reframes as a screening platform. Key partially-verified claims: saturation exponent n=4.9 (local fit only, unstable across voltage range), installation ratio 1.00/0.53/1.71 (directionally correct but fs≈25.6 Hz not disclosed, single-axis only).

**Academic presentation:** Both reports are well-structured. R2 adds Appendix A (change log) — good provenance. R3 MotorPass reports are fit for workshop hand-over, not academic.

**Strongest supported contribution:** low-cost multi-sensor screening platform for rewound single-phase pump motors, with demonstrated repeatability (~5-6 W/kW within-motor vs ~83 W/kW between-motor), installation-sensitivity screen, insulation/winding screen, and MotorPass identity cards — explicitly scoped to exclude efficiency and rewind-equivalence claims.

## Findings

| ID | Verdict | Claim | Issue |
|----|---------|-------|-------|
| F08-RPT01 | CONTRADICTED | R1 subtitle "loss floors" / "rewind-equivalence protocol" | No before/after rewind, no output power, no efficiency possible |
| F08-RPT02 | PARTIALLY VERIFIED | R2 n=4.9 saturation exponent | Local fit only; raw data shows unstable n across voltage range |
| F08-RPT03 | PARTIALLY VERIFIED | R2 installation ratio 1.00/0.53/1.71 | fs≈25.6 Hz not disclosed; single-axis only; exploratory |

## Recommendations for CIU submission

1. Submit R2, not R1.
2. Retitle to screening platform (not efficiency assessment).
3. Remove all efficiency %, loss floor, rewind-equivalence language.
4. Disclose data cleaning, vibration fs≈25.6 Hz, CT turn count (code 8 vs actual 9), clamp-meter unknown class.
5. Frame n=4.9 as local variac-staircase fit; installation ratio as exploratory.
6. Explicitly state n=3 motors limits between-motor inference.
7. Keep MotorPass reports as workshop deliverables, separate from academic report.