# H01b — Historical data catalogue: raw/ day files, August–September 2026

**Task:** H01b (phase 1, mode AB). Catalogue raw/ day files matching `202608*` and `202609*` in `~/Desktop/TPQI_Data/raw`, with per-file/row precision. Independent re-analysis with my own Python (no project imports). Raw data read-only.

## Scope

Files present in `~/Desktop/TPQI_Data/raw` for August–September 2026:

| Slow stream | Vibration stream | Rows (slow) | Rows (vib) | Status |
|---|---|---|---|---|
| `20260803.csv` | `20260803_vib.csv` | 0 | 0 | Empty (header only) |
| `20260805.csv` | `20260805_vib.csv` | 0 | 0 | Empty (header only) |
| `20260823.csv` | `20260823_vib.csv` | 43,051 | 372,494 | Real data, major anomalies |
| `20260830.csv` | `20260830_vib.csv` | 22,951 | 154,552 | Electrical channels all zero; vibration all zero |
| `20260912.csv` | `20260912_vib.csv` | 15,065 | 92,932 | Electrical zero→NaN; vibration live on axis 2 only |

No other `202608*` / `202609*` files exist in `raw/`. (July files were catalogued in H01a; October files and the archive are separate tasks.)

## Per-file detail

### 20260803.csv / 20260803_vib.csv — EMPTY
- Size 87 B / 42 B: header row only, zero data rows.
- Schema (slow): 17 columns `kktc_time, millis, V, I_pzem, P, PF, HZ, RPM, T1, T2, T3, TAMB, SOUND, FLOW, FLOWPULSES, V_INA, I_INA`.
- Schema (vib): 8 columns `kktc_time, millis, ax1, ay1, az1, ax2, ay2, az2`.
- **Conclusion:** no measurement took place (or no data was logged) on 3 Aug and 5 Aug 2026.

### 20260823.csv — real acquisition with severe anomalies
- 43,051 rows, 17-column schema.
- Time span: `2026-08-23T16:20:29.168+03:00` → `2026-08-23T18:58:03.520+03:00` (~2 h 37 min).
- Median inter-row interval 0.20 s (nominal 5 Hz slow stream); one gap of 404 s.
- `V`: 234.7–236.6 V mean ~234.7 V, live throughout.
- `I_pzem`: nonzero in only 6,155 / 43,051 rows; max **87.589 A** (far above any nameplate for a 0.5–5 hp pump motor); mean 5.0 A driven by spikes.
- `P`: nonzero in 42,819 rows; max **7,264.8 W**. **36,681 rows (85%) have P>0 while I_pzem=0** — physically impossible (P = V·I·PF with I=0 ⇒ P=0). The PZEM current and power channels are decoupled/garbage for most of the session.
- `PF`: 0–1, mean 0.909.
- `HZ`: 49.89–50.0 Hz, live.
- `RPM`: nonzero in 166 rows, max **3,900 RPM** (dead Hall/RPM channel emitting noise; no tachometer exists per project rules). Times 16:29:41 → 18:58:00.
- `T1`–`T3`: live, 29–161 °C (T1 max 161 °C at 18:20:01 while I=0, P=1.6 W — thermocouple fault or probe in hot air, not motor heating under load).
- `TAMB`: 29–36 °C (live, unlike later files where it is null).
- `SOUND`, `FLOW`, `FLOWPULSES`: all zero (dead channels).
- `V_INA`, `I_INA`: live, small values (~mV/mA).

### 20260823_vib.csv
- 372,494 rows, same time span as slow stream.
- `ax1`, `ay1`, `az1`: **all zero** (first accelerometer dead — consistent with "one MPU remains, 3 of 6 axes dead").
- `ax2`, `ay2`, `az2`: live, means ≈ +1.0 / −0.07 / +0.07 g (static gravity offset on a stationary axis), std up to 0.38 g.
- Burst structure: rows grouped by identical timestamp; median 3 rows/timestamp, max 21, mean 3.13; 93,747 of 119,016 unique timestamps have >1 row.
- Implied effective sample rate ≈ 39 Hz over the span, **not 100 Hz**. Within a burst the sub-millisecond spacing is the real sampling; between bursts there are gaps.

### 20260830.csv — electrical channels dead
- 22,951 rows, **13-column schema** (older layout: `kktc_time, millis, V, I_pzem, P, PF, HZ, T_fan, T_shaft, T_cable, TAMB, FLOW, FLOWPULSES` — no age columns, no RPM/T1-T3/SOUND/V_INA/I_INA).
- Time span starts `2026-08-30T16:31:44.435+03:00`.
- `V`, `I_pzem`, `P`, `PF`, `HZ`: **all zero for all 22,951 rows** — meter not powered / not measuring.
- `T_fan` ~32.75 °C, `T_shaft` ~32 °C, `T_cable` ~32 °C, `TAMB` = 25.0 °C constant (thermocouples live but at ambient; no heating).
- `FLOW`, `FLOWPULSES`: zero (dead).

### 20260830_vib.csv
- 154,552 rows.
- **All six vibration channels are zero** — accelerometer not logging / unpowered for the whole session.

### 20260912.csv — electrical zero then NaN
- 15,065 rows, **16-column schema** (adds `V_age_ms, I_age_ms, P_age_ms, PF_age_ms, HZ_age_ms`).
- Time span starts `2026-09-12T14:07:51.634+03:00`.
- `V`, `I_pzem`, `P`: zero at start, then `NaN`. `T_fan`, `T_shaft`, `T_cable`: zero then `NaN`. `TAMB`: `NaN` throughout.
- Age columns: `-1` at start (stale/no reading), then populated later — the PC-side merge detected stale PZEM readings.
- **Conclusion:** PZEM failed or was disconnected partway through 12 Sep 2026; no usable electrical data.

### 20260912_vib.csv
- 92,932 rows.
- `ax1`, `ay1`, `az1`: all zero (dead).
- `ax2`, `ay2`, `az2`: live (~1 g gravity offset), same pattern as 23 Aug.

## Cross-file corroboration: rejected.log

`~/Desktop/TPQI_Data/raw/rejected.log` (7,772 lines) records rows the acquisition rejected as `[invalid]`:
- **August: 72 entries, all on 2026-08-23.** Examples: `S,234.90,0.000,1.60,1.000,50.00,9900.0,...` and `...,6900.0,...` — RPM garbage (6,900 / 9,900) matching the live-RPM noise in 20260823.csv; also a mangled `V,...S,` line showing slow/vib stream collision.
- **September: 358 entries, all on 2026-09-12.** Examples: `S,0.00,0.000,0.00,0.000,0.00,0.0,2047.75,...,nan,...` — V=0, RPM=2,047.75 garbage, TAMB=nan, matching 20260912.csv.
- No rejected entries for 30 Aug (consistent with all-channels-zero being logged as valid zeros, not rejected).

## Comparability verdict with 24 Oct 2026

| Variable | 23 Aug | 30 Aug | 12 Sep | vs 24 Oct |
|---|---|---|---|---|
| V, P, PF, HZ | live but garbage (P with I=0) | all zero | zero→NaN | **REJECT** — not comparable |
| I_pzem | spikes to 87.6 A, mostly 0 | all zero | zero→NaN | **REJECT** |
| RPM | garbage to 3,900 | (no column) | garbage 2,047 | **REJECT** (dead channel) |
| T1–T3 | live, up to 161 °C | T_fan/shaft/cable ~32 °C | zero→NaN | **COMPARE WITH CAVEAT** (different channel names; TAMB null on 30 Aug/12 Sep) |
| TAMB | live 29–36 °C | constant 25 °C | NaN | **REJECT** for 30 Aug/12 Sep |
| Vibration ax2/ay2/az2 | live (~1 g offset) | all zero | live (~1 g offset) | **COMPARE WITH CAVEAT** (effective fs ~39 Hz, not 100 Hz; 3 dead axes) |
| SOUND/FLOW | dead | dead | (no column) | **REJECT** |

**None of the August–September data can be pooled with the 24 October 2026 test data.** Different CT loop (8 vs 9 turns), different PZEM (replaced after 16 Sep ground fault), different firmware builds, different channel schemas, and the electrical channels are dead or garbage in every Aug–Sep file. The only potentially comparable signal is the single live vibration axis (gravity-referenced, ~39 Hz effective), and even that is not a calibrated measurement.

## Major conclusions (logged via log_evidence)

See findings H01b-F01…F05 and evidence entries E101…E106 in the audit register.
