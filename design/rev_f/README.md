# MotorPass Rev F: compact motor efficiency test machine

**Status: design. Nothing in this folder has been built, bought or measured.** Latest of six versions: [why each one was replaced](../README.md).

![Rev F, render](renders/hero.jpg)

## The question, answered

*Can a local workshop in North Cyprus manufacture this machine at a realistic cost, connect a motor, safely apply a controlled mechanical load, measure electrical input and mechanical output, calculate actual efficiency, and produce a repeatable technical report?*

**Yes for foot-mounted single-phase motors from 0.37 to 2.2 kW, once the seven open points below are closed.** No open point needs a special technology. Each one needs a quotation, a measurement or a signature.

| Part of the question | Answer |
|---|---|
| Manufacture locally | 58 kg of standard tube and 12 laser-cut plates. Basic welding, a drill, one lathe job |
| Realistic cost | Version A about **70,000 TRY** without KDV (84,000 with 20 % KDV). About 60,000 if the shop uses a 3 kW three-phase motor it already has. One third is estimated, not quoted; freight and customs are not included |
| Connect a motor | Clamps for IEC frames 71 to 100. **Pump motors with no feet or a long pump shaft need an adaptor that cannot be drawn until those shafts are measured** |
| Controlled load | Second motor as a brake, drive with brake resistor, one knob |
| Input and output | Real power from the meter; torque from a load cell on a 150 mm arm; speed from the time of each shaft turn |
| Actual efficiency | Calculated only when torque, speed and power were all measured. Expected uncertainty about ±2.2 points at 0.37 kW, ±1 at 1.1 kW, ±0.7 at 2.2 kW (calculated, k = 2) |
| Repeatable report | PDF from the app, with every reading, the uncertainty and the reasons when a value is missing |

## What still prevents the first test

1. **Shaft ends and feet of real pump motors** are not recorded. Measure five motors: shaft diameter and length, foot holes, shaft height.
2. **Local quotations**: cutting, lathe, cable set, electrician, freight.
3. **Coupling torque rating** and measured hub length from the seller.
4. **Drive maker's confirmation** that 2.2 kW continuous braking is allowed with a 40 Ω bank. 3 kW is not claimed.
5. **A qualified electrician** must check the wiring, the earth and the shop supply (32 A).
6. **Test masses** with a certificate, or steel weighed on a verified scale.
7. **Hole pattern of the load cell** that is really bought (plate F10).

## Files

| File | Content |
|---|---|
| `MotorPass_RevF_design_book.pdf` | everything below plus the drawings, one file to print |
| `docs/01_AUDIT.md` | what was wrong with the earlier designs, what is kept |
| `docs/02_CONCEPTS.md` | four architectures, three brake types, torque methods, choice |
| `docs/03_INSTRUMENTATION.md` | sensor table, uncertainty, calibration and validation |
| `docs/04_ELECTRICAL_AND_SAFETY.md` | circuits, stop chain, drive settings, hazards |
| `docs/05_CALCULATIONS.md` | loads, stiffness, heat, stability |
| `docs/06_BUILD_AND_OPERATE.md` | manufacture, assembly, test procedure, maintenance |
| `docs/07_COST.md` | versions A and B, what is quoted and what is estimated |
| `drawings/MotorPass_revF_drawings.pdf` | nine A3 sheets |
| `cad/` | FreeCAD model, STEP, DXF for cutting, one dimension file `spec.py` |
| `calc/`, `cost/` | scripts and their results |

Software and firmware: `app/loaded_test.py`, `app/ui/loaded_test_dialog.py`, `tpqi_reports/loaded.py`, `firmware/tpqi_rig/` (build D256).

Rebuild: `python calc/calc.py`, `freecadcmd cad/build.py`, `python cost/cost.py`, `python drawings/draw.py`, `python docs/book.py`.
