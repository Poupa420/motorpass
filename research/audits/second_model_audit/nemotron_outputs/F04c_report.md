# F04c Report — Equation Register: Vibration, Signal Processing, Speed/Slip, Aliasing, Frequency Resolution

**Task:** F04c — phase 1, mode AB  
**Auditor:** Nemotron (independent)  
**Method:** Independent Python (`run_python`), no project modules imported for verification. Raw data: `~/Desktop/TPQI_Data/raw/20261024_vib.csv` (1,093,830 rows). Code read: `app/vibration_metrics.py`, `app/fft_vibration.py`, `app/coastdown.py`, `app/equation_register.py` (vibration sections EQ-15/16/25–28/47).

---

## 1. Independent re-analysis of the raw vibration stream

### 1.1 Sampling rate — not the nominal 100 Hz

The firmware claims a nominal 10 ms interval (100 Hz). The raw file contradicts this:

- `kktc_time` (PC receive timestamp): 1,093,830 rows over 18.85 s, but **714,564 of 1,093,829 intervals have dt = 0** (duplicate timestamps). Median 3 rows per timestamp, max 43.
- `millis` (Arduino): 5 reset points (big negative jumps). Within segments, median dt = 17 ms → **effective fs ≈ 58.8 Hz** from unique millis; segment-wise fs_eff = 93.8–98.8 Hz.
- The true sample interval is neither uniform nor verifiably 10 ms.

**Result:** Effective fs is 58.8–98.8 Hz; Nyquist is 29.4–49.4 Hz — not 50 Hz.

### 1.2 Spectral content — energy is below 5 Hz, not at shaft frequency

Independent FFT on the longest clean segment (seg 4, fs ≈ 98.8 Hz, Nyquist ≈ 49.4 Hz, n ≈ 198,000):

- Dominant peaks at **1.22 Hz and 2.44 Hz** — not at the 1× shaft frequency (~47 Hz at 2800 rpm).
- ~99% of total power is below 5 Hz.
- The 1× shaft frequency (~47 Hz) lies at 94–99% of Nyquist, where DFT amplitude and phase are unreliable and any content above Nyquist aliases down.

### 1.3 RMS acceleration — gravity-contaminated, single axis

- `ax1/ay1/az1` are all exactly 0 (dead MPU); only one physical axis (`az2`, approximately vertical) carries signal.
- `az2` shows min = −1.0113 g, max = 1.0185 g — a ~1 g gravity offset plus vibration.
- De-meaned broadband RMS (seg 4): ax2 = 0.0248 g, ay2 = 0.0204 g, az2 = 0.0559 g.
- These values mix gravity and vibration and are not comparable to ISO 20816 velocity severity.

### 1.4 Aliasing

With fs ≈ 98.8 Hz, f_Nyquist ≈ 49.4 Hz. The DLPF=44 Hz setting (post-D-84 firmware) cuts off *below* the shaft frequency (~47 Hz), so the shaft component itself is attenuated. Any vibration above 49.4 Hz (2× shaft at ~94 Hz, bearing defect frequencies in the kHz range) aliases into the 0–49.4 Hz band.

---

## 2. Equation-by-equation verdicts

| ID | Name | Verdict | Key condition |
|---|---|---|---|
| EQ-15 | FFT (Hann-windowed real FFT) | CORRECT WITH CONDITIONS | fs must be known and > 2·f_max; raw stream fs is 58.8–98.8 Hz, not 100 Hz |
| EQ-16 | Bearing fault frequencies (kinematic) | CORRECT WITH CONDITIONS (not defensible on this rig) | Requires kHz sampling; code's own scope statement rules it out |
| EQ-25 | Broadband RMS (DC-removed) | CORRECT WITH CONDITIONS | az2 carries ~1 g gravity; only one axis live; not ISO 20816 comparable |
| EQ-26/27 | Band RMS (0.5–5 Hz, 5–20 Hz) | CORRECT WITH CONDITIONS | Requires fs > 2·hi_hz; marginally met; 1× shaft at Nyquist edge |
| EQ-28 | Velocity RMS from acceleration | INCORRECT (as general formula) | Approximation valid only near 50 Hz; shaft is ~47 Hz → ~6% bias |
| EQ-47 | Coast-down time (rank-only) | CORRECT WITH CONDITIONS | WINDOW_S and COAST_FLOOR_MULT unsourced; inertia unknown; envelope aliased near 47 Hz |
| Speed/slip | s = (n_sync − n)/n_sync | IMPOSSIBLE TO ESTABLISH | RPM meter died; no tachometer; no speed measurement exists |

---

## 3. Findings

| ID | Severity | Verdict | Summary |
|---|---|---|---|
| F04c-VIB01 | critical | CONTRADICTED | Nominal 100 Hz sampling not achieved/verifiable; effective fs 58.8–98.8 Hz; Nyquist 29.4–49.4 Hz |
| F04c-VIB02 | critical | CONTRADICTED | 1× shaft (~47 Hz) at Nyquist edge; band shares and bearing-fault matches not defensible |
| F04c-VIB03 | major | CONTRADICTED | Broadband RMS mixes gravity (~1 g on az2) with vibration; only one physical axis live; not ISO 20816 comparable |

---

## 4. Evidence

- **E066** — Vibration stream effective sampling rate and spectral content independently derived from `~/Desktop/TPQI_Data/raw/20261024_vib.csv` (1,093,830 rows). Effective fs 58.8–98.8 Hz (not nominal 100 Hz); Nyquist 29.4–49.4 Hz; 1× shaft (~47 Hz) at Nyquist edge; FFT dominant peaks at 1.22/2.44 Hz; ~99% of power below 5 Hz; ax1/ay1/az1 all exactly 0; az2 shows ±1 g gravity offset; broadband RMS per axis: ax2=0.0248 g, ay2=0.0204 g, az2=0.0559 g (de-meaned).

---

## 5. Overall conclusion

The vibration equations are mathematically correct as standalone formulas, but **their application to this rig is invalid or severely limited**: the sampling rate is not the nominal 100 Hz, the 1× shaft frequency sits at the Nyquist edge, bearing-fault detection requires kHz sampling the rig does not have, and the broadband RMS is gravity-contaminated on a single axis. All frequency-domain vibration claims (bands, FFT peaks, bearing matches, coast-down) must be downgraded to indicative/rank-only, and the 1× shaft frequency cannot be reliably measured.
