> **Updated 2026-12-18 (D-250), shop day 13 Dec 2026:** megger used = **TES-1600 insulation tester at 1000 V** (earlier tests: Meco-G); clamp = **UNI-T UT203+**; variac = shop unit, **no brand/nameplate**, good condition, sensitive knob, operator states max 238 V (PZEM once read 243.1 V), video taken; qualified supervisor **[on-site supervisor]** (discharged capacitors, safety checks). Sweep ceiling = the wall multimeter reading (D-248). Probes moved on 13 Dec: CS7 → terminal/cable exit, CS9 → fan exit (D-250, handled in app/thermal_probes.py). Record: `TPQI_Data/raw/20261213_shopday_record.json`.

> **Updated 2026-11-18 (D-220)** for R12 (hard limits) and the energy-loss attribution: the variac sweep is ALIVE; locked rotor, equivalent circuit, pump-coupled run, Sub-B efficiency and the speed gate are DEAD and purged (D-208). An automatic latching SSR cut-off exists (D-209).

# EQUIPMENT TRUTH TABLE — 2026-11-14 (equipment freeze)

**Rule (user, 2026-11-14):** nothing can be bought. Every test step, deviation and
equation that needs equipment not on this list is DEAD, or is ADAPTED to what exists.

**Source of the list.** The file named as authoritative
(`project_context/project_Capstone_purchased_items.md`) does not exist in the
repository or anywhere under the home directory (searched 2026-11-14). The list
below is assembled from: the user's 2026-11-14 instruction; the 2026-11-07
handoff plan (`TPQI_V2_1_PLAN_2026-11-07.md`, "the equipment is the rig, a clamp
meter, the megger (fixed at 1000 V) and a variac"); `Capstone_Shopping_List.html`
(2026-06-11); the per-motor records of 2026-10-24; and the deviations that removed
hardware (D-16, D-17, D-77/78, D-95, D-148, D-155). If the purchased-items file
turns up, reconcile this table against it first.

## 1. What exists

| Item | Evidence it exists and works | Used by |
|---|---|---|
| Arduino Mega 2560, firmware D181 | 2026-10-24 session, `hardware_smoke_test.py` | everything on the rig |
| 3 × MAX6675 K-type probes (T_fan, T_shaft, T_cable) | at rest 2026-10-24: spread ≤ 2.25 °C over 19.8 min (bundle panel C) | heating, R(T), loss split, ambient (D-155) |
| 1 × MPU6050 (GY-521) on Support-A | motor-off floor 1.6 mg (95 %), running median 81 mg (panel D) | vibration index (EQ-36), Sub-D ratio (EQ-13), burst FFT |
| PZEM-004T V3.0, 100 A CT, 9 turns, own USB cable (D-156) | 4 clamp points (saved in two files), fit residual ≤ 0.44 % (panel A) | V, I, P, PF, no-load loss |
| Clamp meter (A; nF mode) | calibration 2026-10-24; run-cap µF in every nameplate.json | CT calibration (D-05/D-116), capacitor check |
| Multimeter, DT-830 class (0.1 Ω display) | R_meas 2.2 / 2.3 / 5.1 Ω recorded with probe temperatures (D-154) | cold R, EQ-01/EQ-39 |
| Meco-G insulation tester, **fixed at 1000 V** (D-10 purchased 2026-07-09; D-25) | IR readings on all three motors (≥ 2000 MΩ, 363 MΩ) | megger 1 + 3 min gate (D-177), v2 insulation gate |
| Variac 0–300 V, ≥ 2 A (PARTNER-WORKSHOP) | listed in the plan and the shopping list; not yet used in a recorded test | **ALIVE (D-210)**: variac no-load sweep, ceiling = min(measured mains, V_rated), 10 V steps to the PZEM floor 80 V, ≥ 20 s hold, auto-trip — EQ-41/EQ-42 |
| Phone SPL app (D-20) | `sound_ratio` in every installation_test.json | Sub-D sound ratio (EQ-37) |
| Vernier caliper | `wire_gauge_mm` in nameplate.json (#1, #2) | wire-diameter covariate only (EQ-02 needs turns + mean length, never recorded) |
| SSR-25DA + heatsink, RCD 30 mA, MCB 16 A, latching E-stop | mandatory safety items, in use since 2026-07 | energising, D-08 caps |
| Known-wattage lamp / heater | shopping list §4 | PZEM power cross-check (not done; panel A uses the clamp instead) |
| Pump bench with pressure gauge, off the rig (D-178) | `pump_condition.json` step "Pump bar + A" | **DEAD (D-208, R12: every test runs uncoupled)** |

## 2. What does NOT exist (and never will this semester)

| Item | Where it was assumed | Consequence |
|---|---|---|
| Handheld tachometer | D-24, D-188 step 8, v2 speed gate, validation plan week 1 | **D-201**: protocol step removed; **D-208**: v2 speed gate deleted; shaft frequency for the burst FFT from the nameplate |
| Dynamometer / load bench (incl. the pump used as a dynamometer, Sub-B) | report §8, D-01, D-11 | **DEAD (R12)**: no efficiency % anywhere; losses are reported as a LOWER BOUND (D-210/D-219); Sub-B RETIRED (D-208) |
| Hall RPM sensor | removed D-78 | as above |
| MAX9814 microphone, DHT22, YF-S201 flow meter, INA226 R-test, DS3231 RTC, second MPU | removed D-148, D-155, D-95, D-77/78, D-16, D-17 | none: code already removed |
| 4-wire DC resistance (battery + shunt, or milliohm meter) | validation plan week 1 (`TPQI_VALIDATION §7`) | resistance resolution stays 0.1 Ω (≈ 4.5 % of 2.2 Ω); a 25 % wire-area cut alone stays INCONCLUSIVE (D-199) |
| 50 W power resistors 0.1–1 Ω | plan week 3 (seeded fault A) | ADAPTED and BUILT (D-215): a measured length of the shop's own winding wire in series with the main winding |
| Spare bearing, grease, capacitor set | plan week 5 | shop consumables; not confirmed — treat as UNCONFIRMED, not planned |
| New twin units from supplier stock | plan weeks 6–8 | zero cost but depends on the supplier — UNCONFIRMED |

## 3. Test steps

| Step (`app/protocol.py`) | Equipment | Status |
|---|---|---|
| nameplate, inspection, expert blind grade | none | ALIVE |
| cold winding resistance | multimeter + probes (D-154) | ALIVE (0.1 Ω resolution limit stated) |
| cold-start PF | PZEM | ALIVE |
| megger 1 + 3 min | Meco-G 1000 V | ALIVE (1000 V vs AR100 Table 4-1 500 V: documented, D-25; gate unchanged) |
| no-load run | rig | ALIVE |
| **tachometer RPM** | tachometer | **DEAD → removed (D-201)** |
| operational run | rig | ALIVE |
| cycling 3× | rig | ALIVE |
| Sub-D bolted / finger-tight | MPU + phone SPL | ALIVE |
| pump bar + A | pump bench, off rig | DEAD (D-208, R12 uncoupled only) |
| **variac no-load sweep** (`noload_sweep`, new motors from 2026-11-18, D-217) | variac + PZEM + probes | **ALIVE (D-210)** |
| **coast-down** (`coastdown`, new motors, D-217) | MPU (existing recording) | **ALIVE (D-214)**, rank-only |
| seeded-fault check | shop winding wire + multimeter | ALIVE (D-215), one motor |
| locked-rotor test / equivalent-circuit η (V2.1 plan) | variac + clamp + PZEM | **DEAD — forbidden by R12 (D-207/D-208); never to be built** |
| Polarisation Index 10 min | megger | DEAD (D-177; D-199: random windings saturate the meter, AR100 §4.2.2) |

## 4. Deviations touched by the freeze

| Deviation | Needs | Decision |
|---|---|---|
| D-24 tachometer prompt | tachometer | DEAD — D-201 |
| D-188 protocol step 8 "tacho" | tachometer | DEAD — D-201 (11 steps remain; motors #1–#3 become FINAL) |
| D-182 no η for uncoupled runs | a shaft load or a validated model | KEPT PERMANENTLY (R12): no η, ever; the equivalent-circuit route is DEAD |
| D-190 / D-198 same-reading R_nominal | an independent reference | ADAPTED — D-203: D-32 class lookup is the reference when the operator value is the R_meas reading; MC draws it independently |
| D-01 caliper-physics R (EQ-02) | turns per coil + mean length | DORMANT: inputs never recorded; wire Ø alone cannot give R |
| D-10 / D-25 megger | Meco-G | ALIVE at 1000 V |
| D-11 / D-26 Method-B loaded losses (EQ-12, EQ-33, EQ-34) | coupled run on the rig | DEAD on the rig (D-178); η and kWh/yr are None for every uncoupled motor (D-182) |
| D-43 residential rollup | kWh/yr | DEAD for uncoupled motors (R3: None, not 0) |
| D-199 v2 speed gate | tachometer | DEGRADED: permanently NOT_ASSESSED; a wrong pole count is caught by the inspection topology instead |
| V2.1 plan (2026-11-07) items 2–4: variac sweep, locked-rotor, equivalent circuit | variac, clamp, shaft clamp | SUPERSEDED (D-207): sweep ALIVE (D-210); locked rotor + equivalent circuit DEAD (R12) |
| Validation plan week 1: 4-wire R, 500 V megger setting | purchase; the meter is fixed at 1000 V | DEAD |

## 5. Equations (`EQUATION_REGISTER.md`, 40 registered)

| Equation | Needs | Status |
|---|---|---|
| EQ-02 nominal R from wire geometry | turns, mean length | DORMANT (inputs not recorded) |
| EQ-05 Polarisation Index | 10-min megger reading on a non-saturating winding | DEAD (D-177, D-199) |
| EQ-06 hydraulic power | flow rate (YF-S201 removed, D-95) | DEAD |
| EQ-07 / EQ-30 head from gauge bar | pump-bench gauge | ALIVE (pump-only motors) |
| EQ-12 loaded-loss segregation, EQ-33 projected η, EQ-34 kWh/yr | coupled run with shaft output | DEAD for uncoupled runs (D-182) |
| EQ-16 bearing fault frequencies | shaft speed | DEGRADED: nameplate speed (D-168), labelled |
| EQ-23 V² loss separation | variac sweep | superseded by EQ-41/EQ-42 (D-210), ALIVE |
| EQ-39 R referred to 20 °C, EQ-40 RLI | multimeter, probes, PZEM | ALIVE; EQ-40 needs a motor-specific reference (none recorded yet) |
| all others (EQ-01, 08–11, 13–15, 17–22, 24–29, 31–32, 35–38) | existing rig | ALIVE |
