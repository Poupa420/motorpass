# F09 — Final workshop test review (13 Dec 2026): audit of run sheet v2 + recording sheets

**Source documents audited:**
- `FINAL_DAY_2026-12-13/01_RUN_SHEET_v2.md` (93 lines; supersedes v1)
- `FINAL_DAY_2026-12-13/02_RECORDING_SHEETS.md` (69 lines)
- `NVIDIA_INDEPENDENT_AUDIT_2026-12-12/nemotron_outputs/09_final_day_review.md` (v1 audit, reused)

**Standard of review:** PROJECT_CONTEXT §3 (equipment constraints: variac rating unknown, clamp meter class unknown, TES-1600 250/500/1000 V with 200 MΩ top at 500 V / 2000 MΩ top at 1000 V, rig only). Owner rules: single-phase only, uncoupled tests, voltage never above measured mains, current never above nameplate, no locked shaft, null not 0, no efficiency %, no new equipment, no money.

**Verdicts:** VERIFIED / PARTIALLY VERIFIED / UNVERIFIED / CONTRADICTED / IMPOSSIBLE TO ESTABLISH WITH AVAILABLE EVIDENCE. Safety: SAFETY-NO-GO where the safe configuration cannot be established.

---

## 1. What changed from v1 (and what did not)

| v1 item | v2 change | Still open? |
|---|---|---|
| Variac use assumed safe | Variac NO-GO until rating read | YES — rating still unknown (F09-F01) |
| No insulation-test procedure | Added (step 6, 1000 V) | YES — voltage/ranges not justified per motor (F09-F02, F09-F02b) |
| Kettle test presented as validation | Limits stated (trip-path proof only) | PARTIAL — still no current validation (F09-F05) |
| No capacitor discharge method | Required (step 0) | YES — method not specified (F09-F04) |
| Instrument models not recorded | Required | PARTIAL — label check not specified (F09-F08) |

**Overall:** v2 fixes the most obvious gaps but leaves multiple safety-critical items unresolved. The day should not proceed with energised work until F09-F01, F09-F04, and F09-F07 are closed.

---

## 2. Action-by-action audit

Each action below is taken from the v2 run sheet and recording sheets. For each: what it establishes, equipment, available evidence, safety prerequisites, what is recorded, scientific value, essential/optional, and NO-GO marking where the safe configuration cannot be established.

### Task 1 — Set up rig/laptop, both USB cables, mains through RCD + MCB, E-stop in reach; record mains voltage

| Element | Detail |
|---|---|
| What it establishes | Rig is powered, both USB links (Mega + PZEM) are live, RCD/MCB and E-stop are functional, baseline mains voltage recorded |
| Equipment | Rig, laptop, RCD/MCB lead, multimeter |
| Available evidence | Sheet A records mains voltage at arrival and lunch; no prior baseline exists for 13 Dec |
| Safety prerequisites | RCD/MCB lead must be present and tested; E-stop must be physically in reach and functional |
| What is recorded | Sheet A: mains voltage at two times; smoke test PASS/FAIL |
| Scientific value | Establishes the supply voltage against which all later "never above measured mains" checks are made |
| Essential/optional | ESSENTIAL |
| NO-GO | No — but do not proceed to energised motor steps if RCD/MCB or E-stop is missing |

### Task 2 — Hardware self-test (PZEM comms, thermocouples, accelerometer)

| Element | Detail |
|---|---|
| What it establishes | All acquisition channels respond before any motor is energised |
| Equipment | Rig, laptop |
| Available evidence | Firmware (N02 audit) confirms PZEM Modbus, MAX6675, MPU6050 read paths exist |
| Safety prerequisites | None (no energised motor) |
| What is recorded | Channel PASS/FAIL (suggest adding to Sheet A) |
| Scientific value | Prevents wasting motor run time on a dead channel |
| Essential/optional | ESSENTIAL |
| NO-GO | No |

### Task 3 — Smoke test (option 1): SSR-switched motor runs briefly at mains voltage

| Element | Detail |
|---|---|
| What it establishes | The motor runs, the SSR switches, no obvious fault (smoke, smell, breaker trip) at mains voltage |
| Equipment | Rig, motor #1-#3 (one at a time), multimeter for mains voltage |
| Available evidence | 24 Oct data shows all three motors ran uncoupled at mains; Sheet A has smoke test PASS/FAIL |
| Safety prerequisites | Motor UNCOUPLED, shaft free, supervisor present, E-stop functional, mains voltage recorded first |
| What is recorded | Sheet A: smoke test PASS/FAIL + notes |
| Scientific value | Confirms the rig-motor combination is functional before the formal sweep |
| Essential/optional | ESSENTIAL (gate for all later energised motor work) |
| NO-GO | Yes if supervisor absent, E-stop not functional, or motor coupled/locked |

### Task 4 — Kettle cut-off test (~1 s, then red SAFETY TRIP) + START-refused-while-tripped + reset clears it

| Element | Detail |
|---|---|
| What it establishes | The software trip can cut the SSR (trip-path functional check ONLY). Does NOT validate PZEM current, clamp meter, or any measurement |
| Equipment | Kettle (~1 A resistive), SSR, rig |
| Available evidence | Sheet A lines 15-16 record yes/no; no current value, no tolerance, no comparison to PZEM |
| Safety prerequisites | Kettle unplugged before touching; supervisor present |
| What is recorded | Sheet A: kettle ran ~1 s then trip (yes/no); START refused while tripped (yes/no); reset cleared it (yes/no) |
| Scientific value | LOW — validates the trip circuit only, not measurement accuracy |
| Essential/optional | ESSENTIAL as a safety gate; OPTIONAL as measurement evidence (it is none) |
| NO-GO | No |

**Finding F09-F05 (CONFIRMED-DEFECT):** The kettle test is relabelled as trip-path proof only. It must not be presented as current or power validation.

### Task 4 (continued) — Clamp meter comparison of PZEM current

| Element | Detail |
|---|---|
| What it establishes | Whether PZEM current reading agrees with an independent current reading |
| Equipment | Clamp meter (model/class unknown), PZEM |
| Available evidence | PROJECT_CONTEXT §3: clamp meter model and accuracy class NOT recorded; not an independent real-power reference |
| Safety prerequisites | Motor energised at mains; supervisor present; current below nameplate |
| What is recorded | Clamp meter reading vs PZEM reading (suggest adding to Sheet C) |
| Scientific value | PARTIAL — validates current scaling only, not active power P or PF |
| Essential/optional | ESSENTIAL if any current-based conclusion is drawn |
| NO-GO | Yes if clamp meter model/class unknown — mark comparison UNVERIFIABLE |

**Finding F09-F03 (CONFIRMED-DEFECT):** Specify clamp meter model, accuracy class, and comparison tolerance (e.g. ±5% of reading). State explicitly this validates current only, not P or PF.

### Task 5 — Motor nameplate + inspection record (capacitor, winding resistance, insulation history)

| Element | Detail |
|---|---|
| What it establishes | Motor identity, nameplate current/voltage, capacitor value, winding resistance, prior insulation values (24 Oct) |
| Equipment | Multimeter, motor nameplate, 24 Oct session logs |
| Available evidence | 24 Oct: #1 GAMAK 1.5 kW/10 A/230 V, cap 40 µF nameplate/37.7 µF measured; #2 UNKNOWN 1.5 kW/10 A/230 V, cap 50/45.4 µF; #3 KAILSEN 0.74 kW/4.6 A/230 V, cap 20/13.7 µF. Winding R: #1 2.200 Ω, #2 2.300 Ω, #3 5.100 Ω. Insulation: #1 ≥2000 MΩ (over-range), #2 ≥2000 MΩ (over-range), #3 363 MΩ (1 min)/556 MΩ (3 min) |
| Safety prerequisites | Motor disconnected, capacitor discharged (F09-F04) before touching terminals |
| What is recorded | Sheet C: nameplate values, cap, R, prior insulation |
| Scientific value | Provides the ceiling (nameplate current) for the sweep and the baseline for insulation comparison |
| Essential/optional | ESSENTIAL |
| NO-GO | Yes if capacitor not discharged before resistance/insulation measurement |

### Step 0 — Capacitor discharge method (required but not specified)

| Element | Detail |
|---|---|
| What it establishes | Capacitor is safe to touch before insulation/resistance work |
| Equipment | Insulated discharge resistor, multimeter (DC + AC) |
| Available evidence | None — no method, resistor value, or time specified anywhere in v2 or recording sheets |
| Safety prerequisites | Motor disconnected from rig; capacitor discharged; 0 V confirmed on DC and AC ranges |
| What is recorded | (Nothing currently — add discharge time and confirmed voltage to Sheet B/C) |
| Scientific value | Enables safe insulation and resistance measurement |
| Essential/optional | ESSENTIAL |
| NO-GO | YES — no discharge method specified; do not touch capacitor terminals until one is defined |

**Finding F09-F04 (SAFETY-NO-GO):** Define the discharge method: insulated resistor across terminals, wait ≥5 time constants, confirm 0 V on multimeter DC and AC ranges before touching. Record discharge time and confirmed voltage.

### Task 6 — Set variac to each motor's 24 Oct voltage (229/223/226 V)

| Element | Detail |
|---|---|
| What it establishes | Reproduces the 24 Oct supply voltage for each motor |
| Equipment | Variac (rating unknown), motor, rig |
| Available evidence | 24 Oct raw data: #1 median V ≈ 229 V, #2 ≈ 223 V, #3 ≈ 226 V (verified from 20261024.csv) |
| Safety prerequisites | Variac nameplate current rating read and photographed (≥ 12 A required per v2 line 90); motor current never above nameplate; supervisor present |
| What is recorded | Variac setting per motor |
| Scientific value | Enables direct comparison with 24 Oct data (same voltage) |
| Essential/optional | ESSENTIAL for between-day comparison |
| NO-GO | YES — variac rating unknown; motor #1 draws ~8.95 A at 229 V and ~10.27 A at 235 V (verified). Undersized autotransformer can overheat; no galvanic isolation; output can exceed mains |

**Finding F09-F01 (SAFETY-NO-GO):** Do not use the variac with any motor until its nameplate current rating is read, photographed, and confirmed ≥ 12 A. If unreadable, all variac steps are NO-GO.

### Task 7 — No-load run at each motor's 24 Oct voltage; record V, I, P, PF, T1/T2/T3

| Element | Detail |
|---|---|
| What it establishes | Repeatability of electrical input and temperature vs 24 Oct at the same voltage |
| Equipment | Rig, PZEM, 3 × MAX6675 thermocouples |
| Available evidence | 24 Oct data provides the baseline for each motor at its recorded voltage |
| Safety prerequisites | Variac NO-GO cleared (F09-F01); current below nameplate; motor uncoupled; voltage never above measured mains |
| What is recorded | Sheet C: V, I, P, PF, temperatures per motor |
| Scientific value | MEDIUM — between-day repeatability of input power and temperature; n=3 motors, 1 day only |
| Essential/optional | ESSENTIAL (core comparison with 24 Oct) |
| NO-GO | Yes if variac rating not confirmed or current would exceed nameplate |

**Finding F09-F06 (CONFIRMED-DEFECT):** Add a hard current ceiling: stop sweep if current exceeds nameplate current (motor #1/#2: 10 A; motor #3: 4.6 A). Motor #1 reaches ~10.3 A at 235 V — at its nameplate limit.

### Task 8 — Voltage sweep (variac steps) per motor

| Element | Detail |
|---|---|
| What it establishes | V-I curve shape per motor (nonlinearity, exponent) |
| Equipment | Variac, rig, PZEM |
| Available evidence | 24 Oct motor #1 V-I: 230 V → 8.95 A, 235 V → 10.27 A (verified); nonlinear, not saturation |
| Safety prerequisites | Variac NO-GO cleared; current ceiling per motor; voltage never above measured mains; motor uncoupled |
| What is recorded | V, I, P, PF at each step |
| Scientific value | MEDIUM — characterises V-I behaviour; no efficiency, no mechanical output |
| Essential/optional | OPTIONAL (nice-to-have; lower priority than task 7) |
| NO-GO | Yes if variac rating not confirmed or current ceiling missing |

### Task 9 — Insulation resistance test (1000 V proposed)

| Element | Detail |
|---|---|
| What it establishes | Winding insulation resistance vs 24 Oct baseline |
| Equipment | TES-1600 (or Meco-G — label must be checked), motor disconnected from rig, multimeter for 0 V confirmation |
| Available evidence | PROJECT_CONTEXT §3: TES-1600 — 250/500/1000 V; 200 MΩ top at 250/500 V; 0–2000 MΩ at 1000 V; max display 1999; accuracy "5%+5" on 1000–2000 MΩ range. 24 Oct: #1 ≥2000 MΩ (over-range), #2 ≥2000 MΩ (over-range), #3 363 MΩ (1 min)/556 MΩ (3 min). Discrepancy: earlier records call it "Meco-G" — unresolved |
| Safety prerequisites | Motor disconnected from rig; capacitor discharged (F09-F04); 0 V confirmed; tester model/voltage confirmed; supervisor present |
| What is recorded | Sheet B: test voltage, R@1min, R@10min (or over-range) |
| Scientific value | LOW-MEDIUM — detects gross insulation degradation; 1000 V not justified by any cited standard for 230 V class motors |
| Essential/optional | OPTIONAL (insulation already known intact from 24 Oct) |
| NO-GO | Yes if motor not disconnected, capacitor not discharged, or tester label not checked |

**Finding F09-F02 (CONFIRMED-DEFECT):** Motors #1 and #2 already read ≥2000 MΩ (meter max) at 24 Oct — no voltage adds information. Motor #3 reads 363-556 MΩ, which exceeds the 500 V range's 200 MΩ top, so 1000 V IS needed for #3 only. Do not cite 1000 V as a standard requirement; record actual voltage used; record over-range as "≥ meter limit", never as a finite value.

**Finding F09-F08 (CONFIRMED-DEFECT):** Check the insulation tester label before use (TES-1600 vs Meco-G discrepancy). If not TES-1600, do not assume its ranges/accuracy.

### Task 10 — MotorPass card update + QR sticker + report

| Element | Detail |
|---|---|
| What it establishes | Updates each motor's identity card with 13 Dec data |
| Equipment | Laptop, MotorPass software, QR stickers (printed) |
| Available evidence | Card IDs: #1 TPQI-HQ7B8-XEVDK-7, #2 TPQI-0CBNE-8HN24-E, #3 TPQI-X3WZE-849CN-Q |
| Safety prerequisites | None (no energised work) |
| What is recorded | Updated card JSON, PDF report |
| Scientific value | LOW — administrative; no new physical measurement |
| Essential/optional | OPTIONAL |
| NO-GO | No |

---

## 3. Recording-sheet audit (02_RECORDING_SHEETS.md)

| Sheet | Field | Adequate? | Gap |
|---|---|---|---|
| A | People present / supervisor | NO | Blank field; no name, qualification, isolation point, E-stop drill, emergency contact (F09-F07) |
| A | Mains voltage | PARTIAL | Two times + lunch re-read; good, but no RCD/MCB/E-stop check |
| A | Smoke test | YES | PASS/FAIL + notes |
| A | Kettle test | PARTIAL | yes/no only; no current, no tolerance; relabel as trip-path only (F09-F05) |
| A | Meter phase check | UNCLEAR | "Meter phase…" — field cut off; phase check relevance to single-phase PZEM unclear |
| B | Insulation test voltage | PARTIAL | "1000 V: ___ MΩ" — no provision for 500 V or per-motor voltage; over-range not accommodated |
| B | Capacitor discharge | NO | No discharge-confirmation field (F09-F04) |
| C | Variac setting | PARTIAL | No field for variac nameplate rating confirmation |
| C | Current ceiling | NO | No nameplate current or ceiling recorded (F09-F06) |
| C | Voltage vs mains | NO | No field confirming voltage never above measured mains |

---

## 4. Smallest set of useful physical activities

**Priority 1 (do these, in order):**
1. Sheet A completion: named supervisor, isolation point, E-stop drill, emergency contact (F09-F07) — BEFORE any energised work
2. Capacitor discharge method defined and recorded (F09-F04) — BEFORE touching capacitors
3. Variac nameplate read + photographed, ≥ 12 A confirmed (F09-F01) — BEFORE any variac use
4. Clamp meter model/class recorded + tolerance specified (F09-F03)
5. Insulation tester label checked (TES-1600 vs Meco-G) (F09-F08)
6. Smoke test (task 3) — gate for all motor work
7. Task 7 no-load runs at 24 Oct voltages with current ceiling (F09-F06)

**Priority 2 (if time permits):**
8. Task 8 voltage sweep (only if variac cleared and current ceiling in place)
9. Insulation test: 1000 V for motor #3 only; "≥ 2000 MΩ (meter limit)" for #1 and #2 (F09-F02/F09-F02b)
10. Kettle test (trip-path check only, relabelled) (F09-F05)

**Do not do:** before/after rewind, twin motor, RPM, loaded/pump-coupled/locked-rotor runs, rev C station building, any step the supervisor does not approve.

---

## 5. Findings register

| ID | Severity | Verdict | Summary |
|---|---|---|---|
| F09-F01 | critical | SAFETY-NO-GO | Variac rating unknown; motor #1 draws ~8.95 A at 229 V, ~10.27 A at 235 V |
| F09-F02 | major | CONFIRMED-DEFECT | 1000 V insulation test not justified for #1/#2 (≥2000 MΩ already); 500 V tops at 200 MΩ |
| F09-F02b | major | CONFIRMED-DEFECT | Motor #3 needs 1000 V (363-556 MΩ > 200 MΩ 500 V limit); #1/#2 record "≥ meter limit" |
| F09-F03 | major | CONFIRMED-DEFECT | Clamp meter class unknown; validates current only, not P or PF |
| F09-F04 | critical | SAFETY-NO-GO | No capacitor discharge method specified |
| F09-F05 | minor | CONFIRMED-DEFECT | Kettle test = trip-path proof only, not measurement validation |
| F09-F06 | major | CONFIRMED-DEFECT | No per-motor current ceiling in sweep; motor #1 at nameplate limit at 235 V |
| F09-F07 | major | CONFIRMED-DEFECT | No named supervisor, isolation point, E-stop drill, emergency contact |
| F09-F08 | major | CONFIRMED-DEFECT | Insulation tester label not checked (TES-1600 vs Meco-G discrepancy) |

---

## 6. Go/No-Go summary for 13 Dec

**GO (no energised motor work needed):** Task 1 setup, task 2 self-test, task 10 MotorPass admin.

**CONDITIONAL GO (after F09-F01, F09-F04, F09-F07 closed):** Task 3 smoke test, task 4 kettle trip-path check, task 4 clamp comparison, task 5 nameplate/inspection, task 7 no-load runs at 24 Oct voltages.

**NO-GO (until resolved):** Any variac use (F09-F01), touching capacitors (F09-F04), insulation test without label check (F09-F08), any energised step without named supervisor (F09-F07).

**Scientific value of the day:** Between-day repeatability of electrical input (V, I, P, PF) and temperature for n=3 motors at the same voltages as 24 Oct. No efficiency, no mechanical output, no rewind-quality conclusion. This is the honest maximum the equipment allows.

---

**Independent checks performed:**
- Raw data `20261024.csv` re-derived: motor #1 median V ≈ 229 V, I ≈ 8.95 A at 230 V; I ≈ 10.27 A at 235 V (calibration a=1.0287, b=-0.0607, N=9)
- Session logs confirm 24 Oct insulation values: #1 ≥2000 MΩ, #2 ≥2000 MΩ, #3 363/556 MΩ
- Nameplates: #1 10 A, #2 10 A, #3 4.6 A (all 230 V)
