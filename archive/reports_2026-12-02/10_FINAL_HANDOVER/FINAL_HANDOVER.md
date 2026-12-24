# Final handover: independent audit, data discovery, station design (2 December 2026)

Every number below was re-derived from the original files by scripts that do not import the application (`../tools/`). The 2 December package was not overwritten; this package supersedes its technical claims.

## 1. Claims independently confirmed

| Claim | Independent result |
|---|---|
| Same-motor repeatability ≪ motor-to-motor spread | **6.3 vs 83.0 W/kW** (R-free method), vs 5.4 vs 80.4 previously. Confirmed as within-session repeatability. |
| Motor #3 capacitor far below its label | 13.7 / 20 µF = **−31.5 %**: arithmetic confirmed; far beyond any plausible tolerance plus meter error |
| Uncoupled input power and its decomposition | P_in **414 / 631 / 223 W**; rotational estimate **159.4 / 368.0 / 192.7 W** (reported 160 / 370 / 195) |
| Meter phase sensitivity | **34.85 W/°** for #1, so 4.57° cancels its estimate (exact calculation: 34.78 W/°) |
| Insulation pass | All ≫ 5 MΩ, even after a worst-case temperature correction |
| Thermocouple agreement at rest | Median spread 1.0 °C, maximum 2.25 °C (numbers confirmed; the criterion was not valid) |
| Code arithmetic | 18 implementations match independent calculations (numpy, scipy, first principles) |

## 2. Claims overstated, unsupported or incorrect

| Claim | Problem |
|---|---|
| "Current within **0.44 %** of the clamp meter" | 0.44 % is the in-sample residual of a different (2-parameter) calibration. The applied gain gives **≤ 1.05 %** in-sample and **≤ 1.1 %** leave-one-out, against a clamp meter of unknown class. |
| "**Strict lower bound** on wasted power **while running**" | Not strict for capacitor motors: auxiliary-branch copper is not subtracted, and line current ≠ main current. Not "while running": the backward-field loss shrinks under load. R resolution adds ±11 W. Motor #2's value comes from an 8 s run. |
| Energy and TL per 1000 h | **Withdrawn**: in-service loss was never measured |
| "**No variac data exists**" | False: 4 variac steps (178–229 V) were recorded for #1 during CT calibration |
| Motor #3 "66 % more vibration loose" as part of a maintenance problem | The number holds (1.66–1.71). The cause is the **three-legged frame** (expert's note); the increase is in the mechanical band. |
| Cut-off "replayed with no false trips" | Software only, and incomplete: it **would trip motor #1 in all 5 runs at 235.6 V**. Never tested on hardware. |
| Thermocouple "PASS ≤ 2.25 °C" | The criterion was set equal to the observed maximum. The cold-junction error alone is ±3 °C. |
| Vibration in "mm/s" | Not a velocity: 43–79 % of the energy is the folded 100 Hz magnetic line |
| Diagnostics ("stuck switch 45 %", "eccentricity 55 %", "worn bearings 80 %") | Contradicted or confounded by independent sensors (see 5) |
| Topology of #2 and #3 = capacitor-start | Both have run capacitors: probably PSC |
| Motor #2 capacitor label | 50 µF in one file, 40 µF in another (unresolved) |
| IEEE 112-2004; PZEM "±0.5 % on P and I" | Superseded by 112-2017; PZEM PF accuracy is ±1 % |

## 3. Code and equations corrected

**Code** (branch `audit-2026-12-02`, commits **35c32eb** and **d0e4c03**, not merged, 1140 tests pass):
- `loss_budget.topology_conflict()` flags a "cap_start" label when a run capacitor was measured, and stops trusting the line-current = main-current assumption.
- On the real data it flags motors #2 and #3.
- `CHECKLIST_v2.md` drops the before/after and twin tasks; the old `CHECKLIST.md` is marked superseded.
- Logged as **D-230** in `DEVIATIONS_LOG.md` (backup `.bak_2026-12-02`).

**Equations** (audit tables; register not edited):
- **EQ-41** renamed from "strict lower bound" to "no-load rotational-loss estimate", with its conditions stated.
- **EQ-12 and EQ-33** (efficiency): incorrect as used. Retired, but still marked VERIFIED in the register.
- **EQ-36** ("mm/s"): incorrect as a velocity. Results now use acceleration in mg.
- **EQ-13**: wrong source (ISO 20816 does not define the ratio).
- **EQ-47** (coast-down): measures magnetic decay; not verifiable.
- Totals over 49 equations: **17 correct, 20 correct with conditions, 3 incorrect as used, 9 not independently verifiable, 0 implementation mismatches.**

**Reported, not changed:**
- The phone-SPL dialog pre-fills 65 dB (hidden default).
- "notchy" is shown to users as "grinding".
- The EQ-12/33 status in the register.

## 4. Discovered from the old and new data, not in the original report

1. **Motor #1 saturation:** I ∝ **V^4.9** over the recorded variac steps. Five independent 235.6 V runs match the prediction to 1.5 %, and draw **more than the 10 A nameplate current at no load**.
2. **The vibration is mostly magnetic:** the 100 Hz force folds to 1.25 Hz and carries **44 / 79 / 43 %** of the energy.
3. **Speed without a tachometer (exploratory):** stable current modulation (5.7 / 3.4 / 2.7 s) read as 2·s·f, against the accelerometer's folded shaft line. They agree within **3.5 rpm (#1)** and **1.4 rpm (#3)**; #2 failed the check.
4. **Heating does not track electrical loss between motors** (frame size, 4-pole fan, probe placement, warm start).
5. **The two installation sensors contradict each other** on #2 and #3; #2's "UNSTABLE" came from the phone reading alone.
6. **Old data (July–September):** I and P are not comparable (burned-out meter unit, refused calibration). Current refreshed only every ~3 s, RPM was ≤ 0.8 % non-zero, and the vibration is aliased. Only PF is comparable. The same GAMAK model appears in both generations, but unit identity was never recorded, so it is **not** treated as the same motor.

## 5. Relationships between sensors and diagnostic findings that actually exist

| Software finding | Independent evidence | Verdict |
|---|---|---|
| #1 stuck centrifugal switch | V–I exponent 4.9 (a capacitor would give ≈ 1) | **Contradicted** |
| #1 high no-load current | 15 runs at 2 voltages, saturation curve | **Supported** (cause unattributed) |
| #2 air-gap eccentricity | Inspection: uniform gap, no play; 4 poles explain the current | **Not supported** |
| #2 unstable installation | Vibration ratio 0.47; phone SPL only | **Not supported** |
| #3 worn bearings | Mounting effect plus the "notchy" hand-spin only | **Weak** |
| #3 installation-sensitive | Mechanical-band increase; three-legged frame | **Mounting sensitivity, not a fault** |

**Useful combinations:**
- variac V–I + PF (saturation vs capacitor);
- current modulation + vibration line (speed);
- vibration band split + loose/bolted ratio + operator notes (mounting vs magnetic vs mechanical).

**Not useful:**
- thermal vs electrical between motors;
- phone SPL.

## 6. What the research contribution can fairly claim

A **low-cost multi-sensor screening and condition-assessment platform** for rewound single-phase motors in a workshop:
- a reproducible, safe, fully logged procedure using existing equipment;
- measured repeatability, with measured limits on each channel;
- an installation-sensitivity screen with its confounders identified;
- a demonstrated cross-sensor method that rejects weak single-sensor conclusions and yields an exploratory tachometer-free speed estimate;
- a professional station design.

**Not claimed:**
- efficiency;
- in-service losses;
- rewind quality;
- fault diagnosis;
- population statistics (n = 3).

## 7. The base station

A mobile welded SHS 40×40 bench, 1200 × 650 mm, with an 850 mm worktop:
- 12 mm ground motor bed with slotted rails for IEC 71–90 feet and an axial datum bar, giving the same motor position every test;
- fixed sensor pads (MPU at DE top; three thermocouple pads);
- IP65 instrument enclosure (Arduino, PZEM with 9-turn loop, SSR, MAX6675s, RCBO 30 mA) with segregated cable duct;
- polycarbonate DE guard with interlock;
- hardware E-stop, because an SSR fails closed;
- variac on the lower shelf, laptop on the worktop.

All instruments are existing. Only structure and safety hardware are new.

**Status:** preliminary design, fabricable after an on-site dimension check.

## 8. What the enhanced station adds

- **Repositionable sensors:** a T-slot carriage that slides along the bed, a slider, a 26 mm orientation cube, five standard pads (DE/NDE × V/H, axial), and spring-loaded thermocouple holders.
- **Removable pump module:** dowel-located sub-plate with jacking screws, jaw coupling under a fixed guard, bearing pedestal, end-suction pump.
- **Water circuit on a drawer-slide skid:**
  - 70 L tank over a drip tray, drain and fill;
  - foot valve, strainer and suction isolation;
  - camlock quick-connects;
  - straight flow section (≥ 10 D / 5 D) with flow meter;
  - suction and discharge pressure transducers;
  - globe throttle valve and bypass;
  - splash wall and IP67 low-voltage box (wet/dry separation).
- **Measurement:** P_hyd = ρgQH, giving the **wire-to-water efficiency of the motor-pump set**, explicitly not motor efficiency.
- **Future items:** an optical tachometer and a second PZEM on the capacitor branch.

**Status:** concept, not for fabrication.

## 9. Where everything is saved

Root: `/home/user/Claude/Projects/CAPSTONE & CAREER/FINAL_VERIFICATION_AND_DESIGN/`

| Folder | Contents |
|---|---|
| `01_INDEPENDENT_CODE_AUDIT/` | `CODE_AUDIT.md`: path trace, 15 findings, test-suite audit |
| `02_EQUATION_AND_SOURCE_AUDIT/` | `EQUATION_AUDIT.md` (49 equations), `CLAIMS_AUDIT.md` (9 claims), `SOURCE_REGISTER.md`, `independent_results.json`, `equation_checks.json`, register dump |
| `03_RAW_DATA_AND_SENSOR_RELATIONSHIPS/` | `SENSOR_RELATIONSHIP_STUDY.md`, `DATA_CATALOGUE.csv` (59 rows), result JSONs, figures S1–S6 |
| `04_CORRECTED_RESEARCH_REPORT/` | `TPQI_Corrected_Report.pdf` / `.html` / `.md` (16 pages) |
| `05_BASE_STATION_CAD/` | `TPQI_Base_Station.FCStd` (editable, Params sheet), `.step`, 56 STL parts, `BASE_STATION_DESIGN.md` |
| `06_ENHANCED_STATION_CAD/` | `TPQI_Enhanced_Station.FCStd`, `.step`, 102 STL parts, `ENHANCED_STATION_DESIGN.md` |
| `07_ENGINEERING_DRAWINGS/` | `TPQI_Base_Station_Drawings.pdf` (3 sheets), `TPQI_Enhanced_Station_Drawings.pdf` (4 sheets), PNG sheets, BOM CSVs |
| `08_RENDERS_AND_VIDEOS/` | `stills/` (12 views + comparison); MP4s: `turntable_base`, `turntable_enh`, `exploded_enh`, `water_sensor_enh` |
| `09_INDUSTRY_PRESENTATION/` | `TPQI_Industry_Presentation_v2.pdf` / `.html` (11 slides) |
| `10_FINAL_HANDOVER/` | This file; `WORKSHOP_CHECKLIST_v2` (physical tasks, no before/after); SHA-256 of the raw data at start and end |
| `tools/` | Every script used (audit, study, CAD, drawings, renders): re-runnable |

## 10. Complete vs conceptual

| Deliverable | State |
|---|---|
| Code, equation, test and source audit | **Complete** (self-audit; reproducible scripts; an external reviewer can re-run them) |
| Data catalogue and sensor-relationship study | **Complete** for the existing data. The speed and saturation findings are **exploratory** (n = 2–3 motors). |
| Corrected report and presentation | **Complete** |
| Code correction | **Complete on a branch, not merged** (merge is your decision) |
| Base station CAD, drawings, BOM, renders, video | **Complete as a preliminary design**: verify dimensions before fabrication; no weld or tolerance detailing |
| Enhanced station CAD, drawings, schematic, renders, videos | **Concept**: not for fabrication; pump, pipework and wet-side electrics need detailed design |
| Physical validation (meter phase check, cut-off on hardware, topology confirmation) | **Not done**: needs a shop visit; existing equipment only; listed in report §16 |

**Remaining physical tasks** (existing equipment, no before/after rewind; printable list in `WORKSHOP_CHECKLIST_v2.pdf`):
1. Meter phase check with one run capacitor (10 min).
2. Confirm the capacitor and switch arrangement of motors #2 and #3.
3. Add the variac V–I steps to routine tests.
4. Exercise the cut-off on hardware with a resistive load.
5. Measure the real rig and the motor frames before fabricating the base station.
