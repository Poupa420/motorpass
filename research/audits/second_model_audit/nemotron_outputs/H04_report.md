# H04 — Historical Data: Missed Findings and Combined Verdict

**Task:** H04 — phase 1, mode AB  
**Auditor:** Nemotron (independent)  
**Method:** Independent Python (run_python), no project modules imported. Raw data read-only. Nameplate.json and session_log.txt read directly.  
**Status:** COMPLETE

---

## 1. Missed findings in the old data (never reported)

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

## 2. Which report conclusions depend on historical data — and are they valid?

I examined `FINAL_DELIVERABLES_2026-12-02/01_REPORT/TPQI_Final_Report.md` and the generated MotorPass PDFs.

**No report conclusion depends on historical data.** The only mention of historical data is in the deviation table (line 127): "60–100 motors → 3 current motors (plus 5 archived pre-24-Oct motors measured with an older, refused calibration)". All results, figures, and motor cards are based solely on the 24 Oct data (n = 3 motors).

**Validity:** Since no conclusion rests on historical data, there is no invalid conclusion to retract. The historical data is correctly excluded (REFUSED calibration, PZEM failure, non-physical spikes). The reports are right not to use it.

---

## 3. Final comparability table (variable × dataset)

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

## 4. Combined verdict

The old data contains **three useful findings the project never reported**: (1) the same GAMAK 1.5 kW motor across generations with thinner rewind wire (+10% R), (2) the PF contrast between no-meter-load baseline (~0.05) and loaded motors (0.21–0.52), and (3) a catalogue of unreported faults (PZEM burnout, current spikes, zero sessions, emergency stop, runaway logging). None of these change any reported conclusion, because **no report conclusion depends on historical data** — all results rest on the 24 Oct data alone. The reports are correct to exclude the historical electrical data, but they should disclose the missed findings as data-quality lessons.

---

## Evidence

- E059 — Cross-generation nameplate match (GAMAK 1.5 kW pair; wire 0.98→0.70 mm, R 2.0→2.2 Ω).
- E060 — PF behaviour across generations (July ~0.05 vs 24 Oct 0.21–0.52).
