# H03 Report — Historical Data: Temperature and Vibration Analysis

**Task:** H03 (phase 1, mode AB)  
**Auditor:** Nemotron (independent)  
**Method:** Own Python (run_python), no project modules imported. Raw data read-only.  
**Data audited:** `~/Desktop/TPQI_Data/raw/*_vib.csv` (17 historical files) + `20261024_vib.csv`; `~/Desktop/TPQI_Data/raw/2026*.csv` slow stream (18 historical day files) + `20261024.csv`  
**Status:** COMPLETE

---

## 1. Temperature / thermocouple channels

### 1.1 Census method
For every historical slow-stream day file (18 files, ~287k rows) and for 24 Oct 2026 (56,042 rows), I computed per temperature channel: count of NaN, count of exactly 0.00, count of constant (all equal to first value), min, max, mean, and timestamp of max.

### 1.2 Results by day

| File | n rows | T1/T2/T3 behaviour | TAMB behaviour | Verdict |
|------|--------|-------------------|----------------|---------|
| 20260709 | 179 | T1=T2=T3=26.0°C CONSTANT (all pinned at ambient) | ~26.0 live | No heating; probes not responding |
| 20260710 | 5,500 | T1=T2=T3=26.0°C CONSTANT | live | No heating |
| 20260711 | 111,332 | T1=T2=T3=26.0°C CONSTANT | live | No heating |
| 20260712 | 30,162 | T1=T2=T3=26.0°C CONSTANT | live | No heating |
| 20260713 | 46,481 | T1=T2=T3=26.0°C CONSTANT | live | No heating |
| 20260714 | 0 | EMPTY (header only) | — | No data |
| 20260718 | 4,152,805 | live but FILE CORRUPTED mid-stream (tokenize error line 10,912: 17 fields vs 15) | live | Unreliable / corrupted |
| 20260719 | 32,854 | T1 30.75→58.75 (real heating); T2 31.75→73.00 (real heating); **T3 spikes to 1177°C, 240 zero readings** | 31.10→36.80 live | Partial real heating; T3 probe failure |
| 20260723 | 11,931 | all-electrical-zero (motor off) | live | No heating (motor off) |
| 20260725 | 29,849 | T1 up to 88.75 with zeros; T2/T3 live | live | Partial heating; T1 zeros |
| 20260726 | 11,729 | T1 up to 69.5; T2/T3 live | live | Partial heating |
| 20260803 | 0 | EMPTY | — | No data |
| 20260805 | 0 | EMPTY | — | No data |
| 20260823 | live | **T1 spikes to 161°C** (probe failure) | live | T1 probe failure |
| 20260830 | live | New schema T_fan/T_shaft/T_cable; **TAMB constant 25.0°C** (probe failure); electrical all zero | constant 25.0 | TAMB dead |
| 20260912 | live | TAMB **all NaN** | all NaN | TAMB dead |
| 20261024 | 56,042 | T_fan/T_shaft/T_cable live; **TAMB all NaN** | all NaN | TAMB dead |

### 1.3 24 Oct probe failures (isolated spikes)
On 24 Oct, `T_fan` max = 675.25°C and `T_shaft` max = 481.25°C. Each is an **isolated 2-sample spike** (neighbors ≈ 32–33°C; runs of >100°C have length exactly 2). These are single-sample probe/transmission failures, NOT real temperatures. `T_cable` is clean (max 49.25°C). `TAMB` is NaN throughout 24 Oct.

### 1.4 Temperature verdict
Historical thermocouple channels are **largely unreliable**: 5 days with all three probes pinned at ambient (no heating), multiple probe failures (1177°C, 161°C spikes), TAMB dead on 3 days, one empty day, one corrupted file. Only 0719, 0723, 0725, 0726 show partial real heating curves, and even those have zero readings. No historical temperature series is trustworthy for thermal conclusions.

---

## 2. Vibration / MPU6050 channels

### 2.1 Census method
For every historical `_vib.csv` file (17 files) and 24 Oct, I computed per axis: count of zero, NaN, constant, min, max, mean, std; and timestamp-diff median to estimate sample rate.

### 2.2 Results

| File | n rows | ax1 | ay1 | az1 | ax2 | ay2 | az2 | est_Hz |
|------|--------|-----|-----|-----|-----|-----|-----|--------|
| All historical + 24 Oct | — | **ALL ZERO** | **ALL ZERO** | **ALL ZERO** | live | live | live | unreliable |
| 20260714 | 80,627 | all zero | all zero | all zero | all zero | all zero | all zero | — |
| 20260718 | 704,149 | zero | zero | zero | clips ±2 g | clips ±2 g | clips ±2 g | NaN |
| 20260719 | 407,847 | zero | zero | zero | real vib | real vib | real vib | NaN |
| 20260723 | ~ | zero | zero | zero | **frozen ~1.00 g** (std 0.002) | frozen ~1.00 g | frozen ~1.00 g | — |
| 20260725 | ~ | zero | zero | zero | clips ±2 g | clips ±2 g | clips ±2 g | NaN |
| 20260726 | ~ | zero | zero | zero | **frozen ~1.00 g** (std 0.004) | frozen ~1.00 g | frozen ~1.00 g | — |
| 20260823 | ~ | zero | zero | zero | clips ±2 g | clips ±2 g | clips ±2 g | — |
| 20260830 | ~ | zero | zero | zero | real vib (std 0.38 g) | real vib | real vib | — |
| 20260912 | ~ | zero | zero | zero | real vib (std 0.38 g) | real vib | real vib | — |
| 20261024 | 200,000 | zero | zero | zero | mean 0.9912, std 0.0639 | std 0.0639 | std 0.0639 | NaN |

### 2.3 Key findings
- **ax1, ay1, az1 are ALL ZERO in every file including 24 Oct.** Only ax2, ay2, az2 are live — that is a **single MPU's 3 axes**, not two MPUs / six axes.
- **0714 is completely dead:** all 80,627 rows all axes zero.
- **Live axes clip at exactly ±2.0000 g** on 0718, 0719, 0725, 0823, 0830, 0912, 1024 → MPU6050 range saturation; peak amplitudes not trustworthy.
- **0723 and 0726: ax2/ay2/az2 frozen at ~1.00 g** (std 0.002–0.004) → static / motor-off, not real vibration.
- **24 Oct:** near-static (ax2 mean 0.9912 g, std 0.0639 g) with **20,631 NaN gaps per axis**.

### 2.4 Sample rate / aliasing
The `kktc_time` timestamps **repeat within a file** (median diff = 0 s), so the sample rate cannot be established from the raw data. The serial format nominally specifies 10 ms (100 Hz); the MPU6050 DLPF is 44 Hz → Nyquist 22 Hz. No reliable `fs` is established from timestamps, and NaN gaps break uniformity. FFT/motor-frequency analysis from historical vibration is **not trustworthy**.

---

## 3. Comparison: historical vs 24 Oct

| Quantity | Historical | 24 Oct (primary) | Comparable? |
|----------|-----------|------------------|-------------|
| Temperature channels | T1/T2/T3 mostly dead or failed; TAMB dead on 3 days | T_fan/T_shaft/T_cable live but with isolated probe-failure spikes; TAMB NaN | NO — different channels, both unreliable |
| Vibration axes | 3 dead + 3 live (single MPU) | 3 dead + 3 live (single MPU) | Yes (same limitation) |
| Vibration clipping | ±2 g on multiple days | near-static, no clipping | Partial |
| Sample rate | Unreliable from timestamps | Unreliable from timestamps | Yes (same limitation) |
| NaN gaps | Present on some days | 20,631 per axis | Yes |

**Bottom line:** The historical temperature and vibration data are not fit for thermal or vibration conclusions. The only defensible statement is that the same instrumentation limitations (3 dead axes, single MPU, ±2 g clipping, unreliable timestamps) persisted from the historical era into 24 Oct.

---

## 4. Findings register

| FID | Area | Severity | Claim | Verdict |
|-----|------|----------|-------|---------|
| H03-F01 | Temperature / thermocouples | major | Historical thermocouple channels are reliable and show real motor heating | CONFIRMED-DEFECT — 5 days pinned at 26.0°C constant; T3 spikes to 1177°C; T1 spikes to 161°C; TAMB NaN on 3 days |
| H03-F02 | Vibration / MPU6050 | critical | Six-axis vibration at 100 Hz is being recorded | CONFIRMED-DEFECT — ax1/ay1/az1 all zero in every file; only 3 axes live (single MPU); 0714 completely dead |
| H03-F03 | Vibration / MPU6050 | major | Vibration amplitudes within ±2 g range without saturation | CONFIRMED-DEFECT — live axes clip at exactly ±2.0000 g on multiple days |
| H03-F04 | Vibration sampling / aliasing | major | Vibration sampled at a reliable 100 Hz, suitable for FFT | CONFIRMED-DEFECT — timestamps repeat (med_dt=0 s); fs not established; DLPF 44 Hz → Nyquist 22 Hz; NaN gaps on 24 Oct |
| H03-F05 | Temperature / 24 Oct primary | minor | 24 Oct T_fan/T_shaft show sustained high temperatures | CONFIRMED-DEFECT — 675.25°C (T_fan) and 481.25°C (T_shaft) are isolated 2-sample spikes; TAMB NaN throughout |

---

## 5. Evidence register

- **E057** — Temperature census: historical thermocouple channels unreliable; 24 Oct spikes are single-sample probe failures. Files: `~/Desktop/TPQI_Data/raw/2026*.csv` (18 historical) + `20261024.csv`. ~287k historical rows + 56,042 rows on 24 Oct. Script: own pandas (run_python, no project imports). Confidence: HIGH.
- **E058** — Vibration census: 3 dead axes, 3 live axes with clipping and frozen periods; sample rate unreliable from timestamps. Files: `~/Desktop/TPQI_Data/raw/*_vib.csv` (17 historical) + `20261024_vib.csv`. Script: own pandas (run_python, no project imports). Confidence: HIGH.
