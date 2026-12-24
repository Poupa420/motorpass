# Sensor-relationship study on existing data (2 December 2026)

**Question.** Do independent sensors tell a consistent story about each motor? Can combining them give stronger evidence than the software's single-sensor rules?

**Data.** Existing recordings only. No new tests, no new equipment, no invented values.

**Statistical stance.**
- The unit of evidence is **the motor**: n = 3 in the new generation.
- Within-run samples (1 s windows) are serially correlated. They are used to describe a run, never pooled across motors to inflate n.
- No p-values are claimed for between-motor patterns.

**Reproduce** (each reads `~/Desktop/TPQI_Data` read-only and imports no application code):

| Script | Output |
|---|---|
| `../tools/sensor_study.py` | `sensor_study_results.json`, `between_motor_table.csv`, figures S1–S4, `DATA_CATALOGUE.csv` |
| `../tools/em_band_analysis.py` | `em_band_results.json` |
| `../tools/modulation_analysis.py` | `modulation_results.json`, figure S5 |
| `../tools/slip_crosscheck.py` | `slip_crosscheck.json`, figure S6 |

---

## 1. Data catalogue (summary; the full 59-row table is `DATA_CATALOGUE.csv`)

| Generation | What exists | Channels that work | Dead or removed | Comparable with new data? |
|---|---|---|---|---|
| **Old (Jul–Sep 2026)**: Mega-read PZEM, old firmware | 17 day streams (slow 5 Hz + vibration); 5 archived motor folders, 2 with usable electrical runs (`24072026#1` GAMAK 1.5 kW, `23082026#2` 2.2 kW) | V, PF (PZEM's own), 3 thermocouples, vibration | RPM ≤ 0.8 % non-zero rows, so no usable speed. SOUND/FLOW/INA unused. **Current refreshed only every ~3 s** (round-robin, D-21). Vibration before 29 Aug is aliased (D-84). | **Only PF and temperature trends.** I and P used the burned-out unit's CT calibration, which is refused. |
| **New (24 Oct 2026)**: PC-read PZEM, firmware D181 | Day streams `20261024.csv` (5 Hz), `_pzem.csv` (5 Hz frames, 51 142), `_vib.csv` (98.6–99.0 Hz in-run), ambient; 3 motor folders × 4 run types | V, I, P, PF, Hz (with frame ages); T_fan, T_shaft, T_cable; ax, ay, az (one MPU6050, ±2 g) | TAMB, SOUND, RPM, FLOW (sent as NaN). Vibration timestamps come in bursts of ~10 samples. | Reference set |
| **New, not used before** | **Motor #1 variac staircase** 14:50–14:53 (178 / 196 / 220 / 229 V, 29–64 s each); **5 motor #1 runs at 235.6 V** (14:40–14:48) | All | — | Same motor, same day, same meter (gain 1.0195 applied) |

The new generation has 10–12 energised segments per motor (no-load, operational 240 s, 3 cycling, installation 2 × 33 s, cold start, coast-downs). Data quality: one garbage PZEM frame (CRC-passed, range-rejected); a 2-frame 481 °C thermocouple glitch on #1; no NaN vibration inside the analysed windows.

**Old and new were not merged.** The same model (GAMAK 1.5 kW, 2890 rpm, 40 µF) appears in both generations (`24072026#1`, `24102026#1`), but:
- unit identity was never recorded;
- the recorded wire size differs (0.90–1.06 mm vs 0.70 mm);
- the meter unit and calibration differ.

The two are therefore **not** treated as the same motor. Observed: PF 0.23 (July) vs 0.20–0.21 (Oct); installation ratio 1.89 vs 0.99.

---

## 2. Discoveries not in the 2 Dec report

### D-1 Motor #1 is in deep magnetic saturation, and it exceeds its nameplate current at no load when mains is high

Figure `S2_motor1_variac_saturation.png`.
- Over the four recorded variac steps, the no-load current follows **I ∝ V^4.9** (2.60 → 8.80 A for 178 → 229 V) while PF falls from 0.31 to 0.21. An unsaturated magnetising current would scale roughly as V¹.
- **Independent confirmation:** the fit predicts **10.03 A at 235.6 V**. Five separately recorded earlier runs at 235.6 V measured **10.18–10.19 A**, a 1.5 % difference.
- At 235 V mains this motor draws **more than its 10 A nameplate current with no load at all**, and the software trip would stop it (claims audit #9).
- The IEEE 114 V² plot of these points has an intercept of −49 W. That is not physical: the points lie in the saturated region, so friction and windage stay unresolved.

**What this means:** motor #1's I_NL/I_FL = 0.89 is real and voltage-driven: a saturation signature. It **contradicts** the software's top hypothesis "stuck centrifugal switch". A capacitor left in circuit draws current proportional to V (exponent ≈ 1), not V^4.9.

**What it does not mean:** the cause cannot be attributed. Turns per coil, core condition, or simply the design of this model would all saturate. There is no pre-rewind or OEM data, and wire-gauge blame is forbidden (D-36).

### D-2 Most of the "vibration" is electromagnetic, folded to 1.25 Hz

Figure `S3_vibration_spectra.png`, `em_band_results.json`.
- In all three motors the largest spectral line sits at **1.25 Hz = |100 Hz − f_s|**: the twice-line-frequency magnetic force, folded down by the ~98.8 Hz sampling.
- That band carries **44 % (#1), 79 % (#2) and 43 % (#3)** of the running vibration variance.
- Motor #2's large bolted vibration (0.70 g RMS, 13× motor #3) is therefore **mainly magnetic, not imbalance**. No 1× line was identifiable for #2.

Consequences:
- the "mm/s" values are not velocities (code audit F-07);
- the coast-down from the envelope mostly measures the magnetic field collapsing (EQ-47 NV);
- "bearing" or "imbalance" readings from RMS alone are not supported.

### D-3 Two independent sensors agree on rotor speed, with no tachometer (exploratory)

Figures `S5`, `S6`; `modulation_results.json`, `slip_crosscheck.json`.
- Each motor's current carries a slow, periodic modulation with a **stable, motor-specific period**:
  - #1: **5.7 s**, in 10 separate runs from 14:42 to 17:28;
  - #2: **3.3–3.6 s**;
  - #3: **2.6–3.2 s**.
- **Hypothesis:** this is the twice-slip-frequency (2·s·f) modulation known from motor-current analysis. It implies no-load slips of 0.17 / 0.30 / 0.38 %, i.e. **2995 / 1496 / 2989 rpm**.
- **Independent test:** the vibration spectrum's shaft line (1×, folded about the Nyquist frequency) gives **2991 rpm (#1)** and **2990 rpm (#3)**. These agree with the current-derived values to **3.5 and 1.4 rpm**, which is within the ±3 rpm uncertainty from the sample-rate estimate.
- For 4-pole #2 the test **failed**: no 1× line within ±1.5 Hz of the prediction.

**Status:** a plausible, two-sensor-consistent, **unverified** speed estimate for the two 2-pole motors. It is not a measured RPM and is not used in any result. The modulation depth differs strongly (#1: 0.31 A = 3.5 % of I; #3: ≤ 3 % and usually ≈ 0.3 %). Its meaning for rotor condition **cannot** be judged without reference motors.

**Old data cannot test this:** the July current refreshed only every ~3 s.

### D-4 Heating does not track electrical loss between motors

Figure `S4_between_motor.png`, left panel.

| Motor | Uncoupled P_in | Cable-probe rise in 240 s | mK per W |
|---|---|---|---|
| #2 | 647 W (highest) | 8.25 K | 12.8 |
| #3 | 225 W (lowest) | 9.5 K (highest) | 42.3 |
| #1 | 419 W | 7.1 K | 17.0 |

**Confounders:** frame size and thermal mass (0.74 vs 1.5 kW); fan speed (#2 is 4-pole, so its fan turns at half speed); probe placement at the lead exit; #1 started warm.

**Conclusion:** short-run housing temperature **cannot** cross-validate electrical loss between motors. It can only flag gross local heating inside one motor.

### D-5 The two "installation" sensors contradict each other on two of three motors

| Motor | Vibration ratio | Phone-SPL ratio | Agreement |
|---|---|---|---|
| #1 | 0.99 | 0.89 | Agree (stable) |
| #2 | **0.47** | **4.73** | Opposite directions |
| #3 | **1.66** | **0.68** | Opposite directions |

The software's verdict uses max(vibration ratio, sound ratio), so **#2's "UNSTABLE" comes from the uncalibrated phone reading alone**, while vibration fell by half.

Band split for #3: the loose/bolted increase is in the **non-electromagnetic** part (×1.84), as expected for rocking. That matches the expert's note: "three-legged motors are expected to do this".

### D-6 Within-run coupling between vibration and electrical quantities is weak

1-s windows, 240 s run:
- Spearman ρ(vibration RMS, P) = 0.42 / −0.20 / −0.08.
- ρ(vibration RMS, V) is at most 0.25 in magnitude.
- Only motor #1 shows a shared slow oscillation in current and vibration (cross-correlation up to 0.45).

There is **no** general within-run law linking vibration level to electrical load. That is expected: uncoupled, the load does not change.

---

## 3. Diagnostic evidence matrix

Key: **S** = supports, **C** = contradicts, **–** = no information, **conf** = confounded (another explanation fits equally).

| Software finding or claim | Electrical | Thermal | Vibration | Inspection / expert | Old data | Overall |
|---|---|---|---|---|---|---|
| #1 "stuck centrifugal switch" (45 %) | **C**: I ∝ V^4.9, not ∝ V (D-1) | –: no abnormal heating | – | Start capacitor replaced; no click recorded | – | **Contradicted** |
| #1 high I_NL/I_FL (0.89) | **S**: repeated over 15 runs, 2 voltages; saturation curve | – | – | Expert: HIGH grade | –: July I uncalibrated; PF 0.23 vs 0.21 | **Supported as real; cause unattributed** |
| #1 exceeds I_N at no load above ≈ 234 V | **S**: 5 runs at 235.6 V, 10.2–10.3 A | – | – | – | – | **Supported (new)** |
| #2 "air-gap eccentricity" (55 %) | conf: high I_NL explained by 4 poles | – | conf: high magnetic vibration (79 %) fits eccentricity **and** the 4-pole design | **C**: no radial play; feeler gauge "uniform" | – | **Not supported** |
| #2 "UNSTABLE" installation | – | – | **C**: vibration ratio 0.47 | Phone SPL only (uncalibrated) | – | **Not supported** |
| #2 high bolted vibration | – | – | Mostly magnetic; no 1× line found | Expert: non-original bearings, shaft machined | – | **Inconclusive** |
| #3 "worn bearings" (80 %) | – | –: shaft-probe rise 1.75 K, not elevated | conf: installation ratio = mounting; bearing defects not detectable at 100 Hz (software's own note) | Operator: **notchy** (the software says "grinding"); expert does not mention bearings | – | **Weak: hand-spin only** |
| #3 installation-sensitive (×1.66) | – | – | **S**: increase in the non-magnetic band (×1.84) | **conf**: three-legged frame (expert) | – | **Mounting sensitivity, not a motor fault** |
| #3 run capacitor −31.5 % | – (no reference current or PF) | – | – | Not replaced; measured once | – | **Isolated measurement**: credible, uncorroborated |
| #3 lowest IR (363 MΩ) | – | – | – | Laminations surface-rusted; no impregnation | – | **Consistent with moisture history; ≫ 5 MΩ, not a fault** |
| Repeatability ≪ between-motor spread | **S**: confirmed, 6.3 vs 83 W/kW | – | **S**: within-run vibration CV 6–11 % | – | – | **Supported; the spread is not rewind quality** |
| Loss ranking vs expert grade (ρ = −0.87) | conf: poles and rating differ | – | – | n = 3 with ties | – | **No inference possible** |

---

## 4. Which sensor combinations help

1. **Variac V–I curve + PF** (variac + PZEM). This separates **magnetic saturation** (I rises steeply with V, PF falls) from **a capacitor left in circuit** (I ∝ V). It refuted the software's top hypothesis for #1. It is cheap, uses only existing equipment, and already sits inside the protocol.
2. **Current modulation + the vibration shaft line.** Two physically independent sensors agree on speed for the 2-pole motors. If confirmed on more motors, this gives slip **without** a tachometer, the one quantity the project lost.
3. **Vibration band split (magnetic vs mechanical) + loose/bolted ratio + operator notes.** These separate **mounting effects** (#3), **magnetic vibration** (#2) and genuinely mechanical change. The software's single RMS number cannot.
4. **Inspection and expert notes as recorded confounders.** Twice they explained what a rule had turned into a fault (three-legged frame; 4-pole I_NL).

**Combinations that did not help:**
- Housing temperature vs electrical loss between motors (D-4).
- The phone SPL ratio, which contradicted vibration on 2 of 3 motors (D-5).
- The old-generation data for anything but PF.

---

## 5. Answer to the multi-sensor question

**Combining sensors gave stronger evidence mainly by disproving single-sensor conclusions:**
- **contradicted:** 2 software hypotheses (#1 stuck switch; #2 instability from sound);
- **confounded:** 2 (#2 eccentricity; #3 bearings/installation);
- **supported:** 1 claim (#1's high no-load current is a real saturation effect);
- **new consistency:** 1 (speed from current vs vibration).

The data supports an **exploratory multi-sensor screening framework** with this rule: *a condition finding needs agreement from at least two physically independent channels, plus a check of the inspection and expert notes for confounders.*

It does **not** support:
- calibrated fault probabilities;
- bearing diagnosis at 100 Hz;
- any population claim from three motors.

## 6. False positives, confounders, limitations

- **n = 3 dissimilar motors:** different ratings, pole counts and capacitor arrangements. Every between-motor pattern is descriptive.
- **Shared formulas:** the loss floor and the "specific loss" share P_in, so their agreement is not independent evidence. The study used R-free P_in wherever possible.
- **Folding and timing:** vibration timestamps are batched, the sample rate is estimated (±0.1 %), and 100 Hz and 50 Hz content fold. Frequency claims rely on folding arithmetic, and D-3 carries about ±3 rpm from fs alone.
- **Thermal:** runs are 1–2 % of the thermal time constant, probes are on the housing, and #1 started warm.
- **The phone SPL** is uncalibrated, and the app pre-fills 65 dB.
- **Topology labels** for #2 and #3 are probably wrong (code audit F-02). Interpretations that depend on topology are left open.
- **Old data:** different meter unit, refused calibration, 3 s current refresh, aliased vibration. Only PF is comparable.
- **Exploratory by design:** none of these findings was pre-registered. Each should be confirmed on further motors in normal workshop testing before it is used for decisions.
