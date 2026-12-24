# 11 — Unresolved Limitations

**Task:** F11 (phase 2, mode AB)  
**Auditor:** Nemotron (independent)  
**Deliverable:** `FULL_INDEPENDENT_ENGINEERING_AUDIT/11_unresolved_limitations.md`  
**Status:** COMPLETE  
**Date:** 2026-12-12

---

## Purpose

This document lists **everything that cannot be established with the available equipment and data**, and why; and **what (if anything) the 13 Dec 2026 tests can close**. Every claim is labelled with its evidence status: VERIFIED / PARTIALLY VERIFIED / UNVERIFIED / CONTRADICTED / IMPOSSIBLE TO ESTABLISH WITH AVAILABLE EVIDENCE.

All structural facts below were independently verified from primary raw data (`~/Desktop/TPQI_Data/raw/20261024*.csv`, `data/24102026#1..#3/*`) using my own Python (no project modules imported), not from Claude's reports.

---

## 1. Headline: the project cannot support its original aim

The original research aim was "a comprehensive test station able to compare motor behaviour and **rewind quality (efficiency before/after rewinding)**". That aim is **IMPOSSIBLE TO ESTABLISH WITH AVAILABLE EVIDENCE** because:

- No dynamometer or torque sensor exists → mechanical output power cannot be measured → **efficiency cannot be computed** (verified from equipment list and raw CSV: no torque/RPM columns).
- No before/after rewind experiment was possible (owner constraint; zero budget) → **rewind quality / loss floor / rewind equivalence cannot be judged** (verified from all 3 `summary.json` tpqi_v2 blocks: verdict `NOT ASSESSABLE`).
- n = 3 motors, single day (24 Oct 2026), single operator → **no between-day, between-operator, or between-rewind inference** is supported.

The rig can only measure **electrical input and temperature at fixed points** on uncoupled motors. Anything beyond that is unsupported.

---

## 2. Summary table of unresolved limitations

| # | Limitation | Domain | Cannot establish | Evidence status | Can 13 Dec close? |
|---|---|---|---|---|---|
| LIM-01 | Motor efficiency % | Electrical/energy | η for any motor | CONTRADICTED | No (no torque) |
| LIM-02 | Rewind quality / loss floor / equivalence | Rewind | before/after rewind judgement | CONTRADICTED | No (no pre-rewind data) |
| LIM-03 | Shaft speed, slip, F&W losses | Mechanical | rpm, slip, windage/friction | CONTRADICTED | No (no tachometer) |
| LIM-04 | Two-axis 100 Hz vibration / bearing diagnosis | Vibration | bearing defect frequencies | CONFIRMED-DEFECT | Partially (speed still missing) |
| LIM-05 | Generalizability across motors/rewinds | Statistical | population-level claims | CONFIRMED-DEFECT | Partially (n still = 3) |
| LIM-06 | Instrument traceability | Instrumentation | PZEM/clamp accuracy to reference | CONFIRMED-DEFECT | No (no reference meter) |
| LIM-07 | Thermal resistance / loss split | Thermal | R_th, winding temp, loss breakdown | CONFIRMED-DEFECT | No (no winding sensor) |
| LIM-08 | Standards compliance (efficiency) | Standards | IEC 60034-2-1 / 30-2 conformance | CONTRADICTED | No (no dynamometer) |
| LIM-09 | Unmeasured values integrity | Data | null-with-reason vs 0 substitution | PARTIALLY VERIFIED | No |

---

## 3. Detailed limitations by domain

### LIM-01 — Motor efficiency % (CRITICAL)

**Cannot establish:** efficiency for any of the 3 motors.

**Why:** efficiency = mechanical output / electrical input. Electrical input is measured (PZEM), but mechanical output requires torque × speed. The rig has **no dynamometer, no torque sensor, no tachometer**. The raw slow stream has no torque/RPM columns (verified: `20261024.csv` columns are `V, I_pzem, P, PF, HZ, T_fan, T_shaft, T_cable, TAMB,...`; RPM/TAMB/SOUND/FLOW/V_INA/I_INA are dead fields). All 3 `summary.json` tpqi_v2 blocks return verdict `NOT ASSESSABLE` with reason "no shaft-speed measurement".

**Evidence:** raw CSV columns; session_log #1 speed gate `NOT_ASSESSED` ("no tachometer on this rig, D-201"); summary.json #1–#3.

**Status:** CONTRADICTED (any η% claim is contradicted by the data).

**13 Dec:** Cannot close — no torque/speed instrument is being added (zero money, no new hardware).

---

### LIM-02 — Rewind quality / loss floor / equivalence (CRITICAL)

**Cannot establish:** whether a rewind was good or bad, any "loss floor", or rewind equivalence.

**Why:** rewind quality is judged against the **original winding of the same unit** (AR100-2025 §3.2, per summary.json). No pre-rewind test of any of these 3 units exists, no new unit of the same model was tested, and no OEM loss data is available. Generic per-kW tables vary ≥ 30 % between makers and cannot resolve a rewind defect (R8). No before/after rewind experiment is possible (owner constraint).

**Evidence:** summary.json tpqi_v2 all 3 motors: verdict `NOT ASSESSABLE`, reason "No motor-specific reference...".

**Status:** CONTRADICTED (loss-floor / rewind-equivalence claims contradicted).

**13 Dec:** Cannot close — requires pre-rewind data that does not exist and cannot be created (no motor to rewind, zero budget).

---

### LIM-03 — Shaft speed, slip, F&W losses (CRITICAL)

**Cannot establish:** shaft speed, slip, or windage/friction losses.

**Why:** no tachometer exists on the rig. The slow-stream RPM field is dead (all NaN). session_log #1 explicitly records speed gate `NOT_ASSESSED` ("no shaft-speed measurement (no tachometer on this rig, D-201)"). Without speed, slip and F&W losses are unmeasurable.

**Evidence:** session_log #1; raw CSV (RPM dead field); summary.json speed gate.

**Status:** CONTRADICTED.

**13 Dec:** Cannot close — no tachometer is planned (zero money, no new hardware).

---

### LIM-04 — Two-axis 100 Hz vibration / bearing diagnosis (MAJOR)

**Cannot establish:** bearing defect frequencies or two-axis vibration at 100 Hz.

**Why:** raw `20261024_vib.csv` shows 3 of 6 channels identically zero (ax1=ay1=az1=0 — dead channels); only one MPU6050 axis triplet (ax2/ay2/az2) is live. Sampling is fs≈98.76 Hz (not 100 Hz) with timestamp gaps up to 0.186 s. There is **no speed reference** to map vibration peaks to bearing defect frequencies (BPFO/BPFI require shaft speed). The "folded 100 Hz line" claim in features.json cannot be derived from the data as recorded (N06 finding, CONFIRMED-DEFECT).

**Evidence:** raw vibration CSV (computed fs = 98.76 Hz; 3 zero channels); N06 report finding on folded-100-Hz claim.

**Status:** CONFIRMED-DEFECT.

**13 Dec:** Partially — more vibration data can be collected, but **without a speed reference bearing diagnosis remains impossible**. The single-axis ~99 Hz stream can be repeated for repeatability, not diagnosis.

---

### LIM-05 — Generalizability across motors / rewinds (MAJOR)

**Cannot establish:** population-level or between-rewind conclusions.

**Why:** n = 3 motors, single day (24 Oct 2026), single operator. The 3 motors are different (1.5 kW 2-pole GAMAK; 1.5 kW 4-pole UNKNOWN; 0.74 kW 2-pole KAILSEN) with different nameplates, capacitors, and wire gauges. No between-day data exists (no December raw files; no Dec session folders). Within-motor repeatability (~5–6 W/kW) is demonstrated but between-motor variation (~83 W/kW) dwarfs it, so no cross-motor inference is supported.

**Evidence:** nameplate.json #1–#3 (different ratings); session logs span only 2026-10-24; no `202612*` raw files.

**Status:** CONFIRMED-DEFECT.

**13 Dec:** Partially — a second day adds between-day points but n remains tiny (3 motors × 2 days); still not a comparative study.

---

### LIM-06 — Instrument traceability (MAJOR)

**Cannot establish:** that PZEM / clamp-meter readings are traceable to a reference standard.

**Why:** PZEM-004T accuracy class is not documented in the project. Clamp meter model and accuracy class are not recorded. The initial calibration (N=8 turns) was wrong — the actual loop is 9 turns — and session_log #1 line 4 records that calibration "predates D-116 and belongs to the old (burned-out) unit" and was REFUSED. No independent real-power reference (no power analyser, no reference meter) exists.

**Evidence:** session_log #1 line 4; raw data; equipment constraints (clamp meter accuracy class not recorded).

**Status:** CONFIRMED-DEFECT.

**13 Dec:** Cannot close — no reference meter is being added.

---

### LIM-07 — Thermal resistance / loss split (MAJOR)

**Cannot establish:** thermal resistance, winding temperature, or loss breakdown.

**Why:** only 3 thermocouples at fixed locations (fan/shaft/cable); TAMB field is 0 % populated (dead). No winding temperature sensor. No load/speed/torque → loss split and thermal resistance are unmeasurable. THRM01/THRC01 confirmed.

**Evidence:** raw CSV (TAMB all NaN); thermocouple locations fixed at fan/shaft/cable.

**Status:** CONFIRMED-DEFECT.

**13 Dec:** Cannot close — no winding sensor, no torque/speed for loss split.

---

### LIM-08 — Standards compliance (MAJOR)

**Cannot establish:** compliance with IEC 60034-2-1 (efficiency) or IEC 60034-30-2 (efficiency classes).

**Why:** IEC 60034-2-1 requires a dynamometer/torque measurement — not available. IEC 60034-30-2 is not applicable to fixed-speed single-phase motors (F07: CONTRADICTED). IEEE 43 is used only for the insulation spot-check (IR ≥ 5 MΩ), which is valid. Full standard texts are largely inaccessible (F07: PARTIALLY VERIFIED / UNVERIFIABLE).

**Evidence:** F07 source/standard verification; equipment constraints (no torque).

**Status:** CONTRADICTED for efficiency standards; VERIFIED only for the IEEE 43 insulation spot-check.

**13 Dec:** Cannot close — no dynamometer.

---

### LIM-09 — Unmeasured values integrity (PARTIAL)

**Cannot fully establish:** that every unmeasured value is stored as `null` with a reason, never 0.

**Why:** the rule exists but raw data shows age fields recorded as `-1` (e.g. `V_age_ms = -1`) rather than null, and some fields are silently NaN. The `null`-with-reason rule is partially implemented but not uniformly enforced across all streams.

**Evidence:** raw CSV age columns = -1; slow-stream NaN fields.

**Status:** PARTIALLY VERIFIED.

**13 Dec:** Cannot close — requires software change (out of scope for a test day).

---

## 4. What the 13 Dec 2026 tests can and cannot close

The 13 Dec run sheet (v2) is a **planned** final workshop day. As of this audit, **no December raw data exists** (no `202612*` files, no December session folders), so nothing from 13 Dec has been established.

| Can 13 Dec close? | Limitation | Reason |
|---|---|---|
| **No** | LIM-01 efficiency | No torque/speed instrument |
| **No** | LIM-02 rewind quality | No pre-rewind data; no motor to rewind |
| **No** | LIM-03 shaft speed | No tachometer |
| **No** | LIM-06 traceability | No reference meter |
| **No** | LIM-07 thermal resistance | No winding sensor; no torque |
| **No** | LIM-08 efficiency standards | No dynamometer |
| **Partially** | LIM-04 vibration | More data possible, but no speed reference → no bearing diagnosis |
| **Partially** | LIM-05 generalizability | Second day adds points but n remains = 3 motors |
| **No** | LIM-09 null integrity | Software change, not a test-day action |

**Bottom line:** the 13 Dec tests can add **repeatability** (same motors, second day) but cannot close any of the critical limitations (efficiency, rewind quality, speed, traceability, thermal resistance, standards compliance). They cannot transform the project into a rewind-quality or efficiency study.

---

## 5. What remains supportable (the honest scope)

Given the limitations above, the only defensible claims are:

1. **Electrical input power, voltage, current, PF, frequency** measured by the PZEM on 3 uncoupled motors, uncoupled, at measured mains voltage (within nameplate current).
2. **Insulation resistance** spot-check (IR ≥ 5 MΩ per IEEE 43 Table 3) — the one standards-referenced check that is valid.
3. **Temperature readings** at fan/shaft/cable locations (raw readings only, no thermal resistance).
4. **Single-axis vibration** at ~99 Hz (raw readings only, no bearing diagnosis).
5. **MotorPass identity cards / QR / PDF reports** as a record-keeping product (data integrity of the card hash chain verified independently).
6. **Low-cost multi-sensor screening platform** demonstrated as a procedure and repeatability study (n = 3, within-motor only), explicitly excluding efficiency and diagnosis claims.

Anything beyond this list is **unsupported** and should be withdrawn or relabelled as a proposal/hypothesis.

---

## 6. Evidence register

- **E084** — Structural limitations verified: n=3 motors, single day, all summary.json verdicts NOT ASSESSABLE, TAMB/RPM dead fields. Files: `data/24102026#1..#3/session_log.txt`, `nameplate.json`, `summary.json`; raw `20261024.csv`, `20261024_vib.csv`.
- **E085** — Vibration: single live axis, fs≈98.76 Hz, 3 zero channels, gaps up to 0.186 s. File: `raw/20261024_vib.csv`.

Related prior findings: F11-LIM01…LIM-09 (logged); F03, F04b, F04c, F05a–F05d, F06, F07, F08, F09, F10, N06, N09.

---

**End of deliverable 11.** All limitations are evidenced from primary raw data; none rely on Claude's narrative as proof.