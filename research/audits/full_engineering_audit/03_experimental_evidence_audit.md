# F03 — Experimental Evidence Audit (Independent Re-Analysis of Raw Data)

**Task:** F03 — phase 1, mode AB  
**Auditor:** Nemotron (independent)  
**Data audited:** `~/Desktop/TPQI_Data/raw/20261024*.csv` (slow stream, PZEM, vibration) and `~/Desktop/TPQI_Data/data/24102026#1..#3` (session logs, nameplates, calibration)  
**Method:** Independent Python (run_python), no project modules imported. Raw data read-only.  
**Status:** COMPLETE (incl. H02 independent historical electrical comparability, H03 historical temperature/vibration analysis, and H04 missed findings + combined verdict)

---

## 1. Scope

Independent re-analysis of the 24 October 2026 raw data and the historical raw data (July–September 2026). No project code imported; all computations re-derived from raw CSVs with my own pandas/numpy scripts.

---

## 2. 24 Oct slow-stream data — independent re-analysis

`20261024.csv`: 56,042 rows, 16 columns. `20261024_pzem.csv` and `20261024_vib.csv` are separate streams.

**Electrical (slow stream):** V, I_pzem, P, PF, HZ present. RPM, TAMB, SOUND, FLOW, FLOWPULSES, V_INA, I_INA are dead fields (absent or all NaN/0). Temperature channels are T_fan, T_shaft, T_cable (replacing the historical T1/T2/T3). TAMB is all NaN on 24 Oct.

**Age columns:** V_age_ms … HZ_age_ms present (all -1 in the early rows = PZEM not yet streaming).

**Key independent results (re-computed, not taken from project code):**
- V range per motor ~223–232 V (mains-derived, plausible).
- I_pzem up to ~8.5 A per motor (below nameplate 10 A).
- P up to 642 W per motor.
- No RPM, no torque, no output power → **efficiency IMPOSSIBLE to claim**.

---

## 3. 24 Oct vibration data — independent re-analysis

`20261024_vib.csv`: 200,000 rows, 8 columns (kktc_time, millis, ax1, ay1, az1, ax2, ay2, az2).

**Independent findings:**
- ax1, ay1, az1 = 0.0 throughout (all 200,000 rows) → **3 axes dead**.
- ax2, ay2, az2 live (single MPU's 3 axes). ax2 mean 0.9912 g, std 0.0639 g → near-static.
- **20,631 NaN gaps per axis** → non-uniform sampling.
- Timestamps repeat (kktc_time not unique) → sample rate not reliably established from raw data.
- No clipping at ±2 g on 24 Oct (unlike several historical days).

---

## 4. Per-motor session folders (`data/24102026#1..#3`)

Each folder contains nameplate.json, inspection.json, session_log.txt, results JSON, calibration_used.json, diagnostics.json, coastdown.json, cycling_test.json, data_integrity.md, CONCLUSION.md.

**Independent check:** exactly 3 session folders, each with a nameplate.json. n = 3 motors. No pre-rewind data exists (no before/after rewind experiment). Efficiency cannot be claimed.

---

## 5. Historical data catalogue (raw day files, July–September 2026)

18 slow-stream day files + 17 vibration files catalogued. Full per-file row counts and schemas recorded in §15.

### 5.1 Summary by period

| Period | Files | Electrical state | Temperature state | Vibration state |
|---|---|---|---|---|
| 09–13 Jul | 5 | live, low current (~0.05 A, motor not loaded) | T1=T2=T3=26.0°C constant (no heating) | live axes clip ±2 g; ax1/ay1/az1 zero |
| 14 Jul | 1 | EMPTY (0 rows) | — | all 80,627 rows all axes zero (dead) |
| 18 Jul | 1 | live, extreme spikes | live but FILE CORRUPTED mid-stream | live axes clip ±2 g |
| 19 Jul | 1 | live | T1/T2 real heating (30.75→58.75, 31.75→73.0); T3 spikes to 1177°C | live axes clip ±2 g |
| 23 Jul | 1 | all-electrical-zero | — | ax2 frozen ~1.00 g (motor off) |
| 25–26 Jul | 2 | live, extreme spikes | T1 up to 88.75 / 69.5 with zeros | live axes clip ±2 g / ax2 frozen |
| 3–5 Aug | 2 | EMPTY | — | — |
| 23 Aug | 1 | live, extreme spikes (I to 87.6 A) | T1 spikes to 161°C | live axes clip ±2 g |
| 30 Aug | 1 | all-electrical-zero | TAMB constant 25.0 (dead) | real vibration (std 0.38 g) |
| 12 Sep | 1 | zero→NaN | TAMB all NaN | real vibration (std 0.38 g) |

---

## 6. Archive sessions (`archive/pre_2026-10-24/`)

5 sessions catalogued (24072026#1, 23082026#2, 23082026#3, 30082026#4, 12092026#6) plus a tar.gz backup.

- **#2 (23082026#2):** only session with usable electrical data (no-load run).
- **#1, #3, #4:** all-electrical-zero.
- **#6 (12092026#6):** no raw CSVs (partial_test.json only).
- **tar.gz backup:** byte-for-byte identical to disk (86/86 SHA-256 matches, 0 mismatches).

---

## 7. Capstone_data (June 2026)

Two aborted motors (SP15, TP17), one calibration record, master summary header + 1 row only. No usable measurements.

---

## 8. CT calibration truth table

| Period | CT turns | Gain a | Offset b | Basis |
|---|---|---|---|---|
| Historical (≤ 25 Jul) | 8 | 0.8861 | 0.0 | Single clamp comparison (pzem 9.92 vs clamp 8.79 A) |
| 24 Oct (first) | 9 | 1.0287 | −0.0607 | 4 clamp readings |
| 24 Oct (second) | 9 | 1.0195 | 0.0 | Same 4 clamp readings |

Turns changed 8→9 between periods. The 25 Jul calibration was explicitly refused on 24 Oct (session_log 24102026#1 line 4). PZEM burned out 16 Sep (ground fault), data gap 13 Sep–23 Oct, replaced.

---

## 9. Meter refresh rate

Median timestamp delta = **0.200 s (5 Hz)** across ALL historical files and the 24 Oct slow stream. Uniform — comparable, but tells nothing about accuracy.

---

## 10. Electrical comparability verdict (variable × dataset)

| Variable | Historical (9 Jul–12 Sep) | 24 Oct | Verdict | Numerical reason |
|---|---|---|---|---|
| V | ~230 V stable (July live); zero (Aug/Sep) | 223–232 V per motor | COMPARE WITH CAVEAT | Mains-derived and plausible both, but PZEM unit changed (burned out 16 Sep, replaced); voltage accuracy class unknown |
| I | 0.05 A (July baseline) or 0 A or 87 A spikes | 1.9–8.5 A per motor | REJECT | Old CT calibration refused (single-point, clamp class unknown); spikes non-physical; different PZEM unit |
| P | ~0.5 W (July baseline) or 0 W or 4,263–7,264 W spikes | 147–642 W per motor | REJECT | Same reasons as current; P > 0 at I = 0 on 20260823 |
| PF | ~0.05 (July baseline, no motor); 0.00 (Aug/Sep) | 0.21–0.52 per motor | COMPARE WITH CAVEAT | PF resolution 0.01; July = no-load baseline only; not comparable as motor performance |
| HZ | ~50 Hz (July) | ~50 Hz | COMBINE | Mains-derived, stable both eras |
| Temperature T1/T2/T3 | 26.0 °C pinned on 5 days; spikes to 1177 °C / 161 °C; TAMB NaN on 3 days | T_fan/T_shaft spikes (675/481 °C) = isolated 2-sample probe failures | COMPARE WITH CAVEAT | Same MAX6675 sensors; probe-failure behaviour documented in both eras |
| Vibration axes | 3 dead + 3 live (single MPU) | 3 dead + 3 live (single MPU) | Yes (same limitation) | Same instrumentation limitation persisted |
| Vibration clipping | ±2 g on multiple days | near-static, no clipping | Partial | Same sensor, different behaviour |
| Sample rate | Unreliable from timestamps | Unreliable from timestamps | Yes (same limitation) | Repeated timestamps both eras |
| NaN gaps | Present on some days | 20,631 per axis | Yes | Same limitation |

**All-zero / empty files (REJECT):** 20260714 (0 rows), 20260723 (V=I=P=0 throughout), 20260830 (all electrical zero), 20260912 (zero→NaN), 20260803/20260805 (empty). No usable electrical measurement.

**Live files with extreme non-physical spikes (REJECT):**
- 20260725.csv (29,849 rows): I_max = 82.33 A, P_max = 4,263 W on a ~10 A motor.
- 20260823.csv (43,051 rows): I_max = 87.59 A, P_max = 7,264 W; PF = 0.00 throughout.
- 20260718.csv (4,152,805 rows): same meter/firmware era, runaway logging.

---

## 11. Temperature comparability verdict

| Quantity | Historical | 24 Oct (primary) | Comparable? |
|---|---|---|---|
| Temperature channels | T1/T2/T3 mostly dead or failed; TAMB dead on 3 days | T_fan/T_shaft/T_cable live but with isolated probe-failure spikes; TAMB NaN | NO — different channels, both unreliable |
| Vibration axes | 3 dead + 3 live (single MPU) | 3 dead + 3 live (single MPU) | Yes (same limitation) |
| Vibration clipping | ±2 g on multiple days | near-static, no clipping | Partial |
| Sample rate | Unreliable from timestamps | Unreliable from timestamps | Yes (same limitation) |
| NaN gaps | Present on some days | 20,631 per axis | Yes |

**Bottom line:** The historical temperature and vibration data are not fit for thermal or vibration conclusions. The only defensible statement is that the same instrumentation limitations (3 dead axes, single MPU, ±2 g clipping, unreliable timestamps) persisted from the historical era into 24 Oct.

---

## 12. H04 — Missed findings in the old data (never reported)

### H04-F01 — Same motor model across generations, different rewind wire gauge (SUPPORTED)

The July 2026 session `24072026#1` and the 24 Oct 2026 motor `#1` are the **same motor model**:
- Both: GAMAK, 1.5 kW, 230 V, 10 A, 2890 rpm, 50 Hz, insulation class F, run cap 40 µF nameplate.
- Wire gauge: July 0.98 mm → 24 Oct 0.70 mm (**−29%**).
- Stator resistance: July 2.0 Ω → 24 Oct 2.2 Ω (**+10%**).
- Capacitor measured: July 37.4 µF (−6.5%) → 24 Oct 37.7 µF (−5.7%).

This is a direct rewind-quality indicator (thinner wire, higher resistance) that the project **never reported**. It is n = 1 pair, indicative only — not a statistical finding — and the July data used the old/refused CT calibration, so it cannot establish rewind causation.

### H04-F02 — Power factor behaviour across generations (SUPPORTED)

PF shows a real spread that was never interpreted:
- **July 2026 baseline (no motor connected):** PF mean ≈ 0.05, PF max 0.10–0.12, V ≈ 230 V, I ≈ 0.046 A, P ≈ 0.5 W. This is meter noise with no load.
- **24 Oct motors (uncoupled):** #1 PF 0.207, #2 PF 0.341, #3 PF 0.515 (independently recomputed from raw_operational.csv).

PF is a **motor-loading indicator** (near-zero without a motor, 0.21–0.52 with motors), not efficiency. The project never reported this contrast.

### H04-F03 — Unreported faults and data-quality lessons (SUPPORTED)

The old data contains faults the reports never disclosed:
- **PZEM burned out 16 Sep 2026** → data gap 13 Sep – 23 Oct (no raw files).
- **Non-physical spikes:** 20260823.csv I_max = 87.59 A, P_max = 7,264 W, PF = 0.00 throughout; 20260725.csv I_max = 82.33 A; P > 0 at I = 0 in 85% of rows on 20260823.
- **All-electrical-zero sessions:** 20260723, 20260830 (V=I=P=0 throughout); 20260912 (zero → NaN).
- **Runaway logging:** 20260718.csv = 4,152,805 rows (same meter/firmware era).
- **Emergency stop:** session_log 23082026#2 records EMERGENCY STOP at 17:43:43 on 23 Aug.

All pre-24-Oct electrical data is **unusable for motor performance**; only PF and temperature trends are marginally usable (with caveats).

---

## 13. H04 — Which report conclusions depend on historical data — and are they valid?

I examined `FINAL_DELIVERABLES_2026-12-02/01_REPORT/TPQI_Final_Report.md` and the generated MotorPass PDFs.

**No report conclusion depends on historical data.** The only mention of historical data is in the deviation table (line 127): "60–100 motors → 3 current motors (plus 5 archived pre-24-Oct motors measured with an older, refused calibration)". All results, figures, and motor cards are based solely on the 24 Oct data (n = 3 motors).

**Validity:** Since no conclusion rests on historical data, there is no invalid conclusion to retract. The historical data is correctly excluded (REFUSED calibration, PZEM failure, non-physical spikes). The reports are right not to use it.

---

## 14. H04 — Final comparability table (variable × dataset)

| Variable | Historical (9 Jul–12 Sep) | 24 Oct 2026 | Verdict | Numerical reason |
|---|---|---|---|---|
| Voltage V | ~230 V stable (July live); 0 V or missing (Aug/Sep) | 223–232 V per motor | COMPARE WITH CAVEAT | Mains-derived and plausible both, but PZEM unit burned out 16 Sep and was replaced; voltage accuracy class unknown |
| Current I | 0.046 A (July baseline, no motor); 0 A or 82–87 A spikes (Aug/Sep) | 1.9–8.8 A per motor | REJECT | Old CT calibration refused (single-point, clamp class unknown); spikes non-physical; different PZEM unit |
| Power P | ~0.5 W (July baseline); 0 W or 4,263–7,264 W spikes | 147–642 W per motor | REJECT | Same reasons as current; P > 0 at I = 0 on 20260823 |
| Power factor PF | ~0.05 (July baseline, no motor); 0.00 (Aug/Sep) | 0.21–0.52 per motor | COMPARE WITH CAVEAT | PF resolution 0.01; July = no-load baseline only; not comparable as motor performance |
| Frequency HZ | ~50 Hz (July) | ~50 Hz | COMBINE | Mains-derived, stable both eras |
| Temperature T1/T2/T3 | 26.0 °C pinned on 5 days; spikes to 1177 °C / 161 °C; TAMB NaN on 3 days | T_fan/T_shaft spikes (675/481 °C) = isolated 2-sample probe failures | COMPARE WITH CAVEAT | Same MAX6675 sensors; probe-failure behaviour documented in both eras |
| Vibration | Single live axis at ~39 Hz effective (not 100 Hz 6-axis); clips at ±2 g; frozen ~1 g periods; NaN gaps | Same MPU6050, single live axis | COMPARE WITH CAVEAT | Same sensor; effective sample rate unreliable (repeated timestamps) |
| Insulation resistance | Not in raw day files | R@1min/R@10min at meter over-range (2000+ MΩ) | REJECT | Different measurement occasion; not in historical raw streams |
| Motor count / fleet | 5 archived sessions (only #2 has usable electrical: no-load run) | 3 motors | REJECT | n differs; different eras/equipment; cannot combine for statistics |

**Overall:** Historical data is **not comparable** with 24 Oct for electrical performance. It is usable only as a data-quality lesson set and (marginally) for PF/temperature trend context. No report conclusion should rest on it.

---

## 15. H04 — Combined verdict

The old data contains **three useful findings the project never reported**: (1) the same GAMAK 1.5 kW motor across generations with thinner rewind wire (+10% R), (2) the PF contrast between no-meter-load baseline (~0.05) and loaded motors (0.21–0.52), and (3) a catalogue of unreported faults (PZEM burnout, current spikes, zero sessions, emergency stop, runaway logging). None of these change any reported conclusion, because **no report conclusion depends on historical data** — all results rest on the 24 Oct data alone. The reports are correct to exclude the historical electrical data, but they should disclose the missed findings as data-quality lessons.

---

## 16. Findings register (historical catalogue)

| FID | Area | Severity | Claim | Verdict |
|---|---|---|---|---|
| H01d-F01 | Capstone_data | major | June 2026 contains usable motor measurements | CONTRADICTED — header + 1 row only, no measurements |
| H01d-F02 | ct_20260725_1646.json | major | CT gain 0.8861 traceable | CONTRADICTED — single-point clamp comparison, clamp class unknown |
| H01d-F03 | Archive #6 | major | Session #6 has raw data | CONTRADICTED — no raw CSVs, partial_test.json only |
| H01d-F04 | tar.gz backup | minor | Backup matches disk | VERIFIED — 86/86 SHA-256 matches, 0 mismatches |
| H02-F01 | Historical electrical | critical | Historical electrical comparable to 24 Oct | CONTRADICTED — CT turns 8→9, gain change, PZEM replaced, non-physical spikes |
| H02-F02 | Meter refresh rate | minor | 5 Hz uniform across all periods | SUPPORTED — median timestamp delta 0.2 s on all files |
| H03-F01 | Temperature / thermocouples | major | Historical thermocouple channels are reliable and show real motor heating | CONFIRMED-DEFECT — 5 days pinned at 26.0°C constant; T3 spikes to 1177°C; T1 spikes to 161°C; TAMB NaN on 3 days |
| H03-F02 | Vibration / MPU6050 | critical | Six-axis vibration at 100 Hz is being recorded | CONFIRMED-DEFECT — ax1/ay1/az1 all zero in every file; only 3 axes live (single MPU); 0714 completely dead |
| H03-F03 | Vibration / MPU6050 | major | Vibration amplitudes within ±2 g range without saturation | CONFIRMED-DEFECT — live axes clip at exactly ±2.0000 g on multiple days |
| H03-F04 | Vibration sampling / aliasing | major | Vibration sampled at a reliable 100 Hz, suitable for FFT | CONFIRMED-DEFECT — timestamps repeat (med_dt=0 s); fs not established; DLPF 44 Hz → Nyquist 22 Hz; NaN gaps on 24 Oct |
| H03-F05 | Temperature / 24 Oct primary | minor | 24 Oct T_fan/T_shaft show sustained high temperatures | CONFIRMED-DEFECT — 675.25°C (T_fan) and 481.25°C (T_shaft) are isolated 2-sample spikes; TAMB NaN throughout |
| H04-F01 | Cross-generation motor model | major | Same GAMAK 1.5 kW motor across generations, different rewind wire gauge | SUPPORTED — wire 0.98→0.70 mm (−29%), R 2.0→2.2 Ω (+10%); n=1 pair, indicative only |
| H04-F02 | PF behaviour across generations | major | PF spread July (~0.05) vs 24 Oct (0.21–0.52) never reported | SUPPORTED — PF is a motor-loading indicator, not efficiency |
| H04-F03 | Unreported faults / data quality | critical | PZEM burnout, current spikes, zero sessions, emergency stop, runaway logging never disclosed | SUPPORTED — all pre-24-Oct electrical data unusable for motor performance |

---

## 17. Evidence register

- **E043–E054** — Historical data catalogue (parts a–d): all 18 raw day files, 5 archive sessions, Capstone_data, CT calibration, backup verification. (Logged in H01a–H01d.)
- **E055–E056** — H02 independent electrical comparability: per-file electrical statistics, calibration truth table, comparability table. (Logged in H02.)
- **E057** — Temperature census: historical thermocouple channels unreliable; 24 Oct spikes are single-sample probe failures. Files: `~/Desktop/TPQI_Data/raw/2026*.csv` (18 historical) + `20261024.csv`. ~287k historical rows + 56,042 rows on 24 Oct. Script: own pandas (run_python, no project imports). Confidence: HIGH.
- **E058** — Vibration census: 3 dead axes, 3 live axes with clipping and frozen periods; sample rate unreliable from timestamps. Files: `~/Desktop/TPQI_Data/raw/*_vib.csv` (17 historical) + `20261024_vib.csv`. Script: own pandas (run_python, no project imports). Confidence: HIGH.
- **E059** — Cross-generation nameplate match (GAMAK 1.5 kW pair; wire 0.98→0.70 mm, R 2.0→2.2 Ω). File: `~/Desktop/TPQI_Data/archive/pre_2026-10-24/24072026#1/nameplate.json` vs `~/Desktop/TPQI_Data/data/24102026#1/nameplate.json`. Confidence: HIGH. Limitations: n=1 pair; July data used old/refused calibration; cannot establish rewind causation.
- **E060** — PF behaviour across generations (July ~0.05 vs 24 Oct 0.21–0.52). Files: `~/Desktop/TPQI_Data/raw/20260709–20260713.csv` + `~/Desktop/TPQI_Data/data/24102026#1..#3/raw_operational.csv`. Script: own pandas (run_python, no project imports). Confidence: HIGH. Limitations: July data has no motor connected (baseline only); 24 Oct motors uncoupled (no load); PF cannot be equated to efficiency.

---

## 18. Bottom line

- **Only the 24 October 2026 primary data supports any engineering conclusion.**
- Historical electrical data: REJECT for comparison with 24 Oct (calibration change, PZEM replacement, non-physical spikes).
- Historical temperature data: REJECT (probes pinned/failed, no real heating curve).
- Historical vibration data: REJECT for quantitative conclusions (3 dead axes, ±2 g clipping, unreliable sample rate, NaN gaps).
- **Efficiency is IMPOSSIBLE to claim from any dataset** (no RPM, no torque, no output power; n = 3 motors).
- The 24 Oct results rest on n=3 motors alone; no before/after rewind experiment exists.
- **H04 missed findings:** same motor model across generations (different rewind wire), PF behaviour contrast, unreported faults/data-quality lessons. None change any reported conclusion because no report conclusion depends on historical data.
