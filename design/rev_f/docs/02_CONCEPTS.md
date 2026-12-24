# 2. Concepts, comparison and choice

## Four compact architectures

Masses of C1 and C2 come from the CAD model. C3 and C4 were not drawn; their values are **estimates**.

| | C1 bench unit | **C2 floor unit (chosen)** | C3 folded, belt drive | C4 in-line torque sensor |
|---|---|---|---|---|
| Layout | motor and cradled brake on one rail bed, bolted to a bench; box on the wall | same bed on a bolt-on stand; cabinet and screen on it | brake under the motor, toothed belt | both motors fixed, sensor between two couplings |
| Size, mm | 819 x 400 on the bench | 819 x 510 x 1290 | about 550 x 510 x 1300 | about 1000 x 510 x 1290 |
| Made steel | 41.6 kg | 58.0 kg | about 60 kg | about 50 kg |
| Fabrication | 12 cut plates, 2 rails, 4 cross tubes, 1 lathe job | + 2 end frames, 2 shelf rails, 1 brace | + 2 pulleys, belt tensioner, second bed level | + 2 stiff pedestals, no cradle, finer alignment |
| Cost, version A without KDV | about 69,000 TRY | **70,000 TRY** | about 75,000 TRY | 70,000 TRY less the cradle parts, **plus USD 710** for the sensor, freight and customs |
| Assembly | easy | easy | medium: belt tension | hard: two couplings aligned to the sensor |
| Stability | depends on the bench | 200 N push at shaft height is safe, not bolted | higher weight, narrower | as C2 |
| Maintenance | open, all parts reachable | same | belt wears, hidden brake | sensor returned abroad for repair |
| Expansion | bench space decides | shelf and panel posts are there | little room | good |
| Effect on accuracy | none | none | **belt loss is counted against the motor and cannot be measured** | best in theory |

**Choice: C2.** It costs about 1,000 TRY of steel more than C1 and needs no strong bench. Because the stand is bolted on, **C1 is the same machine without the stand**: a shop with a good bench skips it. C3 fails on accuracy. C4 costs more, depends on import, and the sensor breaks if a motor stalls or is misaligned; the cradle can be repaired in the workshop.

## How to load the motor

| Brake | Judgement |
|---|---|
| **Three-phase motor + drive with brake resistor** | **chosen**. The shop knows motors; load from 0 to 100 % with a knob; 10 Nm at 2850 rpm. Limits: 2.2 kW continuous, needs electrical care |
| Eddy-current disc | an aluminium disc 250 x 8 mm would settle about 255 K above the room at 1.5 kW (calculated). Rejected |
| Same motor fed with direct current | absorbs only about 0.4 kW (calculated). Rejected |
| Motor as generator with capacitors and heaters | cheap, no drive, but the load jumps and can collapse. Kept as a fall-back |
| Friction or rope brake | fades with heat, open moving parts, fire risk. Rejected |
| Water brake or driven pump | pump efficiency unknown. Rejected |

## How to measure torque

| Method | Judgement |
|---|---|
| **Brake housing on four bearings, arm on a load cell** | **chosen**. Checked with weights in ten minutes, parts under 1,000 TRY. IEEE Std 114-2010 §5.2.1 lists stator reaction as an accepted method |
| Rotary torque sensor | good, but USD 710 and factory calibration |
| Motor under test on the cradle instead of the brake | every motor would need balancing on the cradle. Rejected |
| Torque from the drive display | an estimate from current, not a measurement. Rejected |

## Decisions in one line each

1. Brake motor 3 kW, 2-pole, 230 V delta: 10 Nm continuous at the speed of pump motors.
2. Discs of 260 mm on 6201 bearings: friction 0.03 Nm (calculated), all standard parts.
3. Load cell 10 kg at 150 mm = 14.7 Nm. Breakaway peaks go to a stop bolt, not to the cell.
4. The hood covers the coupling only. The motors stay open for cooling and cleaning.
5. The laptop is the display. A 20 x 4 character screen on the machine shows power, current, torque and speed.
