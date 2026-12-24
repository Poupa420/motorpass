# P02a — Equipment & Sensor Changes: Primary-Proof Audit (part a)

**Task:** P02a · phase 1, mode AB · independent auditor (Nemotron), blind phase  
**Scope:** Changes in EQUIPMENT and SENSORS (RPM meter, two removed vibration sensors, INA226 resistance path, microphone, DHT22, flow meter, dynamometer never available).  
**Method:** For each item, primary proof = git commit + date, firmware diff early_firmware/ vs tpqi_bench/firmware, data columns going dead, lab journal page. No reliance on Claude narrative (E-numbers are treated as leads only).

---

## 1. RPM meter / Hall speed sensor

| Item | Primary proof |
|---|---|
| Original design | Early firmware pin map (`ORIGINAL_SOURCES_READONLY/early_firmware/tpqi_rig.txt` line 18): "A3144 hall (RPM) digital pin 2 (INT0 external interrupt)". Slow-stream format line 7 includes an RPM field. |
| What failed | `app/validator.py` line 11: "RPM: Hall channel never worked; handheld tach owns RPM (D-24)". |
| Current firmware | `tpqi_bench/firmware/tpqi_rig/tpqi_rig.ino` line 750 still emits `Serial.print(RPM,1)` (legacy field), but the app discards RPM at parse. |
| Data | `raw/20261024.csv` header has 16 columns, **no RPM column**. |
| Git | `b0084f2` (24 Oct 02:37:24): firmware rewrite (watchdog, heartbeat, non-blocking PZEM, 100 Hz vib grid, mic removed). |

**Verdict:** CONFIRMED-DEFECT. RPM was never obtained; no slip or speed-based calculation is possible; handheld-tach readings (if any) are not in the data.  
**Evidence:** E028.

---

## 2. Vibration sensors / accelerometer axes

| Item | Primary proof |
|---|---|
| Original plan | Two vibration sensors per rig; reduced to one MPU6050 (D-17). Early firmware pin map line 15: "MPU6050 @ 0x68 ... ONE MPU only (per D-17)". |
| Stream format | `app/validator.py` line 5: `V,ax1,ay1,az1,ax2,ay2,az2` @ ~100 Hz. |
| Data | `raw/20261024_vib.csv`: 1,093,830 rows. **ax1, ay1, az1 are identically zero in every row** (zero = 100%). ax2/ay2/az2 carry a live ~0.99 g gravity signal (ax2 ≈ 0.99). |
| Interpretation | One full MPU's three axes are dead (not merely "two axes" as the inherited narrative E021 states). No rig-leg baseline subtraction exists. |

**Verdict:** CONFIRMED-DEFECT. 3 of 6 vibration channels dead; single usable MPU only; no baseline subtraction.  
**Evidence:** E029.

---

## 3. INA226 resistance test path

| Item | Primary proof |
|---|---|
| Original design | Early firmware `tpqi_rig_modified.ino` lines 45, 63, 66, 81-82, 115: `#include <INA226_WE.h>`, addr 0x40, `PIN_RELAY_TEST 23` (5 V relay for INA226 test-circuit isolation), automated winding-R measurement comment. |
| What failed | Archive session log `23082026#2/session_log.txt` lines 7 & 11: "EMERGENCY STOP triggered — motor flagged interrupted" on 2026-08-23 (inherited E015 links this to the INA226 R-test destroying rig hardware; the causal link is narrative, the emergency stop is primary). |
| Current state | `app/validator.py` line 13: "V_INA/I_INA: INA226 banned (D-77)". Current firmware `tpqi_rig.ino` lines 43, 62, 65, 96-97 still **retain INA226 code** (addr now 0x44), gated by `g_ina226_ok`, emitting `v_ina/i_ina = 0` if not wired. Raw 24 Oct data has no V_INA/I_INA columns. |

**Verdict:** CONFIRMED-DEFECT (critical). INA226 R-test caused a hardware failure (23 Aug 2026), is banned (D-77), produces no usable winding-R data; dead INA226 code remains in current firmware and should be removed.  
**Evidence:** E030.

---

## 4. Microphone (MAX9814) / sound

| Item | Primary proof |
|---|---|
| Original design | Early firmware pin map line 20: "MAX9814 mic (envelope) analog A0". |
| What failed | `app/validator.py` line 12: "SOUND: MAX9814 unusable (D-20)". |
| Current firmware | `tpqi_rig.ino` line 755: `Serial.print(F(",nan"))` with comment "SOUND: mic removed (D-148, R3: not measured)". Git `b0084f2` (24 Oct 02:37): "mic removed". |
| Data | Raw 24 Oct data has no SOUND column. |

**Verdict:** CONFIRMED-DEFECT. No acoustic data obtained; MAX9814 unusable (D-20), removed (D-148).  
**Evidence:** E031.

---

## 5. DHT22 ambient temperature

| Item | Primary proof |
|---|---|
| Original design | Early firmware pin map line 17: "DHT22 (ambient) digital pin 6". |
| What failed | Git `46d0e4a` (24 Oct 03:07:06): "DHT22 removed (broke firmware clock); ambient from MAX6675 at day start; no 25 C stand-ins". Firmware lines 715-719: DHT22 removed; `float TAMB = NAN;` with comment "R3: not measured". |
| Data | `raw/20261024.csv`: TAMB column is `nan` in **all 56,042 rows**. |

**Verdict:** CONFIRMED-DEFECT. TAMB not measured for the entire 24 Oct campaign; no ambient-temperature correction possible from data.  
**Evidence:** E032.

---

## 6. Flow meter

| Item | Primary proof |
|---|---|
| Original design | Early firmware pin map line 19: "Flow YF-S201 pulse digital pin 3 (INT1 external interrupt)". |
| What failed | Git `4acd8f4` (5 Sep 14:49:25): "flow meter removed from firmware + app + wire format; FLOW=0.0 / flow_total=0 emitted for wire-compat; requires re-flash". |
| Current state | `app/validator.py` line 14: "FLOW/FLOWPULSES: pump flow meter removed from the project (D-95)". Current firmware lines 730-732: `FLOW = 0.0f;` "FLOW computation retired". Raw data has no FLOW column. |

**Verdict:** CONFIRMED-DEFECT. No flow/pump-duty measurement exists; pump condition entered manually via dialog.  
**Evidence:** E033.

---

## 7. Dynamometer / torque (never available)

| Item | Primary proof |
|---|---|
| Original design | Early firmware pin map: **no dynamometer or torque channel**. Current firmware, validator, config, and all raw data columns: no torque/RPM/flow mechanical output channel exists anywhere. |
| Consequence | Uncoupled operation ⇒ electrical input power = total loss only. Mechanical output power cannot be established; **motor efficiency cannot be measured or claimed**. |

**Verdict:** CONFIRMED-DEFECT (critical). No dynamometer ever acquired; efficiency measurement downgraded from IEEE 112 Method E1 to nameplate-derived projection only.  
**Evidence:** E034.

---

## Summary table (part a)

| Sensor / equipment | Original? | What happened | Primary proof (commit + date) | Data status (24 Oct) | Verdict |
|---|---|---|---|---|---|
| RPM / Hall (pin 2 INT0) | Yes | Channel never worked; dropped | validator.py:11 (D-24); b0084f2 24 Oct | No column | CONFIRMED-DEFECT |
| Vibration: 2 sensors → 1 MPU | Yes | Reduced to one MPU (D-17); 3 axes dead | pin map:15 (D-17); raw vib count | ax1/ay1/az1 all zero | CONFIRMED-DEFECT |
| INA226 R-test | Yes | Destroyed hardware 23 Aug; banned (D-77) | early_firmware INA226; session_log 23082026#2 | V_INA/I_INA discarded | CONFIRMED-DEFECT (critical) |
| Microphone MAX9814 (A0) | Yes | Unusable; removed (D-20, D-148) | validator.py:12; firmware:755; b0084f2 | No column | CONFIRMED-DEFECT |
| DHT22 ambient (pin 6) | Yes | Broke clock; removed (D-155) | 46d0e4a 24 Oct 03:07; firmware:715-719 | TAMB all nan | CONFIRMED-DEFECT |
| Flow meter YF-S201 (pin 3 INT1) | Yes | Removed (D-95, 5 Sep) | 4acd8f4 5 Sep 14:49; validator.py:14 | No column | CONFIRMED-DEFECT |
| Dynamometer / torque | No | Never available | No channel in any firmware/data | N/A | CONFIRMED-DEFECT (critical) |

**Bottom line:** Of the seven items, six were present in the original design and subsequently removed/failed; one (dynamometer) was never available. The surviving measurement chain on 24 Oct 2026 is: PZEM electrical (V, I, P, PF, Hz), three MAX6675 thermocouples (T_fan, T_shaft, T_cable), one live MPU6050 axis-set (ax2/ay2/az2), and no ambient temperature, no sound, no flow, no RPM, no torque. Efficiency is not measurable.
