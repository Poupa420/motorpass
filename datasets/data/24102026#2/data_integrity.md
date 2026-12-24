# Data integrity report — 24102026#2

_Generated: 2026-12-13T17:31:33+03:00_

## Daily slow-stream capture

- Source: `/home/user/Desktop/TPQI_Data/raw/20261024.csv`
- Row count: **19270**
- Span: **5931.19 s** (98.9 min)
- Expected at 5 Hz: **29657**
- Capture efficiency: **64.98%** ⚠️
- Rejected lines that day: **0**

### Gaps > 2 s (top 20 by duration)

| # | at | duration (s) | V/I/P before | V/I/P after |
|---:|---|---:|---|---|
| 1 | 2026-10-24T18:29:00.053000+03:00 | 2031.15 | 227.9/0.0/1.4 | nan/nan/nan |

### Stale runs (top 20 by length)

| # | field | run length | value | starts at |
|---:|---|---:|---|---|
| 1 | PF | 4665 | nan | 2026-10-24T18:27:37.051+03:00 |
| 2 | PF | 3150 | nan | 2026-10-24T17:56:14.005+03:00 |
| 3 | I_pzem | 3020 | 0.0 | 2026-10-24T19:02:51.200+03:00 |
| 4 | I_pzem | 1036 | 0.0 | 2026-10-24T19:17:20.840+03:00 |
| 5 | PF | 1036 | nan | 2026-10-24T19:17:20.840+03:00 |
| 6 | PF | 1018 | nan | 2026-10-24T18:07:00.573+03:00 |
| 7 | I_pzem | 929 | 0.0 | 2026-10-24T19:31:57.425+03:00 |
| 8 | PF | 929 | nan | 2026-10-24T19:31:57.425+03:00 |
| 9 | PF | 922 | nan | 2026-10-24T18:23:55.752+03:00 |
| 10 | PF | 770 | 0.34 | 2026-10-24T18:13:36.336+03:00 |
| 11 | I_pzem | 721 | 0.0 | 2026-10-24T19:14:46.000+03:00 |
| 12 | I_pzem | 696 | 0.0 | 2026-10-24T18:04:30.780+03:00 |
| 13 | PF | 688 | nan | 2026-10-24T18:10:35.893+03:00 |
| 14 | I_pzem | 557 | 0.0 | 2026-10-24T17:58:02.919+03:00 |
| 15 | PF | 556 | 0.51 | 2026-10-24T19:23:14.080+03:00 |
| 16 | I_pzem | 525 | 0.0 | 2026-10-24T18:25:16.129+03:00 |
| 17 | I_pzem | 524 | 0.0 | 2026-10-24T17:56:15.618+03:00 |
| 18 | I_pzem | 498 | 0.0 | 2026-10-24T19:13:03.560+03:00 |
| 19 | PF | 494 | nan | 2026-10-24T19:29:43.185+03:00 |
| 20 | I_pzem | 461 | 0.0 | 2026-10-24T19:29:43.185+03:00 |

## Per-field freshness on the daily raw window (D-98 / V1)

`fresh_frac_pct` is (unique values / total rows). Low for PZEM fields (V, I_pzem, P, PF, HZ) is EXPECTED per D-21 (1 Hz round-robin vs 5 Hz raw-write). One unique value across the whole window = DEAD sensor.

| field | unique | total | fresh_frac_% | longest_stale_run |
|---|---:|---:|---:|---:|
| V | 61 | 19270 | 0.317 | 196 |
| I_pzem | 570 | 19270 | 2.958 | 3020 |
| P | 632 | 19270 | 3.28 | 45 |
| PF | 26 | 19270 | 0.135 | 4665 |
| HZ | 3 | 19270 | 0.016 | 9556 |
| T_fan | 54 | 19270 | 0.28 | 18 |
| T_shaft | 60 | 19270 | 0.311 | 32 |
| T_cable | 105 | 19270 | 0.545 | 32 |
| TAMB | 1 | 19270 | 0.005 | 19270 |

## Per-motor CSV schema conformity

| file | present | rows | schema ok | missing columns |
|---|---|---:|---|---|
| raw_coldstart.csv | ✅ | 34 | ✅ | — |
| raw_noload.csv | ✅ | 81 | ✅ | — |
| raw_operational.csv | ✅ | 1187 | ❌ | state |
| raw_cycling.csv | ✅ | 445 | ❌ | t_s, state |

## Notes

- Capture efficiency 65.0% (< 80%); daily raw contains 19270 rows over 5931 s while nominal 5 Hz would produce 29657. Investigate serial reader stalls or Arduino resets.
- 1 gap(s) longer than 60 s in the slow stream — most likely a serial-thread stall or Arduino watchdog reboot. See D-94.
- Longest stale run 4665 rows — a sensor value did not change over hundreds of samples; PZEM refresh may have stalled (D-87) or the sensor is disconnected.
