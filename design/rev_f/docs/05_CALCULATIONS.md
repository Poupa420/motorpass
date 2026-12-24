# 5. Calculations

All values are **calculated** by `calc/calc.py` from the CAD dimensions. Brake motor data are **assumed** textbook values. Nothing is measured.

## Load points

| Motor | Torque Nm | Drive current A | Heat in resistors W | Result |
|---|---|---|---|---|
| 0.37 kW, 2800 rpm | 1.26 | 4.4 | 104 | ok |
| 0.74 kW, 2800 rpm | 2.52 | 4.6 | 467 | ok |
| 1.1 kW, 2800 rpm | 3.75 | 5.0 | 813 | ok |
| 1.5 kW, 2890 rpm | 4.96 | 5.6 | 1192 | ok |
| 2.2 kW, 2850 rpm | 7.37 | 7.0 | 1833 | ok: **upper limit claimed** |
| 3.0 kW, 2850 rpm | 10.05 | 8.8 | 2538 | only after the drive maker agrees |
| 1.5 kW, 1400 rpm | 10.23 | 8.4 | 1066 | ok |
| 2.2 kW, 1420 rpm | 14.79 | 11.5 | 1567 | **not possible** (drive limit 10 A) |

Resistor bank 4 x 40 Ω 1 kW, two strings of two = 40 Ω. The drive allows 21 Ω or more. Each resistor works at 66 % of its rating at the drive's limit.

## Torque measurement

| Item | Value |
|---|---|
| Full scale | 10 kg x 9.7975 x 0.150 m = 14.7 Nm |
| Used by 10 Nm | 70 % |
| Friction of the four bearings | 0.029 Nm |
| Force on each bearing | 99 N; static rating 3100 N |
| Cradle turn at the stop | 0.33° |
| Breakaway 25.6 Nm (2.5 x rated) | 149 N on the stop bolt, arm stress 1 MPa |

## Structure

| Case | Lowest modes Hz | Side push of 100 N |
|---|---|---|
| 7 kg motor | 38, 46, 97 | 0.02 mm |
| 24 kg motor | 34, 42, 76 | 0.02 mm |
| 45 kg design mass | 31, 37, 67 | 0.02 mm |

Running speeds are 47-50 Hz (2-pole) and 23-25 Hz (4-pole). The gap from 42 or 46 Hz to 48 Hz is small for 2-pole motors: **knock test on the finished machine**; stiffen or bolt down if a mode is within 10 % of the running speed. The model was checked against two textbook cantilever cases inside the script. A finite element study was not made: stresses are around 1 MPa, stiffness decides.

| Other | Value |
|---|---|
| Clamp grip against needed | 2250 Nm against 25.6 Nm |
| Smallest shaft (14 mm) at breakaway | 47 MPa shear |
| Push at 900 mm to tip, empty / with 24 kg motor | 300 / 365 N |
| Safe push with factor 1.5 | 200 / 243 N |

## Equations used by the program

| Check | P = 2π n T / 60 | Brake correction |
|---|---|---|
| Units | (1/s)(Nm) = W | (Nm/W)(W) - Nm = Nm |
| Limit | no torque or no speed gives zero output | a brake without hidden friction gives zero correction |
| Independent | the IEEE 114 form n T / 9.549 agrees | a made-up brake with 0.12 Nm hidden friction is recovered to 0.002 Nm (`tests/test_loaded_test.py`) |
