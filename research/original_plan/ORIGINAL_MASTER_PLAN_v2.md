# capstone — Test Rig Master Plan (v2, fresh)

**Date:** 2026-06-11
**Author:** [student] (Project Lead) + Claude
**Supersedes:** Every prior BOM and sourcing file in this folder. Start fresh.
**Source of truth:** `capstone_Capstone_Report.tex` (LaTeX source, uploaded this session).

---

## 1. What the rig must deliver

A single bench rig that runs end-to-end automated tests on every motor PARTNER-WORKSHOP rewinds. Operator workflow is:

1. Bolt motor + pump to rig.
2. Enter motor ID + nameplate data in the laptop GUI.
3. Click **Run Test**.
4. Walk away. Come back to a finished CSV + auto-computed TPQI score + Method E1 efficiency (if HIGH-quality).

**No manual readings.** No multimeter. No bucket-and-stopwatch. No handheld tach. No SD card. The laptop is hard-wired to the rig over USB and is the only data sink.

---

## 2. What the report locks in (non-negotiable, from the .tex)

| Variable | Sensor (report) | Sample rate | Notes |
|---|---|---|---|
| V, I, P, PF, Hz, kWh | PZEM-004T v3.0 | 1 Hz (Modbus RTU) | Serial1 on Mega |
| 3× housing temperature (DE / NDE / stator) + ambient | MAX6675 K-type ×3 | 1 Hz | SPI |
| Vibration RMS velocity | MPU6050 | 100 Hz raw → 180 s rolling RMS | I²C; ±2g |
| Rotor speed n | A3144 Hall (interrupt) | per-pulse | ±1 rpm |
| Flow rate Q | "Bucket + auto-triggered timer" in report | per fill | Sub-Study C |
| Sound pressure | MAX9814 mic | continuous | A0; 1 m from shaft |
| DC winding resistance | UT61E (manual in report) | once cold, once hot ≤30 s post-shutdown | Method E1 |
| Capacitance (SP only) | Manual capacitance meter (report) | once per motor | ±10 % nameplate gate |
| Insulation R + PI | 500 V megger loan (report) | optional | If available |
| Timestamp | DS3231 RTC | every CSV row | I²C |

**Operator overrides report-defaults that conflict with your "no manual" rule** (covered in Phase 2 brainstorm).

---

## 3. Phased execution plan

### Phase 0 — Read report ✅ done
Captured: data-logging requirements, sensor types, sample rates, test protocols (Sub-Studies A/B/C/D), calibration procedure (Section E.1–E.6), uncertainty budget (Table 9.3), risk register (Table 8.x), CSV row spec.

### Phase 1 — Brainstorm (contradiction loop) — NEXT
For each measurement, write the cheap option, then attack it on (a) drift, (b) accuracy class, (c) automation feasibility, (d) Hepsiburada availability. Hold the winner only if it survives the contradiction.

Targets:
- V/I/P meter (PZEM vs SDM230 vs ZMPT+ACS combo)
- Temperature (K-type vs PT100 RTD vs IR)
- Vibration (MPU6050 vs ADXL345 vs ADXL355)
- RPM (A3144 vs photo interrupter vs optical encoder)
- Flow (YF-S201 vs paddle-wheel vs ISO-8316 auto bucket)
- DC winding R (UT61E manual vs INA226 + constant-current source vs μΩ meter)
- Acoustic (MAX9814 vs INMP441 I²S)
- Microcontroller (Mega vs ESP32-S3 vs Pi Pico W)
- Mains switching (SSR vs contactor)
- Insulation/PI (megger loan vs portable IR tester w/ serial)

### Phase 2 — Lock new BOM
Output: one table with item, qty, Hepsiburada search term, expected price band, purpose, pin assignment, calibration plan.

### Phase 3 — Hepsiburada cart fill
- Log into Hepsiburada in Chrome (user logs in; agent does not enter credentials).
- For each BOM item: search → pick the highest-rated seller within budget → add to cart.
- Report cart total before checkout. **Do not check out.**

### Phase 4 — Arduino sketch
Single sketch on Mega 2560 R3. Modules:
- `pzem.cpp` — Modbus RTU read on Serial1 (use `PZEM004Tv30` library).
- `temps.cpp` — SPI loop over 3× MAX6675 (or MAX31865 if PT100 wins brainstorm).
- `vibration.cpp` — MPU6050 @ 100 Hz → 180-s ring buffer → RMS velocity via single integration.
- `rpm.cpp` — INT0 ISR + 1-s window pulse count → RPM.
- `flow.cpp` — INT1 ISR for flow sensor pulse counting (if YF-S201 wins) or relay-trigger + microsecond timer for auto-bucket method.
- `audio.cpp` — A0 envelope read → 1-s rolling RMS.
- `resistance.cpp` — INA226 read + relay control to inject known DC test current through winding, measure V/I → R = V/I.
- `rtc.cpp` — DS3231 timestamp every row.
- `commands.cpp` — Serial command parser (START_TEST, STOP, GET_STATUS, MOTOR_ID).
- Main loop: state machine (IDLE → COLD_R → NO_LOAD_SWEEP → RUN_COND → STABILISE → ON_LOAD → COOL → HOT_R → DONE).

Output format (CSV, one row per second): `epoch,iso8601,motor_id,phase,V,I,W,PF,Hz,kWh,T_amb,T_de,T_nde,T_stator,vib_rms,rpm,flow_Lmin,audio_rms,test_state`

### Phase 5 — Python data logger (Kali Linux)
Single `Capstone_logger.py` (Python 3.11+, no Windows-only deps):
- `pyserial` reads Arduino at 115200 baud.
- `tkinter` GUI: motor ID + nameplate entry, START / STOP, live readout of all channels, state badge.
- `pandas` writes one CSV per motor: `data/<MOTOR_ID>_<YYYYMMDD_HHMMSS>.csv`.
- `tpqi.py` module — implements Sub-score 1/2/3 from report equations (10.16–10.22), applies veto rule, classifies LOW/MED/HIGH.
- `method_e1.py` module — implements full IEEE 112 Method E1 calc from `Pin`, `I`, `Rc`, `Rh`, `n`, `Pfe`, `Pfw`, `PSL`.
- `qa.py` module — auto-applies Section E checks: pre-session sensor zero, cross-check, thermal stabilisation gate (ΔT < 0.2 °C / 5 min), Grubbs outlier flag, R-to-25 °C correction.
- On test end: auto-export Excel summary row per motor (`master_summary.xlsx`).

### Phase 6 — Docs
- `wiring.md` — text + ASCII pin map; one diagram per sensor.
- `calibration.md` — per-sensor SOP. PZEM: lamp cross-check. PT100/K-type: ice bath + boiling water two-point. ADXL/MPU: gravity zero. Hall: known-RPM drill check. Flow sensor: K-factor calibration vs weighed bucket once. INA226 4-wire: zero offset with shorted leads.
- `test_sop.md` — exact operator steps from "motor arrives in workshop" → "CSV + TPQI ready for next motor".

### Phase 7 — Cross-check
Confirm every BOM item is referenced in: Arduino code path, Python parser column, wiring diagram pin, calibration SOP. Anything dangling gets removed or fixed.

---

## 4. Checklist (tick as we go)

- [x] Phase 0: Report read
- [ ] Phase 1: Brainstorm 10 sensor decisions
- [ ] Phase 2: Lock BOM
- [ ] Phase 3: Hepsiburada cart filled (operator approves checkout)
- [ ] Phase 4: Arduino sketch written + compiled
- [ ] Phase 5: Python logger written + runs on Kali
- [ ] Phase 6: Three docs written
- [ ] Phase 7: Cross-check passed

---

## 5. Hard constraints (your rules, layered on top of the report)

1. **Hepsiburada-only sourcing.**
2. **No manual readings.** Every variable the report measures must come through Arduino → laptop. Exceptions allowed only where physically impossible (e.g., true 500 V insulation test).
3. **No SD card.** Laptop is always connected over USB.
4. **Kali Linux** for the logger.
5. **Low-drift sensors** (we are testing 100+ motors over months — anything that drifts >1 %/month is rejected unless re-zeroable each session).
6. **Conservative budget, full scope** — pick the cheapest sensor that *passes* the drift/accuracy check, not the cheapest sensor that exists.

---

## 6. Open questions to resolve in Phase 1 brainstorm

1. PZEM-004T 10 A built-in vs CT/100 A? Report says 10 A but a 2.2 kW SP motor at 230 V draws up to ~12 A.
2. K-type + MAX6675 (per report) vs PT100 + MAX31865? K-type drifts; PT100 doesn't but costs ~3× more.
3. MPU6050 (per report) vs ADXL345 (lower noise)? Report cites Ferreira 2021 for MPU6050. Keep or upgrade?
4. Flow: how do we automate ISO 8316 cleanly? YF-S201 inline turbine (one-time calibration) vs auto-bucket method (solenoid + load cell)?
5. DC winding R: INA226 + 12 V supply + current-limit resistor is the obvious automation. Is the precision good enough for Sub-score 1 (R\*) thresholds in the report?
6. Mic: MAX9814 (per report) is analog AGC — fine for RMS, blurs absolute SPL. Acceptable?
7. Cold-start PF at 5 s exactly: PZEM samples ~1 Hz so this is ±1 sample uncertainty (covered in report limitations). Worth a higher-rate sampler?
8. Microcontroller: Mega 2560 (per report, 4 hardware UARTs) — confirmed best?

These get answered in the next message.
