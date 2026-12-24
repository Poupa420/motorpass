> **Operators: use `tpqi_bench/CHECKLIST.md` (printed as `CHECKLIST.pdf`) and `./tpqi.sh` on shop day (D-224/D-226).** Every command in this file now has an app button or a launcher menu number; this file is the technical reference.

# WORKSHOP DAY — FINAL VISIT (checklist + paper data sheet)

Built 2026-11-18 (D-218). Print this, take a pen, and fill the sheet **even when the app records**. Paper is the backup (R7).
Rules (R12): only the equipment below, every motor **UNCOUPLED**, **never above measured mains**, never a locked shaft, never above nameplate current.
The app opens the SSR automatically (D-209): over I_N, probe > 120 °C, sweep over the ceiling, current jump. A trip **latches** until you press **Reset trip**.

Equipment: Arduino Mega rig (firmware D181), PZEM-004T v3 on its USB cable, 3 × MAX6675, MPU6050, multimeter, clamp meter, Meco-G megger (1000 V), the shop's variac, a kettle or heater, a spool of the shop's winding wire.

---

## 0. AT HOME, the day before (rig plugged in) — about 20 min

```bash
cd "/home/user/Claude/Projects/CAPSTONE & CAREER/tpqi_bench"
PY="/home/user/Claude/Projects/CAPSTONE & CAREER/tpqi_bench/.venv/bin/python"

# 1. Smoke test: firmware build ≥ D181, PZEM frames, SSR toggles, watchdog cuts after 5 s
"$PY" scripts/hardware_smoke_test.py --port /dev/ttyUSB0 --pzem-port /dev/ttyUSB1 --toggle-ssr --check-watchdog

# 2. A separate data folder so the test motor never enters the fleet, with your CT calibration copied in
mkdir -p ~/Desktop/TPQI_HomeTest/calibration
cp ~/Desktop/TPQI_Data/calibration/ct_*.json ~/Desktop/TPQI_HomeTest/calibration/

# 3. Launch the app on the home-test folder
"$PY" -m app.main --port /dev/ttyUSB0 --pzem-port /dev/ttyUSB1 --data-dir ~/Desktop/TPQI_HomeTest
```

**4. End-to-end trip test with a kettle** (fill it with water first):

1. In the app, create a new motor with today's date as the ID, e.g. `17112026#1`.
2. Enter the nameplate. **Rated current I_N = 1.0 A**, 230 V, 0.1 kW, class F, no pump.
3. Check that the top banner is green, **CAL OK**. If it is red, the app refuses to switch on, and that is correct.
4. Plug the kettle into the rig's motor socket.
5. For the cold R step, enter the kettle's resistance from the multimeter (about 25 Ω; any value works for this test). Then go to **Cold-start PF** and press **Start**.
6. **Expected:**
   - the kettle runs about 1 s (start blank), then the **SSR opens within about 0.4 s more**;
   - a red **SAFETY TRIP** banner shows "over-current: 8.7 A > nameplate I_N 1.00 A …";
   - the kettle goes quiet.
7. Press **Start** again. **Expected:** "MOTOR NOT STARTED — SAFETY TRIP latched", and the kettle does not switch on.
8. Press **Reset trip**. The banner disappears.
9. Check the record:
   ```bash
   cat ~/Desktop/TPQI_HomeTest/data/*/trip.json
   grep -h "SAFETY TRIP\|REFUSED" ~/Desktop/TPQI_HomeTest/data/*/session_log.txt ~/Desktop/TPQI_HomeTest/logs/*.log
   ```

**PASS:**
- the SSR opened by itself in about 1.5 s or less after Start;
- the trip latched (step 7);
- `trip.json` exists.

**If any check fails, do not test motors at the shop.** Bring the log.

Launch command for shop day (the real data folder):

```bash
cd "/home/user/Claude/Projects/CAPSTONE & CAREER/tpqi_bench"
"/home/user/Claude/Projects/CAPSTONE & CAREER/tpqi_bench/.venv/bin/python" -m app.main --port /dev/ttyUSB0 --pzem-port /dev/ttyUSB1
```

---

## 1. AT THE SHOP — before any motor (10 min)

- [ ] Smoke test passes (command 1 above).
- [ ] **Mains at the wall** with the multimeter: ______ V at __:__. This is the variac ceiling; the app takes the minimum of this and the no-load median.
- [ ] **Kettle check at PF ≈ 1** (priority 6, but do it first: it proves the meter). Use the **Calibration** menu, with **no motor loaded**. Compare PZEM A with the clamp A (sheet D).
- [ ] **Meter phase check at low PF (D-222, court 2026-11-18 condition 1). Do this before any motor.** It uses the **Calibration** menu with no motor loaded.
  1. Plug **only a motor run capacitor** into the rig's motor socket through a plug lead. Use one rated ≥ 400 V AC, with an intact case, 16–30 µF. True power ≈ 0, so whatever watts the PZEM shows is its phase error.
  2. Switch on, wait 10 s, and write V, I, P on sheet D. Expect I ≈ V·2π·50·C, about 1.4 A for 20 µF.
  3. Switch off. **Discharge the capacitor** the way the shop does for every motor capacitor, **before touching it**.
  4. At home, run `"$PY" -m scripts.phase_check <V> <I> <P> <µF>`. From then on, the energy report lowers every bound by the measured phase error.
- [ ] Variac: confirm that its output dial can exceed mains. **Always set it to the ceiling with the motor OFF before pressing Start.**

## 2. Priority order (do as many as the day allows, in this order)

| # | What | Why |
|---|---|---|
| 1 | **Every new motor**: full protocol + variac sweep + coast-down | the energy-loss method on new data |
| 2 | **Any motor that still runs before the shop repairs it**: full protocol BEFORE, then AFTER the rewind (`link_retest.py NEW OLD retest`) | court condition 3: one real TPQI v2 verdict |
| 3 | **A new identical motor in stock**: full protocol as the twin reference (`link_retest.py TWIN MOTOR twin`, then `set_tpqi_reference.py`) | a v2 reference |
| 4 | **Motors 24102026#1–#3 if still at the shop**: retest path (below) | court condition 2: second-day cold R, re-rank |
| 5 | **Seeded-fault check** on ONE motor that has a sweep | validates the copper-loss path |
| 6 | PZEM vs clamp on the kettle (§1) | meter check |

### Full protocol, per motor (the app guides each step)

1. Nameplate (photo too). **I_N is mandatory**: without it the app refuses to switch on.
2. Inspection, including **topology** (cap-start / cap-start-cap-run / PSC). For cap-start-cap-run and PSC motors, during the no-load run **clamp the main lead and the aux lead separately** and write both currents (sheet B). The aux-winding I²R is then separable.
3. Expert grade from Expert Ertuğrul, **blind** (before he sees any number).
4. **Cold R**:
   - motor unplugged and at room temperature for ≥ 2 h;
   - main winding, multimeter;
   - write the probe temperature on the sheet.
5. Cold-start PF.
6. Megger: 1 min and 3 min at 1000 V.
7. No-load run, then the operational run, then cycling 3×, then Sub-D (bolted / finger-tight).
   - **After every switch-off, do not touch the motor or the rig for 30 s**: the coast-down comes from the vibration recording.
8. **Variac sweep** (menu → No-load sweep). Motor UNCOUPLED.
   1. The app asks for the **wall mains reading**; type the number from §1.
   2. With the motor OFF, set the variac to the **ceiling** shown.
   3. Press Start on step 1; the motor switches on.
   4. For each next step, turn the variac **down** to the shown voltage while the motor runs, then press Start. Each point holds ≥ 20 s.
   5. The app stops by itself when the current starts rising (normal end) or at 80 V.
9. **Straight after the sweep: UNPLUG the motor** (the SSR is not isolation). Measure the **hot R** at once, on the same leads as the cold R, and note the seconds since switch-off. Type both in the sweep window, then **Fit + save**.
10. Optional, if time allows: one **≥ 30 min** uncoupled run. This is the only way to get thermal closure (D-213).
11. Ask the customer how many **hours per day** the pump runs, and in which months.

### Retest path for 24102026#1–#3

1. Create a **new** motor in the app (today's ID). Then run:
   ```bash
   "$PY" -m scripts.link_retest <NEW_ID> 24102026#1 retest
   ```
2. Cold R (second day). Cold R must be read after ≥ 2 h at room temperature; write the probe temperature.
3. Sweep, then hot R.
4. A **≥ 3 min** no-load run until P settles (#3 only ran 8 s on 24 Oct).
5. Coast-down: hands off for 30 s after each stop.

The original folder is never written.

### Seeded-fault check (one motor with a sweep done)

1. The baseline no-load run is the protocol's no-load run on the motor folder.
2. Unplug the motor. Put a measured length of winding wire **in series with the main winding lead** at the terminal box.
3. Choose the wire with the arithmetic below.
4. Create a new folder, `link_retest.py NEW BASE seeded_fault`, then run **one no-load run** only.
5. Lay the wire in free air, on a non-flammable surface. Remove it afterwards.

Arithmetic (copper ρ = 0.01724 Ω·mm²/m at 20 °C, IEC 60028; R per metre ≈ 0.02195 / d² Ω with d in mm):

- target signal: I_NL²·ΔR ≈ **20 W**, so ΔR = 20 / I_NL²;
- voltage drop cap: I_NL·ΔR ≤ **5 % of mains** (≈ 11.5 V). If the target breaks the cap, use the cap;
- wire diameter: d ≥ √(I_NL / 7.85) mm, i.e. ≤ 10 A/mm² (UNSOURCED, short test in free air);
- length L = ΔR · d² / 0.02195 m. **Measure ΔR with the multimeter**; that value counts, not L.

Example (#3, I_NL 1.92 A): ΔR = 20 / 3.69 = 5.4 Ω, drop 10.4 V (OK), d ≥ 0.49 mm → 0.5 mm wire, L ≈ 62 m.

After the run:

```bash
"$PY" -m scripts.seeded_fault ~/Desktop/TPQI_Data/data/<BASE> ~/Desktop/TPQI_Data/data/<SEEDED> <ΔR_ohm> <L_m>
```

## 3. After the day (at home, ~5 min)

```bash
cd "/home/user/Claude/Projects/CAPSTONE & CAREER/tpqi_bench"
PY="/home/user/Claude/Projects/CAPSTONE & CAREER/tpqi_bench/.venv/bin/python"
"$PY" -m scripts.coastdown_report                 # coast-down per motor, from the day's raw CSVs
nano ~/Desktop/TPQI_Data/energy_inputs.json        # hours (customer), TL/USD (date + source), shop rewinds/year
"$PY" -m scripts.energy_report                    # loss budget + kWh + TL + ranking per motor
MPLBACKEND=Agg "$PY" scripts/validation_bundle.py # every chart + bundle.json
```

---

## PAPER DATA SHEET (one per motor — copy as needed)

**A. Motor**

| Field | Value |
|---|---|
| Motor ID (app) | |
| Retest of / twin of / seeded of | |
| Make, kW, V, **I_N**, class, topology | |
| Expert grade (blind, M. Ertuğrul) | HIGH / MED / LOW — note: |
| Customer: hours per day / months per year | |
| Date, time | |

**B. Cold block**

| Reading | Value | Time | Probe T (°C) |
|---|---|---|---|
| Cold R main winding (Ω) | | | |
| Cold R aux winding (Ω), if accessible | | | |
| No-load clamp: main lead A / aux lead A (cap-run, PSC) | | | |
| Megger 1 min (MΩ) | | | |
| Megger 3 min (MΩ) | | | |
| Mains at the wall (V) | | | |

**C. Variac sweep** (the app records too; write every point)

| Step | Target V | PZEM V | I (A) | P (W) | T max (°C) | Time | Note (steady? trip?) |
|---|---|---|---|---|---|---|---|
| 1 | ceiling | | | | | | |
| 2 | | | | | | | |
| 3 | | | | | | | |
| 4 | | | | | | | |
| 5 | | | | | | | |
| 6 | | | | | | | |
| 7 | | | | | | | |
| 8 | | | | | | | |
| 9 | | | | | | | |
| 10 | | | | | | | |
| 11 | | | | | | | |
| 12 | | | | | | | |
| 13 | | | | | | | |
| 14 | | | | | | | |
| 15 | 80 | | | | | | |

Hot R after the sweep: ______ Ω, read ______ s after switch-off (motor UNPLUGGED).

**D0. Meter phase check (run capacitor alone, PF ≈ 0)**

| Capacitor µF (label) | PZEM V | PZEM A | PZEM W | PZEM PF | Time |
|---|---|---|---|---|---|
| | | | | | |

**D. Kettle check (PF ≈ 1)**

| PZEM V | PZEM A | Clamp A | PZEM W | Time |
|---|---|---|---|---|
| | | | | |
| | | | | |

**E. Coast-down** (hands off 30 s after each stop; tick when done)

| Stop after | Done | Note (anything touched?) |
|---|---|---|
| No-load | | |
| Operational | | |
| Cycling 1 / 2 / 3 | | |
| End of sweep | | |

**F. Seeded fault**

| Field | Value |
|---|---|
| Base folder / seeded folder | |
| Wire Ø (mm), length (m) | |
| ΔR measured (Ω) | |
| I_NL before / after (A) | |

**G. Shop (once)**

| Field | Value | Source (who said it) |
|---|---|---|
| Rewinds per year at PARTNER-WORKSHOP | | |
| Share that are single-phase pump motors | | |
| TL per USD today | | |
