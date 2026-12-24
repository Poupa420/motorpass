# H01d — Historical data catalogue, part d (Capstone_data June 2026, CT calibration, backup comparison)

## Scope
Catalogue three sources:
1. `~/Capstone_data` (June 2026, earliest code/method era)
2. `~/Desktop/TPQI_Data.backup-1785955921/calibration/ct_20260725_1646.json`
3. `~/Desktop/TPQI_Data.backup-1785955921` — which files differ from current data by SHA-256

## 1. ~/Capstone_data (June 2026)

### Files present
| File | Size | Role |
|---|---|---|
| `session_log.txt` | 702 B | Operator log, 2026-06-28 |
| `calibration_log.csv` | 305 B | One calibration record |
| `master_summary.xlsx` | 5,429 B | Header + one row only |
| `SP15-29062026/nameplate.json` | 444 B | Motor SP15 nameplate |
| `SP15-29062026/A_tpqi_summary.json` | 184 B | Sub-study A summary (aborted) |
| `TP17-29062026/nameplate.json` | 443 B | Motor TP17 nameplate |
| `TP17-29062026/A_tpqi_summary.json` | 167 B | Sub-study A summary (aborted) |

### session_log.txt (verbatim)
- `2026-06-28T12:38:20` Session start
- `2026-06-28T12:46:02` FULL calibration completed for next motor SP15-29062026 — passed=True
- `2026-06-28T12:46:52` [SP15-29062026] Sub-A ABORTED — no-load current never settled — check PZEM / motor
- `2026-06-28T12:51:40` Session start
- `2026-06-28T12:54:51` [TP17-29062026] Sub-A ABORTED — operator confirmed motor still coupled
- `2026-06-28T12:56:27` [TP17-29062026] Sub-A ABORTED — no-load current never settled — check PZEM / motor
- `2026-06-28T12:56:38` [TP17-29062026] Sub-A ABORTED — operator confirmed motor still coupled
- `2026-06-28T12:56:45` [TP17-29062026] master_summary row written
- `2026-06-28T13:01:07` Session start (truncated at line 9)

**Interpretation:** Both June motors aborted Sub-A (no-load test). TP17 was also confirmed still coupled — violating the uncoupled-only rule. No usable electrical measurements were produced. These are the earliest records of the scope reduction (60–100 motors → 3 motors one day).

### calibration_log.csv (single row)
| Field | Value |
|---|---|
| timestamp | 2026-06-28T12:46:02 |
| motor_id_at_calibration | SP15-29062026 |
| cal_type | FULL |
| pzem_lamp_err_pct | (empty) |
| max6675_1/2/3_err_c | (empty) |
| mpu6050_1_zero_norm | 0.0141 |
| mpu6050_2_zero_norm | 0.02 |
| ina226_zero_v | (empty) |
| ina226_1ohm_err_pct | (empty) |
| operator | [student] |
| passed | True |
| notes | PZEM lamp check deferred |

**Interpretation:** Only one calibration ever logged (June 28). MPU zero-norms recorded; PZEM lamp check deferred (not verified). No CT-turns calibration here — that came 2026-07-25.

### Nameplates
**SP15-29062026:** MALMBERGS, 0.37 kW, 230 V, 1.67 A, 2730 rpm, 50 Hz, 2-pole, class F, eff_nameplate 70%, run_cap 35 µF (nameplate), measured null, serial 1212073091, entered 2026-06-28T12:45:54.
**TP17-29062026:** INDUCTION MOTOR, 0.37 kW, 220 V, 1.4 A, 3460 rpm, 60 Hz, 4-pole, class D, eff null, cap null, serial L001, entered 2026-06-28T12:54:36.

**Interpretation:** TP17 nameplate mixes 220 V/60 Hz/4-pole (3460 rpm is inconsistent with 4-pole 60 Hz synchronous 1800 rpm — nameplate data itself is internally inconsistent, UNVERIFIED). SP15 is a plausible 0.37 kW 2-pole 50 Hz motor.

### A_tpqi_summary.json (both)
Both: `"aborted": true`. SP15 reason "no-load current never settled — check PZEM / motor". TP17 reason "operator confirmed motor still coupled".

### master_summary.xlsx
Parsed as zip (no openpyxl available). Sheet1 dimension A1:AO2 — header row + exactly one data row. Header: motor_id, test_date, phase, ... The single data row corresponds to TP17-29062026 (aborted). Confirms only one motor ever reached the master summary, and it was aborted.

## 2. calibration/ct_20260725_1646.json (backup, identical to current)
```json
{
  "n_loops": 8,
  "a": 0.8861,
  "b": 0.0,
  "dated": "2026-07-25T16:46:01+03:00",
  "clamp_readings": [
    { "pzem_a": 9.92, "clamp_a": 8.79, "n_loops": 8 }
  ]
}
```
- CT loop = **8 turns** on 2026-07-25 (later changed to 9 on 24 Oct 2026 — see ct_20261024_145428.json).
- Calibration gain `a=0.8861`, offset `b=0.0`, derived from one clamp comparison: PZEM reads 9.92 A vs clamp 8.79 A (ratio 0.8861).
- Single-point calibration, clamp meter of unknown accuracy class — NOT an independent real-power reference.

## 3. Backup vs current — SHA-256 comparison

### Inventory
- Backup: 53 files total.
- Current: 584 files total.

### raw/ directory — byte-identical except rejected.log
All 28 backup raw day files (20260709–20260805, slow + vib pairs, 20260724 gzipped) are **SHA-256 IDENTICAL** to current raw files. No content differences.

| File | Backup | Current | Status |
|---|---|---|---|
| raw/rejected.log | 936,341 B / 7,342 lines | 989,753 B / 7,772 lines | **DIFFERS** |

**rejected.log diff:** Current = backup + 430 appended lines. Backup ends `2026-07-25T16:37:37`; current extends to `2026-09-12T14:47:55` (the 2026-09-12 zero→NaN failure session). SequenceMatcher ratio 0.9715; one insert block at end.

### raw/ files present in current but NOT in backup
- `raw/20260823.csv`, `raw/20260823_vib.csv` (garbage electrical: P>0 at I=0 in 85% of rows, I spikes to 87.6 A)
- `raw/20260830.csv` (all electrical channels zero)
- `raw/20260912.csv`, `raw/20260912_vib.csv` (zero→NaN failure)
- `raw/20261024*` set (the 24 Oct 2026 three-motor test day — current primary evidence)

These were captured after the backup was made (1785955921 ≈ 2026-06-05 epoch? actually the backup predates Aug–Sep and 24 Oct).

### Non-raw backup files (not in current raw tree)
| Path | Size | Notes |
|---|---|---|
| calibration/ct_20260725_1646.json | 188 B | 8-turn CT calibration (above) |
| data/24072026#1/* | 16 files | Archive session #1 (GAMAK 1.5 kW, 24 Jul 2026) |
| logs/app.log | 3,640,314 B | Application log |
| logs/central.log | 3,361,571 B | Central log |
| logs/crash.log | 183,280 B | Crash log |
| logs/ntp_status.json | 464 B | NTP synced, drift null |
| .cache/* | 3 files | motor_id drafts, nameplate draft |

### Archive session #1: data/24072026#1 (from backup)
- **nameplate.json:** GAMAK, 1.5 kW, 230 V, 10 A, 2890 rpm, 50 Hz, class F, pf 0.85, duty 55, run_cap 40 µF nameplate / 37.4 µF measured (−6.5%), wire gauge 0.98 mm (min 0.9 / max 1.06), r_nominal 2.0 Ω, has_pump=false, bearings both_old, eff_nameplate_pct=null (NA flagged).
- **session_log.txt:** Session opened 2026-07-24T14:14; nameplate saved GAMAK 1.5 kW; R_meas captured 3.700 Ω then **edited to 2.000 Ω** via checklist click; PI test at 16:17 R@1min=100.00 MΩ, PI=1.00 QUESTIONABLE; completed 2026-08-05T20:50:25.
- **summary.json:** motor_id 24072026#1, has_pump=false, bearings both_old, calibration n_loops=8 a=0.8861 (dated 2026-07-25), TPQI s_ra=100 s_ic=15.2 s_pf=100 tpqi=40 band LOW veto_triggered=true, I_NL=8.893 A I_FL=10.0 A I_ratio=0.889 PF_coldstart=0.23, vib unanchored vib_rms 23.52 mm/s sound_ratio 5.559 verdict UNSTABLE, time_source NTP synced.
- **tpqi.json:** tpqi=40 LOW veto true; calibration_at_compute n_loops=8 a=0.8861; auto_refresh_reason=resume.
- **pi_test.json:** r_1min=2000 mΩ r_10min=2000 mΩ pi=1.0 band OVER_RANGE test_voltage=1000 V; verdict: both readings at meter over-range (≥2000 MΩ), PI cannot be measured.
- **raw_resistance.json:** R_meas_ohm=2.0 source=manual_edit.
- **manual_corrections.md (2026-07-26T16:57:50):** (1) CT calibration applied retroactively: I_NL 10.036 A → 8.893 A (×a=0.8861), reason: no-load CSV captured before CT calibration file written (D-30). (2) Cold-start PF re-anchored to current onset (D-31); SSR→current delay 1.440 s; PF=0.23 at Δ=4.72 s post-onset. (3) R_nominal empirical formula corrected 12/kW → 3/kW; for 1.5 kW R_nom=8.0 Ω (matches on-bench 2.0 Ω measurement — note: 8.0 ≠ 2.0, internal contradiction). (4) TPQI recomputed 4.6 LOW; sub-scores S_Ra=0.0 S_Ic=15.2 S_PF=0.0; veto triggered.
- Raw CSVs: raw_coldstart.csv (1,094,599 B), raw_noload.csv (109,386 B), raw_operational.csv (12,297,656 B), raw_cycling.csv (66,417 B).

**Interpretation:** Session #1 is the only archive session with usable electrical data (a no-load run). It documents retroactive corrections applied after the fact, including a contradictory R_nominal correction (8.0 Ω formula vs 2.0 Ω measured). The CT calibration (n_loops=8) was in force for this session.

## 4. Calibration lineage (CT turns)
| Date | Source | n_loops | a | b | In force for |
|---|---|---|---|---|---|
| 2026-07-25T16:46 | ct_20260725_1646.json | 8 | 0.8861 | 0.0 | Archive session #1 (24 Jul), raw days through 23 Oct |
| 2026-10-24T14:54 | ct_20261024_145428.json | 9 | — | — | 24 Oct 2026 test day (primary) |

The CT loop changed 8→9 between the historical era and the 24 Oct primary day. Historical current values computed with n_loops=8 are **not directly comparable** to 24 Oct values (n_loops=9) without re-scaling by 9/8.

## 5. Conclusions (part d)
1. Capstone_data (June 2026) contains only two aborted motors (SP15, TP17), one calibration record, and a master summary with one aborted row. **No usable measurements.** Status: UNVERIFIED for any efficiency/performance claim; these are scope-reduction evidence only.
2. ct_20260725_1646.json documents n_loops=8, single-point clamp calibration (a=0.8861), clamp of unknown class. **Not an independent reference.**
3. Backup raw day files are byte-identical to current (SHA-256 match) except rejected.log, which grew by 430 lines (2026-09-12 failure). **No historical raw content was altered by the backup.**
4. Current-only raw files (20260823, 20260830, 20260912, 20261024) postdate the backup.
5. Archive session #1 (24072026#1) is the only historical session with usable electrical data; it used n_loops=8 and required retroactive corrections. **Not comparable to 24 Oct without re-scaling.**

## Evidence register
- E_H01d_Capstone: /home/user/Capstone_data/* — two aborted motors, one calibration, master summary header+1 row.
- E_H01d_CT8: /home/user/Desktop/TPQI_Data.backup-1785955921/calibration/ct_20260725_1646.json — n_loops=8, a=0.8861.
- E_H01d_BACKUP_SHA: SHA-256 inventory (53 backup vs 584 current files); all raw identical except rejected.log.
- E_H01d_SESSION1: backup data/24072026#1/* — GAMAK 1.5 kW, n_loops=8, TPQI=40 LOW, retroactive corrections.

Confidence: HIGH for file inventory and SHA-256 comparison (computed independently). MEDIUM for interpretation of retroactive corrections (relies on manual_corrections.md text).