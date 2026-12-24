---
title: "TPQI / MotorPass: final workshop day, 13 December 2026"
---

# Final workshop day: run sheet (print this) — SUPERSEDED by 01_RUN_SHEET_v2 (12 Dec, safety review)

**Supersedes:**

- `tpqi_bench/CHECKLIST.md`, which still lists the banned before/after rewind pair;
- `WORKSHOP_CHECKLIST_v2` (2 Dec).

Prepared 12 Dec 2026 from the code, the launcher, the 24 Oct records and the corrected report.

**Goal of the day.** Leave with the evidence the report still lacks:

- (1) **a second test day** of the same motors, which turns within-session repeatability into between-day repeatability and gives each MotorPass card its first real comparison;
- (2) the **meter phase check**;
- (3) the **hardware cut-off test**;
- (4) the **capacitor and topology confirmation** of motors #2 and #3;
- (5) **voltage–current steps** for motors #2 and #3;
- (6) the **dimensions** for the station drawings.

## Safety, every time (unchanged)

- The motor is **UNCOUPLED**: nothing on the shaft.
- **Never above the measured mains voltage.** **Never a locked shaft.**
- **UNPLUG before touching.** The software OFF (SSR) and the variac do **not** isolate the motor.
- **Discharge every capacitor** before touching it.
- The workshop owner (or another person competent with mains work) is present whenever something is energised.

## MUST DO, in this order

| # | Task | Equipment | What to record | Time | Output |
|---|---|---|---|---|---|
| 1 | Set up: rig, laptop, both USB cables (**Mega first, then the PZEM**), mains through RCD + MCB, E-stop in reach | Rig, laptop + charger, RCD/MCB lead | Mains voltage at the socket (multimeter) → sheet A | 20 min | Rig ready |
| 2 | **Hardware cut-off test.** `cd tpqi_bench` then `./tpqi.sh` → **1**. Smoke test, then the kettle test with a 1.0 A nameplate (instructions are on the screen) | Rig, kettle with water | PASS/FAIL of each step → sheet A | 15 min | First hardware proof of the cut-off (report §8.4 / §16 item 6). **FAIL → no motor tests today**; do only tasks 5 and 9 |
| 3 | **Meter phase check.** `./tpqi.sh` → **2** → toolbar *Calibration ▾ → Meter phase check (run capacitor)*. **No motor**: one loose run capacitor alone in the motor socket. Switch ON → 10 s → *Read meter now* → OFF → **discharge** → type µF → *Check* | 1 run capacitor (shop stock, ≥ 400 V), clamp meter in nF mode | µF label, measured µF, PASS/REDO → sheet A | 10 min | Decides whether the no-load rotational estimates at PF 0.2–0.5 hold (34.8 W per degree of meter phase error) |
| 4 | **CT calibration of the day.** Same app: *Calibration ▾ → CT calibration (kettle + clamp meter)* | Kettle, clamp meter | Clamp readings typed; CAL OK | 10 min | Today's currents are calibrated today, not with the 24 Oct factor |
| 5 | **Topology + capacitor labels** of motors #1, #2, #3 (if at the shop): open the terminal box, photograph it and the capacitor labels, count the capacitors, and ask the rewinder: start cap? run cap? centrifugal switch? **Read motor #2's label: 50 or 40 µF?** | Phone, screwdriver | Sheet B per motor | 15 min | Resolves audit findings F-02 / F-12 (records conflict) |
| 6 | **Retest motor #1** (GAMAK 1.5 kW, card `TPQI-HQ7B8-XEVDK-7`). See the per-motor procedure below | Rig, variac, multimeter, megger | Sheet C | 45 min | Between-day repeatability; first real card comparison |
| 7 | **Retest motor #2** (1.5 kW, 4-pole, card `TPQI-0CBNE-8HN24-E`). Its 24 Oct no-load run lasted only **8 s**: today run the full no-load time | same | Sheet C | 45 min | Replaces the weakest data point in the report; first V–I curve of a 4-pole motor |
| 8 | **Retest motor #3** (KAILSEN 0.74 kW, card `TPQI-X3WZE-849CN-Q`). Bolt it the same way as on 24 Oct (it has a three-legged frame); note how | same | Sheet C | 45 min | Repeatability on the smallest motor; V–I curve tests the low capacitor (13.7 of 20 µF) |
| 9 | **Measurements for the station drawings** (motors, variac, bench, supply, floor) | Tape, steel rule or vernier, phone | Sheet D | 40 min | Turns every [W] dimension of the rev C drawings into a measured one |
| 10 | **Backup.** Copy the whole `Desktop/TPQI_Data` folder to the USB stick. Check that the new `13122026#…` folders are on it | USB stick | — | 10 min | Raw data cannot be re-taken |

**If motors #1–#3 are no longer at the shop**, tasks 6–8 become: test **one or two rewound motors that are already finished** and on the shelf as **new** MotorPass cards (do not look for a motor that needs rewinding).

- This adds V–I curves and grows the sample from 3.
- It does **not** give a between-day comparison. Say so in the report.

**Total MUST DO:** about **4 h 15 min** with three retests, plus 45 min buffer, so **about 5 h**.

## Per-motor procedure (tasks 6–8)

Use the familiar test program (`./tpqi.sh` → **2**). Link the folder to the card afterwards (end of the day, or at home; see §"After the day"). This keeps the day simple.

1. **Motor cold ≥ 2 h and unplugged.** It has been on the shelf.
2. *Start* → motor ID = today's date `13122026#N`, then *What is this motor? → retest of* `24102026#N`.
3. Nameplate: **rated current filled** (#1 10 A, #2 10 A, #3 4.6 A). The cut-off needs it.
4. **Cold R** with probe temperature (multimeter).
5. **Megger 1 min + 3 min** (1000 V). Discharge afterwards.
6. **Set the variac to the 24 Oct supply voltage** before *Start*, if mains allows: **#1 229 V, #2 223 V, #3 226 V**, within ±3 V.
   - The card comparison refuses electrical features if the voltage differs by more than 3 V.
   - **Never above mains.**
   - **Motor #1:** its current rises as V^4.9 and reaches the 10 A nameplate at about **235 V**. The cut-off **will** trip it if fed above about 234 V. At 229 V it draws about 8.9 A.
7. **No-load run** (full length; hands off 30 s after it stops) → **operational run**.
8. **No-load sweep** (toolbar *No-load sweep*): type the wall voltage, set the variac to the ceiling shown, then each step 10 V down, ≥ 20 s each.
   - It stops by itself at the first current rise.
   - **4–6 steps are enough.**
   - **Hot R right after:** UNPLUG → multimeter → type R + seconds.
9. Skip today: cycling, Sub-D finger-tight, expert grade, customer hours, seeded fault, the 30-min thermal run. They are already recorded, withdrawn, or not worth the time (see the handover).

## DO IF TIME PERMITS (in this order)

| Task | Why | Time |
|---|---|---|
| A finished rewound motor from the shelf as a **new** card (standard test + sweep) | More V–I curves; a fourth motor in the fleet | 45 min |
| Fix the printed QR stickers (`PRODUCT_SYSTEM_2026-12-03/03_IDENTITY_CARDS/stickers/*.png`, printed tonight) on the terminal-box lids of #1–#3 | The card system is physically demonstrated | 5 min |
| Photograph the whole rig from front, side and top with a tape measure in view | Evidence for the report and the station design | 5 min |

## ABANDON (not possible or not worth it)

- **Before/after rewind, new twin, searching for a motor to rewind:** banned by the owner.
- **RPM / tachometer, coast-down as speed:** no instrument; EQ-47 is not verifiable.
- **Second vibration sensor, phone SPL:** removed; SPL is not useful (audit).
- **Pump-coupled or loaded tests, locked rotor, efficiency:** hard limits R12.
- **Energy / TL per year:** withdrawn; in-service loss is never measured.
- **Building or wiring the rev C station or its contactor / E-stop circuit:** a design for later, not for tomorrow.

## Needs the workshop owner or qualified electrical supervision

Tasks 2, 3, 4 and 6–8: anything energised, the 1000 V megger, capacitor discharge.

Tasks 1, 5, 9 and 10 do not, but opening the motor terminal boxes (5) is done **unplugged**.

## Bring

- **Rig:** Mega, PZEM + 9-turn CT loop, SSR + heatsink, 3 × MAX6675, MPU6050, cables, RCD/MCB lead.
- **Computing:** laptop + charger, 2 USB cables, USB stick.
- **Instruments:** multimeter, clamp meter, Meco-G megger.
- **Loads:** kettle; 1 loose run capacitor (or use the shop's).
- **Hand tools and measuring:** tape measure (≥ 3 m), steel rule / vernier, spanners for the motor bolts, screwdriver for the terminal boxes.
- **Paper and phone:** printed run sheet + recording sheets + pen; phone (photos); printed stickers (optional).
