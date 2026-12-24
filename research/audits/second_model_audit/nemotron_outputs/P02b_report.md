# P02b — Measurement-chain changes: primary proof (part b of P02)

**Scope:** Changes in the MEASUREMENT CHAIN between the original design and the 24 Oct 2026 test day:
1. PZEM on Arduino Serial1 → PC's own USB-TTL cable
2. CT loop 8 → 9 turns + calibration files (old refused, new applied)
3. Firmware builds (D-147/148 at 02:37, D-156/157 at 03:29 on 24 Oct) and sampling rates
4. 16 Sep PZEM failure → data gap → replacement 24 Oct

Every claim is backed by primary evidence (raw data, git history, code, session logs, calibration files). Tertiary sources (DEVIATIONS_LOG) are used only as pointers.

---

## 1. PZEM moved from Arduino Serial1 to its own USB-TTL cable

**Primary proof:**

- **Commit `d8cabc1`** (2026-10-24 03:29:39): "D-156/D-157: PZEM on its own USB (0/1622 failures vs ~50%), time-merged into S rows; one bad probe no longer drops the line." Touches `app/main.py`, `app/pzem_usb.py`, `app/raw_logger.py`, `app/validator.py`, `firmware/tpqi_rig/tpqi_rig.ino`, `scripts/hardware_smoke_test.py`, `tests/conftest.py`.
- **`app/pzem_usb.py`** lines 1–18 (docstring): "through the Mega's Serial1 ~50 % of PZEM replies were corrupt (dropped bytes / bit errors, independent of poll rate and of the DHT); through its own USB cable (Prolific PL2303) 0 of 1,622 frames failed. The PZEM therefore moves off the Mega." Also: one Modbus request returns V, I, P, energy, Hz, PF synchronously (the Mega previously read one register per request).
- **Firmware `tpqi_rig.ino`** (post-d8cabc1): `FIRMWARE_CAPS` includes `PZEM=off-Mega` / PZEM on PC USB; `FIRMWARE_BUILD` = 2026-10-24 D181.
- **Raw data `raw/20261024.csv`**: 56,042 rows, 16 columns including per-field age columns `V_age_ms`, `I_age_ms`, `P_age_ms`, `PF_age_ms`, `HZ_age_ms`; V non-null from 14:40:55 to 19:35:05 (time-merged PZEM data present).

**Verdict: VERIFIED.** The PZEM Serial1→USB change is documented in code, commit, and raw data structure.

---

## 2. CT loop 8 → 9 turns + calibration files

**Primary proof:**

- **`calibration/ct_20260725_1646.json`** (13 lines): `n_loops=8`, `a=0.8861`, `b=0.0`, `dated=2026-07-25T16:46:01+03:00`, single clamp point `pzem_a=9.92 / clamp_a=8.79 / n_loops=8`.
- **`calibration/ct_20261024_145428.json`** (59 lines): `n_loops=9`, `a=1.028702900825992`, `b=-0.060682836834270226`, `dated=2026-10-24T14:54:28+03:00`, six clamp cross-check points at kktc_time 14:51:01–14:54:xx with `pzem_a`, `clamp_a`, `V`, `P`, `PF`, `i_age_ms`.
- **`data/24102026#1/calibration_used.json`** (276 lines): history entry 1 (old, N=8) refused: `"no PZEM unit label — calibration predates D-116 and belongs to the old (burned-out) unit"`; history entry 2 (new, N=9) `applied_from=2026-10-24T14:35:29+03:00`.
- **`app/corrections.py`** lines 1–9, 121–129: `I_true = a·(I_pzem/N_loops) + b`, `P_true = a·(P_pzem/N_loops)`, applied on PC only, never on Arduino, never twice; `b` not applied to P.
- **`app/config.py`** line 465: `DEFAULT_N_LOOPS = 8` (default only; overridden by applied calibration).

**Verdict: VERIFIED.** CT loop changed 8→9 on 24 Oct with a new PZEM unit; old N=8 calibration refused under D-116; new N=9 calibration applied same day before testing.

---

## 3. Firmware builds and sampling rates

**Primary proof:**

- **Commit `b0084f2`** (2026-10-24 02:37:24): "D-147/D-148: firmware watchdog + heartbeat, non-negative ages, non-blocking PZEM, 100 Hz vib grid, mic removed." Touches `app/main.py`, `app/relay_control.py`, `firmware/tpqi_rig/tpqi_rig.ino`, `pyproject.toml`, `scripts/hardware_smoke_test.py`, `tests/test_d116_rig_readiness.py`. Commit message: "Verified on the rig: watchdog trips at 5.1 s, vib 99 Hz, PZEM ages <= 0.4 s."
- **Commit `d8cabc1`** (2026-10-24 03:29:39): PZEM-on-USB + time-merge (see §1).
- **Firmware `tpqi_rig.ino`** lines 67–68: `#define SLOW_INTERVAL_MS 200 // 5 Hz`; `#define VIB_INTERVAL_MS 10 // 100 Hz`. Lines 82–84: DLPF 44 Hz continuous / 94 Hz burst. Lines 257–258: `FIRMWARE_BUILD` 2026-10-24 D181; `FIRMWARE_CAPS` DLPF_CONTINUOUS=44Hz, DLPF_BURST=94Hz, FLOW=off, AGES=on, HEARTBEAT=5000ms, TAMB=removed.
- **Measured rates from raw data** (run_python, own code):
  - Slow stream `20261024.csv`: 56,042 rows over 18,852.7 s → **2.97 Hz effective**; V non-null 49,949 rows → **2.65 Hz** (below nominal 5 Hz because PZEM reads block/stagger).
  - Vibration `20261024_vib.csv`: 1,093,830 rows over 18,852.9 s → **58.02 Hz effective** (millis-based 194.78 Hz indicates timestamp clustering/quantization, not true 195 Hz sampling).
  - Dead axes: `ax1`, `ay1`, `az1` = 100% zeros (all 1,093,830 rows); `ax2`, `ay2`, `az2` live (~100% nonzero); 90 all-zero frozen rows.

**Verdict: VERIFIED (nominal), PARTIALLY VERIFIED (measured).** Firmware targets 5 Hz slow / 100 Hz vib; measured effective rates are 2.97 Hz slow / 58 Hz vib, and 3 of 6 accelerometer channels are dead.

---

## 4. 16 Sep PZEM failure → data gap → replacement 24 Oct

**Primary proof:**

- **Raw directory `raw/`**: last pre-gap file `20260912.csv` (15,065 rows, 14:07:51–15:40:24, all V/I non-null); next file `20261024.csv` (56,042 rows, 14:20:52–19:35:05). **No files dated 20260913–20261023.** Gap ≈ 41 days 22 h 40 m.
- **`calibration/ct_20261024_145428.json`**: dated 2026-10-24T14:54:28+03:00 (N=9 calibration created same day as replacement).
- **DEVIATIONS_LOG D-114** (tertiary pointer): PZEM ground-fault killed the meter on 2026-09-16.
- **DEVIATIONS_LOG D-116** (tertiary pointer, 2026-10-23): "New PZEM-004T-100A arrives 2026-10-24, replacing the unit killed on 2026-09-16. The only calibration on disk (`ct_20260725_1646.json`) belongs to the dead unit." Introduces per-unit calibration gate with `unit_label`, `pzem_a_is_raw`, `clamp_position`, `refusal_reason()`.
- **DEVIATIONS_LOG D-167** (tertiary pointer): PZEM Mega Serial1 → PC USB.

**Verdict: VERIFIED (data gap and replacement date), PARTIALLY VERIFIED (exact 16 Sep failure time only in tertiary log).**

---

## Summary table

| Change | Date | Primary proof | Status |
|---|---|---|---|
| PZEM Serial1 → own USB cable | 24 Oct 2026 | commit d8cabc1; pzem_usb.py docstring; raw age columns | VERIFIED |
| CT loop 8 → 9 turns | 24 Oct 2026 | ct_20260725_1646.json (N=8); ct_20261024_145428.json (N=9); calibration_used.json (refused/applied) | VERIFIED |
| Firmware D-147/148 + D-156/157 | 24 Oct 2026 | commits b0084f2, d8cabc1; firmware FIRMWARE_BUILD/CAPS | VERIFIED |
| Sampling rates 5 Hz / 100 Hz | 24 Oct 2026 | firmware lines 67–68; measured 2.97 Hz / 58 Hz effective from raw | VERIFIED (nominal) / PARTIALLY (measured) |
| PZEM ground-fault + gap | 16 Sep → 24 Oct 2026 | raw/ gap (no files 0913–1023); ct_20261024_145428.json dated 24 Oct | VERIFIED (gap) / PARTIALLY (failure time) |

---

## Evidence register

- **E035** — PZEM Serial1→USB move (pzem_usb.py, commit d8cabc1, raw/20261024.csv age columns)
- **E036** — CT loop 8→9 + calibration files (ct_20260725_1646.json, ct_20261024_145428.json, calibration_used.json, corrections.py)
- **E037** — Firmware builds + sampling rates (commits b0084f2/d8cabc1, firmware lines 67–68/257–258, run_python rate computation)
- **E038** — 16 Sep failure + data gap + replacement (raw/ directory gap, ct_20261024_145428.json dated 24 Oct)
