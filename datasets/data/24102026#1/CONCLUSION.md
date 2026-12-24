# Conclusion — motor 24102026#1 (GAMAK 1.5 kW, 230 V, 10 A, 2890 rpm, cap-start/cap-run)

Generated 2026-10-24T17:42:01+03:00 from this folder's raw files with code master (D-182). **Uncoupled run (no pump, has_pump = false).**

## Results
| Test | Result | Valid? |
|---|---|---|
| Winding R (multimeter) | 2.2 Ω; R_nominal 2.2 Ω (same multimeter reading, smaller winding) → S_Ra = 100 by construction | measured; S_Ra circular (D-175) |
| Megger 1000 V | Winding INTACT — insulation ≥ 2000 MΩ at 1 min and ≥ 2000 MΩ at 3 min (IEEE 43 min 5 MΩ). No short to frame. | ✔ |
| Cold-start PF | 0.2 at 5.0 s after reported onset (≈ +1.2–2.2 s meter lag) | ✔ value (PF flat from 3 s) |
| No-load I_NL | 8.93 A = 0.89 × I_FL (typical 0.20–0.70) | ✔ — HIGH |
| No-load input (all loss) | 410 W at 229 V, PF 0.2 → **273 W/kW** | ✔ |
| No-load split (IEEE 114 §7.4) | I²R 182.5 W (R at 34.75 °C housing), core+F&W 227.5 W | ✔ (I²R lower bound) |
| Operational 4 min, uncoupled | 423 W → 282 W/kW; I²R 190.7 W, core+F&W 232.6 W | ✔ |
| Efficiency / kWh per year | **not defined — uncoupled, no shaft output** | — |
| Cycling 3× | 3 cycles, steady I 8.916, 8.868, 8.914 A, PF 0.209, 0.21, 0.21 → CONSISTENT | ✔ |
| Installation (bolted vs finger-tight) | 5.71 vs 5.67 mm/s (ratio 0.993), sound ratio 0.891 → STABLE | ✔ |
| TPQI | **70.0 (MED)** — S_Ra 100.0, S_Ic 0.0, S_PF 100.0 | S_Ra circular |
| Expert (blind) | HIGH — "MOTOR JUST BEEN REWOUND, SO ITS STRONGER THAN THE BEARINGS THAT ARE USED" | — |

## Conclusion
- **Insulation intact** (≥ 2000 MΩ at 1 and 3 min).
- **The motor runs, but it is heavily over-magnetised at no load:** 8.9 A = 89 % of nameplate, PF 0.20, 410 W input = 273 W/kW. Of that, ≈ 228 W is core + friction + windage.
- Fault hypotheses: the diagnostic engine (`diagnostics.json`, the only owner of fault verdicts, R6) matched **no rule**. That means "not diagnosed", not "healthy" (R8). The TPQI S_Ic red advisory lists the candidates for a high I_NL/I_FL: iron/core losses, air-gap non-uniformity, stuck centrifugal switch (start cap remains connected), run capacitor failure or drift. Recommended checks: measure run-cap µF with LCR meter (spec ±10 % of nameplate); visual air-gap check with feeler gauge; listen for centrifugal switch click on de-energisation (Fitzgerald ch 6 §6.3; Veinott 'Fractional & Subfractional HP Motors' ch 11-12).
- Repeatable: cycling steady I within 0.6 %, PF 0.21 every cycle.
- Mounting-insensitive: vibration ratio ≈ 1.0.
- **The TPQI MED is driven by S_Ic = 0 (the high no-load current).** The expert grade is HIGH: disagreement recorded, not resolved.

## Superseded files (kept, R7)
- `waste_no_load.json` (η 67 % "DEGRADED") and `waste_loaded.json` ("INCONSISTENT") applied loaded-motor maths to an uncoupled run (D-182). Use `noload_loss.json` and `operational_loss.json`.
- `heating_operational.json`: the "equilibrium 56 / 169 °C" projections are linear extrapolations of a 4-min run and are not valid (D-182). Measured: T_cable +7.5 °C over 4 min; T_fan −4.75 °C, because the fan exit was cooled by its own airflow and the motor was already warm (≈ 34–44 °C) from earlier runs, so this was not a cold start.
- `heating_noload.json`, earlier no-load runs and the bearing diagnosis from the first session: see D-175.
- `partial_test.json`: the 16:51 megger abort (MPU NaN, fixed by the D-181 firmware).
