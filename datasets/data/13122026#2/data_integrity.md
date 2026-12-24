# Data integrity report — 13122026#2

_Generated: 2026-12-13T17:31:33+03:00_

## Daily slow-stream capture

- Source: `/home/user/Desktop/TPQI_Data/raw/20261213.csv`
- Row count: **10597**
- Span: **2144.81 s** (35.7 min)
- Expected at 5 Hz: **10725**
- Capture efficiency: **98.81%** ✅
- Rejected lines that day: **0**

### Gaps > 2 s (top 20 by duration)

| # | at | duration (s) | V/I/P before | V/I/P after |
|---:|---|---:|---|---|
| 1 | 2026-12-13T17:19:05.924000+03:00 | 4.57 | 226.8/0.0/1.3 | 226.9/0.0/1.3 |
| 2 | 2026-12-13T17:30:44.471000+03:00 | 3.33 | 230.8/0.0/1.3 | 230.8/0.0/1.3 |

### Stale runs (top 20 by length)

| # | field | run length | value | starts at |
|---:|---|---:|---|---|
| 1 | V | 3199 | nan | 2026-12-13T16:55:03.092+03:00 |
| 2 | I_pzem | 3199 | nan | 2026-12-13T16:55:03.092+03:00 |
| 3 | P | 3199 | nan | 2026-12-13T16:55:03.092+03:00 |
| 4 | PF | 3199 | nan | 2026-12-13T16:55:03.092+03:00 |
| 5 | I_pzem | 1663 | 0.0 | 2026-12-13T17:07:22.143+03:00 |
| 6 | PF | 1663 | nan | 2026-12-13T17:07:22.143+03:00 |
| 7 | PF | 1082 | 0.34 | 2026-12-13T17:14:57.759+03:00 |
| 8 | I_pzem | 885 | 0.0 | 2026-12-13T17:22:02.811+03:00 |
| 9 | PF | 885 | nan | 2026-12-13T17:22:02.811+03:00 |
| 10 | I_pzem | 721 | 0.0 | 2026-12-13T17:25:36.386+03:00 |
| 11 | PF | 721 | nan | 2026-12-13T17:25:36.386+03:00 |
| 12 | I_pzem | 648 | 0.0 | 2026-12-13T17:28:36.947+03:00 |
| 13 | PF | 648 | nan | 2026-12-13T17:28:36.947+03:00 |
| 14 | I_pzem | 532 | 0.0 | 2026-12-13T17:13:08.839+03:00 |
| 15 | PF | 532 | nan | 2026-12-13T17:13:08.839+03:00 |
| 16 | I_pzem | 405 | 0.0 | 2026-12-13T17:05:51.223+03:00 |
| 17 | PF | 405 | nan | 2026-12-13T17:05:51.223+03:00 |
| 18 | V | 272 | 230.8 | 2026-12-13T17:29:29.562+03:00 |
| 19 | V | 265 | 230.8 | 2026-12-13T17:23:41.186+03:00 |
| 20 | V | 259 | 230.8 | 2026-12-13T17:27:09.886+03:00 |

## Per-field freshness on the daily raw window (D-98 / V1)

`fresh_frac_pct` is (unique values / total rows). Low for PZEM fields (V, I_pzem, P, PF, HZ) is EXPECTED per D-21 (1 Hz round-robin vs 5 Hz raw-write). One unique value across the whole window = DEAD sensor.

| field | unique | total | fresh_frac_% | longest_stale_run |
|---|---:|---:|---:|---:|
| V | 94 | 10597 | 0.887 | 3199 |
| I_pzem | 325 | 10597 | 3.067 | 3199 |
| P | 332 | 10597 | 3.133 | 3199 |
| PF | 13 | 10597 | 0.123 | 3199 |
| HZ | 4 | 10597 | 0.038 | 4049 |
| T_fan | 72 | 10597 | 0.679 | 16 |
| T_shaft | 63 | 10597 | 0.595 | 26 |
| T_cable | 27 | 10597 | 0.255 | 30 |
| TAMB | 1 | 10597 | 0.009 | 10597 |

## Per-motor CSV schema conformity

| file | present | rows | schema ok | missing columns |
|---|---|---:|---|---|
| raw_coldstart.csv | ✅ | 34 | ✅ | — |
| raw_noload.csv | ✅ | 40 | ✅ | — |
| raw_operational.csv | ✅ | 1186 | ❌ | state |
| raw_cycling.csv | ✅ | 450 | ❌ | t_s, state |

## Notes

- Longest stale run 3199 rows — a sensor value did not change over hundreds of samples; PZEM refresh may have stalled (D-87) or the sensor is disconnected.
