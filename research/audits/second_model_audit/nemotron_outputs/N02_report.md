# N02 — Firmware acquisition audit (Capstone TPQI rig)

**Scope:** `tpqi_bench/firmware/tpqi_rig/tpqi_rig.ino` (776 lines, single `.ino`).  
**Method:** read the source directly; re-derive timing from the raw vibration CSV (`~/Desktop/TPQI_Data/raw/20261024_vib.csv`) with my own Python (never importing project modules). No energised work.

---

## 1. MPU6050 range, DLPF (register 0x1A) and real sample rate

| Item | What the firmware says | What I verified independently |
|---|---|---|
| Full-scale range | Divisor `16384.0` in `print_g()` (line 590) → **±2 g** (default, 16384 LSB/g). No explicit `ACCEL_CONFIG` (0x1B) write found in the file (grep for `0x1B`/`0x1C`/`ACCEL_CONFIG` = none). Relies on power-on default. | Confirmed ±2 g from the divisor. Range is **not explicitly configured** — a clone/part that powers up differently would silently change scale. |
| DLPF (0x1A) | `#define MPU_DLPF_CONTINUOUS 3 // 44 Hz bandwidth` (line 86); `mpuMount.setDLPFMode(MPU_DLPF_CONTINUOUS)` (line 318). DLPF=3 = 44 Hz bandwidth per MPU-6000 register map. | Confirmed in source. 44 Hz low-pass is **above Nyquist** (see below), so it does not prevent aliasing. |
| Nominal stream rate | `#define VIB_INTERVAL_MS 10 // 100 Hz` (line 68); header line 8: `V,... @ ~100 Hz`. | **Measured from raw timestamps:** largest clean segment = 3941.3 s, 389 241 rows → **fs = 98.76 Hz** (my own computation). Median active-segment rate = 98.94 Hz; active segments span 81.8–273.7 Hz (bursts/gaps). Overall including gaps = 58.0 Hz. |

**Verdict N02-F01 (CONFIRMED-DEFECT, major):** The stream is not a stable 100 Hz. Reports must state the measured rate (~98.8 Hz) and Nyquist (49.4 Hz), not "100 Hz / 50 Hz".

---

## 2. Does the 100 Hz magnetic line reach the sampler, and what does it alias to?

**Yes — and it aliases into the measurement band.**

- Real `fs = 98.76 Hz` → Nyquist = **49.38 Hz**. A 100 Hz signal is above Nyquist, so it aliases.
- Alias formula: `f_alias = |f_signal − round(f_signal/fs)·fs| = |100 − 1·98.76| = **1.24 Hz**`.
- DLPF=3 (44 Hz, 1st-order estimate) gives only `1/sqrt(1+(100/44)^2) = 0.403` → **−7.9 dB** at 100 Hz. The 100 Hz line is NOT removed before sampling.
- **Welch spectrum of `az2` on the largest clean segment:** dominant peak at **1.222 Hz** (power 1.59e-1), with sidebands at 1.203–1.248 Hz — exactly matching the predicted 1.24 Hz alias. No peak near 50 Hz (Nyquist) that would represent a correctly sampled 100 Hz line.

**Verdict N02-F02 (CONFIRMED-DEFECT, critical):** Any "folded-100 Hz" interpretation of the vibration spectrum is invalid. The 100 Hz magnetic line aliases to ~1.24 Hz and contaminates the low-frequency band (where the 1.2 Hz peak sits). The DLPF 44 Hz setting is insufficient as an anti-alias filter (it must be well below Nyquist ~49 Hz, and ideally the sample rate must exceed 2× the highest frequency of interest).

---

## 3. MAX6675 reads and NaN handling

- Custom frame-validated read `tc_word()` (lines 460–465): accepts a frame only if fixed bits (D15 dummy=0, D1 device ID=0, D2 open-TC=0) are correct **and** two back-to-back reads agree; otherwise **NaN**.
- Reads at most every 250 ms (datasheet conversion 0.17–0.22 s); range check 0–1023.75 °C, else NaN (D-157, ~line 710).
- Transition-only fail/recover markers (~lines 724–727).
- `AUDIT-FIX #1` (lines 691–698): explicitly rejects substituting 0 °C or 25 °C ambient for failed reads; NaN is emitted so the app can distinguish "probe unplugged" from a real value.

**Verdict N02-F04 (SUPPORTED, major):** The NaN logic is sound on paper. Cannot verify actual thermocouple fault behaviour without energised work (prohibited). Downstream handling of NaN in `validator.py` is task N03.

---

## 4. PZEM-004T v3

- On `Serial1` (RX1 pin 19, TX1 pin 18), 9600 baud (lines 47–48, 242). PZEM-004T v3 with 100 A CT (line 14).
- Raw ModBus read (line 116: "library returns NaN reliably; raw works"). Scaling on Arduino:
  - `V = (r & 0xFFFF) * 0.1` (line 195)
  - `I = r * 0.001` (line 196)
  - `P = r * 0.1` (line 197) — **active power is a single PZEM register × 0.1**, not computed by the rig from V×I×PF
  - `HZ = (r & 0xFFFF) * 0.1` (line 198)
  - `PF = (r & 0xFFFF) * 0.01` (line 199)
- Non-blocking state machine with retries (up to 3) and per-field last-success timestamps (D-112/D-147).

**Verdict N02-F05 (SUPPORTED, major):** Active power traceability rests on the PZEM's internal computation; the rig does not independently recompute P from V/I/PF. This limits independent validation of reported power (relevant to N06 question 4).

---

## 5. Watchdog M0

- Lines 602–605: if the SSR is ON and the PC has been silent for `HOST_TIMEOUT_MS = 5000 ms` (line 234), the firmware opens the SSR and prints `# WATCHDOG M0 host silent`. Refreshed by any PC line including the ~1 Hz heartbeat "H".
- **There is no AVR hardware watchdog** (`wdt_enable`/`wdt_reset`): grep for `wdt`/`WDT` found nothing. It is a **software host-silence trip (5 s)**, not a CPU watchdog.

**Verdict N02-F06 (CONFIRMED-DEFECT, major):** Relabel "watchdog M0" as "host-silence software trip (5 s)". It does **not** protect against SSR fail-short, inductive load/inrush, temperature trip, or sweep trips. See task N08.

---

## 6. Units

- Header line 10: "No units are converted on the Arduino — raw values only." This is **partially misleading**: the PZEM register scalings (×0.1 V, ×0.001 A, ×0.1 W, ×0.01 PF) *are* raw-count→engineering-unit conversions performed on the Arduino. What is true: no RMS, no ÷N CT-loop correction, no clamp calibration on the Arduino — those happen on the PC (task N03). Dead fields per the handoff: RPM, TAMB, SOUND, FLOW, V_INA, I_INA (note: the code does compute RPM from hall pulses at line 689, so "dead" status should be confirmed against the actual emitted stream).

---

## Summary of findings

| Fid | Severity | Verdict | Core issue |
|---|---|---|---|
| N02-F01 | major | CONFIRMED-DEFECT | Stream is ~98.8 Hz, not 100 Hz; Nyquist 49.4 Hz |
| N02-F02 | critical | CONFIRMED-DEFECT | 100 Hz line aliases to ~1.24 Hz; spectrum peak at 1.222 Hz confirms; DLPF 44 Hz insufficient |
| N02-F03 | major | CONFIRMED-DEFECT | ±2 g range not explicitly configured; DLPF=3=44 Hz above Nyquist |
| N02-F04 | major | SUPPORTED | MAX6675 NaN/frame logic sound on paper |
| N02-F05 | major | SUPPORTED | PZEM raw Modbus + scalings; P from PZEM internal register only |
| N02-F06 | major | CONFIRMED-DEFECT | "Watchdog M0" is a 5 s host-silence software trip, no hardware watchdog |

**Key engineering consequence:** The vibration analysis (folded-100 Hz interpretation, 1x mechanical vs 100 Hz magnetic separation) reported elsewhere is not supportable from this acquisition chain because the 100 Hz line aliases to ~1.24 Hz, right in the band used for low-frequency interpretation.
