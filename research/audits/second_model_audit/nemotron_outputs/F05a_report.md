# F05a — Software audit: acquisition, synchronisation, calibration, conversion, filtering

**Scope:** `tpqi_bench/firmware/tpqi_rig/tpqi_rig.ino` + `app/serial_io.py`, `app/pzem_usb.py`, `app/validator.py`, `app/corrections.py`, `app/calibration.py`, `app/raw_logger.py`, `app/day_ambient.py` (+ `app/main.py` dispatch). Timestamps, channel assignment, CT scaling, silent data loss, NaN/null handling, units, hidden defaults.

**Method:** read source directly; re-derive timing and anomalies from raw CSVs with my own pandas (no project imports). Firmware findings reused from N02_report.md (firmware acquisition audit). Evidence IDs E069, E070.

---

## 1. Firmware (tpqi_rig.ino) — reused from N02

| Item | What firmware claims | Independent result | Verdict |
|---|---|---|---|
| MPU6050 DLPF | 44 Hz narrow band | Confirmed DLPF=44 Hz (register 0x1A) | CORRECT |
| MPU sample rate | 100 Hz (VIB_INTERVAL_MS=10) | Real ~58 Hz continuous / ~98.8 Hz in first 300 k rows only | INCORRECT (implementation does not match theory) |
| Vibration axes | 6 fields (2 MPUs) | ax1..az1 always 0; only 3 live axes = single MPU | CONTRADICTED |
| Thermocouple validation | frame bits + double-read agree | CS8/CS9 cross-talk detected; NaN on reject | CORRECT WITH CONDITIONS |
| Watchdog | SSR off if host silent | Present | CORRECT |
| Burst mode | 250 Hz fixed 4 ms grid | 474 samples, 237 Hz avg, 5–17 ms holes | INCORRECT |

Source: N02_report.md; vibration re-derived from `~/Desktop/TPQI_Data/raw/20261024_vib.csv` (calc_1797124378546206.out, calc_1797124395764581.out).

---

## 2. Timestamps and synchronisation

**serial_io.py** (`tpqi_bench/app/serial_io.py`): each queued line carries `millis` = PC-side milliseconds since port opened, on a monotonic clock, anchored to KKTC wall time at connect (`kktc_at_connect`). An NTP step cannot move it backwards. This is sound design.

**main.py dispatch** (`tpqi_bench/app/main.py:1099-1110`, `_dispatch_slow_usb_pzem`): the S line's PZEM fields come from the USB PZEM frame newest when the S line was received (both on PC monotonic clock); no fresh frame → NaN and age −1 (R3), never a held value. This is the intended synchronisation rule.

**Independent check:** slow-stream implied fs = 2.97 Hz (56 042 rows over 18 852.7 s), not the claimed 5 Hz (calc_1797124378546206.out lines 24-26). Vibration implied fs = 58.0 Hz over the full file (not 100 Hz; 98.8 Hz only in the first 300 k rows) (calc_1797124395764581.out lines 2-4). SLOW dt median 0.2 s, p95 0.221 s, max 3359.7 s; 13 gaps >1 s, 6 gaps >10 s (calc_1797124395764581.out lines 11-12). The nominal rates in docstrings (5 Hz slow, 100 Hz vib) are NOT achieved in the recorded data.

**Finding F05a-03:** Nominal sample rates (5 Hz slow / 100 Hz vibration) are not met: slow ≈ 2.97 Hz, vibration ≈ 58 Hz (full file). Timestamps exist and are monotonic, but the rate is a hidden default mismatch. **Verdict: CONFIRMED-DEFECT.** Correction: update docstrings/config to state actual achieved rates; do not claim 5 Hz / 100 Hz in analysis.

---

## 3. Channel assignment

**validator.py** (`tpqi_bench/app/validator.py:1-10`): slow stream `S,V,I_pzem,P,PF,HZ,_,T_fan,T_shaft,T_cable,TAMB[,_,_,_[,_,_]]`; vibration `V,ax1,ay1,az1,ax2,ay2,az2` in g. RPM, TAMB, SOUND, FLOW, V_INA, I_INA are dead fields (discarded at parse). Historical 13/15-field streams supported.

**Independent check:** vibration `ax1,ay1,az1` are all zero in every historical and 24 Oct file; only `ax2,ay2,az2` are live → single MPU, not two (calc_1797124378546206.out lines 6-12). Channel assignment in code matches reality only if "leg" fields (ax2..az2) are understood as the live motor axes and ax1..az1 as dead.

**Finding:** Channel labels are misleading (ax1..az1 implied motor, ax2..az2 implied leg, but live axes are ax2..az2). **Verdict: CONFIRMED-DEFECT (documentation/labeling).** Correction: relabel live axes or add a channel map in the raw header.

---

## 4. CT scaling and calibration

**config.py** (`tpqi_bench/app/config.py:465-467`): `DEFAULT_N_LOOPS = 8`, `DEFAULT_CLAMP_A = 1.00`, `DEFAULT_CLAMP_B = 0.00`.

**corrections.py** (`tpqi_bench/app/corrections.py:42-45`): `CtCalibration.n_loops` defaults to `DEFAULT_N_LOOPS = 8`; `correct_current(i_pzem, cal) = cal.a * (i_pzem / cal.n_loops) + cal.b`; `correct_power(p_pzem, cal) = cal.a * (p_pzem / cal.n_loops)` (slope only, no offset).

**calibration.py** (`tpqi_bench/app/calibration.py:17-54`): `CalibrationStore.latest_ct()` returns the most recent dated CT calibration JSON; refuses unreadable files rather than falling back to an older file.

**main.py** (`tpqi_bench/app/main.py:1373-1374`): `calibration = cal_store.latest_ct() or CtCalibration()` — if no calibration file exists, it falls back to `CtCalibration()` with `n_loops=8, a=1.0, b=0.0` (a hidden default).

**Independent check:** The 24 Oct calibration files both record `n_loops = 9` (`ct_20261024_145428.json`, `ct_20261024_155437.json`), but the code default is `DEFAULT_N_LOOPS = 8`. The physical loop count used on 24 Oct was 9 (nine-turn loop through the 100 A CT). Using N=8 instead of N=9 over-reads current by 12.5% (factor 9/8).

Calibration fit from clamp readings (ct_20261024_145428.json): `a = 1.0287029, b = -0.0606828`, `n_loops = 9`. Independent re-fit from raw data confirmed `I_true = 1.028703 × (I_pzem/9) − 0.060683`, RMSE 0.0202 A (F04a work).

**Finding F05a-04:** `DEFAULT_N_LOOPS = 8` conflicts with the actually used N = 9. If `latest_ct()` returns None, the hidden default N=8 silently corrupts all current/power. **Verdict: CONFIRMED-DEFECT.** Correction: make `n_loops` mandatory (no default), or default to 9 and log a warning when falling back.

**Finding F05a-05:** `correct_power()` omits the offset `b` that `correct_current()` applies. The comment claims `b` is an amp offset requiring V·PF at correction time. This is defensible but asymmetric: current gets `+b`, power does not. At low PF the omitted `b·V·PF` term is small but nonzero; at high load it matters. **Verdict: CORRECT WITH CONDITIONS.** Correction: document the asymmetry explicitly; either apply `b` consistently with measured V/PF or state the residual error bound.

---

## 5. Silent data loss and garbage frames

**validator.py** range checks (V 0–300, I 0–50, P 0–15000, PF 0–1, HZ 45–65, temperatures −40–200) exist for the Arduino S line but are **bypassed on the PZEM USB path** (`_dispatch_slow_usb_pzem` overwrites Arduino fields with PZEM values without re-applying range checks).

**Independent check:** raw 20261024.csv row 5947 / PZEM frame 0 at energization: V=217.5, I_pzem=3 622 990.967 A, P=403 974 336.0 W, PF=526.0, HZ=2817.8 Hz, `alarm=0` (calc_1797124395764581.out lines 14-17; calc_1797124449084744.out line 5). Physically impossible, yet written verbatim into the raw stream. PZEM `alarm` flag does NOT detect garbage.

Pre-energization rows 5940–5946 are all-NaN (V_age_ms=-1, I_age_ms=-1) yet written as valid rows (calc_1797124416886077.out lines 3-7). 6 093 slow rows are entirely NaN in V/I/P/PF/HZ (calc_1797124378546206.out lines 27-31).

**Finding F05a-01 / F05a-07:** The pipeline writes physically impossible and fully-NaN rows as valid data, with no quality/reject flag, and the PZEM `alarm` flag is silent on garbage. **Verdict: CONFIRMED-DEFECT (critical).** Correction: re-apply validator range checks to PZEM-overwritten fields; flag/reject out-of-physics frames; set PZEM alarm on garbage; mark all-NaN rows as gaps (null with reason), not valid samples.

---

## 6. NaN / null handling

**validator.py** `_in_or_nan` accepts NaN for temperature/TAMB fields (NaN = probe disconnected, a valid outcome). But the slow stream writes bare NaN with no reason column.

**Independent check:** TAMB is NaN for all 56 042 slow rows (20261024.csv) — the DHT22 was removed and no replacement feeds the slow stream (calc_1797124378546206.out lines 27-31). `day_ambient.py` computes a once-per-day ambient from the three MAX6675 probes and writes `raw/YYYYMMDD_ambient.json`, but does **not** backfill TAMB in the slow CSV.

**Finding F05a-06:** TAMB all-NaN (56 042/56 042), daily ambient JSON not backfilled into the slow stream. Per owner rules, unmeasured values must be stored as `null` with a reason, never 0. Bare NaN with no reason column violates this. **Verdict: CONFIRMED-DEFECT.** Correction: backfill TAMB from the daily ambient JSON with a reason column, or store null+reason.

---

## 7. Units and hidden defaults

- **config.py** `DEFAULT_N_LOOPS = 8` (hidden default; actual N=9) — see F05a-04.
- **config.py** `DEFAULT_CLAMP_A = 1.00`, `DEFAULT_CLAMP_B = 0.00` — hidden defaults used when no calibration exists.
- **main.py:1374** `CtCalibration()` fallback with all defaults — silent path to uncalibrated outputs.
- **raw_logger.py** writes every VALID serial line; bad lines go to `rejected.log`. All-NaN rows are "valid" per the parser (they pass the line-format check) so they are logged, not rejected.
- **pzem_usb.py**: PZEM on its own USB-TTL cable; 0/1622 frames failed in bench check vs ~50% corrupt via Mega Serial1. Sound engineering decision.
- **serial_io.py**: monotonic `millis` anchored to KKTC at connect — sound; no wall-clock step backwards.

---

## 8. Findings register (F05a)

| Fid | Severity | Claim | Verdict |
|---|---|---|---|
| F05a-01 | critical | PZEM garbage frame (P=404 MW, I=3.6 MA, PF=526, HZ=2818 Hz) written verbatim at energization; `alarm=0` | CONFIRMED-DEFECT |
| F05a-02 | major | PZEM USB path bypasses validator range checks | CONFIRMED-DEFECT |
| F05a-03 | major | Nominal rates not met: slow ≈2.97 Hz (not 5 Hz), vibration ≈58 Hz (not 100 Hz) | CONFIRMED-DEFECT |
| F05a-04 | major | `DEFAULT_N_LOOPS=8` conflicts with actual N=9; hidden default corrupts I/P if no cal file | CONFIRMED-DEFECT |
| F05a-05 | minor | `correct_power()` omits offset `b` that `correct_current()` applies (asymmetric) | CORRECT WITH CONDITIONS |
| F05a-06 | major | TAMB all-NaN (56 042/56 042); daily ambient JSON not backfilled | CONFIRMED-DEFECT |
| F05a-07 | major | Physically impossible + fully-NaN rows written as valid; no reject flag; `alarm` silent | CONFIRMED-DEFECT |

---

## 9. Evidence register

**E069** — Raw 20261024.csv row 5947 garbage frame and 6 093 all-NaN slow rows; vibration fs 58 Hz / slow fs 2.97 Hz. File: `~/Desktop/TPQI_Data/raw/20261024.csv` and `20261024_vib.csv`. Scripts: calc_1797124378546206.py, calc_1797124395764581.py, calc_1797124416886077.py, calc_1797124429695706.py, calc_1797124449084744.py, calc_1797124461644561.py. Result: garbage frame present; alarm=0; rates not met. Confidence: HIGH. Limitation: single day, single rig.

**E070** — CT calibration files `ct_20261024_145428.json` and `ct_20261024_155437.json` both record `n_loops=9` while code default `DEFAULT_N_LOOPS=8`; `a=1.0287029, b=-0.0606828`. File: `~/Desktop/TPQI_Data/calibration/`. Source: `tpqi_bench/app/config.py:465`, `corrections.py:42-45,121-132`. Result: N mismatch confirmed; I over-read by 12.5% if N=8 used. Confidence: HIGH. Limitation: calibration applied on PC only; cannot confirm which N the analysis pipeline actually used for each result without re-running.

---

## 10. Overall verdict

The acquisition software is **functional but not trustworthy as recorded**: it writes physically impossible values and all-NaN rows into the raw stream as valid data, bypasses validator checks on the PZEM path, does not achieve its nominal sample rates, and carries hidden defaults (N=8 vs actual N=9; clamp a=1/b=0) that silently corrupt electrical outputs if no calibration file loads. The timestamp anchoring and per-field age tracking are sound, and the PZEM-on-USB move was a good engineering decision. All electrical results derived from the raw stream must be re-validated against range checks before use.

**Status of this section:** VERIFIED (source code read directly; anomalies re-derived from raw data with independent pandas).
