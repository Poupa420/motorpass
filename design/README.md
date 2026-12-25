# MotorPass design versions

Six versions were drawn between 2 and 24 December 2026. Each one was replaced for a reason, and this page gives it. **Rev F is the latest and the one to build.** None has been built: every picture is a computer render and every strength or vibration figure is a calculation.

![All six versions](versions/all_versions.jpg)

## The differences at a glance

| | A | B | C | D | E | **F (latest)** |
|---|---|---|---|---|---|---|
| Idea | open bench | same bench, stiffer | closed cabinet | closed cabinet, anchored to the floor | motor on a heavy isolated base | **compact machine with a brake** |
| Steel or made parts, kg | not recorded | 139 | 381 (whole product) | 457 | 285 (with 122 of concrete base) | **58** |
| Guard | small shaft guard | small shaft guard | hood over the motor | front-opening hood | hinged hood | coupling hood with interlock |
| Water tank (option) | about 70 L | about 70 L | 80 L | cart, 84 L | cart, 65 L | none |
| Loads the motor with | the pump | the pump | the pump | the pump | the pump | **a brake, 0.37 to 2.2 kW** |
| Measures torque and speed | no | no | no | no | no | **yes** |
| Efficiency it can give | pump and motor together | pump and motor together | pump and motor together | prepared only | prepared only | **motor alone** |

The flow meter and pressure gauges of the water tank were drawn in A to C and never bought; D and E only have the connection points. Masses are for the base bench without tank. They are calculated from the models and do not all count the same items, so read them as sizes, not as a ranking.

## Why each version was replaced

**A → B. The frame shook at motor speed.** The simulation put two natural frequencies at 47 and 50 Hz, the running speed of a two-pole pump motor. A tube brace and a stiffer back plate were added.

**B → C. The fix was too small, and the bench was not safe enough.** A finer calculation gave 52.3 Hz, not the 55.7 Hz first reported. Cables and motor were exposed and the controls hung at knee height. The bench became a closed cabinet with a full hood and a console at eye height.

**C → D. Parts collided and one frequency sat near 100 Hz.** A check of the model found 16 places where parts overlapped, and a frame mode at 108 Hz, close to the 100 Hz magnetic force of the motor. The cabinet was redrawn without collisions and fixed to the floor.

**D → E. More steel did not solve the vibration.** With realistic floor anchors the frame still came out at 102 Hz, and the result depended on a floor nobody had measured. Instead of stiffening again, the motor was put on a separate heavy base on rubber mounts.

**E → F. The task changed from holding a motor to testing it.** Versions A to E hold and protect a motor that runs free. Their water tank can load it through a pump, but then the result is for pump and motor together. Rev F measures the motor alone: a second motor works as a brake, a load cell measures the torque, a sensor times each turn of the shaft. The heavy base, the full enclosure and the separate tower are gone.

## The water-tank option

![Water tank in version A and version E](versions/water_tank.jpg)

The simplest way to an efficiency figure needs no torque sensor. The motor drives a pump, the pump moves water from the tank and back, and a valve sets the load. A flow meter and two pressure gauges give the power in the water:

- Water power = density x gravity x flow x head. Example: 30 litres per minute at 20 m head is about 98 W (calculated).
- Efficiency of the set = water power / electrical input power = motor efficiency x pump efficiency.

**Good for:** judging a complete household pump, because this is what the electricity bill pays for. **Not enough for:** judging a winding, because a worn pump and a poor winding look the same. That is why Rev F uses a brake and a load cell.

## What Rev F kept

- From A and B: a simple welded tube frame that a small workshop can make.
- From C and D: controls at eye height, interlocked guard, emergency stop, one model that feeds drawings, parts list and calculations.
- From E: checks against the model for tipping, stiffness and collisions, and prices with their source.
- From the test bench: the same controller, power meter, temperature and vibration sensors, and the same software.

## Files

| Version | Where |
|---|---|
| **F, latest** | [`rev_f/`](rev_f/): [design book, 21 pages](rev_f/MotorPass_RevF_design_book.pdf), [drawings](rev_f/drawings/MotorPass_revF_drawings.pdf), CAD, calculations, costs |
| E, previous | [`rev_e/`](rev_e/): CAD, drawings, renders, animations. Its base and guard are the reference for a vibration-only station |
| A to D | this page and [`versions/`](versions/). The full models are kept offline, because nothing in them should be built any more |

This page as one PDF: [`MotorPass_design_versions.pdf`](MotorPass_design_versions.pdf).

## Still open for Rev F

Shaft and foot sizes of real pump motors, local quotations, the coupling rating, the drive maker's word on continuous braking, an electrician's check and certified test masses. Details in [`rev_f/README.md`](rev_f/README.md).
