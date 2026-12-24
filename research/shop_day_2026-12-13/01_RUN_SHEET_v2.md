---
title: "Final workshop day, 13 Dec 2026: run sheet v2 (supersedes v1)"
---

# Final workshop day: run sheet **v2**

**What changed from v1** (safety review of 12 Dec evening):
- the variac: its model and rating are not yet documented (the variac is not known to be faulty: on 24 Oct it ran motor #1 at 178–229 V without incident). Record the rating plate first; it is **GO** once the 5 checks in step 0 pass;
- an insulation-test procedure is added;
- the limits of the kettle test are stated;
- a capacitor discharge method is required;
- the instrument models are recorded.

v1 is kept unchanged for traceability.

**Rule for the whole day:** the workshop owner, or a person competent with mains work, approves and supervises every energised step. **If they say no, it is no.** Nothing on this sheet overrides their judgement because it is the last day.

## Safety, every time

- **Motor:** UNCOUPLED, never a locked shaft.
- **Voltage:** never above the measured mains voltage.
- **Isolation:** UNPLUG before touching. The SSR, the software OFF and the variac do **not** isolate.
- **Capacitors:** discharge each one with the agreed method (step 0) and confirm 0 V with the multimeter (DC and AC ranges) before touching it.

## Step 0: verify before anything is energised (20 min, MUST, no power needed)

| Check | Record on sheet A | If it fails |
|---|---|---|
| **Variac: physical condition and rating plate.** (1) Condition: case undamaged, knob and brush move smoothly, no burn marks or smell, leads intact. (2) Rating plate: make, model, input V, output V range, **rated output current (A)** and/or VA, fuse. Photograph it | photo + values | (3) **Suitability:** GO for #1/#2 if the rated output current is **≥ 12 A** (they draw 8.6–8.9 A at no load, plus a start-up surge of about 1 s; ask the supervisor if the plate gives a short-time rating). GO for #3 if **≥ 6 A** (1.9 A at no load, 4.6 A nameplate). Below that: use the variac only for the motor(s) it suits, and run the others on direct mains |
| Variac installation: (4) supply through the RCD (30 mA) + MCB; protective earth connected to its case (multimeter continuity case ↔ plug earth pin, unplugged); a plug or switch that disconnects it; output goes only to the rig's motor socket; the supervisor agrees. (5) Remember: a variac is an autotransformer, so its output is **not isolated** from mains. That is normal for this test; the RCD, "unplug before touching" and never touching live parts handle it | yes/no | If a check fails or is unclear: run motors on direct mains today, and record what is missing |
| **Clamp meter:** make, model, range, stated accuracy (label or manual) | photo | Still usable, but the calibration has an unknown class: write that |
| **Insulation tester:** make, model, **available test voltages** (is there a 500 V position?), ranges | photo | Not confirmed: skip the IR step |
| **Capacitor discharge method** agreed with the supervisor (bleed resistor about 10 kΩ / 5 W on insulated leads, or the shop's tool) | method | **No agreed method: skip task 3 and any capacitor handling** |
| E-stop, RCD test button, MCB present on the rig supply | yes/no | Missing: NO-GO for every energised step |
| **Named supervisor** (name, role or qualification), **who switches off the mains and where** (isolation point), emergency phone number, one E-stop press rehearsed before the first energised step | names + place | No named supervisor: NO-GO for every energised step |
| **Per-motor ceilings written on sheet C:** voltage ≤ measured mains (re-read at lunch); current ≤ nameplate (#1 10 A, #2 10 A, #3 4.6 A). The software trips at these as well, but write them down | values | — |

## MUST DO (in this order)

| # | Task | What it establishes (and what it does NOT) | Time |
|---|---|---|---|
| 1 | Mains voltage at the socket (multimeter); repeat at lunch | Ceiling for the day | 5 min |
| 2 | **Smoke test + kettle cut-off test** (`./tpqi.sh` → 1), supervised | **Establishes:** with a resistive load and a 1.0 A nameplate, software over-current detection → `M0` → SSR opens, plus latch and reset. **Does NOT establish:** protection against an SSR failing short; behaviour with motor inrush or inductive current; the temperature trip; the sweep trips; response time with a motor. Report it as *a partial hardware test of the cut-off* | 15 min |
| 3 | **Meter phase check** (`./tpqi.sh` → 2 → *Calibration ▾ → Meter phase check*), supervised, capacitor rated ≥ 400 V AC, **only if step 0 agreed a discharge method** | Measures the PZEM's phase error at PF ≈ 0. This decides whether the low-PF power readings (PF 0.2–0.5) can be trusted | 10 min |
| 4 | **CT calibration** (kettle + clamp) | Current gain at PF ≈ 1 against the clamp meter of step 0. **It does not validate active power at low PF** (that is task 3) | 10 min |
| 5 | **Topology and capacitor labels** of #1–#3, terminal boxes open, motors **UNPLUGGED** | Settles the conflicting records (cap-start vs run capacitor; motor #2 label 50 or 40 µF) | 15 min |
| 6–8 | **Retest #1, #2, #3** (see the per-motor rules) | **Between-day repeatability** (the only repeatability so far is within one day); the first real card comparisons; V–I steps for #2/#3 **only if the variac passed step 0** | 45 min each |
| 9 | Measurements for the station drawings (sheet D) | Real dimensions instead of assumptions | 40 min |
| 10 | Copy all of `Desktop/TPQI_Data` to the USB stick | Backup | 10 min |

**Total ≈ 5 h.** If the variac is not used, it is about 30 min shorter: no voltage steps.

## Per-motor rules (tasks 6–8)

1. **Cold R** (multimeter), with the probe temperature. Motor unplugged and cold ≥ 2 h.
2. **Insulation (IR), only if step 0 confirmed the tester:**
   - motor **disconnected from the rig** (the PZEM and SSR must not see the test voltage);
   - winding-to-frame;
   - use **500 V DC if the tester has it** (recommended for windings rated < 1000 V; IEEE 43 cited SECONDARY), else 1000 V with the supervisor's approval;
   - 1 min and 3 min readings;
   - **discharge the winding afterwards** (most testers do this automatically: wait for it);
   - write "≥" when the display is over-range.
3. **Supply voltage:**
   - **Variac GO (step 0 passed for this motor):** set it to the 24 Oct voltage (#1 229 V, #2 223 V, #3 226 V, ±3 V), never above mains. The card comparison needs this.
   - **Variac not used for this motor:** direct mains. Record the voltage. If it differs from 24 Oct by more than 3 V, the card will say NOT COMPARABLE for power. That is honest; do not fix it any other way.
   - **Motor #1 on direct mains:** if the mains is **above 234 V, do NOT run motor #1.** It exceeds its 10 A nameplate current with no load, and the cut-off will (correctly) trip it.
4. No-load run → operational run (full length; hands off 30 s after stop).
5. **Voltage steps only where the variac is GO for that motor:** 4–6 steps down, ≥ 20 s each; the sweep stops by itself at the first current rise.
6. **Hot R** right after: UNPLUG first.
7. **Not today:** cycling, the finger-tight vibration test, the expert grade, customer hours, the seeded fault, the 30-min thermal run.

## DO IF TIME PERMITS

- A finished rewound motor from the shelf, as a **new** card. Same rules.
- Stickers on #1–#3.
- Photos of the whole rig with a tape measure in view.

## DO NOT DO

- Before/after rewind, twin, or searching for a motor to rewind.
- RPM, coast-down as a speed measure, phone sound readings.
- Any loaded, pump-coupled or locked-rotor run.
- Building or wiring the rev C station.
- Any step the supervisor does not approve.

## VERIFY FIRST, THEN GO (GO once the condition is met)

| Step | Condition to go |
|---|---|
| Variac use with a motor | Step 0 checks (1)–(5) passed and its rated output current suits that motor (≥ 12 A for #1/#2, ≥ 6 A for #3); then **GO** within these limits, supervised |
| Meter phase check | Agreed capacitor discharge method + capacitor ≥ 400 V AC + supervisor |
| Insulation test | Tester model and voltage confirmed; motor disconnected from the rig |
| Any energised step | E-stop + RCD + MCB in the supply; supervisor present |
