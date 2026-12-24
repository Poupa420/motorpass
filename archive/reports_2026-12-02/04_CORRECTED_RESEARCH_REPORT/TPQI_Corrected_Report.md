# A Low-Cost Multi-Sensor Screening Platform for Rewound Single-Phase Induction Motors in a Workshop: Measurement Validation, Sensor-Relationship Analysis and Station Design

**capstone — TPQI project · the partner workshop, North Cyprus · Corrected edition, 2 December 2026**

*This edition supersedes the technical claims of the 2 December final report (`FINAL_DELIVERABLES_2026-12-02`), which is kept unchanged for traceability. Every change is listed in Appendix A. It rests on an independent self-audit (folders 01–02) and a new data study (folder 03).*

---

## Abstract

Rewinding workshops repair small single-phase pump motors but have no practical way to measure them afterwards. This project built and used a **low-cost, multi-sensor test bench**:
- an Arduino Mega, with a PZEM-004T power meter on a 9-turn current loop;
- three K-type thermocouples and one MEMS accelerometer;
- the workshop's multimeter, 1000 V insulation tester and variac;
- a desktop application with an enforced test procedure, data logging and a latching software cut-off.

Three rewound motors (0.74–1.5 kW) were tested **uncoupled** on 24 October 2026.

**What the bench establishes:**
1. **Electrical repeatability.** Uncoupled input power repeats within a session to about 5–6 W/kW. That is roughly 13 times smaller than the differences between the three (dissimilar) motors.
2. **Insulation.** All three motors are far above the 5 MΩ acceptance level.
3. **Input power.** Uncoupled input power is 414 / 631 / 223 W. At no load all of it is loss. After the main-winding copper loss at the insulation-class limit temperature is removed, about 160 / 370 / 195 W of rotational and auxiliary-branch loss remains. This is a conditional estimate, not a strict bound, and not a measure of in-service losses.
4. **Saturation (new).** A previously unused variac staircase shows that motor #1 is deeply saturated: no-load current rises as V^4.9. At 235 V mains it exceeds its nameplate current with no load at all.
5. **Vibration (new).** 43–79 % of the measured vibration is the 100 Hz magnetic force, folded to 1.25 Hz by the ~99 Hz sampling.
6. **Speed without a tachometer (new).** For the two 2-pole motors, a slow current modulation and the folded shaft line of the accelerometer agree on rotor speed to within 1.4–3.5 rpm. This is consistent with the twice-slip-frequency hypothesis, and exploratory.

**What the bench does not establish:**
- motor efficiency;
- in-service losses;
- rewind quality;
- bearing condition;
- any population-level statistic.

The software's diagnostic rules are measurement-driven screening prompts, not validated diagnoses. Cross-checking them against independent sensors contradicted two of them and showed two others to be confounded.

**Proposed designs.** Two station designs complete the work:
- a fabricable **base station** around the existing instruments;
- a **concept** enhanced station with repositionable sensors and a removable pump-and-water module for wire-to-water measurements.

The contribution is **a reproducible, safe, low-cost screening method and data pipeline whose limitations are measured rather than assumed.**

---

## 1. Introduction

Small single-phase capacitor motors drive most household water pumps in North Cyprus. When they fail they are rewound locally. The workshop judges a rewind by experience: hand-spin, smell, sound, an insulation test. It has no record of electrical, thermal or vibration behaviour.

The project set out to give the workshop a cheap, safe bench that records these quantities in a repeatable way, and to find out what such a bench can honestly say about a motor.

## 2. Problem statement and scope

A rewinding workshop needs, at minimal cost:
1. a safe, repeatable test of a repaired motor before it returns to a customer;
2. measured evidence (not impressions) that can be compared between motors and over time;
3. a clear statement of what the measurement can and cannot conclude.

**Scope:** single-phase motors only (D-03); uncoupled tests only; existing equipment only (R12).

**Out of scope, and not claimed:**
- efficiency;
- shaft output;
- rewind-quality verdicts, which need a motor-specific reference that the workshop cannot obtain;
- bearing diagnosis.

## 3. Objectives as achieved

| # | Objective | Status |
|---|---|---|
| O1 | Build a low-cost multi-sensor bench with enforced, safe procedure and full raw-data logging | **Achieved.** 3 motors, about 10 energised segments each, all raw streams kept (574 files checksummed). |
| O2 | Validate the measurement chain as far as existing equipment allows | **Partly.** Current is checked against a clamp meter (~1 %). Repeatability is established. Phase accuracy at low PF, absolute temperature and vibration calibration remain open. |
| O3 | Quantify no-load electrical behaviour and its loss content | **Achieved, with stated conditions** (§9.1). |
| O4 | Assess installation sensitivity | **Achieved as a screening ratio.** The interpretation is corrected (§9.4). |
| O5 | Test whether independent sensors support the software's findings | **Achieved (new)** (§10). |
| O6 | Design a professional station (as-built and enhanced) | **Achieved:** CAD, drawings and videos (§12). |

## 4. Literature (verified sources only)

- **Rewinding.** EASA/AEMT [2] found that good repair practice keeps efficiency within about ±0.2 %, measured on **larger three-phase motors**. Its transfer to small single-phase motors is not established. EASA AR100-2025 [1] defines good practice and insulation acceptance via IEEE 43 [6].
- **Loss separation.** IEEE 114-2010 [3] gives the single-phase no-load test at variable voltage: (P_in − I²R) plotted against V², with friction and windage as the intercept. IEEE 112 [4] gives winding temperatures by insulation class (the cited 2004 edition is superseded by 112-2017).
- **Single-phase theory.** Double-revolving-field theory [10, 11]: at no load, the backward field induces rotor losses. A capacitor sized for rated load balances the field near that load, so the backward-field loss is **not** constant with load.
- **Current-signature analysis.** Rotor asymmetry modulates stator current at twice slip frequency. That is the standard basis of slip and rotor-fault estimation from current, and it is used here only as a hypothesis to be tested against the accelerometer (§10.3).
- **Instruments.**
  - PZEM-004T v3 [9]: 80–260 V; P ±0.5 %; PF ±1 % at 0.01 resolution; the PF at which accuracy applies is not specified.
  - MAX6675 [13]: 0.25 °C resolution; cold-junction error ±3 °C.
  - ISO 20816-1 [14] severity zones need 10–1000 Hz velocity, so they do **not** apply at ~99 Hz sampling.

## 5. Theory used (corrected)

**Uncoupled input is loss.** With no shaft load, output is zero, so the measured P_in is the total no-load loss. This is the strongest, R-free result of the bench.

**Copper correction (IEEE 114 Eq. 3).** R(T) = R(T₀)·(234.5 + T)/(234.5 + T₀).

**No-load rotational estimate (EQ-41, renamed).**

> P_rot,NL ≈ P_in − I_line²·R_main(T_upper) − 2u_meter

T_upper is the insulation-class limit (155 °C for class F; 180 °C if unknown). It contains core loss, friction and windage, **backward-field rotor loss and auxiliary-branch copper loss**.

It is **not a guaranteed lower bound** for capacitor motors, because:
- the line current is the phasor sum of the main- and auxiliary-branch currents;
- the auxiliary branch's I²R is not subtracted;
- R_aux was not measured.

It is **not a floor on in-service loss**, because the backward-field part shrinks as load approaches the capacitor's design point.

**Saturation exponent (new).**

> n = d ln I / d ln V

It is measured on the no-load V–I curve: n ≈ 1 for linear magnetisation, n ≫ 1 in saturation. A capacitor left in circuit (stuck switch) adds current ∝ V, so n ≈ 1 for that branch.

**Folding of vibration (new).** With sampling rate f_s ≈ 98.8 Hz:
- a component at f > f_s/2 appears at f_s − f;
- the 100 Hz magnetic force appears at |100 − f_s| ≈ 1.25 Hz;
- a 2-pole shaft at ~49.8 Hz appears at ≈ 49.0 Hz.

**Slip from current modulation (new, hypothesis).**
- Modulation frequency f_m = 2·s·f, so s = f_m / (2f).
- Mechanical speed n = (120 f / p)(1 − s).
- This is checked independently against the folded 1× vibration line.

**Hydraulic power (enhanced station only).**
- P_hyd = ρ g Q H, with H = (p₂ − p₁)/(ρg) + Δz + Δ(v²)/2g.
- Wire-to-water efficiency = P_hyd / P_in. It describes **the motor-pump set**, never motor efficiency: shaft power is not measured.

## 6. Deviations from the original plan (summary)

The original proposal promised a validated 0–100 rewind-quality score, efficiency, and pump and noise sub-studies. Lost or removed along the way (DEVIATIONS_LOG D-01…D-230):
- the tachometer (died);
- the second accelerometer, the microphone and the flow meter (removed);
- any means of measuring shaft power.

About 30 % of the original scope was kept, 40 % transformed and 30 % dropped.

**D-230 (this edition):**
- headline claims corrected after an independent audit;
- unused variac data analysed;
- the diagnostic rules tested against independent sensors;
- station CAD produced.

**The before/after rewind comparison is not part of this project and is not proposed as future work.** The workshop cannot obtain it.

## 7. Equipment (as built)

| Function | Item | Notes |
|---|---|---|
| Electrical | PZEM-004T v3 (100 A CT, 9-turn loop), USB-TTL to PC | 5 frames/s; V, I, P, PF, Hz with frame ages |
| Switching and safety | SSR (motor), firmware heartbeat watchdog, software latching cut-off | Cut-off never tested physically (§8.4) |
| Thermal | 3× K-type + MAX6675: T_fan (fan cowl), T_shaft (DE bearing housing), T_cable (lead exit) | Housing surface, not winding |
| Vibration | 1× MPU6050 (GY-521), ±2 g, DLPF 44 Hz, ~99 Hz stream | Timestamps in bursts of ~10 samples |
| Workshop instruments | Multimeter (R two-wire, 0.1 Ω; capacitance), clamp meter, Meco-G 1000 V megger, variac | Clamp-meter class not recorded |
| Software | PyQt6 application, 10-step enforced protocol, 1140 automated tests | §8.5 |

## 8. Measurement-system validation (corrected)

Four kinds of validation are kept separate: software, numerical, measurement and safety.

### 8.1 Current

Four clamp-meter readings (2.5–8.9 A) on one motor during a variac staircase were compared with the PZEM current per turn:
- The applied gain (1.0195, through the origin) leaves in-sample residuals of **+1.05 / +0.74 / +0.38 / −0.48 %**.
- Leave-one-out prediction errors reach **1.1 %**.
- The clamp/PZEM ratio rises with current (1.009 → 1.024).
- *Corrected claim:* current is traceable to a clamp meter of unknown accuracy class to about ±1 %. (The earlier "0.44 %" was the residual of a different, two-parameter fit applied only to motor #1's first runs.)

![Current calibration points](figures/A_pzem_vs_clamp.png)

### 8.2 Power and phase

P/(V·I·PF) = 0.986–1.002 shows **internal consistency only**: the meter's own PF is used. The meter's phase accuracy at PF 0.2–0.5 is untested.

Sensitivity is 34.8 / 31.0 / 6.5 W per degree of phase error for motors #1/#2/#3; a 4.6° error would cancel motor #1's rotational estimate. **The run-capacitor phase check (10 min, existing equipment) remains the most valuable open measurement.**

### 8.3 Temperature and resistance

Before the first start, the three probes agreed to a median spread of **1.0 °C** (95th percentile 1.5 °C, maximum 2.25 °C). That is agreement, not calibration: the converter's cold-junction error alone is ±3 °C. The earlier pass criterion (≤ 2.25 °C) had been set equal to the observed maximum and is withdrawn.

Winding resistance is a single two-wire reading with 0.1 Ω resolution. On 2.2–2.3 Ω windings that moves the rotational estimate by **±11 W**.

### 8.4 Safety cut-off

The latching rules (over-current after a 1 s blank; over-temperature; sweep rules) are **software-validated by replay**.

Replaying every energised segment of 24 October shows the rule **would have stopped motor #1 in all five runs at 235.6 V mains** (10.2–10.3 A against a 10 A nameplate). That is a correct stop: see §9.2.

**Not validated:** the SSR opening on the real rig, its latency, and the SSR's fail-closed behaviour. The cut-off is a protective layer, not a certified safety function. The E-stop and guard interlock of the station design (§12) add hardware layers.

### 8.5 Software

There are 1140 automated tests (80 % line coverage; the physics modules 88–100 %). For 18 equations the implementation reproduces an independent calculation (numpy, scipy, first principles).

Most physics tests compare the code with the author's own formula. They prove that the implementation is faithful, not that the physics is right. The equation audit covers all 49 equations:
- **17** correct;
- **20** correct with conditions;
- **3** incorrect as used: the retired efficiency equations EQ-12 and EQ-33, and the "mm/s" pseudo-velocity EQ-36;
- **9** not independently verifiable (project-invented indices).

## 9. Results

### 9.1 Uncoupled electrical behaviour

| Motor | Rating, poles | V | I_NL (÷ I_N) | PF | **P_in, no load (all loss)** | Rotational estimate* | Run-to-run u |
|---|---|---|---|---|---|---|---|
| #1 GAMAK | 1.5 kW, 2-pole, cap-start-cap-run | 229.4 | 8.89 A (0.89) | 0.20 | **414 W** | ≈ 160 W | 5.6 W |
| #2 make unknown | 1.5 kW, **4-pole**, label "cap_start" (run capacitor present) | 223.5 | 8.43 A (0.84) | 0.33 | **631 W** (8 s run) · 646–659 W (240 s) | ≈ 370 W (≈ 396 W from the 240 s run) | 11.1 W |
| #3 KAILSEN | 0.74 kW, 2-pole, label "cap_start" (run capacitor present) | 226.1 | 1.92 A (0.42) | 0.52 | **223 W** | ≈ 195 W | 4.2 W |

\*Main-winding copper removed at the class-limit temperature. Conditional on the line-current assumption, ±11 W from R resolution (#1, #2), and the meter's phase accuracy. Not an in-service loss.

- **Repeatability vs spread:** within-session pooled SD **6.3 W/kW** against a between-motor SD of **83 W/kW**. That establishes repeatability. The between-motor spread mixes rating, pole count and capacitor design; it is not a quality ranking.
- **Topology:** two motors are recorded as capacitor-start but carry run capacitors (PSC likely). The software now flags this (D-230, unmerged branch); the labels must be confirmed at the shop.

![Input power during uncoupled runs](figures/fig2_input_power.png)

### 9.2 Motor #1: deep saturation, and above I_N at no load (new)

The variac staircase recorded during current calibration (178 / 196 / 220 / 229 V) gives:
- **n = d ln I / d ln V = 4.9**;
- PF falling from 0.31 to 0.21.

Five separately recorded runs at 235.6 V match the fit's prediction to 1.5 %, at 10.18–10.19 A against a 10 A nameplate.

**Interpretation:** the high I_NL/I_N is a real, voltage-driven saturation effect. It is **not** a capacitor left in circuit, which would give n ≈ 1. The cause (turns, core condition, design) cannot be attributed without reference data.

The IEEE 114 intercept from these points is −49 W: unresolved, because every point is in the saturated region.

![Motor #1 saturation from recorded variac steps](figures/S2_motor1_variac_saturation.png)

### 9.3 Insulation and winding

| Motor | IR 1 min | IR 3 min | ≥ 5 MΩ | Cold R (two-wire) |
|---|---|---|---|---|
| #1 | ≥ 2000 MΩ | ≥ 2000 MΩ | PASS | 2.2 Ω at 35 °C |
| #2 | ≥ 2000 MΩ | ≥ 2000 MΩ | PASS | 2.3 Ω at 28 °C |
| #3 | 363 MΩ | 556 MΩ | PASS (lowest) | 5.1 Ω at 25.5 °C |

The megger was fixed at 1000 V. A lower test voltage may be recommended for windings below 1 kV (IEEE 43 table not re-checked), and IR is not corrected to 40 °C. Neither changes the PASS. Motor #3's laminations are surface-rusted and its winding is unimpregnated, which is consistent with its lower IR.

### 9.4 Vibration and installation sensitivity (reinterpreted)

The spectra are dominated by the folded 100 Hz magnetic line (**44 / 79 / 43 %** of variance). Motor #2's high bolted level (0.70 g RMS) is mainly magnetic.

Installation ratio (loose / bolted RMS), recomputed from raw: **1.00 / 0.53 / 1.71**.
- Motor #3's increase lies in the non-magnetic band (×1.84), as expected for rocking.
- The workshop expert attributes it to **the motor's three-legged frame**.
- It is a **mounting sensitivity, not evidence of an internal defect**.

The phone-SPL ratio contradicted the vibration ratio for #2 and #3. It is uncalibrated and is not used for conclusions.

![Vibration spectra](figures/S3_vibration_spectra.png)

### 9.5 Thermal

In 240 s the lead-exit probe rose 7.1 / 8.25 / 9.5 K. The runs are 1–2 % of the thermal time constant, so no equilibrium or thermal resistance is claimed.

Between motors, heating does **not** follow electrical loss (#2: most power, middle rise; #3: least power, largest rise). Frame size, fan speed (4-pole), probe placement and #1's warm start confound it.

![Housing temperatures](figures/fig1_temperatures.png)

## 10. Sensor-relationship study (new; full study in folder 03)

### 10.1 Synchronised view

1-s aggregates of power, current, voltage, three temperatures and vibration RMS are aligned on the PC clock for each 240 s run. Within a run, vibration correlates only weakly with electrical quantities (|ρ| ≤ 0.42, signs inconsistent), as expected with no load change.

![Synchronised runs](figures/S1_synchronised_runs.png)

### 10.2 Between motors

With n = 3 dissimilar motors, every between-motor pattern is descriptive. No correlation coefficient is offered as evidence.

![Between-motor comparison](figures/S4_between_motor.png)

### 10.3 Two-sensor speed agreement (exploratory)

Each motor's current carries a stable slow modulation:
- #1: 5.7 s, in 10 runs;
- #2: about 3.4 s;
- #3: about 2.7 s.

As 2·s·f, these imply no-load speeds of about 2995 / 1496 / 2989 rpm.

The accelerometer's folded shaft line independently gives **2991 rpm (#1)** and **2990 rpm (#3)**, agreeing within 3.5 and 1.4 rpm. For 4-pole #2 the check failed.

This is a tachometer-free speed estimate supported by two independent sensors on two motors. It is **exploratory** and is used in no result.

![Speed cross-check](figures/S6_slip_crosscheck.png)

## 11. Assessment of the diagnostic software

**What the engine does.** It ranks hypotheses from measured primitives using hand-set rules. Its "%" values are ordinal.

**Testing its 24 October findings against independent sensors:**

| Finding | Verdict from independent evidence |
|---|---|
| #1 "stuck centrifugal switch" | **Contradicted** by the V–I exponent (4.9 ≠ 1) |
| #1 high I_NL | **Supported** as a real saturation effect (15 runs, 2 voltages) |
| #2 "air-gap eccentricity" | **Not supported**: inspection found uniform air gap, no play; 4-pole design explains I_NL |
| #2 "UNSTABLE installation" | **Not supported**: the vibration ratio fell to 0.47; the verdict came from the phone SPL alone |
| #3 "worn bearings" | **Weak**: rests on a mounting effect and an operator "notchy" spin, which the software rewords as "grinding" |
| #3 "installation-sensitive" | **Mounting sensitivity**, confounded by the three-legged frame |

**Conclusion:** combining sensors helped most by **rejecting** single-sensor conclusions. The supported operating rule is: *a condition finding needs two physically independent channels in agreement, plus a confounder check of the inspection and expert notes.*

## 12. Station design (proposed)

The bench was a set of modules on a table. Two designs turn it into an engineering product. Both were modelled in FreeCAD 1.1, with the main dimensions driven by a parameter spreadsheet, and rendered in Blender 5.2 from the same geometry. Files: folders 05–08.

**Base station (fabricable after on-site dimension check)**
- **Frame:** welded SHS 40×40×3 frame, 1200 × 650 × 850 mm worktop, on braked castors.
- **Motor bed:** 12 mm ground bed plate with two slotted rails for IEC 71–90 feet and an axial datum bar, giving a repeatable motor position.
- **Guard:** hinged polycarbonate guard over the drive end, with an interlock micro-switch.
- **Sensor positions:** MPU6050 on a standard M6 stud pad (DE top); three thermocouple pads (fan cowl, DE bearing housing, lead exit).
- **Electrics:** IP65 instrument enclosure on a back panel (Arduino, PZEM with CT loop, SSR, MAX6675 boards, RCBO 30 mA), segregated cable duct, and an E-stop in the SSR chain.
- **Operator stations:** variac on the lower shelf, laptop on the worktop.
- **What is new hardware:** only the fabricated frame, enclosure fittings and safety parts (E-stop, RCBO, interlock). Every instrument is existing.

![Base station](figures/base_iso.png)

**Enhanced modular station (concept, not built)**

It adds:
- **A sensor carriage:** 20×20 T-slot, sliding along the bed, with a slider and an orientation cube. It puts the same accelerometer at five standard pads (DE/NDE radial vertical and horizontal, axial). Spring-loaded thermocouple holders give repeatable contact.
- **A removable pump module:** dowel-located sub-plate with jacking screws for alignment, jaw coupling with a fixed guard, bearing pedestal, end-suction pump.
- **A removable water skid on drawer slides:**
  - a 70 L reservoir over a drip tray, with drain and fill;
  - suction isolation and strainer; camlock quick-connects;
  - a flow-measurement straight run (≥ 10 D upstream) with flow meter;
  - suction and discharge pressure transducers;
  - a throttle valve and a bypass;
  - a splash wall separating the wet skid from the variac and electrics.
- **Future-only items:** a mounting for an optical tachometer and a second PZEM on the auxiliary branch.

The **wire-to-water** efficiency P_hyd/P_in of the motor-pump set becomes measurable. Motor efficiency still does not, because shaft power is not measured. Without the module, the base-station tests are unchanged.

![Enhanced station](figures/enh_iso.png)
![Water circuit](figures/Enhanced_04_Water_Circuit.png)

## 13. Contribution (what can fairly be claimed)

1. A **reproducible, low-cost (existing-equipment) workshop test procedure** with enforced steps, raw-data preservation, and checksums.
2. **Combined electrical, thermal and vibration logging** on one PC time base, with measured repeatability (≈ 5–6 W/kW) and measured limits (≈ 1 % current traceability; unknown phase accuracy; ±3 °C absolute temperature; ~99 Hz vibration).
3. **A demonstrated multi-sensor cross-check method.** It rejected two of the software's single-sensor hypotheses and produced an exploratory tachometer-free speed estimate.
4. **An installation-sensitivity screen**, with the confounders (frame design, magnetic vibration) identified.
5. **A professional station design** (base: fabricable after verification; enhanced: concept) that turns the bench into repeatable equipment.

**It does not claim:**
- efficiency;
- in-service loss;
- rewind quality;
- fault diagnosis;
- any statistic beyond three motors.

## 14. Limitations

- **Sample:** three dissimilar motors on one day; within-session repeats only.
- **Meter:** phase accuracy at low PF unverified; current traceable only to a clamp meter of unknown class.
- **Resistance:** two-wire, 0.1 Ω resolution; auxiliary-winding resistance not measured.
- **Topology:** labels inconsistent for two motors.
- **Thermal:** housing temperatures; runs much shorter than the thermal time constant.
- **Vibration:** one sensor, ~99 Hz with burst timestamps, folded content, no calibration.
- **Safety:** the cut-off has never been exercised on hardware.
- **Diagnostics:** rule weights and thresholds are mostly unsourced (labelled UNSOURCED in the code).
- **Exploratory findings:** the speed and saturation results are exploratory and need confirmation on further motors in normal testing.

## 15. Conclusions

The bench delivers what a workshop can use today:
- a safe, repeatable, logged test;
- measured uncoupled losses;
- insulation status;
- a mounting-sensitivity screen;
- an evidence trail.

Its value was increased, not reduced, by challenging it. The data showed things the original report missed:
- a saturated motor drawing more than its nameplate current at no load;
- magnetic vibration posing as mechanical vibration;
- a mounting effect posing as a bearing fault;
- a possible speed measurement without a tachometer.

The honest framing is a **screening and condition-assessment platform**, not a rewind-quality or efficiency instrument.

## 16. Future work (existing equipment unless stated)

1. **Meter phase check** with one motor run capacitor (10 min).
2. **Confirm the topology labels** of motors #2 and #3 by inspecting the capacitor and switch arrangement.
3. **Add the variac V–I step test** (4 steps, ≥ 20 s each, never above mains) to every motor's routine test. It discriminates saturation from capacitor faults.
4. **Confirm the two-sensor speed estimate** on every motor tested in normal workshop work.
5. **Second-day cold resistance** on any motor still at the shop.
6. **Hardware test of the cut-off** with a resistive load and a low nameplate current (home test in `CHECKLIST.md`).
7. **Fabricate the base station** after verifying dimensions on the real equipment; the enhanced station later, if funded.

## 17. References

1. ANSI/EASA AR100-2025, *Recommended Practice for the Repair of Rotating Electrical Apparatus*.
2. EASA/AEMT (2003), *The Effect of Repair/Rewinding on Motor Efficiency — Rewind Study and Good Practice Guide* (larger three-phase motors).
3. IEEE Std 114-2010, *Test Procedure for Single-Phase Induction Motors*, §5.1.5.1.1, §7.3.3.
4. IEEE Std 112-2004, Table 1 (superseded by IEEE Std 112-2017; values not re-checked against 2017).
5. IEC 60034-1, class limits and efficiency tolerance (SECONDARY, via manufacturer notes).
6. IEEE Std 43-2013, insulation resistance (Inactive-Reserved since 2024; values via AR100).
7. JCGM 100:2008 (GUM).
8. JCGM 101:2008 (GUM Supplement 1).
9. Innovators Guru, *PZEM-004T V3.0 user manual* (third-party-hosted copy): ranges and accuracies.
10. A. E. Fitzgerald, C. Kingsley, S. D. Umans, *Electric Machinery*, single-phase motor chapter (SECONDARY; edition to be stated).
11. C. G. Veinott, *Theory and Design of Small Induction Motors*, McGraw-Hill, 1959 (SECONDARY).
12. KIB-TEK tariff PDF, 1 June 2026. Retained only for the archived energy notes; no energy figure appears in this edition.
13. Maxim/Analog Devices, *MAX6675 datasheet*: resolution 0.25 °C; cold-junction error ±3 °C.
14. ISO 20816-1:2016, context only; not applicable at this sample rate.

---

## Appendix A — Corrections relative to the 2 December report

| Previous statement | Corrected statement | Evidence |
|---|---|---|
| Current agrees with the clamp meter within 0.44 % | ≈ ±1 % (in-sample ≤ 1.05 %, leave-one-out ≤ 1.1 %) against a clamp meter of unknown class | 02/CLAIMS_AUDIT #1 |
| Thermocouples agree within 2.25 °C (PASS) | Median spread 1.0 °C; post-hoc criterion withdrawn; absolute accuracy ±3 °C cold junction | #2 |
| Repeatability 5.4 vs 80.4 W/kW (×14.9) | Confirmed independently (6.3 vs 83, ×13). The spread is not rewind quality. | #3, #4 |
| "Strict lower bound on wasted power while running: 160/370/195 W" | Uncoupled input 414/631/223 W (all loss); rotational estimate ≈ 160/370/195 W, conditional; not in-service | #7, EQ-41 |
| Energy per 1000 h, TL figures | **Withdrawn** (an in-service loss was not measured) | F-04 |
| "No variac data exists" | 4 variac steps recorded for #1; saturation n = 4.9 | 03 D-1 |
| Motor #3: "coherent maintenance problem" incl. 66 % installation sensitivity | Installation sensitivity is a mounting effect (three-legged frame); the capacitor deficit and low IR stand as separate, uncorroborated facts | #6, 03 §3 |
| Cut-off "replayed with no false trips" | Software-only; would stop #1 at 235 V; hardware never tested | #9 |
| Vibration "mm/s" | RMS acceleration in mg; 43–79 % magnetic | EQ-36 |
| Diagnostics listed as findings | Screening prompts; 2 contradicted, 2 confounded | 03 §3 |
| Recommendation: a before/after pair or new twin | **Removed** (not available to the workshop) | Owner instruction |
| IEEE 112-2004 | Superseded by 112-2017 | 02/SOURCE_REGISTER |
| PZEM "±0.5 % on P and I" | P ±0.5 %, PF ±1 % (PF at which it applies unspecified) | Source register #9 |

## Appendix B — Reproducibility

- **Raw data:** `~/Desktop/TPQI_Data` (unchanged; SHA-256 lists at start and end in folder 10).
- **Audit and study scripts:** `FINAL_VERIFICATION_AND_DESIGN/tools/`.
  - They import no application code.
  - Run with `tpqi_bench/.venv/bin/python tools/<script>.py`.
- **Code fix:** branch `audit-2026-12-02`, commit 35c32eb (not merged).
- **CAD:** `freecadcmd tools/cad/build_station.py`.
- **Drawings:** `.venv/bin/python tools/cad/drawings.py`.
- **Videos:** `tools/cad/render_all_videos.sh`.
