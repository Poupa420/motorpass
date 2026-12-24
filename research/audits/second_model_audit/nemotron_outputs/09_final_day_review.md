# N09 — Final-day run sheet safety & validity review (13 Dec 2026)

**Source documents audited:** `FINAL_DAY_2026-12-13/01_RUN_SHEET.md` (103 lines) and `02_RECORDING_SHEETS.md` (69 lines).
**Status:** Phase 1, mode A — blind audit. No prior Claude audit read. All claims re-derived from the run sheets, the app code, the raw nameplate/calibration records, and first principles.

---

## 1. What the run sheet proposes

| # | Task (as written) | Equipment | Time |
|---|---|---|---|
| 1 | Set up rig/laptop, both USB cables (Mega first, then PZEM), mains through RCD + MCB, E-stop in reach; record mains voltage | Rig, laptop, RCD/MCB lead | 20 min |
| 2 | **Hardware cut-off test:** `./tpqi.sh` → 1; smoke test, then kettle test with a 1.0 A nameplate kettle | Rig, kettle with water | 15 min |
| 3 | Record nameplate + inspection for all three motors; photograph terminal boxes | Motors, camera | 20 min |
| 4 | Standard test + sweep on #1, #2, #3 (uncoupled, no-load) | Rig, motors | 90 min |
| 5 | Repeat standard test + sweep on #1 (repeatability) | Rig | 30 min |
| 6 | MotorPass cards: new card for a finished rewound motor from the shelf; stick QR stickers on #1–#3 | Card system, stickers | 45 + 5 min |
| 7 | Photograph rig front/side/top with tape measure | Camera, tape | 5 min |

**Abandoned:** before/after rewind, new twin, RPM/tachometer, coast-down (no instrument).

---

## 2. Findings

### N09-F01 — Variac rating & isolation: SAFETY-NO-GO UNTIL VERIFIED (critical)

**Claim:** The shop variac (0–300 V AC, ≥ 2 A) is adequate for the voltage sweep on all three motors.

**Evidence:**
- `Capstone_Shopping_List.html:138`: "Variac (Tek fazlı ayarlı trafo, 0–300 V AC, ≥ 2 A)" — marked REPORT-CRITICAL. No make/model, no current rating beyond "≥ 2 A", no isolation stated.
- Nameplates (`~/Desktop/TPQI_Data/data/24102026#1-3/nameplate.json`): #1 GAMAK 1.5 kW 230 V **10 A**; #2 UNKNOWN 1.5 kW 230 V **10 A**; #3 KAILSEN 0.74 kW 230 V **4.6 A**.
- Project rules: current never above nameplate current; voltage never above measured mains.

**Independent check:** At 230 V, #1/#2 draw up to 10 A (2300 VA) at nameplate. A variac rated "≥ 2 A" ≈ ≥ 460 VA — roughly **one fifth** of the nameplate VA of #1/#2. The variac cannot deliver nameplate current for #1/#2. Moreover a variac is an **autotransformer**: there is no galvanic isolation between mains and the variac output, so the output is live relative to earth at all settings.

**Verdict:** CONFIRMED-DEFECT. The sweep task as written is **SAFETY-NO-GO UNTIL VERIFIED**: confirm variac make/model/current rating and isolation; restrict the sweep to a voltage/current below both the variac rating and the nameplate current; never run #1/#2 near nameplate current on the variac.

---

### N09-F02 — Clamp meter & insulation tester unspecified (major)

**Claim:** The recording sheets support a capacitor µF check and an insulation test.

**Evidence:**
- `02_RECORDING_SHEETS.md` Sheet B line 17: "capacitor label µF / clamp-measured µF" — no clamp make/model/accuracy class.
- `Capstone_Shopping_List.html:143`: "Capacitance meter / clamp meter with nF mode ... Already on site" — no model/accuracy.
- Project map / `Capstone_MASTER_PLAN_v2.md:35`: insulation tester recorded as "Meco-G, 1000 V" vs Master Plan "500 V megger loan (report) | optional | If available" — **contradiction** on voltage (1000 V vs 500 V) and on whether it is even available.

**Independent check:** No clamp meter make/model/accuracy class appears anywhere in `app/`, `config.py`, or the reports. The 24 Oct CT calibration (`ct_20261024_145428.json`) uses the clamp as the reference with only n=4 points, clamp ages 9–191 ms, PF 0.21–0.32, V 178–229 V — the clamp itself is unverified as a reference.

**Verdict:** CONFIRMED-DEFECT. Record clamp meter make/model/accuracy class and insulation tester make/model/test voltage **before** use. Capacitor check requires a specified discharge method (resistor, not a screwdriver) with the motor unplugged. Insulation test only with capacitors/electronics disconnected; resolve the 500 V vs 1000 V conflict for 230 V motors.

---

### N09-F03 — Kettle test scope overstated (major)

**Claim:** The kettle cut-off test (1.0 A nameplate kettle, ~1 s run then red SAFETY TRIP) is "first hardware proof of the cut-off" and gates all motor testing.

**Evidence:**
- `01_RUN_SHEET.md` task 2: "FAIL → no motor tests today"; `02_RECORDING_SHEETS.md` Sheet A line 15: "Kettle cut-off test: kettle ran ~1 s, then a red SAFETY TRIP yes/no".
- `app/safety_trip.py`: trip on `I > I_N` over `OVER_I_FRAMES` after `INRUSH_BLANK_S`; firmware watchdog (D-147) opens SSR after 5 s host silence — the backstop, not the kettle test.

**Independent check:** A 1 A **resistive** kettle validates only the SSR software trip path at ~1 A resistive load. It cannot validate: SSR fail-short (welded contacts), inductive motor inrush, temperature trip, sweep voltage/current trips, or response time under motor load. Response time is especially unproven: `safety_trip.py` notes the 200 ms PZEM frame averages inrush out.

**Verdict:** CONFIRMED-DEFECT. Relabel the kettle test as "SSR software trip path proof at 1 A resistive only". Add explicit scope limits: does **not** test SSR fail-short, inductive inrush, thermal trip, sweep trips, or response time. Motor tests require separate inductive-load validation or a documented residual-risk acceptance.

---

### N09-F04 — Sweep above measured mains / nameplate current risk (major)

**Claim:** Task 4 runs a standard test + sweep on all three motors uncoupled.

**Evidence:** Run sheet task 4 (no voltage ceiling stated). Project rules: voltage never above measured mains; current never above nameplate current; never a locked shaft.

**Independent check:** The sweep has no stated voltage ceiling, no current ceiling per motor, and no abort condition other than the safety trip. #1/#2 nameplate 10 A; #3 nameplate 4.6 A. Without per-motor ceilings the operator could exceed nameplate current or measured mains voltage.

**Verdict:** CONFIRMED-DEFECT. Add per-motor voltage ceiling (= measured mains at socket, re-read at lunch) and per-motor current ceiling (= nameplate current: 10 A / 10 A / 4.6 A). Abort on any approach to the ceiling, not only on trip.

---

### N09-F05 — Missing supervision & emergency detail (major)

**Claim:** Sheet A records "People present (who supervised energised work)".

**Evidence:** `02_RECORDING_SHEETS.md` Sheet A line 12. No name, no qualification, no E-stop drill, no "who can isolate" recorded.

**Independent check:** Energised work on 230 V mains with a variac (no isolation) and an SSR-switched motor requires a named, qualified supervisor and a documented isolation procedure. None is specified.

**Verdict:** CONFIRMED-DEFECT. Add: named supervisor (qualified), isolation point, E-stop drill, phone/emergency contact, and "who can cut mains" before any energised step.

---

### N09-F06 — MotorPass card for a "finished rewound motor from the shelf" is not a TPQI test (minor)

**Claim:** Task 6 creates a MotorPass card for a shelf motor as a "new card (standard test + sweep)".

**Evidence:** `01_RUN_SHEET.md` line 77. The owner's rules ban before/after rewind pairs; a shelf motor with no rewind record cannot be compared.

**Independent check:** MotorPass identity (permanent ID + QR + card file) does not require a rewind comparison. Creating a card is valid; claiming it is a "standard test + sweep" comparison is not supported.

**Verdict:** DISPUTED-CLAIM. Card creation is fine; do not present it as a before/after rewind comparison.

---

## 3. Required actions with times

### MUST DO (in this order)

| # | Action | Time | Gate |
|---|---|---|---|
| M1 | Confirm named qualified supervisor; record isolation point, E-stop drill, emergency contact on Sheet A | 10 min | Before any energised work |
| M2 | Verify variac make/model/current rating & isolation; set per-motor voltage ceiling = measured mains; per-motor current ceiling (#1 10 A, #2 10 A, #3 4.6 A); write on Sheet A | 15 min | Before task 4 sweep |
| M3 | Record clamp meter make/model/accuracy class and insulation tester make/model/test voltage on Sheet A; resolve 500 V vs 1000 V conflict | 10 min | Before Sheet B capacitor/insulation steps |
| M4 | Kettle test: run, record PASS/FAIL; **relabel as SSR software trip path at 1 A resistive only**; if FAIL → no motor tests, do only tasks 5 and 9 | 15 min | Before task 4 |
| M5 | Record nameplate + inspection for #1–#3; photograph terminal boxes (capacitors, centrifugal switch) with motors **unplugged** | 20 min | Before energising any motor |
| M6 | Standard test + sweep on #1, #2, #3 uncoupled, within per-motor ceilings; abort on ceiling approach | 90 min | After M2–M5 pass |
| M7 | Repeat standard test + sweep on #1 (within-day repeatability only) | 30 min | After M6 |
| M8 | MotorPass card for shelf motor (identity only, no rewind comparison); QR stickers on #1–#3 | 50 min | Anytime |
| M9 | Photograph rig front/side/top with tape measure | 5 min | End of day |

**Total MUST DO:** ≈ 3 h 25 min.

### IF TIME PERMITS (in this order)

- Re-read mains voltage at lunch (Sheet A).
- Second photograph set if lighting changes.
- Any additional within-day repeatability on #2/#3 (only if ceilings respected).

### DO NOT DO

- **Before/after rewind, new twin, searching for a motor to rewind** — banned by owner (run sheet line 83).
- **RPM / tachometer, coast-down as speed** — no instrument; EQ-47 not verifiable (run sheet line 84).
- **Locked-shaft test** — prohibited by project rules.
- **Voltage above measured mains** or **current above nameplate current** — prohibited by project rules.
- **Insulation test with capacitors/electronics connected** — risk of damage; voltage conflict unresolved.
- **Efficiency %** — prohibited by project rules.

### SAFETY-NO-GO UNTIL VERIFIED

1. Variac sweep (task 4) — until variac rating/isolation confirmed and per-motor ceilings set (N09-F01, N09-F04).
2. Insulation test — until insulation tester make/model/test voltage confirmed and capacitors/electronics disconnected (N09-F02).
3. Capacitor µF check — until clamp meter make/model/accuracy recorded and a resistor discharge method specified (N09-F02).
4. Any motor energisation — until named supervisor and isolation/E-stop drill recorded (N09-F05).

---

## 4. Recording-sheet corrections (02_RECORDING_SHEETS.md)

- Sheet A: add clamp meter make/model/accuracy; insulation tester make/model/test voltage; variac rating/isolation; named supervisor; isolation point; per-motor current ceilings.
- Sheet B: add "motor unplugged + capacitor discharged (resistor, method)" column; change "label µF / clamp µF" to include clamp accuracy; resolve insulation voltage (500 V vs 1000 V).
- Sheet A line 15: change "kettle ran ~1 s, then a red SAFETY TRIP" to "SSR software trip at 1 A resistive — PASS/FAIL; scope: resistive trip path only".

---

## 5. Bottom line

The day is **feasible and useful** for within-day repeatability and MotorPass identity, but the run sheet as written over-claims the kettle test, under-specifies the clamp/insulation equipment, and has no per-motor voltage/current ceilings for the sweep. The variac sweep is **SAFETY-NO-GO UNTIL VERIFIED** (rating + isolation). Adopt the MUST DO list above; treat the kettle test as a narrow resistive trip-path proof, not a motor-load cut-off validation.
