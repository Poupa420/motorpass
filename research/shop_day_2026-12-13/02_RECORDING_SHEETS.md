---
title: "Final workshop day, 13 December 2026: recording sheets"
---

# Recording sheets: write in pen, photograph every sheet before leaving

## Sheet A: day setup and checks

| Item | Value |
|---|---|
| Date / arrival time | 13 Dec 2026 · ______ |
| People present (who supervised energised work) | |
| Mains voltage at the socket, multimeter (V) | ________ at ____:____ · ________ at ____:____ (re-read at lunch) |
| Smoke test (option 1) | PASS / FAIL · notes: |
| Kettle cut-off test: kettle ran ~1 s, then a red SAFETY TRIP | yes / no |
| START refused while tripped · *Reset trip* cleared it | yes / no · yes / no |
| Meter phase check: capacitor label µF / clamp-measured µF | ______ / ______ |
| Meter phase check result (PASS / REDO), capacitor discharged | ______ · yes |
| CT calibration: CAL OK banner, clamp readings | yes / no · ______ |

## Sheet B: topology and capacitors (one line per motor, terminal box open, UNPLUGGED)

| Motor | Card ID | Capacitors seen (how many, µF and V on each label) | Centrifugal switch? (rewinder's answer) | Topology (cap-start / cap-start-cap-run / PSC) | Photos taken |
|---|---|---|---|---|---|
| #1 GAMAK 1.5 kW | TPQI-HQ7B8-XEVDK-7 | | | | |
| #2 1.5 kW 4-pole | TPQI-0CBNE-8HN24-E | **label: 50 µF or 40 µF?** | | | |
| #3 KAILSEN 0.74 kW | TPQI-X3WZE-849CN-Q | | | | |

## Sheet C: retest, one per motor

Motor #___ · new folder `13122026#___` · retest of `24102026#___` · card `TPQI-_____-_____-_`

| Step | Value | 24 Oct value (for comparison) |
|---|---|---|
| Hours unplugged before the test | | — |
| Cold R (Ω) + probe temp (°C) | | #1 2.2 · #2 2.3 · #3 5.1 Ω |
| Megger 1 min / 3 min (MΩ) | | #1 ≥ 2000 · #2 ≥ 2000 · #3 363 (1 min) |
| Variac set to (V), measured at the start | | #1 229.4 · #2 223.4 · #3 226.2 V |
| No-load current (A) / power (W) / PF (from the screen) | | #1 8.88 A / 417 W / 0.20 · #2 8.56 A / 653 W / 0.34 · #3 1.94 A / 219 W / 0.50 |
| Run capacitor measured, unplugged, discharged (µF, clamp nF mode) | | #1 37.7 · #2 45.4 · #3 13.7 µF |
| Sweep: steps completed, voltage where it stopped | | — |
| Hot R right after the sweep (Ω) + seconds after OFF | | — |
| Mounting: same as 24 Oct? (bolted, MPU on the DE pad) | | bolted, DE pad |
| Any trip / anomaly | | — |

## Sheet D: measurements for the station drawings (rev C, `17_DOCS/07` part 1)

**Per motor:**

| Motor | A: foot holes across (mm) | B: foot holes along shaft (mm) | H: shaft height (mm) | Foot hole Ø | Body Ø | Length incl. fan cowl | Shaft Ø | Mass (kg) |
|---|---|---|---|---|---|---|---|---|
| #1 | | | | | | | | |
| #2 | | | | | | | | |
| #3 | | | | | | | | |
| Largest pump the shop sees (motor + pump) | | | | | | | | |

**Shop and equipment:**

| Item | Value |
|---|---|
| Variac: size (W × D × H), knob on top or front, mass | |
| Existing SSR: current rating on its label | |
| Supply where the station would stand: socket type (16 A / 32 A, CEE?), RCD present? | |
| Floor: concrete? level over 2 m? | |
| Free space: footprint available, space behind, ceiling | |
| Door width | |
| Present bench: length × depth × height | |

How to measure H: put the motor on a flat surface, measure from the surface to the top of the shaft, then subtract half the shaft diameter.
