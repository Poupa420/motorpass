# MotorPass / TPQI

A low-cost test bench for rewound single-phase pump motors, and measured lower bounds on the power they waste at no load.

![MotorPass Rev F, rendered design (not built)](design/rev_f/renders/hero.jpg)

*Rev F, the latest design: a compact machine designed to load a motor and measure its efficiency. Render; it has not been built.*

**Start here:** [final report (PDF)](docs/report/MotorPass_final_report_public.pdf) · [all six design versions and why each changed](design/README.md) · [Rev F design book (PDF)](design/rev_f/MotorPass_RevF_design_book.pdf) · [app](app/) · [field data](datasets/)

## 1. Introduction

Final-year university capstone, 2026, carried out with a pump-motor rewinding workshop in North Cyprus. It contains the test-bench software and firmware, the field data, the method with every change to it, independent audits, the final study and the design of a purpose-built test station (MotorPass).

## 2. Engineering problem

Household water pumps are commonly rewound rather than replaced. A rewinding shop has no dynamometer or efficiency laboratory, so the condition of a repaired motor is rarely measured. The question here: what can be measured honestly with inexpensive equipment already available?

## 3. Original objectives and adapted scope

| Proposed | Delivered |
|---|---|
| Classify rewind quality of many motors with a three-proxy index | 7 uncoupled tests; the 0-100 index is kept in the code but marked legacy and not validated |
| Motor efficiency (IEEE 112 methods) | Not possible without loading and speed measurement. No efficiency is reported; only a lower bound on no-load loss |
| Effect of rewinding | Not measured: no motor was tested both before and after a rewind |
| Installation conditions | Loose / bolted comparison; most results are inconclusive |

## 4. Experimental system

| Part | Detail |
|---|---|
| Controller | Arduino Mega 2560 (`firmware/tpqi_rig/`) |
| Power meter | PZEM-004T v3 on its own USB-TTL cable, multi-turn current loop |
| Temperature | 3 x MAX6675 K-type thermocouples |
| Vibration | 1 x MPU6050 accelerometer (about 100 Hz) |
| Switching | SSR behind an RCD, MCB and E-stop. The SSR is a software switch, not isolation |
| Hand instruments | Multimeter, clamp meter, 1000 V insulation tester, workshop variac, phone sound meter |

No tachometer, dynamometer, flow or pressure instrument. Every run is uncoupled and never above measured mains voltage.

## 5. MotorPass software

A PyQt6 desktop application: guided test sequence, raw logging, automatic over-current cut-off, loss analysis, permanent motor ID cards with a hash chain, and PDF reports.

![MotorPass Workshop results screen](docs/images/motorpass_results.png)

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m app.workshop --data-dir datasets   # browse the recorded tests without the rig
./tpqi.sh                                              # operator menu (needs the rig for tests)
```

## 6. Main findings

Tests: three motors on 24 October 2026; the same three plus a fourth on 13 December 2026. Uncoupled, so all input power is loss.

![Measured no-load input and strict lower bound, 13 December](docs/images/f1_loss.png)

| 13 Dec motor | Rating | No-load input | Lower bound on rotational loss |
|---|---|---|---|
| #1 | 1.5 kW | 383.6 W | 135.4 W |
| #2 | 1.1 or 1.5 kW (unresolved) | 622.2 W | 379.5 W |
| #3 | 0.74 kW | 214.3 W | 182.6 W |
| #4 (variac sweep) | 1.1 kW | 394.0 W | 357.5 W |

- The bounds are **conditional** on the power meter's rated accuracy. Its phase accuracy at low power factor was not checked; each 1 degree of error moves a bound by 6 to 33 W, depending on the motor.
- Retested seven weeks later, no-load input changed by -1 % to -7 %; the lower bound moved by up to -15 %.
- On every motor the terminal / cable exit warmed first (+6 to +10 degC in about 4 minutes; not thermal equilibrium).
- One run capacitor measured 32 % and 36 % below its nameplate on the two days.
- Fault rules give **screening flags**, not diagnoses. None was confirmed by teardown.
- Rankings compare a motor with at most one peer of the same rating.

![Same motor retested seven weeks later](docs/images/f2_repeat.png)

## 7. Evidence and methodology

| What | Where |
|---|---|
| Final field study (PDF and HTML) | [`research/final_study_2026-12-19/`](research/final_study_2026-12-19/) |
| Full project report, public edition without names (PDF, 122 pages) | [`docs/report/`](docs/report/MotorPass_final_report_public.pdf) |
| Raw and derived data per test, earlier versions of corrected files kept | [`datasets/`](datasets/) |
| Every change to the plan, with reason and cost | [`research/DEVIATIONS_LOG.md`](research/DEVIATIONS_LOG.md) |
| Independent audits of the code, equations and claims | [`research/audits/`](research/audits/) |
| Equations, equipment limits, loss method | [`research/notes/`](research/notes/) |

Reproduce the numbers:

```bash
QT_QPA_PLATFORM=offscreen MPLBACKEND=Agg .venv/bin/python -m pytest -q
gunzip -k datasets/raw/*_vib.csv.gz
.venv/bin/python -I scripts/audit_independent.py datasets            # independent recomputation from raw files
MPLBACKEND=Agg .venv/bin/python scripts/study_report.py datasets out # rebuild the study report
```

Passing tests show the code does what it was written to do; they do not validate the engineering method.

## 8. Design versions

Six versions were drawn in December 2026. Rev F is the latest and the one to build. None has been built, tested or certified.

[![All six versions](design/versions/all_versions.jpg)](design/README.md)

| Version | What it added | Why it was replaced |
|---|---|---|
| A, open bench with optional water tank | one place for motor, instruments and laptop; the tank could give the efficiency of pump and motor together | frame vibrated at motor speed (47 and 50 Hz, simulated) |
| B, stiffer frame | tube brace, stiffer back plate, panel | gain too small (52.3 Hz); motor and cables exposed |
| C, cabinet bench | closed cabinet, full hood, console | 16 collisions in the model; a mode at 108 Hz |
| D, enclosed platform | no collisions, fixed to the floor | 102 Hz with realistic anchors: more steel did not help |
| E, isolated base | motor on a heavy base on rubber mounts | cannot load a motor by itself, so cannot measure its efficiency |
| **F, efficiency machine** | **brake, torque, speed; 58 kg instead of 285 kg** | **latest** |

Full comparison: [`design/README.md`](design/README.md), also as [PDF](design/MotorPass_design_versions.pdf).

## 9. Rev F: the latest design

![Rev F drive line](design/rev_f/renders/drive_line.jpg)

*Left, the motor under test. Right, the brake motor in its roller cradle; its arm pushes on the load cell.*

![Rev F torque measurement](design/rev_f/renders/torque_cell.jpg)

*Fan end: the cradle disc, the arm and the load cell that measures the torque.*

- Loads foot-mounted single-phase motors from 0.37 to 2.2 kW with one knob.
- Measures real input power, torque and speed, and calculates efficiency only when all three were measured.
- Expected uncertainty, calculated: about ±1 point of efficiency at 1.1 kW.
- Estimated cost about 70,000 TRY without KDV, freight and customs; one third is not yet quoted.
- App and firmware already contain the loaded test, checked with simulated signals only. No efficiency has been measured yet.

## 10. CAD downloads

| | FreeCAD | STEP | Drawings |
|---|---|---|---|
| **Rev F** | [FCStd](design/rev_f/cad/MotorPass_revF.FCStd) | [STEP](design/rev_f/cad/MotorPass_revF_assembly.step) | [PDF](design/rev_f/drawings/MotorPass_revF_drawings.pdf), [cutting files](design/rev_f/cad/dxf/) |
| Rev E, base station MP-B1 | [FCStd](design/rev_e/engineering/cad_B1/MotorPass_revE_B1.FCStd) | [STEP](design/rev_e/engineering/cad_B1/MotorPass_revE_B1_assembly.step) | [PDF](design/rev_e/engineering/drawings/MotorPass_revE_B1_drawings.pdf) |
| Rev E, with water module MP-E1 | [FCStd](design/rev_e/engineering/cad_E1/MotorPass_revE_E1.FCStd) | [STEP](design/rev_e/engineering/cad_E1/MotorPass_revE_E1_assembly.step) | [PDF](design/rev_e/engineering/drawings/MotorPass_revE_E1_drawings.pdf) |

## 11. Renders and animations

Rev F: [`design/rev_f/renders/`](design/rev_f/renders/), [Blender file](design/rev_f/render/MotorPass_revF.blend) and [script](design/rev_f/render/render.py). Rev E: [`design/rev_e/renders/`](design/rev_e/renders/) and [animations](design/rev_e/videos/). All images are computer renders.

## 12. Technical documentation

- [Operator manual](docs/OPERATOR_MANUAL.md), [wiring guide](docs/WIRING_GUIDE.html), [Arduino setup](docs/ARDUINO_SETUP.md), [bench checklist](docs/BENCH_CHECKLIST.md), [shop-day checklist](CHECKLIST.md)
- Code: `app/` (application), `tpqi_cards/` (motor identity), `tpqi_reports/` (reports), `scripts/` (analysis), `tests/`
- [`CHANGELOG.md`](CHANGELOG.md), [`WITHHELD.md`](WITHHELD.md) (what is not published), [`archive/`](archive/) (superseded work, kept for the record)

Rules the code enforces: single-phase only; never above measured mains, never a locked shaft; an unmeasured value is `null` with a reason, never zero; no pass/fail band without a published standard; raw data is never overwritten.

## 13. Limitations

- No before/after-rewind measurement, so no statement that rewinding improved or degraded any motor.
- No efficiency figures: all tests so far are uncoupled. The loaded test in the app has been checked with simulated signals only.
- Not validated on hardware: the meter's phase accuracy at low power factor, and the automatic over-current cut-off (checked in software and by replay only).
- Seven tests on four motors, at most two per rating.
- The rating of one motor is unresolved.
- Sound levels come from an uncalibrated phone at one position.
- All station and machine designs are unbuilt; their structural results are simulation.

## 14. Future development

- Close the open points of Rev F (shaft and foot sizes of real pump motors, quotations, electrician's check), build one and validate it before any efficiency figure is quoted.
- Accumulate repeat records per motor on MotorPass cards so that change over time can be judged against that motor's own history.
- Photograph every nameplate so that ratings are not left to memory.

---

Development assisted by Claude (Anthropic). No licence is granted: all rights reserved.
