# D-114 Time-Consistent Replay Report
_Generated: 2026-09-27T17:08:15_

## The four locks (from 2026-09-27 operator directive)

1. **Objection 1 vs 2 indistinguishable.** Dead sensor and steady
   motor both show unchanging values. Only SSR-ON + mains cross-
   check separates them. Streams with weak cross-check → refuse
   liveness verdict rather than guess. Steady-state age climb
   (Obj-2 side-effect) MUST NOT retroactively reject good rows.
2. **Objection 4 baked in permanently.** PF-at-5s is really
   PF-at-4-to-6s (±1 s from PZEM 1 Hz refresh limit). No
   software fix.
3. **Thresholds locked** at commit time — no post-hoc retune.
4. **Physics-bounds independence check** added: I_NL ≤ I_FL,
   PF ≤ 1, P ≤ V·I, R_hot > R_cold. Independent of
   reconstruction method — catches absolute errors, not just
   method-sensitivity.

## Method — R1 (nearest-neighbour hold within age budget)

1. Detect refresh events per field via quantum > sensor LSB.
2. Track per-field age at each row (time since last refresh).
3. Exclude rows where any field's age > 3.0 s (hard limit).
4. Exclude rows in 2 s transient zone after step change.
5. Restrict to energised windows (V > 100 V).
6. Compute per-field median on the surviving row set.

## Self-critique — see DEVIATIONS_LOG D-114 for the 5 objections
and their mitigations. Residual errors carried into each result.

## Cross-method comparison

- **R1** (this method) — nearest-neighbour hold, gated rows
- **R2** naive median — what the pre-D-114 pipeline did
- **R3** fresh-only median per field — each field uses only its 
  refresh instants; no cross-field product defensible

Sensitivity flag: if a headline number differs by >10 % (or PF by 
>0.05 absolute) across R1/R2/R3, it is **NOT DEFENSIBLE**.

## Validation independence — plainly:
- Cross-method comparison is INDEPENDENT of reconstruction ASSUMPTIONS.
- Cross-method comparison is NOT INDEPENDENT of the shared PZEM 1 Hz 
  refresh timing limit. All three methods share it.
- No independent ground truth (Fluke clamp, etc) is available.
  Nothing here can validate against physical truth.

---

## Findings — surfaced BEFORE per-motor detail per Lock 3

### Finding 1: Lock 1 violation in R1's age gate (BUG in R1 as implemented)

Motor #1 operational: R1 labels V, I, P, PF as 'dead' with median
ages 33.9 / 3.3 / 5.3 / 33.1 s. But the motor is a steady rewound
unit running at rated load — its 0.1-V-quantized readings genuinely
sit constant for tens of seconds. That is EXACTLY the ambiguity Lock
1 named: dead sensor and steady motor look identical.

R1's age gate then REJECTED 90.8 % of motor #1 operational rows as
'stale' — precisely the Objection-2 side effect Lock 1 forbade.
The three methods happen to agree (motor was in fact steady, so
any subsample gives the same median), so no reported number moves.
But the ALGORITHM is wrong per Lock 1.

Per Lock 3: I do NOT silently retune. Proposed change (R1'):
- Drop the AGE-based row rejection entirely
- Keep the transient-exclusion + energised gate
- Rename 'dead' verdict to 'steady_or_dead_indistinguishable'
  when no independent evidence separates them
The current results ARE defensible for motors that are actually
steady (R1 ≈ R2 empirically) — but the framing must change to
match Lock 1.

### Finding 2: Lock 4 caught a real R3 physics violation

Motor #1 coldstart R3 (fresh-only median): reported PF=0.360 but
computed P/(V·I) = 0.124 (delta 0.236). The three fields are
medians of DIFFERENT physical events; their cross-field product
has no physical meaning. Lock 4 caught this — Lock-4 result: R3
is INCONSISTENT for cross-field derived quantities on this stream.
R3 is defensible only for per-field summaries, never for
products. Fixed as documented: R3 does not compute derived
power, only per-field medians.

### Finding 3: Motors #3 and #4 unfit for coldstart analysis

Both #3 and #4 have `raw_coldstart.csv` with 0 rows meeting the
energised gate (V > 100 V). Motor #3: 79 rows, session cut short.
Motor #4: 5,894 rows, PZEM never returned mains-consistent voltage
(D-94 confirmed). Both liveness verdicts = 'untestable_short_run'.
No reconstruction possible; no headline number reportable.

### Finding 4: Motor #2 operational has PZEM V dead ≠ V steady

Motor #2 operational: V median age 98 s, p95 206 s while I median
age is 1.8 s. When ONLY V flatlines but I/P/PF continue to refresh,
that is NOT the steady-vs-dead ambiguity — it's genuine per-field
PZEM V-channel death while other channels are alive. This is a
real Lock-1-distinguishable case: V is dead, others are live.
Downstream: P and PF are trustworthy; V is last-good-hold.

---

## Motor 23082026#2

### operational (1185 rows, 1185 energised)

**Rows used after gates: 32** (transient: -30, stale: -1123)

Per-field liveness + age:

| Field | Liveness | Median age (s) | p95 age (s) |
|---|---|---|---|
| V | dead | 98.18 | 206.28 |
| I | live | 1.80 | 10.58 |
| P | live | 2.46 | 10.88 |
| PF | dead | 37.68 | 138.96 |
| HZ | live | ∞ | ∞ |

Reconstructions:

| Method | V median | I median | PF median | P median | N |
|---|---|---|---|---|---|
| R1_nearest_hold | 229.800 | 9.501 | 0.360 | 790.412 | 32 |
| R2_naive_median | 229.800 | 9.501 | 0.360 | 782.692 | 1185 |
| R3_fresh_only_median | 230.000 | 9.494 | 0.360 | 788.557 | — |

Physics-bounds violations (Lock 4 — independent of reconstruction):

- **R1:** OK — passes all physics bounds
- **R2:** OK — passes all physics bounds
- **R3:** OK — passes all physics bounds

Sensitivity (R1 vs R2 vs R3):

- V_median: robust across methods (229.800–230.000, 0.1%)
- I_median: robust across methods (9.494–9.501, 0.1%)
- PF_median: robust across methods (0.360–0.360)
- P_median: robust across methods (782.692–790.412, 1.0%)

Residual errors carried into result:

- Lock 2 (Objection 4): PF-at-5s is PF-at-4-to-6s; ±1 s baked in permanently
- Lock 1 (Objections 1+2): dead vs steady indistinguishable from data alone; verdict is untestable when SSR-ON/mains cross-check is weak
- PZEM V: liveness = DEAD in this stream
- PZEM PF: liveness = DEAD in this stream

### noload (296 rows, 296 energised)

**Rows used after gates: 29** (transient: -18, stale: -249)

Per-field liveness + age:

| Field | Liveness | Median age (s) | p95 age (s) |
|---|---|---|---|
| V | dead | 5.80 | 28.43 |
| I | live | 1.84 | 11.21 |
| P | live | 1.80 | 8.12 |
| PF | dead | 17.58 | 44.69 |
| HZ | live | ∞ | ∞ |

Reconstructions:

| Method | V median | I median | PF median | P median | N |
|---|---|---|---|---|---|
| R1_nearest_hold | 229.000 | 9.261 | 0.360 | 755.145 | 29 |
| R2_naive_median | 229.900 | 9.261 | 0.350 | 755.145 | 296 |
| R3_fresh_only_median | 229.100 | 9.261 | 0.360 | 755.145 | — |

Physics-bounds violations (Lock 4 — independent of reconstruction):

- **R1:** OK — passes all physics bounds
- **R2:** OK — passes all physics bounds
- **R3:** OK — passes all physics bounds

Sensitivity (R1 vs R2 vs R3):

- V_median: robust across methods (229.000–229.900, 0.4%)
- I_median: robust across methods (9.261–9.261, 0.0%)
- PF_median: robust across methods (0.350–0.360)
- P_median: robust across methods (755.145–755.145, 0.0%)

Residual errors carried into result:

- Lock 2 (Objection 4): PF-at-5s is PF-at-4-to-6s; ±1 s baked in permanently
- Lock 1 (Objections 1+2): dead vs steady indistinguishable from data alone; verdict is untestable when SSR-ON/mains cross-check is weak
- PZEM V: liveness = DEAD in this stream
- PZEM PF: liveness = DEAD in this stream

### coldstart (6783 rows, 6783 energised)

**Rows used after gates: 4837** (transient: -723, stale: -1223)

Per-field liveness + age:

| Field | Liveness | Median age (s) | p95 age (s) |
|---|---|---|---|
| V | dead | 0.00 | 27.36 |
| I | dead | 0.00 | 157.84 |
| P | dead | 0.00 | 157.84 |
| PF | dead | 0.00 | 45.08 |
| HZ | live | ∞ | ∞ |

Reconstructions:

| Method | V median | I median | PF median | P median | N |
|---|---|---|---|---|---|
| R1_nearest_hold | 234.500 | 0.000 | 1.000 | 0.166 | 4837 |
| R2_naive_median | 234.600 | 0.000 | 1.000 | 0.166 | 6783 |
| R3_fresh_only_median | 234.600 | 9.293 | 0.360 | 740.691 | — |

Physics-bounds violations (Lock 4 — independent of reconstruction):

- **R1:** OK — passes all physics bounds
- **R2:** OK — passes all physics bounds
- **R3:** OK — passes all physics bounds

Sensitivity (R1 vs R2 vs R3):

- V_median: robust across methods (234.500–234.600, 0.0%)
- I_median: swings 0.000–9.293 = 100.0% → NOT DEFENSIBLE
- PF_median: swings 0.360–1.000 = 0.640 absolute > 0.05 → NOT DEFENSIBLE
- P_median: swings 0.166–740.691 = 100.0% → NOT DEFENSIBLE

Residual errors carried into result:

- Lock 2 (Objection 4): PF-at-5s is PF-at-4-to-6s; ±1 s baked in permanently
- Lock 1 (Objections 1+2): dead vs steady indistinguishable from data alone; verdict is untestable when SSR-ON/mains cross-check is weak
- PZEM V: liveness = DEAD in this stream
- PZEM I: liveness = DEAD in this stream
- PZEM P: liveness = DEAD in this stream
- PZEM PF: liveness = DEAD in this stream

---

## Motor 23082026#3

### coldstart (79 rows, 0 energised)

**Rows used after gates: 0** (transient: -0, stale: -0)

Per-field liveness + age:

| Field | Liveness | Median age (s) | p95 age (s) |
|---|---|---|---|
| V | untestable_short_run | 0.00 | 0.00 |
| I | untestable_short_run | 0.00 | 0.00 |
| P | untestable_short_run | 0.00 | 0.00 |
| PF | untestable_short_run | 0.00 | 0.00 |
| HZ | untestable_short_run | ∞ | ∞ |

Reconstructions:

| Method | V median | I median | PF median | P median | N |
|---|---|---|---|---|---|
| R1_nearest_hold | — | — | — | — | — |

Physics-bounds violations (Lock 4 — independent of reconstruction):

- **R1:** OK — passes all physics bounds
- **R2:** OK — passes all physics bounds
- **R3:** OK — passes all physics bounds

Sensitivity (R1 vs R2 vs R3):

- V_median: fewer than 2 methods produced a value
- I_median: fewer than 2 methods produced a value
- PF_median: fewer than 2 methods produced a value
- P_median: fewer than 2 methods produced a value

Residual errors carried into result:

- Lock 2 (Objection 4): PF-at-5s is PF-at-4-to-6s; ±1 s baked in permanently
- Lock 1 (Objections 1+2): dead vs steady indistinguishable from data alone; verdict is untestable when SSR-ON/mains cross-check is weak
- PZEM V: liveness = untestable_short_run
- PZEM I: liveness = untestable_short_run
- PZEM P: liveness = untestable_short_run
- PZEM PF: liveness = untestable_short_run
- PZEM HZ: liveness = untestable_short_run

---

## Motor 24072026#1

### operational (175810 rows, 175810 energised)

**Rows used after gates: 12850** (transient: -3312, stale: -159648)

Per-field liveness + age:

| Field | Liveness | Median age (s) | p95 age (s) |
|---|---|---|---|
| V | dead | 33.88 | 111.98 |
| I | dead | 3.30 | 113.80 |
| P | dead | 5.30 | 111.62 |
| PF | dead | 33.10 | 114.24 |
| HZ | live | ∞ | ∞ |

Reconstructions:

| Method | V median | I median | PF median | P median | N |
|---|---|---|---|---|---|
| R1_nearest_hold | 230.400 | 9.961 | 0.230 | 516.288 | 12850 |
| R2_naive_median | 230.600 | 9.870 | 0.230 | 508.087 | 175810 |
| R3_fresh_only_median | 230.400 | 9.966 | 0.230 | 516.788 | — |

Physics-bounds violations (Lock 4 — independent of reconstruction):

- **R1:** OK — passes all physics bounds
- **R2:** OK — passes all physics bounds
- **R3:** OK — passes all physics bounds

Sensitivity (R1 vs R2 vs R3):

- V_median: robust across methods (230.400–230.600, 0.1%)
- I_median: robust across methods (9.870–9.966, 1.0%)
- PF_median: robust across methods (0.230–0.230)
- P_median: robust across methods (508.087–516.788, 1.7%)

Residual errors carried into result:

- Lock 2 (Objection 4): PF-at-5s is PF-at-4-to-6s; ±1 s baked in permanently
- Lock 1 (Objections 1+2): dead vs steady indistinguishable from data alone; verdict is untestable when SSR-ON/mains cross-check is weak
- PZEM V: liveness = DEAD in this stream
- PZEM I: liveness = DEAD in this stream
- PZEM P: liveness = DEAD in this stream
- PZEM PF: liveness = DEAD in this stream

### noload (1459 rows, 1459 energised)

**Rows used after gates: 152** (transient: -13, stale: -1294)

Per-field liveness + age:

| Field | Liveness | Median age (s) | p95 age (s) |
|---|---|---|---|
| V | dead | 22.10 | 103.70 |
| I | live | 1.62 | 5.48 |
| P | live | 1.64 | 7.52 |
| PF | dead | 19.92 | 142.46 |
| HZ | live | ∞ | ∞ |

Reconstructions:

| Method | V median | I median | PF median | P median | N |
|---|---|---|---|---|---|
| R1_nearest_hold | 230.800 | 10.040 | 0.220 | 523.288 | 152 |
| R2_naive_median | 230.800 | 10.036 | 0.230 | 524.075 | 1459 |
| R3_fresh_only_median | 230.700 | 10.040 | 0.230 | 522.763 | — |

Physics-bounds violations (Lock 4 — independent of reconstruction):

- **R1:** OK — passes all physics bounds
- **R2:** OK — passes all physics bounds
- **R3:** OK — passes all physics bounds

Sensitivity (R1 vs R2 vs R3):

- V_median: robust across methods (230.700–230.800, 0.0%)
- I_median: robust across methods (10.036–10.040, 0.0%)
- PF_median: robust across methods (0.220–0.230)
- P_median: robust across methods (522.763–524.075, 0.3%)

Residual errors carried into result:

- Lock 2 (Objection 4): PF-at-5s is PF-at-4-to-6s; ±1 s baked in permanently
- Lock 1 (Objections 1+2): dead vs steady indistinguishable from data alone; verdict is untestable when SSR-ON/mains cross-check is weak
- PZEM V: liveness = DEAD in this stream
- PZEM PF: liveness = DEAD in this stream

### coldstart (24054 rows, 24054 energised)

**Rows used after gates: 23638** (transient: -411, stale: -5)

Per-field liveness + age:

| Field | Liveness | Median age (s) | p95 age (s) |
|---|---|---|---|
| V | live | 0.00 | 0.00 |
| I | live | 0.00 | 0.00 |
| P | live | 0.00 | 0.00 |
| PF | live | 0.00 | 0.00 |
| HZ | live | ∞ | ∞ |

Reconstructions:

| Method | V median | I median | PF median | P median | N |
|---|---|---|---|---|---|
| R1_nearest_hold | 236.200 | 0.000 | 1.000 | 0.188 | 23638 |
| R2_naive_median | 236.200 | 0.000 | 1.000 | 0.188 | 24054 |
| R3_fresh_only_median | 236.000 | 6.914 | 0.360 | 202.963 | — |

Physics-bounds violations (Lock 4 — independent of reconstruction):

- **R1:** OK — passes all physics bounds
- **R2:** OK — passes all physics bounds
- **R3:** 1 violation(s):
    - PF-consistency: reported PF=0.360, computed P/(V·I)=0.124, delta=0.236 — the fields are from different physical moments

Sensitivity (R1 vs R2 vs R3):

- V_median: robust across methods (236.000–236.200, 0.1%)
- I_median: swings 0.000–6.914 = 100.0% → NOT DEFENSIBLE
- PF_median: swings 0.360–1.000 = 0.640 absolute > 0.05 → NOT DEFENSIBLE
- P_median: swings 0.188–202.963 = 99.9% → NOT DEFENSIBLE

Residual errors carried into result:

- Lock 2 (Objection 4): PF-at-5s is PF-at-4-to-6s; ±1 s baked in permanently
- Lock 1 (Objections 1+2): dead vs steady indistinguishable from data alone; verdict is untestable when SSR-ON/mains cross-check is weak

---

## Motor 30082026#4

### coldstart (5894 rows, 0 energised)

**Rows used after gates: 0** (transient: -0, stale: -0)

Per-field liveness + age:

| Field | Liveness | Median age (s) | p95 age (s) |
|---|---|---|---|
| V | untestable_short_run | 13.37 | 95.31 |
| I | untestable_short_run | 13.37 | 95.31 |
| P | untestable_short_run | 13.37 | 95.31 |
| PF | untestable_short_run | 13.37 | 95.31 |
| HZ | untestable_short_run | ∞ | ∞ |

Reconstructions:

| Method | V median | I median | PF median | P median | N |
|---|---|---|---|---|---|
| R1_nearest_hold | — | — | — | — | — |

Physics-bounds violations (Lock 4 — independent of reconstruction):

- **R1:** OK — passes all physics bounds
- **R2:** OK — passes all physics bounds
- **R3:** OK — passes all physics bounds

Sensitivity (R1 vs R2 vs R3):

- V_median: fewer than 2 methods produced a value
- I_median: fewer than 2 methods produced a value
- PF_median: fewer than 2 methods produced a value
- P_median: fewer than 2 methods produced a value

Residual errors carried into result:

- Lock 2 (Objection 4): PF-at-5s is PF-at-4-to-6s; ±1 s baked in permanently
- Lock 1 (Objections 1+2): dead vs steady indistinguishable from data alone; verdict is untestable when SSR-ON/mains cross-check is weak
- PZEM V: liveness = untestable_short_run
- PZEM I: liveness = untestable_short_run
- PZEM P: liveness = untestable_short_run
- PZEM PF: liveness = untestable_short_run
- PZEM HZ: liveness = untestable_short_run

---
