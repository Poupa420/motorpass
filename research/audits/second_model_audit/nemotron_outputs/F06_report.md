# F06 Report — Instrumentation and Uncertainty Review

## Scope
PZEM-004T (resolution, accuracy, PF resolution 0.01, phase error at low PF), CT + 9-turn loop + clamp-meter calibration, MAX6675 (resolution, cold junction), MPU6050 (range, DLPF 44 Hz, sample rate), multimeter 0.1 Ω on 2–5 Ω windings, TES-1600 (ranges, over-range, 500 vs 1000 V), variac. Honest uncertainty budget per reported quantity (Type A vs Type B); items impossible to establish identified.

## Key verified facts (from primary evidence)
- **PZEM resolution confirmed from raw data:** V steps 0.1 V, PF steps 0.01, Hz steps 0.1 Hz, I raw steps 0.001 A (before ÷N). (raw 20261024.csv unique-value analysis)
- **PZEM accuracy secondary-sourced only:** V ±0.5% of reading; PF ±5% of reading + 0.02 abs floor (app/safety_trip.py:37–40, uncertainty.py:248). Datasheet could not be opened.
- **PF register staleness:** registers update every 1.2–1.4 s vs 5 Hz polling; median row ages V 1.62 s, I 1.26 s, PF 20.50 s. PF staleness u ≈ 0.033 (median drift) to 0.731 (p95 drift).
- **CT turn-count DEFECT:** calibration files ct_20261024_* record n_loops=9; config.py DEFAULT_N_LOOPS=8 → 12.5% current/power bias if default used. CONFIRMED-DEFECT.
- **Clamp meter:** make/model/accuracy class NOT recorded → CT calibration traceability UNVERIFIABLE.
- **MAX6675:** 0.25 °C resolution confirmed from data (0.25 °C steps); cold-junction error unquantified; measures housing shell, not winding; TAMB all-NaN.
- **MPU6050:** ±2 g, DLPF 44 Hz continuous; fs ≈ 98.7 Hz (not 100 Hz) from raw vibration data; one axis only (ax1..az1 dead).
- **Multimeter:** 0.1 Ω resolution → u = 0.029 Ω (0.58–1.44% over 2–5 Ω); accuracy class unrecorded.
- **TES-1600:** specs from product page (tes.com.tw); 250/500/1000 V; max display 1999 (over-range >2000 MΩ not displayable); "Meco-G" vs TES-1600 identity unresolved.
- **Variac:** make/model/rating not documented; UNVERIFIABLE.

## Uncertainty budget highlights
| Quantity | Dominant terms | u_c (typical) | Expanded U (≈2σ) | Status |
|---|---|---|---|---|
| Voltage | PZEM ±0.5% acc | ≈0.66 V @230 V | ≈±1.3 V | PARTIALLY VERIFIED |
| Current | clamp class unknown, N bias | not establishable | — | UNVERIFIABLE |
| PF | resolution + accuracy + staleness | ≈0.043 @PF0.5 | ≈±0.09 | PARTIALLY VERIFIED |
| Frequency | resolution 0.1 Hz | ≈0.029 Hz | ≈±0.06 Hz | VERIFIED |
| Temperature | resolution 0.25 °C + cold junction | ≥0.07 °C | — | PARTIALLY VERIFIED |
| Resistance | 0.1 Ω resolution | ≥0.029 Ω | — | PARTIALLY VERIFIED |
| Power P=V·I·PF | all above + PF staleness | ≈5–10% of reading | — | NOT DEFENSIBLE |
| Vibration | fs≈98.7 Hz, ±2 g | not establishable | — | PARTIALLY VERIFIED |

Example power: V=230 V, I=10 A, PF=0.5 → P=1150 W, u_c/P≈5.2% (±60 W) before clamp-class and PF-staleness terms.

## Impossible to establish with available evidence
1. PZEM datasheet accuracy (could not open datasheet; PF accuracy is workshop estimate)
2. Clamp meter accuracy class (not recorded)
3. MAX6675 cold-junction error (not quantified)
4. Winding temperature (shell only)
5. Multimeter accuracy class / lead resistance (not recorded)
6. TES-1600 per-motor test voltage and over-range handling; identity discrepancy
7. Variac rating and suitability (not documented)
8. Vibration sensitivity/noise density (not quantified)
9. Any efficiency % (prohibited — no mechanical output power)

## Recommended corrections (for Claude to confirm)
1. Set DEFAULT_N_LOOPS = 9 (config.py:465) to match 24 Oct calibration.
2. Record clamp meter make/model/accuracy class; state CT traceability limit.
3. Cite PZEM PF accuracy as secondary-sourced workshop estimate, not datasheet fact.
4. Record TES-1600 test voltage per motor; over-range as >2000 MΩ or null, never 2000.
5. Resolve "Meco-G" vs TES-1600 identity by checking the instrument label.
6. State MAX6675 cold-junction error and shell-vs-winding limitation explicitly.
7. Document Variac physical condition, rating, protection before further energised use.
