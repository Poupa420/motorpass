# TPQI — paper outline (workshop-grade method), drafted 2026-11-14

Target venue: a practitioner / applied journal or conference (EASA Convention
technical paper, IEEE IAS/IEMDC applied session, or a regional engineering
journal). Every citation below is marked **OPENED** (the document was read by
this project and the clause checked) or **UNSOURCED / SECONDARY** (not opened:
quoted via another document). R2 applies: nothing UNSOURCED may be promoted
without opening the primary text.

Working title: *A low-cost bench for characterising rewound single-phase pump
motors: no-load loss as a repeatable rewind-quality indicator, with declared
uncertainty.*

---

## 0. Main contribution (2026-11-18): energy-loss attribution without a dynamometer

**Title candidate:** *A measured lower bound on the energy wasted by rewound single-phase pump motors, from a no-load variable-voltage test on workshop equipment.*

Contribution:
1. A strict lower bound on no-load rotational loss: P_in − I²R(T_upper) − 2u at the top of an IEEE 114-2010 §7.3.3 variable-voltage test (opened and quoted), capped at measured mains. It is labelled honestly for a single-phase machine as core + F&W + backward-field rotor I²R, because no locked-rotor test is allowed.
2. The F&W / core split is reported as secondary attribution with a "not resolved" state.
3. Energy and cost at a sourced tariff, with UNSOURCED hours called out.
4. A latching automatic cut-off validated by replay of every recorded run.
5. Cross-checks: thermal R_th, an envelope coast-down and a seeded-fault I²ΔR test (the last two run on the final workshop day).

Results so far: n = 3 (bounds 160 / 370 / 195 W; bundle panel H). Sweep, seeded fault and thermal closure: TO BE MEASURED. Equations EQ-41…EQ-48, all passing R9. Deviations D-207…D-220.

## 1. Abstract (≈ 200 words, draft)

Rewinding is the usual repair for small single-phase pump motors, yet the
workshop has no way to tell a good rewind from a poor one except by running the
motor. We built a bench (Arduino Mega 2560, PZEM-004T power meter with a
9-turn CT, three MAX6675 thermocouples, one MPU6050 accelerometer, a 1000 V
insulation tester, a clamp meter and a multimeter; under 10 000 TL) that
characterises a rewound motor in about twenty minutes: cold winding resistance
referred to 20 °C, insulation resistance at 1 and 3 min, cold-start power
factor, no-load current, no-load loss P_in − I²R(T) split from the stator
copper loss, a 3-cycle drift test and a bolted-versus-finger-tight vibration
ratio. Each quantity carries a GUM standard uncertainty. On three motors tested
on 2026-10-24 the specific no-load loss varied by 5.4 W/kW (pooled SD) across
same-day repeat runs against a between-motor SD of 80.4 W/kW (per-motor CV
0.7–3.1 %, max–min 1.4–4.3 %), so motors can be ranked within the fleet on
specific no-load loss (W per rated kW). Where a motor-specific
reference exists (pre-rewind test of the same unit, a new twin, or OEM loss
data), a rewind-equivalence verdict is issued against a 15 % loss tolerance
(EASA/AEMT 2003, quoting IEC/NEMA; secondary-sourced) with a 95 % interval; otherwise the method states NOT ASSESSABLE. An
earlier absolute-band 0–100 score is shown to be unvalidatable and is retained
only as a legacy indicator. The method is a workshop quality indicator with
stated limits, not a certification and not an efficiency measurement.

## 2. Introduction and problem

- Rewind quality is defined by the repair standard as equivalence to the
  original winding — same electrical characteristics, wire area not reduced,
  core losses not increased (ANSI/EASA AR100-2025 §3.2, §3.6, §3.1.1 — OPENED).
- The validated way to measure it is before/after loss and efficiency on the
  same motor (EASA/AEMT 2003 — OPENED, pp. 1-5, 1-14, 1-16).
- A small rewinding shop has no dynamometer; motors arrive burned, so no
  pre-rewind test exists for most of them. The question is what an
  under-10 000 TL bench can honestly say.
- Scope: single-phase PSC / cap-start pump motors, 0.37–3 kW, 230 V, one
  workshop in North Cyprus (D-03, D-04).

## 3. Method

### 3.1 Bench
Hardware list with the measured calibration state of each channel
(`EQUIPMENT_TRUTH_2026-11-14.md`, bundle panels A, C, D). Serial protocol at
250 000 baud, 5 Hz slow stream, 100 Hz vibration stream, PC-side PZEM over
USB with per-field ages (D-156, D-160). Safety caps (D-08).

### 3.2 Test sequence (`app/protocol.py`, 11 mandatory steps)
nameplate → pre-test inspection → expert blind grade → cold R with probe
temperatures → cold-start PF (5 s after current onset, D-31) → insulation
1 + 3 min → no-load run with auto-stop → operational run → 3× cycling →
Sub-D bolted / finger-tight → (pump bar + A, pump-fitted motors only). A
step may be skipped only with a typed reason printed on the report (D-188).

### 3.3 Quantities and equations (`EQUATION_REGISTER.md`, 48 registered (EQ-41…48 added 2026-11-18),
40/40 pass dimensional, limiting-case and independent checks)
- R20 = R·(234.5 + 20)/(234.5 + T) — IEEE 114-2010 §5.1.5.1.1 Eq 3 (OPENED), EQ-01/EQ-39.
- P_cfw = P_in − I²·R(T_hot), housing-probe maximum as a lower bound for the winding — EASA/AEMT 2003 p. 1-14 (OPENED), EQ-35.
- Specific no-load loss = P_in / P_rated (W/kW), ranked within the fleet (R4).
- Vibration index v ≈ a_rms/(2π·50 Hz) — labelled an index, UNSOURCED as an
  absolute (EQ-36, D-189); mounting ratio EQ-13.
- Insulation gate IR1min ≥ 5 MΩ — AR100-2025 Table 4-2 (OPENED), citing IEEE 43 Table 3 (SECONDARY).
- RLI = [I_FL²·(R20 − R20,ref)·k_T + (P_cfw − P_cfw,ref)] / L_ref, τ = 15 % —
  EQ-40; τ is EASA/AEMT 2003 p. 1-5 quoting IEC (SECONDARY: IEC 60034-1 not opened).

### 3.4 Uncertainty
GUM (JCGM 100:2008 Eq 10 — OPENED) for every stored quantity; Monte Carlo
(JCGM 101:2008 — SECONDARY, clause not checked) as the primary interval for the
legacy score. Instrument terms: PZEM-004T V3.0 manual §1.2.4 ±0.5 % (OPENED,
D-166); multimeter ±0.5 % + 0.05 Ω (DT-830 class datasheet — SECONDARY);
measured PZEM register age 0.75 s median (D-160, rig measurement 2026-10-24).

### 3.5 Verdict logic (TPQI v2, `app/tpqi_v2.py`)
FAIL / NOT ASSESSABLE / EQUIVALENT / INCONCLUSIVE / DEGRADED by the 95 %
interval of RLI against τ. Accepted references: pre-rewind same unit, new
same-model unit (adds τ/√3 unit-to-unit term), OEM datasheet. Generic per-kW
tables are refused as a reference (maker spread ≈ 30 %).

## 4. Equipment and uncertainty budget (table)

| Channel | Instrument | u (k = 1) | Evidence |
|---|---|---|---|
| I, P | PZEM-004T V3.0 + 9-turn CT, clamp-calibrated (4 points) | 0.5 %/√3 of reading (manual §1.2.4) + clamp fit residual ≤ 0.44 % | bundle A |
| R | multimeter 0.1 Ω display | 0.005·R + 0.05 Ω | D-30 |
| T | 3 × MAX6675 | ≤ 2.25 °C spread at rest; 0.25 °C resolution | bundle C |
| vibration | MPU6050 ±2 g, 100 Hz | floor 1.7 mg (95 %) vs 81 mg running | bundle D |
| IR | Meco-G, 1000 V fixed | meter class — UNSOURCED (certificate not on file) | D-25 |
| P_cfw run-to-run | 2–3 independent runs per motor | pooled SD 5.1 W (same day) | bundle E |

## 5. Results (n = 3, 2026-10-24)

| Motor | P_N | R20 (Ω) | IR1min | P_cfw (W, bundle E mean) | W/kW (bundle E mean, rank) | Vib ratio | v2 verdict |
|---|---|---|---|---|---|---|---|
| 24102026#1 GAMAK 1.5 kW 2-pole | 1.5 | 2.078 | ≥ 2000 MΩ | 240.5 ± 5.6 | 160.3 (1) | 0.99 STABLE | NOT ASSESSABLE |
| 24102026#2 unknown 1.5 kW 4-pole | 1.5 | 2.228 | ≥ 2000 MΩ | 474.7 ± 11.1 | 316.5 (3) | — | NOT ASSESSABLE |
| 24102026#3 KAILSEN 0.74 kW | 0.74 | 4.992 | 363 MΩ | 201.1 (runs 205.4 / 196.7) | 271.7 (2) | 1.66 | NOT ASSESSABLE |

± values for #1 and #2 are the app's GUM u for P_cfw (`tpqi_v2.json`). #3's stored u (0.7 W) is not quoted: it averages a different run pair and understates the 8.7 W spread between the two independent runs (D-206 open finding).

- Repeatability vs fleet spread (bundle E): within 5.4 W/kW, between 80.4 W/kW (ratio 14.9); in watts 5.1 W vs 147.9 W. Same-day runs sharing one cold-R reading.
- Operating characteristic of the v2 decision under measured noise
  (`tpqi_v2_operating_characteristic.py`): DEGRADED called in 96–99 % of
  cells with true RLI > 20 %, 0 % false DEGRADED below 10 %.
- Legacy v1: with an independent reference (D-203) all three score LOW with
  intervals spanning LOW–MED; the index does not respond to seeded wire-area or
  core-loss defects (D-199). Reported as a negative result.

## 6. Honest limits

1. n = 3; no v2 verdict issued yet (no motor-specific reference recorded).
2. No shaft speed (no tachometer): the speed gate is NOT_ASSESSED; slip is
   unresolved; FFT orders use the nameplate speed.
3. No efficiency: no dynamometer; uncoupled runs have no output (D-182/D-202).
4. Resistance resolution 0.1 Ω ≈ 4.5 % of a 2.2 Ω winding: a 25 % wire-area
   cut alone is INCONCLUSIVE.
5. Core loss and friction/windage are lumped (variac sweep available, not run).
6. Housing probes stand in for the winding temperature (I²R is a lower bound).
7. τ = 15 % and the 5 MΩ gate are SECONDARY-sourced; IEEE 43 and IEC 60034-1
   were not opened.
8. Insulation tested at 1000 V where AR100 Table 4-1 gives 500 V.
9. Within-motor repeats are same-day and share one cold-R reading.
10. Single workshop, single operator; expert grade is a secondary check only.

## 7. Future work (next iteration, not current weakness)

- Tachometer: clears the AR100 §4.5.1 speed gate and the slip term.
- 4-wire DC resistance: brings the ΔR channel to ≤ 0.5 %.
- Variac no-load sweep (wizard exists) and a reduced-voltage locked-rotor
  test → IEEE 114 double-revolving-field circuit → predicted rated current,
  slip and efficiency with Monte-Carlo uncertainty (`TPQI_V2_1_PLAN_2026-11-07.md`).
- Seeded faults at zero cost: a measured length of the shop's winding wire in
  series (known ΔR); over-voltage sweep as a proxy for fewer turns.
- Before/after pairs on motors that still run; original-winding data recorded
  at stripping (turns, wire Ø, mean length → EQ-02) for burned motors; new
  twins from supplier stock. Pre-registered acceptance criteria in
  `TPQI_VALIDATION_2026-11-07.md` §7.
- Dynamometer validation of the equivalent-circuit η on a sample.

## 8. References (status)

| Ref | Status |
|---|---|
| ANSI/EASA AR100-2025, Recommended Practice for the Repair of Rotating Electrical Apparatus | OPENED (free PDF, easa.com) |
| EASA/AEMT (2003) The Effect of Repair/Rewinding on Motor Efficiency | OPENED |
| IEEE Std 114-2010 §5.1.5.1.1, §7.3.3, §7.4 | OPENED (clauses as cited in EQ-01/EQ-12/EQ-35) |
| JCGM 100:2008 (GUM) | OPENED |
| JCGM 101:2008 (GUM Supplement 1) | SECONDARY — clause not verified |
| IEEE Std 43-2013 | SECONDARY — paywalled; values via AR100 / EASA summaries |
| IEC 60034-1 tolerance table | UNSOURCED — not opened |
| PZEM-004T V3.0 user manual | OPENED (D-166) |
| Maxim MAX6675 datasheet (conversion time) | OPENED (D-148) |
| OECD/JRC (2008) Handbook on Constructing Composite Indicators | OPENED |
| Kueck, Otaduy, Hsu (ORNL, ACEEE 1995) in-service efficiency methods | OPENED (three-phase; context only) |
| Xinnuomotor single-phase winding-resistance chart | OPENED (manufacturer web page, D-32) |
| DT-830 multimeter accuracy | SECONDARY (generic class datasheet) |
| IEC 60584-1 K-type class-2 tolerance | SECONDARY |
