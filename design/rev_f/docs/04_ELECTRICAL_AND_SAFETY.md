# 4. Electrical design and safety

Sheets F-07 (power), F-08 (stop chain), F-09 (signals).

## Power path

Wall 32 A, then lockable main switch Q0, then two separate branches.

- **Motor under test:** residual-current breaker 30 mA, contactor K1, SSR, power meter, one of three motor protection breakers (4-6.3 A, 6-10 A, 9-14 A), socket.
- **Brake:** residual-current device 100-300 mA type F or B, breaker, contactor K2, drive, brake motor. The four resistors sit in the ventilated cage.

The drive's manual asks for more than 30 mA for its own residual-current device. Therefore the brake circuit is fixed wiring with a tested earth, never a plug.

## What stops the machine

The stop chain is 24 V and made of wires and contacts. Everything in it drops **both** contactors: emergency stop, hood switch, resistor thermostat 90 °C, overload breakers Q1-Q3, relay K3 of the controller, STOP button. After a power cut nothing restarts by itself.

Software limits (rated current, 120 °C, lost computer) come **on top** and also drop both contactors through K3. They do not replace the hardware.

## Order of a start

1. START closes K1 and K2. Nothing turns.
2. BRAKE switch, in the direction of the motor: the drive brings the shaft to speed.
3. The app switches the motor on. It is already near its speed, so there is no heavy starting current.
4. The knob lowers the drive frequency. The brake holds the motor back: that is the load.

If the direction is wrong the current rises at once and the app trips above rated current. The three motor breakers are the hardware backup.

## Drive settings (INVT GD20-2R2G-S2, manual V1.9)

| Setting | Value | Why |
|---|---|---|
| P00.01 | 1 | run command from the BRAKE switch |
| P00.03, P00.04 | 50 Hz; 25 Hz for 4-pole motors | top speed limit |
| P00.06 | 2 | knob on AI2 |
| P05.38 / P05.40 | 100 % / 86 % | knob left = no load, right = full load |
| P01.08 | 1 | coast at stop |
| P01.18 | 0 | no start by itself after power-up |
| P08.37, P08.38 | 1, 380 V | brake chopper on |
| Motor data | from the brake motor plate, delta 230 V | |

## Hazards and measures

| Hazard | Measure | Left over |
|---|---|---|
| Turning coupling | bolted, hinged steel hood with key switch | the shaft coasts for seconds after opening: **wait for standstill**. No guard lock is fitted |
| Electric shock | earth to every metal part, 30 mA on the motor side, lockable main switch | drive capacitors stay charged: wait the time in its manual |
| Hot resistors | cage, thermostat, IP65 bodies, no plastic near | about 2.9 kW goes into the room at full load: ventilate |
| Motor capacitor | discharge through a resistor before touching | operator training |
| Motor breaking loose | four M10 clamps, 88 times the needed grip (calculated) | check torque before each test |
| Cradle swinging | stop bolt and keeper bolts | none known |
| Machine tipping | safe to 200 N push at 900 mm | bolt down where people lean on it |

**No standard is claimed to be met.** The chain has one channel. Before other people use the machine, a qualified person must do a risk assessment, and may ask for a two-channel safety relay; space is left for it.

## Checks by the electrician before the first power-on

1. Earth continuity from every metal part to the plug.
2. Insulation of the wiring, drive disconnected.
3. Trip test of both residual-current devices.
4. Each contact of the stop chain, one by one: both contactors must drop.
5. Settings of Q1-Q3 and the drive current limit.
