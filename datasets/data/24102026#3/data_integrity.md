# Data integrity report — 24102026#3

_Generated: 2026-12-13T17:31:33+03:00_

## Daily slow-stream capture

- Source: `/home/user/Desktop/TPQI_Data/raw/20261024.csv`
- Row count: **9452**
- Span: **1913.14 s** (31.9 min)
- Expected at 5 Hz: **9567**
- Capture efficiency: **98.8%** ✅
- Rejected lines that day: **0**

### Stale runs (top 20 by length)

| # | field | run length | value | starts at |
|---:|---|---:|---|---|
| 1 | PF | 4149 | nan | 2026-10-24T19:03:12.060+03:00 |
| 2 | I_pzem | 2916 | 0.0 | 2026-10-24T19:03:12.060+03:00 |
| 3 | I_pzem | 1036 | 0.0 | 2026-10-24T19:17:20.840+03:00 |
| 4 | PF | 1036 | nan | 2026-10-24T19:17:20.840+03:00 |
| 5 | I_pzem | 929 | 0.0 | 2026-10-24T19:31:57.425+03:00 |
| 6 | PF | 929 | nan | 2026-10-24T19:31:57.425+03:00 |
| 7 | I_pzem | 721 | 0.0 | 2026-10-24T19:14:46.000+03:00 |
| 8 | PF | 556 | 0.51 | 2026-10-24T19:23:14.080+03:00 |
| 9 | I_pzem | 498 | 0.0 | 2026-10-24T19:13:03.560+03:00 |
| 10 | PF | 494 | nan | 2026-10-24T19:29:43.185+03:00 |
| 11 | I_pzem | 461 | 0.0 | 2026-10-24T19:29:43.185+03:00 |
| 12 | I_pzem | 304 | 0.0 | 2026-10-24T19:28:07.196+03:00 |
| 13 | PF | 304 | nan | 2026-10-24T19:28:07.196+03:00 |
| 14 | PF | 265 | 0.52 | 2026-10-24T19:22:20.440+03:00 |
| 15 | V | 196 | 227.8 | 2026-10-24T19:17:20.840+03:00 |
| 16 | V | 195 | 227.8 | 2026-10-24T19:12:12.559+03:00 |
| 17 | PF | 171 | 0.52 | 2026-10-24T19:21:45.621+03:00 |
| 18 | I_pzem | 145 | 0.0 | 2026-10-24T19:26:05.755+03:00 |
| 19 | PF | 145 | nan | 2026-10-24T19:26:05.755+03:00 |
| 20 | I_pzem | 144 | 0.0 | 2026-10-24T19:27:05.895+03:00 |

## Per-field freshness on the daily raw window (D-98 / V1)

`fresh_frac_pct` is (unique values / total rows). Low for PZEM fields (V, I_pzem, P, PF, HZ) is EXPECTED per D-21 (1 Hz round-robin vs 5 Hz raw-write). One unique value across the whole window = DEAD sensor.

| field | unique | total | fresh_frac_% | longest_stale_run |
|---|---:|---:|---:|---:|
| V | 26 | 9452 | 0.275 | 196 |
| I_pzem | 205 | 9452 | 2.169 | 2916 |
| P | 273 | 9452 | 2.888 | 45 |
| PF | 11 | 9452 | 0.116 | 4149 |
| HZ | 1 | 9452 | 0.011 | 9452 |
| T_fan | 32 | 9452 | 0.339 | 18 |
| T_shaft | 31 | 9452 | 0.328 | 32 |
| T_cable | 75 | 9452 | 0.793 | 32 |
| TAMB | 1 | 9452 | 0.011 | 9452 |

## Per-motor CSV schema conformity

| file | present | rows | schema ok | missing columns |
|---|---|---:|---|---|
| raw_coldstart.csv | ✅ | 37 | ✅ | — |
| raw_noload.csv | ✅ | 41 | ✅ | — |
| raw_operational.csv | ✅ | 1187 | ❌ | state |
| raw_cycling.csv | ✅ | 447 | ❌ | t_s, state |

## Notes

- Longest stale run 4149 rows — a sensor value did not change over hundreds of samples; PZEM refresh may have stalled (D-87) or the sensor is disconnected.
