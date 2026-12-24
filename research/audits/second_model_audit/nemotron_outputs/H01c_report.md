# H01c Report — Historical Data Catalogue: archive/pre_2026-10-24/ + tar.gz backup

**Task:** H01c (phase 1, mode AB) — Catalogue EVERY dataset in `archive/pre_2026-10-24/` (5 sessions, MANIFEST.json) and `data_backup_before_D172 tar.gz` (open with tarfile, compare member hashes with extracted copies). Per-file/row precision; log_evidence for each major conclusion; checkpoint after each item.

**Status:** COMPLETE. All 5 sessions catalogued; tar.gz integrity verified byte-for-byte.

---

## 1. Scope and method

- Read `MANIFEST.json` (8489 B) and `README.md` (380 B) in `archive/pre_2026-10-24/`.
- Listed every file in each of the 5 session folders with byte sizes.
- Read `session_log.txt` and `nameplate.json` for all 5 sessions (what was physically performed, motor, date, firmware context).
- `csv_inspect` on every raw CSV: columns, row counts, first rows, descriptive statistics.
- Opened `data_backup_before_D172_20261024.tar.gz` with `tarfile`, extracted to a temp dir, computed SHA-256 of each member, compared pairwise against `MANIFEST.json` and against the extracted disk copies.
- Logged findings `H01c-F01`…`H01c-F04` and evidence entries `E048`–`E050`.

---

## 2. Archive overview (MANIFEST.json + README.md)

`MANIFEST.json` tracks **86 files** across **5 motor test sessions**, each with a SHA-256 hash. `README.md` states:

> "Archived motors (D-172). Tested before 2026-10-24 on firmware/code with known faults (DEVIATIONS_LOG D-147…D-171). Kept byte-for-byte (SHA-256 per file in MANIFEST.json), hidden from TPQI, scores and fleet statistics."

So the archive is explicitly **excluded from TPQI fleet statistics** because it was collected on known-faulty firmware. This is important: these sessions are **not comparable** with the 24 Oct 2026 data without careful calibration/procedure reconciliation (see H02).

### Sessions catalogued

| Session | Date | Motor (nameplate) | kW | V rated | I rated | Raw CSVs present | Electrical usable? |
|---|---|---|---|---|---|---|---|
| `24072026#1` | 2026-07-24 | GAMAK | 1.5 | 230 | 10.0 | coldstart, noload, cycling, operational | NO (I=0 throughout) |
| `23082026#2` | 2026-08-23 | unknown | 2.2 | 0.0 | 0.0 | coldstart, noload, cycling, operational | YES (no-load run) |
| `23082026#3` | 2026-08-23/30 | UNKNOWN | 1.5 | 0.0 | 0.0 | coldstart only (79 rows) | NO (all electrical zero) |
| `30082026#4` | 2026-08-30 | UNKNOWN | 1.1 | 230 | 10.0 | coldstart only (5894 rows) | NO (all electrical zero) |
| `12092026#6` | 2026-09-12 | UNKNOWN | 1.1 | 230 | 10.0 | NONE | NO (no raw CSV files) |

### File inventory per session (byte sizes)

**`24072026#1/`** — 34 files: AUDIT.md, cycling_test.json, data_integrity.md, diagnostics.json, diagnostics.json.pre_d102, equation_summary.md, heating_operational.json, installation_test.json, installation_test.json.pre_d102, manual_corrections.md, nameplate.json, partial_test_reconstructed_01.json, raw_coldstart.csv, raw_cycling.csv, raw_noload.csv, raw_operational.csv, raw_resistance.json, replay_diff.md, session_log.txt, summary.json, tpqi.json, + 13 more JSON/markdown files.

**`23082026#2/`** — 25 files: AUDIT.md, cycling_test.json, data_integrity.md, diagnostics.json, diagnostics.json.pre_d102, equation_summary.md, heating_noload.json, heating_operational.json, installation_test.json, installation_test.json.pre_d102, manual_corrections.md, nameplate.json, partial_test_reconstructed_02.json, raw_coldstart.csv, raw_cycling.csv, raw_noload.csv, raw_operational.csv, raw_resistance.json, replay_diff.md, session_log.txt, summary.json, tpqi.json, + 3 more.

**`23082026#3/`** — 9 files: data_integrity.md, equation_summary.md, nameplate.json, partial_test_reconstructed_01.json, raw_coldstart.csv, raw_resistance.json, replay_diff.md, session_log.txt, summary.json.

**`30082026#4/`** — 9 files: data_integrity.md, equation_summary.md, nameplate.json, partial_test.json, raw_coldstart.csv, raw_resistance.json, replay_diff.md, session_log.txt, summary.json.

**`12092026#6/`** — 5 files: inspection.json, nameplate.json, partial_test.json, session_log.txt, summary.json. **No raw CSV files.**

---

## 3. What was physically performed (session logs + nameplates)

### `24072026#1` — GAMAK 1.5 kW, 24 Jul 2026
- Session opened, nameplate saved (GAMAK 1.5 kW, 230 V, 10 A, 2890 rpm, 50 Hz, run cap 40 µF nameplate / 37.4 µF measured, wire 0.98 mm, R_nominal 2.0 Ω).
- Resistance captured (multimeter): R_meas = 3.700 Ω, then **edited to 2.000 Ω** via checklist click (a manual correction, not a re-measurement).
- PI (insulation resistance) test: R@1min = 100.00 MΩ, PI = 1.00, flagged "QUESTIONABLE", marginal insulation.
- Multiple session opens/resumes; partial test reconstructed.
- **Motor never ran electrically** (raw data: I = 0, P = 0.1875 W constant, RPM = 0).

### `23082026#2` — unknown 2.2 kW → edited to 2.2 kW, 23 Aug 2026
- Nameplate initially "unknown 22.0 kW", then **edited via toolbar to "unknown 2.2 kW"**, wire=0.0 mm, R_nom=2.5 Ω, I_rated=0.0 A.
- Resistance captured: R_meas = 2.500 Ω.
- EMERGENCY STOP triggered — motor flagged interrupted.
- Multiple resumes; partial test reconstructed.
- **Motor ran at no-load** (raw data: I ~8.7–9.4 A, P ~681–740 W, PF ~0.39).

### `23082026#3` — UNKNOWN 1.5 kW, 23–30 Aug 2026
- Nameplate: UNKNOWN 1.5 kW, V=0, I=0, speed=0, R_meas = 4.400 Ω, run cap measured 21.43 µF.
- EMERGENCY STOP triggered twice (23 Aug and 30 Aug) — motor flagged interrupted both times.
- Session resumed across days (23 Aug → 30 Aug).
- **Motor never ran** (raw: all V=I=P=PF=0, 79 rows).

### `30082026#4` — UNKNOWN 1.1 kW, 30 Aug 2026
- Nameplate: UNKNOWN 1.1 kW, 230 V, 10 A, speed=0, R_meas = 4.200 Ω, run cap 20.0 µF nameplate / 20.76 µF measured, wire 0.7 mm, R_nominal 2.05 Ω.
- EMERGENCY STOP triggered — motor flagged interrupted.
- partial_test.json written (reason=external_interruption).
- Operator jumped back to COLD_PF via checklist click.
- **Motor never ran** (raw: all V=I=P=PF=0, 5894 rows).

### `12092026#6` — UNKNOWN 1.1 kW, 12 Sep 2026
- Nameplate: UNKNOWN 1.1 kW, 230 V, 10 A, speed=0, R_meas = 2.05 Ω, run cap 20.0 µF / 20.5 µF measured, wire 0.85 mm, R_nominal 2.05 Ω.
- Inspection saved; EMERGENCY STOP triggered — motor flagged interrupted; partial_test.json written (reason=other, severity=concerning).
- Session resumed; EMERGENCY STOP again.
- **No raw CSV files at all** — only metadata JSONs.

**Key pattern:** 4 of 5 sessions ended with EMERGENCY STOP / motor flagged interrupted. Only session #2 achieved a running no-load state. All sessions used `has_pump=False`, `bearings=both_new` (except #1 which used `both_old`).

---

## 4. Raw CSV data catalogue (per-file/row precision)

### `24072026#1` — GAMAK 1.5 kW (4 raw CSVs)

| File | Rows | Columns | Key observations |
|---|---|---|---|
| `raw_coldstart.csv` | 24,054 | t_s, V, I, P, PF, RPM, T1, T2, T3 | V ~236 V stable; I = 0; P = 0.1875 W constant; PF = 1.0; RPM = 0; T1/T2/T3 ~34–35 °C |
| `raw_noload.csv` | 1,459 | t_s, V, I, P, PF, RPM, T1, T2, T3, state | Same dead electrical; state = "steady" throughout; t_s spans 0.17–295.9 s |
| `raw_cycling.csv` | 896 | cycle, t_on_s, V, I, P, PF, RPM, T1, T2, T3 | 3 cycles; I = 0; P = 0.175 W; PF = 1.0; t_on_s up to ~30 s |
| `raw_operational.csv` | 175,810 | t_s, V, I, P, PF, RPM, T1, T2, T3, SOUND | Largest file; V ~232.7 V (mean), SOUND 61–371; I = 0; P = 0.1875 W; RPM = 0 |

**Verdict:** Motor never energised/running. All electrical channels are dead (I=0, P≈0.18 W idle, PF=1.0). Only voltage, temperature, and sound are live. No useful electrical performance data.

### `23082026#2` — unknown 2.2 kW (4 raw CSVs)

| File | Rows | Columns | Key observations |
|---|---|---|---|
| `raw_coldstart.csv` | 6,783 | t_s, V, I, P, PF, RPM, T1, T2, T3 | V ~234.3 V; I mean 0.043 A but spikes; P ~0.166 W baseline |
| `raw_noload.csv` | 296 | t_s, V, I, P, PF, RPM, T1, T2, T3, state | V ~235.4 V; I = 0 in head rows; state = "steady" |
| `raw_cycling.csv` | 840 | cycle, t_on_s, V, I, P, PF, RPM, T1, T2, T3 | 3 cycles; PF = 0.32 in head rows; I = 0 |
| `raw_operational.csv` | 1,185 | t_s, V, I, P, PF, RPM, T1, T2, T3, SOUND | **Real running data**: I up to 9.6 A, P up to 804 W, V ~235 V, SOUND 100–347 |

**Verdict:** Only session with genuine motor running. No-load operation confirmed (I ~8.7–9.4 A against 10 A nameplate — but nameplate I_rated was 0.0 in the edited nameplate, so this is self-inconsistent). PF ~0.39 (very low, typical of no-load single-phase). Useful as a single no-load reference point but not comparable with 24 Oct without calibration reconciliation (CT turns changed 8→9 on 24 Oct; PZEM moved Arduino→PC USB).

### `23082026#3` — UNKNOWN 1.5 kW (1 raw CSV)

| File | Rows | Columns | Key observations |
|---|---|---|---|
| `raw_coldstart.csv` | 79 | t_s, V, I, P, PF, T_fan, T_shaft, T_cable | **All V=I=P=PF=0** (79 rows); t_s = 0 throughout; different temperature schema (T_fan/T_shaft/T_cable vs T1/T2/T3) |

**Verdict:** Electrically dead. Different temperature channel names prevent direct merging with sessions #1/#2 without schema mapping.

### `30082026#4` — UNKNOWN 1.1 kW (1 raw CSV)

| File | Rows | Columns | Key observations |
|---|---|---|---|
| `raw_coldstart.csv` | 5,894 | t_s, V, I, P, PF, T_fan, T_shaft, T_cable | **All V=I=P=PF=0** (5,894 rows); t_s spans 0–118.7 s; same T_fan/T_shaft/T_cable schema as #3 |

**Verdict:** Electrically dead. Same temperature schema as #3, so #3 and #4 are mutually comparable thermally but not electrically.

### `12092026#6` — UNKNOWN 1.1 kW (0 raw CSVs)

**Verdict:** No raw data files exist. Only metadata (nameplate, inspection, partial_test, session_log, summary). Cannot contribute any measurements.

---

## 5. Temperature and vibration schema note

- Sessions #1 and #2 use temperature columns `T1, T2, T3`.
- Sessions #3 and #4 use `T_fan, T_shaft, T_cable` — a different schema.
- No vibration (MPU6050) CSVs exist in any archive session. The archive predates the vibration stream or it was not recorded.
- Session #1's `raw_operational.csv` includes a `SOUND` column; sessions #2–4 do not.

---

## 6. Tar.gz backup integrity verification

**File:** `data_backup_before_D172_20261024.tar.gz` (2,909,516 bytes), located at `/home/user/Desktop/TPQI_Data/archive/`.

Method: opened with `tarfile` (mode `r:gz`), extracted all 92 members to a temp directory, computed SHA-256 of each data file, compared pairwise against `MANIFEST.json` and against the extracted copies on disk.

**Result:**
- Tar members (data files): 86
- Manifest entries: 86
- Hash mismatches (tar vs manifest): **0**
- Missing in tar: **0**
- Extra in tar (not in manifest): **0**
- Disk mismatches (tar vs disk): **0**
- Tar files not on disk: **0**

**Conclusion:** The tar.gz backup is a **byte-for-byte integrity-preserving copy** of the archive. Every file matches its MANIFEST.json SHA-256 exactly, and every tar member matches its disk copy. The backup can be trusted as an exact replica; no files are missing, altered, or duplicated.

---

## 7. Comparability with 24 Oct 2026 data (preview for H02)

| Variable | Archive sessions | 24 Oct 2026 | Comparable? |
|---|---|---|---|
| Voltage V | #1,#2 live; #3,#4,#6 zero | live (PZEM USB) | PARTIAL — #2 only |
| Current I | #2 live (CT N=8); #1,#3,#4 zero | live (CT N=9) | NO — CT turns changed 8→9 on 24 Oct |
| Power P | #2 live only | live | PARTIAL — #2 only, with CT caveat |
| PF | #2 live (~0.39) | live | PARTIAL — #2 only |
| Temperature | #1,#2: T1/T2/T3; #3,#4: T_fan/T_shaft/T_cable | T1/T2/T3 | SCHEMA MISMATCH for #3/#4 |
| Vibration | none | MPU6050 (1 axis live) | NO |
| RPM | 0 everywhere | dead field | NO |
| Insulation (PI/R) | #1 PI test done | not in archive | PARTIAL |

**Bottom line:** Only session `23082026#2` has usable electrical data, and even that is on the old CT (N=8) calibration and old PZEM path (Arduino Serial1). None of the archive sessions can be pooled with the 24 Oct data without explicit calibration/procedure reconciliation. Sessions #1, #3, #4, #6 contribute no usable electrical measurements.

---

## 8. Findings and evidence register

**Findings:**
- `H01c-F01` — Archive contains exactly 5 sessions, 86 files, MANIFEST.json SHA-256 per file, all pre-24 Oct on known-faulty firmware, hidden from fleet statistics. (SUPPORTED)
- `H01c-F02` — Only 1 of 5 sessions (#2) has usable electrical raw data; #1,#3,#4 all-electrical-zero; #6 no raw CSVs. (SUPPORTED)
- `H01c-F03` — tar.gz backup is byte-for-byte integrity-preserving: 86/86 SHA-256 matches vs MANIFEST and disk, 0 mismatches. (SUPPORTED)
- `H01c-F04` — Two temperature schemas (T1/T2/T3 vs T_fan/T_shaft/T_cable); SOUND column only in #1; no vibration CSVs anywhere. (SUPPORTED)

**Evidence entries:**
- `E048` — Archive scope: 5 sessions, 86 tracked files, pre-24 Oct, known-faulty firmware, excluded from fleet statistics. (VERIFIED)
- `E049` — Raw data usability: only session #2 has usable electrical data; #1,#3,#4 electrically dead; #6 missing raw CSVs. (VERIFIED)
- `E050` — Tar.gz integrity: 86/86 SHA-256 matches vs MANIFEST and disk; byte-for-byte copy. (VERIFIED)

---

## 9. Conclusion

The archive `pre_2026-10-24/` contains 5 sessions (86 files) tested before 24 Oct 2026 on known-faulty firmware, explicitly excluded from TPQI fleet statistics. Only **one session** (`23082026#2`) produced usable electrical raw data (a no-load run). The other four are electrically dead or missing raw files entirely. The tar.gz backup is a verified byte-for-byte copy. None of these sessions can be combined with the 24 Oct 2026 data without explicit calibration and procedure reconciliation (CT turns 8→9, PZEM path change, firmware fixes D-147…D-171). This catalogue feeds directly into H02 (electrical comparability analysis) and H03 (temperature/vibration analysis).
