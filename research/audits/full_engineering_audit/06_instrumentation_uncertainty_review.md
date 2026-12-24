# F06 — Instrumentation and Uncertainty Review

**Status:** COMPLETE (phase 1, mode AB)  
**Auditor:** Nemotron (independent)  
**Evidence base:** primary raw data (`~/Desktop/TPQI_Data/raw/20261024*`), calibration JSONs, firmware (`tpqi_bench/firmware/tpqi_rig/`), application source (`tpqi_bench/app/`), TES-1600 product page (tes.com.tw, fetched 12 Dec 2026). Datasheets for PZEM-004T, MAX6675, MPU6050 could NOT be opened (fetch timeouts / 503); their specs are treated as secondary-sourced unless confirmed from raw data.

---

## 1. Instruments reviewed

| # | Instrument | Role | Evidence class for spec |
|---|---|---|---|
| 1 | PZEM-004T v3 | V, I, P, PF, Hz (via USB-TTL, own cable) | Secondary-sourced (accuracy); resolution confirmed from raw data |
| 2 | 100 A CT + 9-turn wire loop | Current sensing (PZEM secondary) | Calibration JSONs (n_loops=9); config default wrong (N=8) |
| 3 | Clamp meter (make/model/class NOT recorded) | Reference for CT calibration D-05 | UNVERIFIABLE — no identity, class, or certificate |
| 4 | MAX6675 × 3 K-type thermocouples | T_fan, T_shaft, T_cable | Resolution confirmed from raw data (0.25 °C steps); cold-junction unquantified |
| 5 | MPU6050 × 1 | Vibration ax/ay/az (SupportA only; ax1..az1 dead) | Range/DLPF from firmware comments; fs from raw data |
| 6 | Multimeter 0.1 Ω | Winding resistance 2–5 Ω | Resolution from config/equipment record; accuracy class not recorded |
| 7 | TES-1600 insulation tester | Insulation resistance | Product page fetched (tes.com.tw); "Meco-G" label discrepancy unresolved |
| 8 | Variac (make/model/rating NOT documented) | Voltage supply | UNVERIFIABLE — only shopping-list requirement "≥ 2 A" |

---

## 2. Per-instrument findings

### F06-INS01 — PZEM-004T resolution and accuracy
- **Resolution (confirmed from raw data, Type A):** V steps of exactly 0.1 V; PF steps of exactly 0.01; Hz steps of exactly 0.1 Hz; I raw steps of 0.001 A (before ÷N). Raw CSV unique-value analysis confirms these quantisation steps.
- **Accuracy (secondary-sourced, NOT datasheet-verified):** V ±0.5% of reading (≈1.15 V at 230 V); PF ±5% of reading + 0.02 abs floor (app/safety_trip.py:37–40, uncertainty.py:248). The PZEM v3 datasheet has no PF spec; the PF figure is a workshop estimate from Fluke 87V cross-checks (D-05).
- **Register staleness (Type B, empirical):** PZEM registers update every 1.2–1.4 s while the slow stream polls at 5 Hz (200 ms). Median row ages: V 1.62 s, I 1.26 s, PF 20.50 s (uncertainty.py:120–122). PF staleness dominates: u ≈ 0.00286 × 20 / √3 = 0.033 PF (median drift) up to 0.06332 × 20 / √3 = 0.731 PF (p95 drift).
- **Verdict:** Resolution SUPPORTED from data; accuracy PARTIALLY VERIFIED (secondary only); staleness CORRECT WITH CONDITIONS (empirical, fleet-wide, not per-motor).

### F06-INS02 — CT turn count: DEFAULT_N_LOOPS=8 vs actual N=9 (CRITICAL DEFECT)
- Calibration files `ct_20261024_145428.json` and `ct_20261024_155437.json` both record `n_loops: 9`, slope a≈1.02–1.03, offset b≈−0.06/0.0.
- `config.py:465` sets `DEFAULT_N_LOOPS = 8`.
- If N=8 is used instead of N=9, current and power are biased by (9/8 − 1) = **+12.5%**.
- The 24 Oct calibration was taken the same day as the tests; an older calibration `ct_20260725_1646.json` used n_loops=8 (pre-D-116, belongs to a burned-out PZEM unit — refused, calibration_used.json).
- **Verdict:** CONFIRMED-DEFECT. Correction: set DEFAULT_N_LOOPS=9; audit all processing for which N was used.

### F06-INS03 — Clamp meter reference of unknown class
- The CT calibration is a least-squares fit against a clamp meter whose make, model, and accuracy class are **not recorded anywhere** (project context equipment table; calibration JSONs contain `clamp_a` values but no instrument identity).
- `CALIB_STALE_DAYS = 7` is UNSOURCED (config.py:470).
- Per D-116, a CT calibration is valid only for the PZEM unit it was taken on; two different calibrations exist for 24 Oct (14:54 and 15:54) with different slopes/offsets — the choice of which to apply is not fully documented per motor.
- **Verdict:** UNVERIFIABLE. Traceability of current/power rests on an instrument of unknown class.

### F06-INS04 — MAX6675 thermocouples
- **Resolution (confirmed from raw data):** T_fan/T_shaft/T_cable steps are multiples of 0.25 °C (MAX6675 14-bit, 0.25 °C/LSB). equation_register.py:1809 cites "0.25 °C thermocouple resolution".
- **Conversion time:** up to 0.22 s (datasheet 0.17–0.22 s); firmware reads at most every 250 ms after D-161 fix (firmware:699–708). Earlier 200 ms reads starved a slow chip (garbage 113–2046 °C).
- **Cold-junction compensation:** internal to MAX6675; error **not quantified** anywhere in the project.
- **Measurement point:** housing thermocouples measure shell temperature, **not winding temperature** (thermal_dynamics.py:26, 48). TAMB is all-NaN (dead field).
- **Verdict:** PARTIALLY VERIFIED (resolution confirmed; cold-junction and winding-vs-shell error unquantified).

### F06-INS05 — MPU6050 accelerometer
- **Range:** ±2 g full-scale (AFS_SEL=0), 16 384 counts/g (config.py:58). One MPU only (SupportA); ax1..az1 are always 0 (firmware:15–16, D-17 removed second sensor).
- **DLPF:** firmware explicitly sets DLPF for 44 Hz bandwidth on the 100 Hz continuous stream (firmware:80–85). Hardware POR default is DLPF_CFG=0 → 260 Hz; historical 100 Hz data was aliased (firmware comment).
- **Sample rate (Type A from raw data):** vibration `millis` dt median 0 ms with bursts; mean interval ≈10.13 ms → **fs ≈ 98.7 Hz, not 100 Hz** (raw 20261024_vib.csv analysis). Burst mode at 250 Hz (BURST_VIB_INTERVAL_MS=4).
- **Verdict:** PARTIALLY VERIFIED (range/DLPF from code; fs confirmed ≈98.7 Hz from data; sensitivity/noise density not established).

### F06-INS06 — Multimeter 0.1 Ω on 2–5 Ω windings
- Resolution 0.1 Ω → standard uncertainty u = 0.05/√3 = 0.029 Ω.
- Relative uncertainty: 1.44% at 2 Ω, 0.82% at 3.5 Ω, 0.58% at 5 Ω.
- Accuracy class of the multimeter **not recorded**; lead resistance, contact resistance, and temperature correction (copper α) not applied to winding resistance.
- **Verdict:** PARTIALLY VERIFIED (resolution quantified; accuracy and method errors unquantified).

### F06-INS07 — TES-1600 insulation tester
- From product page (tes.com.tw, fetched): test voltages 250/500/1000 V; ranges 200 MΩ at 250/500 V, 0–1000 MΩ and 1000–2000 MΩ at 1000 V; max display 1999; accuracy "3%+5" (250 V range), "5%+5" (1000–2000 MΩ range); test current 1 mA; continuity 200 Ω; AC V 600 V; automatic discharge; overload protection.
- **Over-range:** readings above 2000 MΩ cannot be displayed (max 1999 on the top range); "over-range" behaviour not documented. Insulation values above range must be stored as `>2000 MΩ` or `null`, never as 2000.
- **500 vs 1000 V:** different ranges/accuracy; the project does not record which voltage was used per motor.
- **Label discrepancy:** project records call the tester "Meco-G, 1000 V"; the owner identifies it as TES-1600. Unresolved — check the label.
- **Verdict:** PARTIALLY VERIFIED (specs from product page; per-motor test voltage and over-range handling unconfirmed; identity discrepancy unresolved).

### F06-INS08 — Variac
- Make, model, rating **not documented anywhere**; only shopping-list requirement "≥ 2 A".
- 24 Oct data shows motor #1 run at 178–229 V (Variac in circuit).
- A conventional variac is an autotransformer (no galvanic isolation) — handled by RCD/disconnection/supervision.
- Per owner's 12 Dec rule: do not call it unsafe solely because its rating was omitted; assess physical condition, rated output V/I/VA, suitability for running/starting current, protection, earthing, disconnection, supervision.
- **Verdict:** UNVERIFIABLE — VERIFY FIRST → GO within documented limits once verified.

---

## 3. Uncertainty budget per reported quantity

Type A = from repeated measurements (raw data scatter); Type B = from instrument specs/resolution (rectangular: half-width/√3). Combined standard uncertainty u_c = √(Σu²); expanded U ≈ 2·u_c (95% coverage, approx.).

### 3.1 Voltage (V)
| Component | Type | Value | Notes |
|---|---|---|---|
| Resolution 0.1 V | B | 0.029 V | half-width 0.05/√3 |
| Accuracy ±0.5% of reading | B | 0.52–0.66 V | at 180–230 V; secondary-sourced |
| **u_c (at 230 V)** | | **≈ 0.66 V** | accuracy dominates |
| Expanded U (95%) | | **≈ ±1.3 V** | |

### 3.2 Current (I, after ÷N and clamp calibration)
| Component | Type | Value | Notes |
|---|---|---|---|
| CT slope uncertainty | B | not quantified | from clamp fit residuals; not reported |
| CT offset b | B | not quantified | b not applied to power (corrections.py:11–14) |
| Wrong N (8 vs 9) | B | **12.5% bias** | systematic if DEFAULT used — must be eliminated |
| Clamp meter class | B | unknown | UNVERIFIABLE reference |
| **u_c** | | **not establishable** | dominated by unknown clamp class + N bias |

### 3.3 Power factor (PF)
| Component | Type | Value | Notes |
|---|---|---|---|
| Resolution 0.01 | B | 0.0029 | half-width 0.005/√3 |
| Accuracy ±5% of reading + 0.02 | B | 0.020–0.038 | at PF 0.3–0.9; secondary-sourced |
| Register staleness (median) | B | 0.033 | 0.00286 × 20 s / √3 |
| Register staleness (p95) | B | 0.731 | 0.06332 × 20 s / √3 |
| **u_c (typical, median)** | | **≈ 0.043** | at PF≈0.5 |
| **u_c (p95 drift)** | | **≈ 0.732** | staleness dominates |

At low PF the phase error is large relative to the reading: at PF=0.3, u_c≈0.043 is **14% of reading**; at PF=0.9, u_c≈0.038 is **4% of reading**. PF near zero (idle) is dominated by the 0.02 abs floor.

### 3.4 Frequency (Hz)
- Resolution 0.1 Hz → u = 0.029 Hz. Observed scatter in clean operation: std ≈ 0.004 Hz (Type A much smaller than resolution).
- **u_c ≈ 0.029 Hz**, expanded ≈ ±0.06 Hz. Negligible for a 50 Hz supply.

### 3.5 Temperature (°C)
| Component | Type | Value | Notes |
|---|---|---|---|
| Resolution 0.25 °C | B | 0.072 °C | half-width 0.125/√3 |
| Cold-junction compensation | B | **unquantified** | not in project |
| Shell vs winding | B | **unquantified** | measures shell, not winding |
| **u_c** | | **≥ 0.07 °C** | plus unquantified terms |

### 3.6 Winding resistance (Ω)
- Resolution 0.1 Ω → u = 0.029 Ω; relative 0.58–1.44% over 2–5 Ω.
- Accuracy class, lead/contact resistance, temperature correction: unquantified.
- **u_c ≥ 0.029 Ω** plus unquantified method terms.

### 3.7 Real power (P = V·I·PF)
Propagation (independent inputs): u_P/P = √[(u_V/V)² + (u_I/I)² + (u_PF/PF)²].
- Example at V=230 V, I=10 A, PF=0.5 → P=1150 W: u_c/P ≈ 5.2%, **u_c ≈ ±60 W**, expanded ≈ ±120 W — **before** current calibration (clamp class unknown, N bias) and PF staleness are added.
- With PF staleness (median) included, u_P/P rises to ≈ 9–10%.
- **Verdict:** power uncertainty is not defensible as a single number; the unknown clamp class and N=8/9 defect dominate.

### 3.8 Vibration (g)
- Range ±2 g; resolution from 16-bit counts over ±2 g ≈ 0.00012 g/count (quantisation negligible vs noise).
- fs ≈ 98.7 Hz (not 100 Hz); DLPF 44 Hz continuous → Nyquist 50 Hz, clean.
- Sensitivity, noise density, axis alignment: unquantified.
- **u_c:** not establishable from available evidence.

---

## 4. What is impossible to establish with available evidence

1. **PZEM-004T datasheet accuracy** for V, I, P, PF, Hz — datasheet could not be opened; PF accuracy is a workshop estimate only.
2. **Clamp meter accuracy class** — not recorded; CT calibration traceability unknown.
3. **MAX6675 cold-junction error** — not quantified.
4. **Winding temperature** — thermocouples measure housing shell only.
5. **Multimeter accuracy class / lead resistance** — not recorded.
6. **TES-1600 per-motor test voltage and over-range handling** — not recorded; "Meco-G" vs TES-1600 identity unresolved.
7. **Variac rating and suitability** — not documented.
8. **Vibration sensitivity/noise density** — not quantified.
9. **Any efficiency %** — prohibited by owner rules (no mechanical output power, no dynamometer).

---

## 5. Summary verdict

The instrumentation is low-cost and fit for a **screening/comparative** purpose, but **not** for absolute metrology. The dominant uncertainties are: (1) CT turn-count defect (12.5% bias if N=8 used), (2) clamp meter of unknown class as the sole calibration reference, (3) PF register staleness (up to 0.73 PF at p95 drift), and (4) unquantified cold-junction / clamp-class / multimeter-class terms. Reported electrical quantities (V, I, P, PF) carry unquantified or large uncertainties; no efficiency, no validated diagnosis, and no standards compliance can be claimed from these measurements alone.

**Recommended corrections (for Claude to confirm):**
1. Set `DEFAULT_N_LOOPS = 9` to match the 24 Oct calibration (config.py:465).
2. Record clamp meter make/model/accuracy class; state CT calibration traceability limit.
3. Cite PZEM PF accuracy as secondary-sourced workshop estimate, not datasheet fact.
4. Record TES-1600 test voltage per motor; handle over-range as `>2000 MΩ` or `null`, never 2000.
5. Resolve "Meco-G" vs TES-1600 identity by checking the instrument label.
6. State MAX6675 cold-junction error and shell-vs-winding limitation explicitly.
7. Document Variac physical condition, rating, and protection before further energised use.
