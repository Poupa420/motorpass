# 3. Instrumentation, calibration, validation

## Formulas

Output power = 2π x speed x torque / 60. Efficiency = output / real input power x 100. Input is the real power of the meter, never volts x amps.

## Sensor table

Prices in TRY without KDV, read on 24 December 2026. **No North Cyprus shop publishes prices for these parts: every KKTC price is "quote needed".** Ask first at Velis Trade, Elektrokur, Kıbrıs Hırdavat and Elparts; then order from Turkey.

| Parameter | Sensor | Range | Accuracy | Cost | Priority | Availability |
|---|---|---|---|---|---|---|
| Input power, V, I, PF, Hz, energy | PZEM-004T v3 | 80-260 V, 100 A | 0.5 % (maker) | owned | **essential** | owned; Turkey |
| same, better | panel analyser Entes MPR-24 | 230 V, CT input | read the data sheet before buying | 5,261 | version B | Turkey |
| Shaft torque | 10 kg load cell + HX711 | 14.7 Nm on 150 mm | proven by the weight test, limit 0.5 % of the top load | 185 | **essential** | Turkey |
| same, alternative | rotary sensor DYN-200 | choose 20 Nm | not checked | USD 710 + freight | not needed | international |
| Shaft speed | Hall sensor KY-003 + 1 magnet | to 6000 rpm | 0.1 % after clock check | 33 | **essential** | Turkey |
| same, check | optical hand tachometer | | | price not searched | optional | borrow once |
| Torque check | 5 kg M1 mass + 2 kg | 3.9 to 14.7 Nm | mass class M1 | 1,710 + 1,000 est. | **essential** | Turkey |
| Winding resistance | multimeter | from 0.1 Ω | too coarse below 2 Ω | owned | essential for the safety check | owned |
| same, better | 4-wire ohmmeter | mΩ | | **price unavailable** | version B | quote needed |
| Insulation | 1000 V megger | | | owned | **essential before power** | owned |
| Temperature | 3 x MAX6675 type K | to 1023 °C | 0.25 °C steps | owned | essential for "motor is warm" | owned |
| Vibration | MPU6050 | ±2 g | comparison only | owned | optional | owned |

## Expected uncertainty of efficiency (calculated, k = 2)

| Motor output | with the owned meter | after kettle and capacitor check | with a 0.2 % analyser |
|---|---|---|---|
| 0.37 kW | ±2.2 points | ±2.2 | ±2.2 |
| 0.74 kW | ±1.3 | ±1.2 | ±1.2 |
| 1.1 kW | ±1.0 | ±0.9 | ±0.9 |
| 1.5 kW | ±0.9 | ±0.7 | ±0.7 |
| 2.2 kW | ±0.7 | ±0.6 | ±0.5 |

Small motors are limited by torque, not by the power meter: **a better meter is not the first thing to buy.** Not included: different motor temperature between two tests, and repeatability, which must be measured. A change of half a point cannot be seen with this machine. That is why the app compares two tests only beyond their combined uncertainty.

## Calibration

| What | How | Limit | When |
|---|---|---|---|
| Torque | arm F11 on the cradle; 0, 2 kg at 200 and 250 mm, 5 kg at 200 and 250 mm; up and down | worst point 0.5 % of the largest load; at least 4 points | before the first test, then yearly, and after any work on the cradle |
| Torque zero | before and after every test | 0.03 Nm | each test; the app refuses the result otherwise |
| Current and power | existing clamp procedure; capacitor check for phase error | existing app limits | monthly |
| Speed | board clock against PC clock, automatic | 30 s of running | each test |

Gravity used: 9.7975 m/s² (GRS80 formula, 35.2° N). The standard value 9.80665 would give 0.09 % too much torque.

## Correction for brake losses

Fan and bearing drag of the brake that the cradle does not feel is found from two extra readings: coupled with the brake off, and uncoupled at the same voltage (IEEE Std 114-2010 §5.2.1.1.1). The slope is the one in the standard. The offset form was **derived** here; the printed equation 5 was not available. Without these readings the efficiency is still shown, marked as slightly low.

## Validation before any result is given to a customer

| Step | Pass |
|---|---|
| 1. Weights up and down, three times | all points within 0.5 % of the top load |
| 2. Cradle friction: smallest mass that moves the reading | under 0.05 Nm |
| 3. Speed against a borrowed tachometer | within 0.2 % |
| 4. Same motor, full test on three days | spread of efficiency below the stated uncertainty |
| 5. Motor turned the other way, if its wiring allows | same efficiency within the uncertainty |
| 6. Energy check: input minus winding loss minus no-load rotational loss | agrees with output within 5 % of the input (UNSOURCED limit, first guess) |
| 7. One new motor with a published efficiency | inside maker's tolerance plus our uncertainty |

**No claim of IEEE 114 or IEC 60034-2-1 compliance.** IEEE 114-2010 §4.1 asks for instruments of 0.2 % of full scale for efficiency; the owned meter is 0.5 %.
