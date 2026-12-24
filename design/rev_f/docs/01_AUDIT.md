# 1. Audit of the existing design

Read: Rev E FreeCAD models, STEP, drawings, bill of materials, price list, structural decks and results, firmware, application, test data of 24 October and 13 December 2026, deviations log.

## Main finding

**Rev E cannot measure efficiency.** It holds and guards a motor running free. It has no way to load the shaft and no torque measurement. All seven recorded tests are uncoupled, so they give losses at no load and nothing more. That was correctly stated in the study; the machine was simply built around the wrong task.

| Rev E (MP-B1) | Value |
|---|---|
| Size | 1591 x 737 x 1682 mm |
| Made parts | about 285 kg: concrete base 122, frame and guard 104, electrical tower 54 |
| Motors it holds | 7 to 24 kg |
| Lines of the bill with a price | 17 of 36 |
| Steel / polycarbonate / feet in that list | 15,007 / 7,881 / 6,566 TRY |

## Decision for each part

| Part | Decision | Reason |
|---|---|---|
| Concrete base and rubber buffers | **remove** | made for vibration research, not for efficiency; buffer stiffness was never known |
| Full polycarbonate guard | **remove** | only the coupling needs a guard: a 0.7 kg perforated steel hood |
| Separate electrical tower | **remove** | tips over when not tied down (safety factor 0.19). Cabinet goes under the bed |
| Water module (MP-E1) | **remove** | heats and measures nothing needed here |
| Arduino Mega, PZEM meter, 3 thermocouples, accelerometer, SSR | **keep** | owned, tested, supported by the app |
| INA226 code | leave unused | hardware destroyed earlier (log D-77/D-78) |
| Speed by counting pulses for 0.2 s | **replace** | one pulse is 300 rpm. The new firmware times each turn |
| Desktop app, ID cards, reports, raw logs | **keep and extend** | working and covered by tests |
| Torque sensor, brake, load control | **missing: add** | without them there is no output power |
| Winding resistance after the test | **weak: improve** | a multimeter reads about 0.1 Ω steps; a 4-wire meter is listed for version B without a price |

## Weak points found in Rev F itself while drawing it

| Found | Corrected |
|---|---|
| Stand had a natural mode at 50 Hz, the running speed | end diagonals, bigger foot bars, 800 mm bed: modes now 34, 42 and 76 Hz with a 24 kg motor |
| Calibration arm of 500 mm overloaded the cell with 5 kg | holes at 200, 250, 300 mm |
| After a software cut-off the brake drive would keep turning the shaft | relay K3 in the stop chain: every stop drops motor and drive |
| The 2.2 kW drive cannot catch a motor that is already spinning (manual: 4 kW and up) | the brake brings the shaft to speed first; the app refuses Motor ON while the shaft stands still |

Modes at 34 to 42 Hz are below the running speed: the machine passes them during run-up and coasts through them at stop. Bolt the feet to the floor if they are felt.
