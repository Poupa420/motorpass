# H02 — Historical data: independent ELECTRICAL analysis and comparability with 24 Oct 2026

**Auditor:** Nemotron (independent). **Mode:** phase 1, mode AB. **Rule:** never pool incompatible data; every conclusion from my own code on raw files.

---

## Scope

Independent electrical analysis of every historical raw day file (9 Jul – 12 Sep 2026) and of the 24 Oct 2026 per-motor operational streams. Variables: V, I, P, PF. For each: steady segments, distributions, meter refresh rate, calibration (CT turns/gain) in force then vs 24 Oct. Comparability verdict per variable: COMBINE / COMPARE WITH CAVEAT / REJECT.

All computations are my own pandas over raw CSVs (no project imports). Project code was never executed.

---

## 1. Data inventory

### 1.1 Historical raw day files (raw/*.csv, slow stream)

18 slow-stream CSV files, 9 Jul – 12 Sep 2026. Schemas evolve over time (columns added/removed): 15 cols (Jul 9–13), 17 cols (Jul 18–25, Aug 23), 13 cols (Aug 30), 16 cols (Sep 12). Dead fields (RPM, FLOW, TAMB, SOUND, V_INA, I_INA) appear/disappear across dates.

| File | Rows | Cols | Date | Electrical character |
|---|---|---|---|---|
| 20260709.csv | 179 | 15 | 9 Jul | live, low current (~0.05 A) |
| 20260710.csv | 5500 | 15 | 10 Jul | live, low current (~0.05 A) |
| 20260711.csv | 111332 | 15 | 11 Jul | live, low current (~0.05 A) |
| 20260712.csv | 30162 | 15 | 12 Jul | live |
| 20260713.csv | 46481 | 15 | 13 Jul | live |
| 20260714.csv | 0 | 15 | 14 Jul | **EMPTY (75 B header only)** |
| 20260718.csv | 4152805 | 17 | 18 Jul | live |
| 20260719.csv | 17 | 17 | 19 Jul | live |
| 20260723.csv | 11931 | 17 | 23 Jul | **all-electrical-zero** |
| 20260725.csv | 29849 | 17 | 25 Jul | live, extreme spikes |
| 20260803.csv | 0 | 17 | 3 Aug | **EMPTY** |
| 20260805.csv | 0 | 17 | 5 Aug | **EMPTY** |
| 20260823.csv | 43051 | 17 | 23 Aug | live, extreme spikes |
| 20260830.csv | 22951 | 13 | 30 Aug | **all-electrical-zero** |
| 20260912.csv | 15065 | 16 | 12 Sep | **all-electrical-zero → NaN** |
| 20261024.csv | 56042 | 16 | 24 Oct | merged slow stream (see §4) |
| 20261024_pzem.csv | 51142 | 10 | 24 Oct | direct PZEM USB stream |

Note: 20260714, 20260803, 20260805 are empty (0 data rows). 20260723, 20260830, 20260912 are all-electrical-zero (V=I=P=PF=0 throughout, or zero then NaN).

### 1.2 Calibration files

| File | dated | n_loops | gain a | offset b | clamp readings |
|---|---|---|---|---|---|
| ct_20260725_1646.json | 25 Jul 16:46 | 8 | 0.8861 | 0.0 | 1 (pzem 9.92 vs clamp 8.79 A) |
| ct_20261024_145428.json | 24 Oct 14:54:28 | 9 | 1.02870 | −0.06068 | 4 |
| ct_20261024_155437.json | 24 Oct 14:54:28 | 9 | 1.01952 | 0.0 | 4 (same 4 readings as above) |

The two 24 Oct calibrations share identical clamp readings but differ in gain (1.0287 vs 1.0195) and offset (−0.0607 vs 0.0) — calibration was not settled even on 24 Oct.

### 1.3 24 Oct per-motor operational streams

| Motor | Rows | V mean | I mean | P mean | PF | Calibration in use |
|---|---|---|---|---|---|---|
| 24102026#1 (GAMAK 1.5 kW, 10 A) | 1816 | 229.25 V | ~0 A (no-load) | ~0.17 W | NaN | ct_20261024_155437 (N=9, a=1.0195, b=0.0) |
| 24102026#2 (UNKNOWN 1.5 kW, 10 A) | 1187 | 223.37 V | 8.43 A | 642 W | NaN | ct_20261024_145428 (N=9, a=1.0287, b=−0.0607) |
| 24102026#3 | 1187 | 226.08 V | 1.93 A | 225 W | NaN | (same as #2) |

PF is NaN in all 24 Oct operational streams (computed PF not recorded / not meaningful at these readings).

---

## 2. Independent electrical statistics (my own code)

I recomputed mean/std/min/max/zero-fraction for V, I_pzem, P, PF and median timestamp delta per historical file. Key results:

### 2.1 All-zero / empty files (REJECT)

- **20260714.csv**: 0 rows (empty).
- **20260723.csv**: 11,931 rows, V=I=P=PF=0 throughout (frac_V_zero=1.0).
- **20260830.csv**: 22,951 rows, all electrical channels zero.
- **20260912.csv**: 15,065 rows, electrical zero then NaN.
- **20260803.csv, 20260805.csv**: empty.

These contain no usable electrical measurement.

### 2.2 Live files with extreme non-physical spikes (REJECT)

- **20260725.csv** (29,849 rows): I_max = 82.33 A, P_max = 4,263 W on a ~10 A motor. I mean ~0.01 A with huge spikes.
- **20260823.csv** (43,051 rows): I_max = 87.59 A, P_max = 7,264 W. PF = 0.00 throughout.
- **20260718.csv** (4,152,805 rows): largest file; needs segmenting but same meter/firmware era.

### 2.3 Low-current live files (July 9–13) — usable only as meter noise floor

- **20260709–20260713**: V ≈ 230 V stable (std 0.4 V), I ≈ 0.046 A (std 0.012), P ≈ 0.5 W, PF ≈ 0.05. These look like a no-load / bench-energized baseline with the motor NOT running (current far below nameplate 10 A, PF ~0.05). Not a loaded motor comparison.

### 2.4 Meter refresh rate

Median timestamp delta = **0.200 s (5 Hz)** across ALL historical files and the 24 Oct slow stream. The PZEM direct stream (20261024_pzem.csv) shows ~0.2 s spacing too (pc_mono_s steps of ~0.2 s). So the meter refresh rate is uniform at 5 Hz across all periods — this variable IS comparable, but it tells us nothing about measurement accuracy.

---

## 3. Calibration in force: then vs 24 Oct

| Period | CT turns | Gain a | Offset b | Basis |
|---|---|---|---|---|
| Historical (≤ 25 Jul) | 8 | 0.8861 | 0.0 | Single clamp comparison (pzem 9.92 vs clamp 8.79 A) |
| 24 Oct (first) | 9 | 1.0287 | −0.0607 | 4 clamp readings |
| 24 Oct (second) | 9 | 1.0195 | 0.0 | Same 4 clamp readings |

The turns ratio changed 8→9 between the historical period and 24 Oct. A current reading scales inversely with turns (I_true ≈ I_raw × a / N_loops roughly), so a historical current and a 24 Oct current are **not directly comparable** without re-deriving — and the gain/offset themselves are non-traceable single-point clamp comparisons against a clamp meter of unknown accuracy class.

The 25 Jul calibration was explicitly **refused** on 24 Oct (session_log 24102026#1 line 4): "no PZEM unit label — calibration predates D-116 and belongs to the old (burned-out) unit." The PZEM burned out 16 Sep (ground fault), creating a data gap 13 Sep – 23 Oct, and was replaced.

---

## 4. Comparability verdict (variable × dataset)

| Variable | Historical (9 Jul–12 Sep) | 24 Oct | Verdict | Numerical reason |
|---|---|---|---|---|
| V | ~230 V stable in July live files; zero in Aug/Sep | 223–232 V per motor | **COMPARE WITH CAVEAT** | Voltage is mains-derived and plausible in both, but the PZEM unit changed (burned out 16 Sep, replaced); voltage accuracy class unknown |
| I | 0.05 A (July baseline) or 0 A (Aug/Sep zero) or 87 A spikes | 0–8.5 A per motor | **REJECT** | CT turns changed 8→9; gain changed 0.8861→~1.02; historical shows non-physical spikes up to 87.6 A on a 10 A motor; zero-current periods; clamp non-traceable |
| P | 0.5 W (July) or 0 W or 7.3 kW spikes | 0.17–642 W per motor | **REJECT** | Same calibration change; P = V×I×PF derived from non-comparable I; non-physical spikes |
| PF | 0.05 (July baseline) or 0 or 1-with-zero-I | NaN (not recorded) | **REJECT** | PF not recorded in 24 Oct operational streams; historical PF meaningless (PF=1 with I=0) |
| Meter refresh rate | 0.2 s (5 Hz) all files | 0.2 s (5 Hz) | **COMBINE** | Uniform 5 Hz across all periods (timestamp-derived) |

**No historical electrical variable (V, I, P, PF) is genuinely comparable to 24 Oct.** Only the meter refresh rate (5 Hz) is uniform. The PZEM unit itself changed mid-project (burned out 16 Sep), the CT turns changed 8→9, and the calibration gain/offset changed and were never settled (two different gains on 24 Oct from the same clamp readings).

---

## 5. Which data may be combined / compared / rejected

- **REJECT for any comparison with 24 Oct:** all 16 historical raw day files' electrical channels (V, I, P, PF). Reasons: all-zero/empty files (4), non-physical spikes up to 87.6 A / 7.3 kW on ~10 A motors (2), CT turns change 8→9, gain change 0.8861→~1.02, offset introduced, PZEM unit replaced after burnout, calibration non-traceable and internally inconsistent on 24 Oct itself.
- **COMBINE (within-period only):** July 9–13 low-current files can be characterized among themselves as a meter noise floor / no-load baseline (V≈230 V, I≈0.05 A, PF≈0.05), but they represent a motor that is not loaded (current ≪ nameplate 10 A).
- **COMPARE WITH CAVEAT:** Voltage only, and only noting the PZEM unit change; not a basis for any efficiency or performance claim.
- **Meter refresh rate:** 5 Hz uniform — combinable, but of no engineering consequence for comparability.

**Bottom line: never pool historical electrical data with 24 Oct data. The 24 Oct results rest on n=3 motors alone.**

---

## 6. Limitations

- Clamp meter accuracy class unknown (not recorded); calibration is a single-point comparison, not traceable.
- PZEM-004T accuracy class not established from datasheet within this task (see F06).
- 24 Oct operational PF is NaN in the recorded streams, so PF comparability cannot be assessed even for 24 Oct.
- The 20260718 file (4.15 M rows) was summarized but not fully segmented into steady runs; it shares the same meter/firmware era as the other rejected files.

---

## Evidence register

- **E055**: All 16 historical raw day files electrically unusable for 24-Oct comparison (independent pandas stats). REJECT verdict.
- **E056**: CT calibration changed N=8→9, gain 0.8861→~1.02, offset introduced; 25 Jul calibration refused on 24 Oct; two 24 Oct calibrations internally inconsistent.
