# 6. Manufacture, assembly, operation

## Tools

Tape, square, level, MIG or stick welder, drill press to 14 mm, taps M8 and M10, angle grinder, torque wrench. Outside work: laser or plasma cutting from the DXF files, one lathe job.

## Manufacture

1. **Before cutting:** buy the brake motor, coupling and load cell. Compare them with `cad/spec.py`. Change the holes of F10 to the cell you have.
2. Cut the plates F01-F12 from `cad/dxf/` (thickness and quantity on sheets F-04, F-05).
3. Lathe: clamp F01 and F02 together, turn the edge to 260 mm. Roundness here is torque accuracy.
4. Cut the tubes from the list on sheet F-03.
5. Weld the bed flat on a table. The rail tops must be level within 0.5 mm.
6. Weld the stand. Drill, remove burrs, paint. Keep the earth points bare.
7. Bend the hood and the cage (sheet F-06).

## Assembly

1. Bolt the bed on the stand, or on a bench. Level it.
2. Mount roller plates F05 with the four bearings. Lay the cradle on them.
3. Bolt the brake motor on F03. Shim until the shaft is in the middle of the discs within 0.2 mm.
4. Fit the keeper bolts with 3 mm of play, then load cell, arm F04 and stop plate F12.
5. Roll the cradle by hand. **It must move freely and never touch anything but the cell.**
6. Lead the brake cable in a loose loop of 300 mm.
7. Mount cabinet, cage and panel. The electrician does the wiring and the checks of chapter 4.
8. Load firmware D256. Do the torque calibration.

## Test of one motor (about 90 minutes)

1. **Standard test first:** resistance, insulation, run without load. Stop here if insulation is bad. Write down the no-load power and the direction of rotation.
2. Main switch off and locked. Bolt the motor down with the right risers, set the coupling within 0.2 mm with 1-2 mm of end play, close the hood.
3. Plug into the socket whose range contains the nameplate current. Set the breaker to that current.
4. In the app: *Loaded test (efficiency)* and follow the seven steps on the screen.
5. Keep the current at or below the nameplate. Let the motor get warm, then record about 100, 75, 50 and 25 % load, highest first.
6. Record the idle point with the BRAKE switch at 0, stop, take the zero again. The report is made automatically.

**Never:** open the hood while the shaft turns, load above the nameplate current, block the shaft, switch the brake on while a motor is already running.

## Maintenance

| When | What |
|---|---|
| each test | cradle moves freely, clamps tight, hood switch stops the machine |
| monthly | test buttons of the residual-current devices, emergency stop, K1 and K2 both drop |
| yearly | torque calibration, bearings, coupling spider, earth test by an electrician |

The accelerometer, thermocouples, load cell and speed sensor each have their own plug and can be changed without opening the cabinet.
