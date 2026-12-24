# Data integrity report — 13122026#1

_Generated: 2026-12-13T17:31:32+03:00_

## Daily slow-stream capture

- Source: `/home/user/Desktop/TPQI_Data/raw/20261213.csv`
- Row count: **10331**
- Span: **2090.84 s** (34.8 min)
- Expected at 5 Hz: **10455**
- Capture efficiency: **98.81%** ✅
- Rejected lines that day: **0**

### Gaps > 2 s (top 20 by duration)

| # | at | duration (s) | V/I/P before | V/I/P after |
|---:|---|---:|---|---|
| 1 | 2026-12-13T16:16:53.302000+03:00 | 5.38 | 230.9/0.0/1.5 | 230.9/0.0/1.5 |
| 2 | 2026-12-13T16:28:24.038000+03:00 | 3.41 | 230.9/0.0/1.6 | 230.9/0.0/1.6 |

### Stale runs (top 20 by length)

| # | field | run length | value | starts at |
|---:|---|---:|---|---|
| 1 | PF | 3313 | nan | 2026-12-13T15:57:47.047+03:00 |
| 2 | I_pzem | 2003 | 0.0 | 2026-12-13T15:57:47.047+03:00 |
| 3 | I_pzem | 1304 | 0.0 | 2026-12-13T16:04:33.865+03:00 |
| 4 | I_pzem | 1043 | 0.0 | 2026-12-13T16:22:47.156+03:00 |
| 5 | PF | 1043 | nan | 2026-12-13T16:22:47.156+03:00 |
| 6 | I_pzem | 980 | 0.0 | 2026-12-13T16:09:06.727+03:00 |
| 7 | PF | 980 | nan | 2026-12-13T16:09:06.727+03:00 |
| 8 | PF | 689 | 0.21 | 2026-12-13T15:55:00.671+03:00 |
| 9 | I_pzem | 470 | 0.0 | 2026-12-13T16:26:52.955+03:00 |
| 10 | PF | 470 | nan | 2026-12-13T16:26:52.955+03:00 |
| 11 | PF | 436 | 0.2 | 2026-12-13T16:13:13.646+03:00 |
| 12 | V | 431 | 229.4 | 2026-12-13T15:59:48.507+03:00 |
| 13 | V | 424 | 229.4 | 2026-12-13T16:01:23.247+03:00 |
| 14 | V | 423 | 229.4 | 2026-12-13T16:02:58.086+03:00 |
| 15 | PF | 408 | nan | 2026-12-13T15:53:37.009+03:00 |
| 16 | I_pzem | 407 | 0.0 | 2026-12-13T15:53:37.010+03:00 |
| 17 | V | 368 | 227.8 | 2026-12-13T16:15:26.685+03:00 |
| 18 | PF | 342 | 0.21 | 2026-12-13T16:15:33.145+03:00 |
| 19 | V | 341 | 230.9 | 2026-12-13T16:24:00.235+03:00 |
| 20 | V | 322 | 230.7 | 2026-12-13T16:10:46.547+03:00 |

## Per-field freshness on the daily raw window (D-98 / V1)

`fresh_frac_pct` is (unique values / total rows). Low for PZEM fields (V, I_pzem, P, PF, HZ) is EXPECTED per D-21 (1 Hz round-robin vs 5 Hz raw-write). One unique value across the whole window = DEAD sensor.

| field | unique | total | fresh_frac_% | longest_stale_run |
|---|---:|---:|---:|---:|
| V | 95 | 10331 | 0.92 | 431 |
| I_pzem | 446 | 10331 | 4.317 | 2003 |
| P | 445 | 10331 | 4.307 | 71 |
| PF | 11 | 10331 | 0.106 | 3313 |
| HZ | 3 | 10331 | 0.029 | 3355 |
| T_fan | 57 | 10331 | 0.552 | 28 |
| T_shaft | 49 | 10331 | 0.474 | 28 |
| T_cable | 100 | 10331 | 0.968 | 1991 |
| TAMB | 1 | 10331 | 0.01 | 10331 |

## Per-motor CSV schema conformity

| file | present | rows | schema ok | missing columns |
|---|---|---:|---|---|
| raw_coldstart.csv | ✅ | 37 | ✅ | — |
| raw_noload.csv | ✅ | 40 | ✅ | — |
| raw_operational.csv | ✅ | 1188 | ❌ | state |
| raw_cycling.csv | ✅ | 451 | ❌ | t_s, state |

## Notes

- Longest stale run 3313 rows — a sensor value did not change over hundreds of samples; PZEM refresh may have stalled (D-87) or the sensor is disconnected.
