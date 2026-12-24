# Data integrity report — 24102026#1

_Generated: 2026-12-13T17:31:33+03:00_

## Daily slow-stream capture

- Source: `/home/user/Desktop/TPQI_Data/raw/20261024.csv`
- Row count: **55745**
- Span: **18793.1 s** (313.2 min)
- Expected at 5 Hz: **93967**
- Capture efficiency: **59.32%** ❌
- Rejected lines that day: **0**

### Gaps > 2 s (top 20 by duration)

| # | at | duration (s) | V/I/P before | V/I/P after |
|---:|---|---:|---|---|
| 1 | 2026-10-24T15:54:27.707000+03:00 | 3359.71 | 232.5/0.021/1.6 | nan/nan/nan |
| 2 | 2026-10-24T18:29:00.053000+03:00 | 2031.15 | 227.9/0.0/1.4 | nan/nan/nan |
| 3 | 2026-10-24T17:30:34.540000+03:00 | 1501.55 | 232.3/0.0/1.5 | nan/nan/nan |
| 4 | 2026-10-24T16:51:44.993000+03:00 | 319.93 | 232.3/0.02/1.5 | nan/nan/nan |
| 5 | 2026-10-24T17:09:42.758000+03:00 | 261.45 | 232.1/0.0/1.5 | nan/nan/nan |
| 6 | 2026-10-24T15:26:33.734000+03:00 | 37.83 | 229.5/78.665/3618.9 | nan/nan/nan |
| 7 | 2026-10-24T15:27:27.026000+03:00 | 9.22 | 229.4/78.824/3659.1 | 229.4/79.472/3686.7 |
| 8 | 2026-10-24T15:28:17.239000+03:00 | 2.21 | 232.5/0.02/1.5 | 232.5/0.02/1.5 |

### Stale runs (top 20 by length)

| # | field | run length | value | starts at |
|---:|---|---:|---|---|
| 1 | PF | 8123 | nan | 2026-10-24T14:53:46.323+03:00 |
| 2 | PF | 5667 | nan | 2026-10-24T15:35:16.815+03:00 |
| 3 | V | 5650 | nan | 2026-10-24T14:21:52.098+03:00 |
| 4 | I_pzem | 5650 | nan | 2026-10-24T14:21:52.098+03:00 |
| 5 | P | 5650 | nan | 2026-10-24T14:21:52.098+03:00 |
| 6 | PF | 5650 | nan | 2026-10-24T14:21:52.098+03:00 |
| 7 | PF | 4665 | nan | 2026-10-24T18:27:37.051+03:00 |
| 8 | PF | 3817 | nan | 2026-10-24T17:28:58.013+03:00 |
| 9 | I_pzem | 3020 | 0.0 | 2026-10-24T19:02:51.200+03:00 |
| 10 | PF | 1667 | nan | 2026-10-24T17:04:24.268+03:00 |
| 11 | PF | 1550 | nan | 2026-10-24T15:21:18.452+03:00 |
| 12 | PF | 1074 | nan | 2026-10-24T17:18:27.167+03:00 |
| 13 | PF | 1062 | nan | 2026-10-24T16:58:01.728+03:00 |
| 14 | I_pzem | 1036 | 0.0 | 2026-10-24T19:17:20.840+03:00 |
| 15 | PF | 1036 | nan | 2026-10-24T19:17:20.840+03:00 |
| 16 | PF | 1018 | nan | 2026-10-24T18:07:00.573+03:00 |
| 17 | I_pzem | 929 | 0.0 | 2026-10-24T19:31:57.425+03:00 |
| 18 | PF | 929 | nan | 2026-10-24T19:31:57.425+03:00 |
| 19 | PF | 922 | nan | 2026-10-24T18:23:55.752+03:00 |
| 20 | PF | 770 | 0.34 | 2026-10-24T18:13:36.336+03:00 |

## Per-field freshness on the daily raw window (D-98 / V1)

`fresh_frac_pct` is (unique values / total rows). Low for PZEM fields (V, I_pzem, P, PF, HZ) is EXPECTED per D-21 (1 Hz round-robin vs 5 Hz raw-write). One unique value across the whole window = DEAD sensor.

| field | unique | total | fresh_frac_% | longest_stale_run |
|---|---:|---:|---:|---:|
| V | 152 | 55745 | 0.273 | 5650 |
| I_pzem | 1378 | 55745 | 2.472 | 5650 |
| P | 1435 | 55745 | 2.574 | 5650 |
| PF | 40 | 55745 | 0.072 | 8123 |
| HZ | 6 | 55745 | 0.011 | 9556 |
| T_fan | 65 | 55745 | 0.117 | 28 |
| T_shaft | 61 | 55745 | 0.109 | 42 |
| T_cable | 105 | 55745 | 0.188 | 34 |
| TAMB | 1 | 55745 | 0.002 | 55745 |

## Per-motor CSV schema conformity

| file | present | rows | schema ok | missing columns |
|---|---|---:|---|---|
| raw_coldstart.csv | ✅ | 104 | ✅ | — |
| raw_noload.csv | ✅ | 398 | ✅ | — |
| raw_operational.csv | ✅ | 1816 | ❌ | state |
| raw_cycling.csv | ✅ | 447 | ❌ | t_s, state |

## Notes

- Capture efficiency 59.3% (< 80%); daily raw contains 55745 rows over 18793 s while nominal 5 Hz would produce 93967. Investigate serial reader stalls or Arduino resets.
- 5 gap(s) longer than 60 s in the slow stream — most likely a serial-thread stall or Arduino watchdog reboot. See D-94.
- Longest stale run 8123 rows — a sensor value did not change over hundreds of samples; PZEM refresh may have stalled (D-87) or the sensor is disconnected.
