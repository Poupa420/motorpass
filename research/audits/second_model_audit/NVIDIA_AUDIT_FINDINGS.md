# NVIDIA audit findings

Each finding is logged by Nemotron with evidence, then checked by Claude (CONFIRMED / REJECTED with evidence).
Until a Nemotron session has run, this file has no Nemotron findings.

### N09-F01 · Final-day run sheet / equipment rating · critical · CONFIRMED-DEFECT
- **Claim / object:** The variac (shop variac, 0–300 V AC, ≥ 2 A) can be used for the no-load voltage sweep on all three motors.
- **Evidence (paths, lines, values):** Capstone_Shopping_List.html:138 lists "Variac (Tek fazlı ayarlı trafo, 0–300 V AC, ≥ 2 A)" as REPORT-CRITICAL. Nameplates: #1 GAMAK 1.5 kW 230 V 10 A; #2 UNKNOWN 1.5 kW 230 V 10 A; #3 KAILSEN 0.74 kW 230 V 4.6 A (~/Desktop/TPQI_Data/data/24102026#1-3/nameplate.json). At 230 V, ≥2 A ≈ ≥460 VA, far below the 10 A nameplate of motors #1/#2 (2300 VA).
- **Independent check:** P = V·I: 230 V × 10 A = 2300 VA required at nameplate; variac rated ≥2 A = ≥460 VA. Variac cannot deliver nameplate current for #1/#2. Also a variac is an autotransformer → no galvanic isolation between mains and output.
- **Proposed correction:** Mark variac sweep SAFETY-NO-GO UNTIL VERIFIED: confirm variac model, current rating, and isolation; restrict sweep to voltage below variac current rating and below nameplate current; never run #1/#2 near nameplate current on the variac.
- *logged 2026-12-12T15:06:09-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### N09-F02 · Final-day run sheet / measurement traceability · major · CONFIRMED-DEFECT
- **Claim / object:** Clamp meter and insulation tester are specified well enough for the recording sheets (capacitor µF check, insulation test).
- **Evidence (paths, lines, values):** Recording sheets Sheet B line 17: "capacitor label µF / clamp-measured µF" — no clamp model/accuracy given. Capstone_Shopping_List.html:143: "Capacitance meter / clamp meter with nF mode ... Already on site" — no model/accuracy. Project map: insulation tester recorded as "Meco-G, 1000 V". Master Plan v2 line 35: "Insulation R + PI | 500 V megger loan (report) | optional | If available" — contradicts 1000 V and says optional/if available.
- **Independent check:** No clamp meter make/model/accuracy class anywhere in the app, config, or reports. CT calibration (ct_20261024_145428.json) uses the clamp as reference with n=4 points, clamp ages 9–191 ms, PF 0.21–0.32, V 178–229 V — clamp itself unverified. Insulation voltage conflict: 1000 V (project map) vs 500 V (Master Plan) vs appropriate for 230 V motor with capacitors/electronics.
- **Proposed correction:** Record clamp meter make/model/accuracy class and insulation tester make/model/test voltage before use. Capacitor check must discharge first with a specified method (resistor, not screwdriver). Insulation test only with capacitors/electronics disconnected; verify voltage rating.
- *logged 2026-12-12T15:06:09-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### N09-F03 · Final-day run sheet / kettle test scope · major · CONFIRMED-DEFECT
- **Claim / object:** The kettle cut-off test (1.0 A nameplate kettle, ~1 s run then red SAFETY TRIP) proves the hardware cut-off for motor testing.
- **Evidence (paths, lines, values):** Run sheet task 2: "Hardware cut-off test ... kettle test with a 1.0 A nameplate ... FAIL → no motor tests today". Recording sheet Sheet A line 15: "Kettle cut-off test: kettle ran ~1 s, then a red SAFETY TRIP yes/no". safety_trip.py: thresholds I > I_N on OVER_I_FRAMES after INRUSH_BLANK_S; firmware watchdog 5 s host-silence (D-147).
- **Independent check:** A 1 A resistive kettle test validates only the SSR software trip path at ~1 A resistive load. It cannot validate: SSR fail-short (welded contacts), inductive motor inrush, temperature trip, sweep voltage/current trips, or response time under motor load. Firmware watchdog is the backstop, not the kettle test.
- **Proposed correction:** Relabel kettle test as "SSR software trip path proof at 1 A resistive only". Add explicit scope limits: does not test SSR fail-short, inductive inrush, thermal trip, sweep trips, or response time. Motor tests require separate inductive-load validation or a documented residual-risk acceptance.
- *logged 2026-12-12T15:06:09-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### N06-F01 · PDF report — page 3 blank · major · CONFIRMED-DEFECT
- **Claim / object:** Page 3 'Data inventory and quality' is blank in single-motor reports.
- **Evidence (paths, lines, values):** pdf.py lines 258-261: section 2 renders only a heading when inventory_rows is None; single-motor reports pass no inventory_rows, so page 3 is empty. Confirmed visually: fleet report p.3 has table+Figure Q; each single-motor report p.3 is blank.
- **Independent check:** Read pdf.py build logic; rendered page 3 images of all four PDFs.
- **Proposed correction:** Populate single-motor page 3 with that motor's per-file inventory rows (from DATA_INVENTORY.csv filtered to the motor) or remove the blank page / merge section 2 into section 1.
- *logged 2026-12-12T15:16:50-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### N06-F02 · PDF report — figure numbering · minor · CONFIRMED-DEFECT
- **Claim / object:** Figure numbers skip (F2, F3, F8 absent; present F1, F4, F5, F6, F7, F9, Q).
- **Evidence (paths, lines, values):** figures directory listing: F1_vi_steps_1, F4_run_to_run*, F5_repeatability, F6_vib_envelope*, F7_vib_spectrum*, F9_temperatures*, Q_quality_timeline. No F2/F3/F8 files. figures.py lines 3-4 list rejected graphs but do not explain the skipped numbers; report text never defines F2/F3/F8.
- **Independent check:** Listed figures dir; searched pdf.py/figures.py for F2/F3/F8 — none defined.
- **Proposed correction:** Renumber figures sequentially (F1..F7) or explicitly state reserved/omitted numbers and why; do not leave unexplained gaps.
- *logged 2026-12-12T15:16:50-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### N06-F03 · PDF report — ± values meaning · major · CONFIRMED-DEFECT
- **Claim / object:** The ± values are run-to-run spread (SD between same-day runs, k=1), NOT measurement uncertainty.
- **Evidence (paths, lines, values):** Report section 1 (all PDFs): "The ± figure is the standard deviation between runs on the same day (k = 1)." features.json method fields repeat "u = SD between runs (same day only)". This is repeatability/spread, not instrument uncertainty; it omits PZEM/CT/clamp/thermocouple error.
- **Independent check:** Read report text and features.json method strings; confirmed ± is intra-day SD only.
- **Proposed correction:** Relabel ± as "run-to-run SD (same day, k=1), repeatability only — not measurement uncertainty"; add a separate instrument-uncertainty note or state uncertainty is not quantified.
- *logged 2026-12-12T15:16:50-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### N06-F04 · PDF report — current calibration vs active power · major · CONFIRMED-DEFECT
- **Claim / object:** Current calibration (CT gain vs clamp meter) does NOT validate active power.
- **Evidence (paths, lines, values):** calibration ct_20261024_155437.json: only n_loops=9, gain a=1.0195, b=0, derived from clamp_A vs pzem_a/9 comparisons (current only). Active power P = V×I×PF additionally needs voltage accuracy and PF; neither is calibrated here. Two calibrations exist (14:54:28 a=1.0287 b=-0.0607; 15:54:28 a=1.0195 b=0) and the session log shows the first was REFUSED then swapped mid-day — traceability unclear which applies to which motor.
- **Independent check:** Read both calibration JSONs and session_log.txt lines 4-5, 33.
- **Proposed correction:** State calibration validates current scaling only; active power uncertainty is unquantified; document which calibration file applies to each motor and why two were used in one day.
- *logged 2026-12-12T15:16:50-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### N06-F05 · PDF report — PF resolution · major · CONFIRMED-DEFECT
- **Claim / object:** PF resolution (0.01) is not represented and is coarser than the reported ± u.
- **Evidence (paths, lines, values):** Raw PZEM PF unique values are quantized in 0.01 steps (0.19, 0.20, 0.21, ... 42 unique values). Reported PF u for motor #1 = 0.0052, which is BELOW the 0.01 instrument resolution — not representable. Report never states PF resolution.
- **Independent check:** Computed unique PF values from raw/20261024_pzem.csv; min positive diff = 0.01; compared to features.json u=0.0052.
- **Proposed correction:** State PZEM PF resolution = 0.01; round reported PF u to at least the resolution; do not report sub-resolution uncertainty.
- *logged 2026-12-12T15:16:50-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### N06-F06 · PDF report — insulation resistance · major · CONFIRMED-DEFECT
- **Claim / object:** IR should be reported as '>= 2000 MOhm' (meter over-range), not '2000 MOhm'.
- **Evidence (paths, lines, values):** session_log.txt lines 7-8: "R@1min = 2000.00 MΩ" then "Both R@1min and R@10min at meter over-range (≥ 2000 MΩ)". The true value is at/above the meter ceiling; reporting exactly 2000 understates it.
- **Independent check:** Read session_log.txt; analysis.py line 285 reports ir_1min_mohm with note 'at or above meter range' but the PDF table shows '2000' without the over-range qualifier.
- **Proposed correction:** Report IR as "≥ 2000 MΩ (meter over-range)" everywhere; do not imply the value is exactly 2000.
- *logged 2026-12-12T15:16:50-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### N06-F07 · PDF report — folded 100 Hz vibration · critical · CONFIRMED-DEFECT
- **Claim / object:** The folded-100 Hz interpretation is NOT supportable from the recorded data.
- **Evidence (paths, lines, values):** Raw vib timestamps show effective sampling ≈ 25.6 Hz (unique timestamps, median dt 39 ms), NOT 100 Hz. A 100 Hz signal sampled at 25.6 Hz aliases to |100 − 4×25.6| ≈ 2.4 Hz or 23.2 Hz, not the reported 1.42 Hz. If sampled at 100 Hz, 100 Hz → 0 Hz (DC). The firmware DLPF fix (44 Hz BW, ino lines 80-87) would attenuate 100 Hz before sampling. The report's 'folded 100 Hz line (1.42 Hz)' (features.json vib_em_share method) cannot be derived from the data as recorded.
- **Independent check:** Computed effective sample rate from raw/20261024_vib.csv unique timestamps = 25.64 Hz; alias math shows 1.42 Hz is inconsistent with a 100 Hz line.
- **Proposed correction:** Withdraw the 'folded 100 Hz' claim; report the observed low-frequency vibration peak without assigning it to the 100 Hz electrical line unless sampling/DLPF are proven.
- *logged 2026-12-12T15:16:50-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### N06-F08 · PDF report — saturation claim · major · CONFIRMED-DEFECT
- **Claim / object:** n=4.94 supports only a nonlinear V-I, not 'saturation'.
- **Evidence (paths, lines, values):** features.json sat_exponent = 4.9372 ± 0.0852 (motor #1 only; #2/#3 have no variac steps). My independent fit of steady plateaus gives n≈3.50; all running points give n≈4.48. The value depends heavily on which points are included (variac plateaus vs steady runs) and is distorted at low voltage by current near the CT/clamp noise floor. A high exponent indicates strong nonlinearity; 'saturation' (magnetic) is a specific mechanism not established here.
- **Independent check:** Fit log I vs log V on plateau medians (n=3.50) and all running points (n=4.48) from raw PZEM; compared to report's 4.94.
- **Proposed correction:** Relabel as 'nonlinear V-I exponent (empirical)'; remove 'saturation' claim; report sensitivity to point selection and low-voltage noise.
- *logged 2026-12-12T15:16:50-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### N06-F09 · PDF report — insulation test voltage · major · CONFIRMED-DEFECT
- **Claim / object:** 1000 V DC IR on 230 V motors is not justified; capacitor disconnect not stated.
- **Evidence (paths, lines, values):** session_log.txt line 7: PI at 1000 V (implied by 'megger 1000 V' context). For ≤1 kV motors, IEC 60034/IEEE 43 typically specify 500 V DC, not 1000 V. A 40 µF run capacitor is present (nameplate run_cap_uf=40); applying 1000 V DC to it is hazardous and the report never states capacitors/electronics were disconnected.
- **Independent check:** Read nameplate.json (run_cap 40 µF) and session_log.txt; compared to standard practice (500 V for ≤1 kV).
- **Proposed correction:** Justify test voltage per applicable standard (500 V typical for 230 V class), explicitly confirm capacitor/electronics disconnected and discharged before testing, or retest at the correct voltage.
- *logged 2026-12-12T15:16:50-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### N06-F10 · PDF report — ±3 V comparison gate · major · CONFIRMED-DEFECT
- **Claim / object:** The ±3 V grouping gate is an internal choice, not a justified metrological criterion.
- **Evidence (paths, lines, values):** Report section 1: 'median over steady runs at the same supply voltage (within 3 V)'. analysis.py SAME_V_TOL groups runs within 3 V (~1.3% of 230 V). No standard or uncertainty basis is cited; it is an internal operational choice presented as a validity condition.
- **Independent check:** Read report text and analysis.py grouping logic; no external source cited for 3 V.
- **Proposed correction:** Label ±3 V as an internal grouping tolerance (not a standard); state its effect on the reported values or test sensitivity to a tighter/looser band.
- *logged 2026-12-12T15:16:50-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### N06-F11 · PDF report — traceability · major · CONFIRMED-DEFECT
- **Claim / object:** Not every graph/number traces cleanly to raw data with quantified uncertainty.
- **Evidence (paths, lines, values):** Most electrical values trace to raw PZEM via features.json (median of N steady runs). But vib_em_share uses an 'audit method' not the firmware method; sat_exponent mixes variac plateaus and steady runs; IR is reported as exactly 2000 (should be ≥2000); PF u is sub-resolution; the ±3 V gate and 'steady' definition are internal. Calibration applicability per motor is unclear (two calibrations used same day).
- **Independent check:** Cross-checked features.json methods against raw PZEM and calibration files; identified the above non-traceable or weakly-traceable items.
- **Proposed correction:** Add a traceability column to the data table naming the raw file and calibration for each number; quantify or bound uncertainty for vibration, exponent, and IR; resolve which calibration applies to which motor.
- *logged 2026-12-12T15:16:50-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### N02-F01 · firmware / vibration sampling · major · CONFIRMED-DEFECT
- **Claim / object:** Firmware header claims the V vibration stream runs at ~100 Hz.
- **Evidence (paths, lines, values):** tpqi_rig.ino lines 67-68: #define VIB_INTERVAL_MS 10 // 100 Hz; header line 8: V,... @ ~100 Hz. Measured from raw/20261024_vib.csv kktc_time timestamps: largest clean segment 3941.3 s, 389241 rows → fs = 98.76 Hz (my own computation, run_python). Median active-segment rate 98.94 Hz; range 81.8–273.7 Hz across segments.
- **Independent check:** Recomputed from raw CSV timestamps (not from firmware comments): mean inter-arrival over the 3941 s segment = 1/98.76 s. Confirmed ≠ 100 Hz.
- **Proposed correction:** State the measured rate (~98.8 Hz, not exactly 100 Hz) and Nyquist (49.4 Hz) in all reports; do not claim a 100 Hz stream or 50 Hz Nyquist.
- *logged 2026-12-12T15:20:25-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### N02-F02 · firmware / vibration aliasing · critical · CONFIRMED-DEFECT
- **Claim / object:** The 100 Hz magnetic line reaches the sampler and is correctly interpreted (folded-100 Hz analysis).
- **Evidence (paths, lines, values):** Real fs = 98.76 Hz → Nyquist = 49.38 Hz. A 100 Hz signal aliases to |100 − round(100/98.76)·98.76| = |100 − 98.76| = 1.24 Hz (computed from raw timestamps). Welch spectrum of az2 on the largest clean segment shows dominant peak at 1.222 Hz (power 1.59e-1), exactly matching the alias prediction. DLPF=3 (44 Hz bandwidth, register 0x1A value 3) gives only −7.9 dB attenuation at 100 Hz (1st-order estimate), so the 100 Hz line is NOT removed before sampling.
- **Independent check:** My own Welch spectrum from raw/20261024_vib.csv az2; alias formula applied to measured fs. Peak at 1.222 Hz matches predicted 1.24 Hz alias.
- **Proposed correction:** Retract any 'folded-100 Hz' interpretation; the 100 Hz line aliases to ~1.24 Hz and contaminates the low-frequency band. The DLPF 44 Hz setting does not prevent aliasing (anti-alias filter must be well below Nyquist ~49 Hz).
- *logged 2026-12-12T15:20:31-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### N02-F03 · firmware / MPU6050 range & DLPF · major · CONFIRMED-DEFECT
- **Claim / object:** MPU6050 full-scale range and DLPF bandwidth are configured and documented.
- **Evidence (paths, lines, values):** tpqi_rig.ino line 590: print_g divides by 16384.0 → ±2 g full scale (default, 16384 LSB/g). Line 86: #define MPU_DLPF_CONTINUOUS 3 // 44 Hz bandwidth; line 318: mpuMount.setDLPFMode(MPU_DLPF_CONTINUOUS). No explicit ACCEL_CONFIG full-scale register write found (search for 0x1B/0x1C/ACCEL_CONFIG returned none) → relies on power-on default ±2 g. DLPF=3 = 44 Hz bandwidth per MPU-6000 register map (0x1A = 3).
- **Independent check:** Confirmed divisor 16384 = ±2 g. No full-scale range override in the .ino (grep for ACCEL_CONFIG/0x1B/0x1C found nothing).
- **Proposed correction:** Document ±2 g range explicitly (write ACCEL_CONFIG) and note DLPF=3 = 44 Hz; the 44 Hz LPF is above Nyquist (49.4 Hz) so it does not prevent aliasing of the 100 Hz line.
- *logged 2026-12-12T15:20:36-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### N02-F04 · firmware / MAX6675 temperature & NaN handling · major · SUPPORTED
- **Claim / object:** MAX6675 reads are validated and faults emitted as NaN (not substituted).
- **Evidence (paths, lines, values):** tpqi_rig.ino lines 460-465: custom tc_word with frame validation (fixed bits D15/D1/D2 must be right AND two back-to-back reads agree, else NaN). Lines 699-714: reads at most every 250 ms (datasheet conversion 0.17–0.22 s); range check 0–1023.75 °C, else NaN (D-157). Lines 724-727: transition-only fail/recover markers. Lines 691-698: AUDIT-FIX #1 explicitly rejects substituting 0/25 °C for faults.
- **Independent check:** Read the code directly; logic is sound on paper. Cannot verify actual TC fault behavior without energised work (prohibited).
- **Proposed correction:** None needed for the NaN logic itself; but confirm downstream validator.py treats NaN as missing (task N03).
- *logged 2026-12-12T15:20:40-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### N02-F05 · firmware / PZEM power meter · major · SUPPORTED
- **Claim / object:** PZEM-004T v3 is read over its own USB-TTL cable (Serial1, 9600 baud) with raw Modbus, fields scaled on Arduino (V×0.1, I×0.001, P×0.1, HZ×0.1, PF×0.01).
- **Evidence (paths, lines, values):** tpqi_rig.ino lines 47-48: PZEM on Serial1 (pins 19/18), 9600 baud. Lines 194-199: raw Modbus parse with scaling g_V=(r&0xFFFF)*0.1f, g_I=r*0.001f, g_P=r*0.1f, g_HZ=(r&0xFFFF)*0.1f, g_PF=(r&0xFFFF)*0.01f. Header line 14: PZEM-004T v3 (100A CT). Line 116: "raw MODBUS PZEM read (library returns NaN reliably; raw works)".
- **Independent check:** Read code directly; scaling factors are explicit. Active power P is read as a single register ×0.1 — no PC-side recomputation from V×I×PF, so active power traceability rests on the PZEM's own internal computation (not independently verified by this rig).
- **Proposed correction:** Document that active power comes from the PZEM's internal computation (single register), not computed by the rig from V/I/PF; this limits independent validation of P.
- *logged 2026-12-12T15:20:49-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### N02-F06 · firmware / watchdog M0 · major · CONFIRMED-DEFECT
- **Claim / object:** "Watchdog M0" protects against host silence by opening the SSR.
- **Evidence (paths, lines, values):** tpqi_rig.ino lines 602-605: if SSR is ON and PC silent > HOST_TIMEOUT_MS (5000 ms, line 234), firmware opens SSR and prints "# WATCHDOG M0 host silent". Refreshed by any PC line including heartbeat "H" (~1 Hz). There is NO AVR hardware watchdog (wdt_enable/wdt_reset) anywhere in the .ino (grep for wdt/WDT found nothing). It is a software host-silence trip, not a CPU watchdog.
- **Independent check:** Searched entire .ino for wdt/WDT — no matches. Confirmed it is host-silence only (5 s), does not cover SSR fail-short, inductive load, inrush, temperature trip, or sweep trips.
- **Proposed correction:** Relabel "watchdog M0" as "host-silence software trip (5 s)". It does not constitute a hardware watchdog and does not protect against SSR fail-short or motor-load faults.
- *logged 2026-12-12T15:20:53-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### N05-F01 · raw_data · major · CONFIRMED-DEFECT
- **Claim / object:** V-I exponent fit (e.g. n=4.94 reported as "saturation") is not supportable from the 24 Oct raw data because mains voltage varies only ±3 V (224.9–232.3 V for motor 1, 222.3–227.8 V for motor 2, 222.3–227.7 V for motor 3).
- **Evidence (paths, lines, values):** raw_operational.csv for each motor: V std = 0.32 V (M1), 0.11 V (M2), similar for M3. Log-log fit of I vs V yields ill-conditioned exponents: M1 n=23.69±0.98 (r²=0.56), M2 n=27.93±1.87 (r²=0.42), M3 n=-29.81±0.42 (r²=0.94, but driven by V-I anticorrelation). Confidence intervals are enormous relative to the exponent value.
- **Independent check:** Regressed log(I) vs log(V) on all running points (I>0.5 A) from raw_operational.csv for each motor; computed 95% CI via t-distribution. Also checked cycling data where V range is 221.6–229.5 V — still too narrow (exponent n=46.5±2.7 for M1).
- **Proposed correction:** Report that V-I is approximately linear over the measured narrow voltage band; no saturation exponent can be estimated. Do not claim n=4.94 as "saturation" without a multi-voltage sweep.
- *logged 2026-12-12T15:25:31-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### N05-F02 · raw_data · major · CONFIRMED-DEFECT
- **Claim / object:** PF resolution is 0.01 (PZEM register resolution), but the per-motor operational data shows only 3-4 discrete PF values per motor, and the report's ± PF values are run-to-run SD, not measurement uncertainty.
- **Evidence (paths, lines, values):** raw_operational.csv: M1 PF unique = [0.20, 0.21, 0.25, 0.28]; M2 = [0.31, 0.33, 0.34, 0.35]; M3 = [0.47, 0.51, 0.52]. PZEM raw has 43 unique PF values with min step 0.01. The per-motor PF values are quantized to 0.01 steps but only a few values appear.
- **Independent check:** Extracted unique PF values from raw_operational.csv for each motor and from raw/20261024_pzem.csv; computed min step size.
- **Proposed correction:** State PF resolution = 0.01 (PZEM register step). Report ± values as run-to-run spread (SD across cycles), not measurement uncertainty. Do not report sub-0.01 uncertainty.
- *logged 2026-12-12T15:25:35-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### N05-F03 · raw_data · major · CONFIRMED-DEFECT
- **Claim / object:** Input power repeatability within-day is poor: motor 1 P std = 9.5 W (CV 2.3%), motor 2 P std = 17.5 W (CV 2.7%), motor 3 P std = 8.7 W. At fixed voltage bins, P is constant (std=0) suggesting quantization, but across the run P varies by several percent.
- **Evidence (paths, lines, values):** raw_operational.csv: M1 P mean=417.3 W std=9.5 W; M2 P mean=645.0 W std=17.5 W; M3 P mean=226.1 W std=8.7 W. V-bin analysis shows P is exactly constant within narrow V bins (std=0.0), indicating the PZEM reports quantized P values.
- **Independent check:** Grouped running points by 5 V bins; computed P mean/std per bin. Computed overall P mean/std/CV for running points (I>0.5 A).
- **Proposed correction:** Report power repeatability as observed within-day SD (≈2-3% CV), not as a precise measurement. Note PZEM power quantization.
- *logged 2026-12-12T15:25:41-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### N05-F04 · raw_data · critical · CONFIRMED-DEFECT
- **Claim / object:** Motor 1 T_shaft sensor reads 481.25°C at t≈62 s (physically impossible for a 1.5 kW uncoupled motor; housing probes stay ≤37.5°C). This is a MAX6675/thermocouple fault or wiring fault, not a real temperature.
- **Evidence (paths, lines, values):** raw_operational.csv motor 1: T_shaft = 481.25 at rows 306-307, while T_fan=31.5°C, T_cable=35.75°C at same time. T_shaft max = 481.25°C overall; 12 NaN values elsewhere.
- **Independent check:** Filtered raw_operational.csv for T_shaft > 100°C; found exactly 2 rows at 481.25°C surrounded by physically plausible readings.
- **Proposed correction:** Flag T_shaft=481.25°C as sensor fault; store as null with reason. Do not use in any thermal analysis or loss budget.
- *logged 2026-12-12T15:25:45-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### N05-F05 · raw_data · major · CONFIRMED-DEFECT
- **Claim / object:** The 100 Hz magnetic vibration line aliases to 1.224 Hz at the measured sample rate of 98.76 Hz (Nyquist 49.38 Hz). The dominant spectral peak at 1.224 Hz is the alias, not a real low-frequency vibration.
- **Evidence (paths, lines, values):** raw/20261024_vib.csv segment 0: 389,241 rows over 3941.3 s → fs = 98.76 Hz. Welch spectrum of ax2 shows dominant peak at 1.224 Hz (power=0.0151). |100 - 98.76| = 1.24 Hz matches. ax1, ay1, az1 are all 0 (single MPU, not 3 thermocouples as claimed elsewhere).
- **Independent check:** Computed sample rate from contiguous vib segment timestamps; ran Welch PSD; identified peak at 1.224 Hz; verified alias formula |100 - fs| = 1.24 Hz.
- **Proposed correction:** Do not interpret the 1.22 Hz peak as mechanical 1x or a real structural mode. It is the aliased 100 Hz magnetic line. State effective sample rate 98.76 Hz, Nyquist 49.38 Hz, and that 100 Hz is above Nyquist.
- *logged 2026-12-12T15:25:50-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### N05-F06 · raw_data · major · CONFIRMED-DEFECT
- **Claim / object:** Motor 3 shows a strong negative V-I correlation (r=-0.973) — as voltage increases, current decreases. This is physically unusual for an induction motor and suggests a measurement or control artifact (e.g., variac interaction with the motor's non-linear input impedance, or PZEM/CT phase issues at low current).
- **Evidence (paths, lines, values):** raw_operational.csv motor 3: V vs I r=-0.973, V vs P r=-0.972. Sample data: at V=222.3, I=3.28 A, P=346 W; at V=226.6, I=1.93 A, P=222 W. Current drops by 41% while voltage rises by 1.9%.
- **Independent check:** Computed Pearson correlation between V and I for running points (I>0.5 A) on motor 3 operational data. Verified with first-difference correlation.
- **Proposed correction:** Investigate motor 3 V-I anticorrelation before accepting any power/efficiency derived values. Flag as measurement anomaly.
- *logged 2026-12-12T15:25:54-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F09-F01 · Variac rating unknown — SAFETY-NO-GO · critical · SAFETY-NO-GO
- **Claim / object:** The v2 run sheet plans to use the variac to set supply voltages (229/223/226 V) for motors #1-#3, but the variac's current rating is unknown (PROJECT_CONTEXT §3: only shopping-list "≥ 2 A" recorded). Motor #1 at 229 V draws ~8.9 A (verified from raw data) and reaches ~10.3 A at 235 V — near its 10 A nameplate. An undersized autotransformer can overheat and, having no galvanic isolation, can output above mains.
- **Evidence (paths, lines, values):** PROJECT_CONTEXT §3: variac rating not recorded, only "≥ 2 A" shopping-list requirement; autotransformer = no isolation, output can exceed mains. Raw data: motor #1 median I at 230 V = 8.95 A, at 235 V = 10.27 A (verified via run_python on 20261024.csv with calibration a=1.0287, b=-0.0607, N=9). v2 run sheet line 62: set variac to 24 Oct voltages; line 90: NO-GO until nameplate current ≥ 12 A read and photographed.
- **Independent check:** Recomputed motor #1 V-I from raw CSV: 230 V → 8.95 A median, 235 V → 10.27 A median. Confirmed the run sheet's claim that ~10 A is reached at ~235 V.
- **Proposed correction:** Do not use the variac with any motor until its nameplate current rating is read, photographed, and confirmed ≥ 12 A (to cover motor #1's ~10 A draw plus margin). If it cannot be read, the variac steps (task 8 sweep, tasks 6-8 voltage setting) are NO-GO.
- *logged 2026-12-12T15:32:45-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F09-F02 · TES-1600 insulation tester voltage/ranges — insulation test design · major · CONFIRMED-DEFECT
- **Claim / object:** The v2 run sheet proposes a 1000 V insulation test (step 6) but PROJECT_CONTEXT §3 records the tester as "TES-1600" with test voltages 250/500/1000 V. On the 500 V range the top is 200 MΩ; on 1000 V it reads 0–2000 MΩ. Motor #1 and #2 both read ≥2000 MΩ (over-range) on 24 Oct, so a 500 V test would give the same ≥2000 MΩ result with no added information. A 1000 V test on a 230 V motor is not justified by any cited standard (IEEE 43 minimum is 5 MΩ; no standard requires 1000 V for 230 V class).
- **Evidence (paths, lines, values):** PROJECT_CONTEXT §3: TES-1600 ranges — 200 MΩ at 250/500 V, 0–2000 MΩ at 1000 V; max display 1999; accuracy "5%+5" on 1000–2000 MΩ range. Raw session logs: motor #1 R@1min = 2000 MΩ over-range; motor #2 ≥2000 MΩ at 1 and 3 min; motor #3 363 MΩ at 1 min / 556 MΩ at 3 min. v2 run sheet lines 48-50: insulation test at 1000 V; recording sheet Sheet B line 10: "1000 V: ___ MΩ".
- **Independent check:** Confirmed from session logs that motors #1 and #2 already read ≥2000 MΩ (the meter's max), so 500 V cannot add information; motor #3 reads 363-556 MΩ which is within range at either voltage.
- **Proposed correction:** Use 500 V for the insulation test (matches 24 Oct practice, within the 200 MΩ top of the 500 V range for motors #1/#2 which already read over-range). Only use 1000 V if a specific standard requires it — none is cited. Record the actual voltage used and the over-range reading as "≥ 2000 MΩ (meter limit)", never as a finite value.
- *logged 2026-12-12T15:32:50-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F09-F03 · Clamp meter — no independent real-power reference · major · CONFIRMED-DEFECT
- **Claim / object:** The v2 run sheet (step 4) proposes comparing the PZEM current against a clamp meter to validate current, but PROJECT_CONTEXT §3 states the clamp meter's model and accuracy class are not recorded, and it is NOT an independent real-power reference unless its capabilities support that. The run sheet does not specify what agreement tolerance to use, nor does it address that the clamp meter reads RMS current while the PZEM reads active power — they measure different quantities.
- **Evidence (paths, lines, values):** PROJECT_CONTEXT §3: clamp meter model and accuracy class not recorded; not an independent real-power reference unless capabilities support it. v2 run sheet line 44: "compare PZEM current vs clamp meter". No tolerance or comparison method specified.
- **Independent check:** The PZEM reports V, I, P, PF; a clamp meter only reads current (RMS). Comparing I_pzem vs clamp I validates current scaling only, not active power P. This is a partial validation at best.
- **Proposed correction:** Specify: clamp meter model, accuracy class, and the comparison tolerance (e.g. ±5% of reading). Record both readings. State explicitly that this validates current only, not active power or power factor. If the clamp meter's class is unknown, mark the comparison as UNVERIFIABLE and do not use it to calibrate the PZEM.
- *logged 2026-12-12T15:32:55-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F09-F04 · Capacitor discharge method — not specified · critical · SAFETY-NO-GO
- **Claim / object:** The v2 run sheet requires a capacitor discharge method (step 0) and confirms 0 V with a multimeter before touching, but never states the method (discharge resistor, bleeder, screwdriver-across-terminals is dangerous), the discharge time, or how to confirm 0 V on both DC and AC ranges. Motor run capacitors (20-50 µF) at 230 V can hold a lethal charge. The recording sheets have no field for discharge confirmation.
- **Evidence (paths, lines, values):** v2 run sheet line 23: "discharge each one with the agreed method (step 0) and confirm 0 V with the multimeter (DC and AC ranges)". Step 0 itself does not define the method. Recording sheets Sheet A/B/C have no discharge-confirmation field. PROJECT_CONTEXT: no discharge tool specified.
- **Independent check:** No discharge method, resistor value, or time constant is specified anywhere in v2 or the recording sheets. This is a missing safety-critical procedure.
- **Proposed correction:** Define the discharge method explicitly: use an insulated discharge resistor (e.g. 100 Ω / 25 W) across capacitor terminals, wait ≥ 5 time constants, then confirm 0 V on multimeter DC and AC ranges before touching. Record discharge time and confirmed voltage in the recording sheet. Never short terminals with a screwdriver.
- *logged 2026-12-12T15:33:00-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F09-F05 · Kettle test scope — only validates SSR trip path, not current measurement · minor · CONFIRMED-DEFECT
- **Claim / object:** The v2 run sheet (step 4) describes a kettle cut-off test: kettle runs ~1 s then a red SAFETY TRIP. This only proves the SSR can be cut by the software trip — it does NOT validate the PZEM current reading, the clamp meter, or any measurement accuracy. A 1 A resistive load is far below motor currents (~4-10 A), so it exercises none of the measurement chain used in the actual tests.
- **Evidence (paths, lines, values):** v2 run sheet line 44-46: kettle cut-off test description. Recording sheet Sheet A line 15-16: "Kettle cut-off test: kettle ran ~1 s, then a red SAFETY TRIP | yes / no". No current value, no comparison to PZEM, no tolerance.
- **Independent check:** The kettle test is a functional test of the trip circuit only. It establishes nothing about measurement accuracy. It should be relabelled as such.
- **Proposed correction:** Relabel the kettle test as "SSR trip-path functional check only — does not validate any measurement". Keep it as a quick safety check but do not present it as measurement validation. The clamp meter comparison (step 4) is the actual current validation.
- *logged 2026-12-12T15:33:04-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F09-F06 · Voltage/current ceilings missing from sweep task · major · CONFIRMED-DEFECT
- **Claim / object:** The v2 run sheet task 8 (voltage sweep) has no per-motor voltage or current ceiling. Motor #1 at 230 V draws ~8.95 A and at 235 V ~10.27 A — at its 10 A nameplate limit. Without a hard current ceiling, the sweep could exceed nameplate current, violating the project rule "Current: Never above nameplate current."
- **Evidence (paths, lines, values):** v2 run sheet line 62-66: sweep task with voltage steps but no current ceiling. Raw data verified: motor #1 median I = 8.95 A at 230 V, 10.27 A at 235 V. PROJECT_CONTEXT rule: "Current: Never above nameplate current."
- **Independent check:** Confirmed from raw data that motor #1 exceeds its 10 A nameplate at 235 V. A sweep without a current ceiling risks violating the nameplate-current rule.
- **Proposed correction:** Add a hard rule: stop the sweep immediately if current exceeds nameplate current for that motor (or 95% of it as a warning threshold). Record nameplate current on Sheet C before starting. For motor #1 (10 A nameplate), cap at 10 A; motor #2 (10 A), cap at 10 A; motor #3 (4.6 A), cap at 4.6 A.
- *logged 2026-12-12T15:33:08-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F09-F07 · Supervision and emergency detail still missing · major · CONFIRMED-DEFECT
- **Claim / object:** The v2 run sheet still does not name a qualified supervisor, specify the isolation point, E-stop drill, emergency contact, or who can cut mains. Sheet A only has a blank "People present (who supervised energised work)" field. Energised work on 230 V mains with a variac (no galvanic isolation) and an SSR-switched motor requires this.
- **Evidence (paths, lines, values):** v2 run sheet line 16: "the workshop owner, or a person competent with mains work, approves and supervises every energised step" — but no name, no qualification recorded. Recording sheet Sheet A line 12: blank field for people present. No E-stop drill, no isolation point, no emergency contact anywhere.
- **Independent check:** No named supervisor, no isolation procedure, no E-stop drill is specified in v2 or the recording sheets. This is the same defect as N09-F05 from the v1 audit.
- **Proposed correction:** Add to Sheet A: named supervisor (with qualification), isolation point location, E-stop drill confirmation, emergency contact, and "who can cut mains" — all filled in BEFORE any energised step. The supervisor must sign off each energised task.
- *logged 2026-12-12T15:33:12-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F09-F08 · Insulation tester model discrepancy (TES-1600 vs "Meco-G") · major · CONFIRMED-DEFECT
- **Claim / object:** PROJECT_CONTEXT §3 records an unresolved discrepancy: the owner identifies the tester as "TES-1600" (2000 MΩ / 1000 V) while earlier project records call it "Meco-G". The v2 run sheet does not require checking the label before use. If the actual instrument is not a TES-1600, its voltages, ranges, and accuracy may differ from what the run sheet assumes.
- **Evidence (paths, lines, values):** PROJECT_CONTEXT §3: "TES-1600 per the manufacturer's product page..." vs "Earlier project records call the tester 'Meco-G': an unresolved discrepancy, to be checked on the label". v2 run sheet does not mention checking the instrument label.
- **Independent check:** The discrepancy is recorded in PROJECT_CONTEXT §3 as unresolved. No label check is specified in v2 or the recording sheets.
- **Proposed correction:** Add to Sheet A: "Insulation tester: model read from label = ____ (confirm TES-1600 or Meco-G); test voltage selected = ____ V". Check the label before any insulation test. If the label says Meco-G or anything other than TES-1600, do not assume the TES-1600 ranges/accuracy — treat as UNVERIFIABLE.
- *logged 2026-12-12T15:33:20-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F09-F02b · Insulation test voltage — 1000 V justified for motor #3, not for #1/#2 · major · CONFIRMED-DEFECT
- **Claim / object:** The v2 run sheet proposes 1000 V insulation testing for all three motors. PROJECT_CONTEXT §3: TES-1600 at 500 V tops at 200 MΩ; at 1000 V it reads 0–2000 MΩ (max display 1999). Motor #3 reads 363 MΩ (1 min) / 556 MΩ (3 min) — both exceed the 500 V range limit, so 1000 V IS needed to read motor #3's actual value. Motors #1 and #2 read ≥2000 MΩ (over-range even at 1000 V), so no voltage adds information for them. No standard is cited to justify 1000 V on 230 V class motors.
- **Evidence (paths, lines, values):** PROJECT_CONTEXT §3: TES-1600 ranges — 200 MΩ at 250/500 V, 0–1000 MΩ and 1000–2000 MΩ at 1000 V; max display 1999. Raw session logs: motor #3 R@1min = 363 MΩ, R@3min = 556 MΩ (both > 200 MΩ = over-range at 500 V); motors #1 and #2 ≥2000 MΩ (over-range at 1000 V max). v2 run sheet lines 48-50: 1000 V insulation test for all motors.
- **Independent check:** 363 MΩ and 556 MΩ both exceed 200 MΩ, confirming motor #3 needs 1000 V. Motors #1/#2 at ≥2000 MΩ exceed even the 1000 V max display of 1999.
- **Proposed correction:** Use 1000 V for motor #3 only (to read its 363-556 MΩ value). For motors #1 and #2, record "≥ 2000 MΩ (meter limit at 1000 V)" — no voltage adds information. Do not cite 1000 V as a standard requirement; record the actual voltage used and treat over-range as "≥ meter limit", never as a finite value.
- *logged 2026-12-12T15:33:40-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F01-F01 · project_reconstruction · info · VERIFIED
- **Claim / object:** Original research question was "Effect of Rewinding Quality on Electric Motor Efficiency" covering copper gauge, insulation, rotor condition, bearing state, foundation quality, cooling conditions.
- **Evidence (paths, lines, values):** Project handoff §1; corroborated by Capstone_MASTER_PLAN_v2.md (2026-06-11) describing end-to-end automated bench with TPQI score + Method E1 efficiency.
- **Independent check:** Read master plan directly; title not in the plan itself but confirmed in handoff context.
- **Proposed correction:** None needed for reconstruction; note that efficiency aim was later abandoned.
- *logged 2026-12-12T15:44:22-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F01-F02 · project_reconstruction · critical · VERIFIED
- **Claim / object:** No dynamometer, tachometer, or before/after rewind experiment was ever available; efficiency cannot be claimed.
- **Evidence (paths, lines, values):** DEVIATIONS_LOG D-01 (no dynamometer), D-24/D-78 (RPM lost), D-208 (pump-coupled/Sub-B/speed gate retired), project rules (no before/after rewind). Master plan originally planned Method E1 efficiency.
- **Independent check:** Confirmed in deviations log and equipment truth table; no dynamometer/tachometer in equipment list.
- **Proposed correction:** Report must not claim efficiency; final report correctly states "NOT ASSESSABLE" for efficiency and rewind equivalence.
- *logged 2026-12-12T15:44:22-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F01-F03 · project_reconstruction · major · VERIFIED
- **Claim / object:** Only the 24 Oct 2026 test day (3 motors) is valid experimental evidence with current rig/firmware; historical data is archived and not comparable.
- **Evidence (paths, lines, values):** ~/Desktop/TPQI_Data/archive/pre_2026-10-24/README.md (D-172): tested before 2026-10-24 on firmware/code with known faults D-147…D-171, hidden from TPQI/scores/fleet stats. DEVIATIONS_LOG timing table (lines 5503–5517): different PZEM path, timing, vibration sample rate, ambient sensor between eras.
- **Independent check:** Read archive README and MANIFEST.json; compared timing table entries across eras.
- **Proposed correction:** Clearly separate historical vs 24 Oct data in all reporting; do not pool them.
- *logged 2026-12-12T15:44:22-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F01-F04 · project_reconstruction · minor · UNVERIFIED
- **Claim / object:** Insulation tester identity unresolved: "Meco-G" in earlier records vs "TES-1600" per owner; 1000 V vs 500 V conflict noted.
- **Evidence (paths, lines, values):** Project handoff §3 (TES-1600 per manufacturer page; Meco-G discrepancy unresolved). EQUIPMENT_TRUTH_2026-11-14.md.
- **Independent check:** No label photo or purchase record found in repo to resolve the discrepancy.
- **Proposed correction:** Check physical label on the instrument before relying on 1000 V rating.
- *logged 2026-12-12T15:44:22-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F01-F05 · project_reconstruction · info · VERIFIED
- **Claim / object:** All substantial changes are documented in DEVIATIONS_LOG.md with reasons and costs; documentation is a project strength.
- **Evidence (paths, lines, values):** DEVIATIONS_LOG.md (7,252 lines, D-01…D-237) — every entry records plan vs actual vs why vs cost. Spot-checked D-01, D-02, D-03, D-08, D-16, D-24, D-30, D-41, D-78, D-114, D-167, D-168, D-169, D-178, D-208, D-214, D-230, D-232, D-233.
- **Independent check:** Read deviations log in parts across its full length; cross-referenced with git log D-numbers.
- **Proposed correction:** None; continue using deviations log as authoritative change record.
- *logged 2026-12-12T15:44:22-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F01-F06 · project_reconstruction · major · VERIFIED
- **Claim / object:** MotorPass products (cards, reports, Workshop UI, rev C CAD) represent a pivot from the original academic research; station rev C is designed but unbuilt.
- **Evidence (paths, lines, values):** PRODUCT_SYSTEM_2026-12-03/00_README.md: "Nothing is built, bought, measured or tested. The drawings say CONCEPT – NOT FOR MANUFACTURE." PROGRESS_LOG: MotorPass build started 2026-12-03; reports done 2026-12-07; cards done 2026-12-07.
- **Independent check:** Read rev C README and progress log directly.
- **Proposed correction:** Distinguish academic deliverables (report) from product deliverables (MotorPass) in assessment.
- *logged 2026-12-12T15:44:22-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F02-F01 · Methodology - Original research questions · critical · CONFIRMED-DEFECT
- **Claim / object:** Original research question was "Effect of Rewinding Quality on Electric Motor Efficiency: Influence of Copper Gauge, Insulation, Rotor Condition, Bearing State, Foundation Quality, and Cooling Conditions" — aiming to measure efficiency before/after rewinding.
- **Evidence (paths, lines, values):** Project handoff §1: "Title as originally proposed: 'Effect of Rewinding Quality on Electric Motor Efficiency...'"; FINAL_DELIVERABLES report §6: "The submitted proposal described a fully automated rig... that would... report efficiency... compute a 0–100 rewind-quality score validated against insulation tests over 60–100 motors."
- **Independent check:** Read Capstone_MASTER_PLAN_v2.md and DEVIATIONS_LOG.md; confirmed original aim was efficiency + rewind quality validation on 60–100 motors.
- **Proposed correction:** State explicitly that the original RQ (efficiency before/after rewind) is NOT achievable with available equipment; no efficiency is reported anywhere in the final report.
- *logged 2026-12-12T15:47:19-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F02-F02 · Methodology - Sample size n=3 · critical · CONFIRMED-DEFECT
- **Claim / object:** Only n = 3 motors tested, all on one day (24 Oct 2026), one site, one session each. Report claims bench is "repeatable to 5.4 W/kW against an 80.4 W/kW spread between motors, which is enough to rank motors within a tested fleet."
- **Evidence (paths, lines, values):** Report §12 conclusion 2: "repeatable to 5.4 W/kW against an 80.4 W/kW spread between motors, which is enough to rank motors within a tested fleet (O1)."; Report §11 limitation 1: "n = 3 motors, one site, one test day."; Data: 3 session folders 24102026#1, #2, #3; all raw data from 20261024.csv.
- **Independent check:** Verified: only 3 motor session folders exist under ~/Desktop/TPQI_Data/data/ for 24102026; raw data spans 14:20–19:35 on 24 Oct 2026 only; no second day of data exists.
- **Proposed correction:** Retract the claim that n=3 is "enough to rank motors"; state that n=3 supports only descriptive comparison of three specific motors, not fleet-level ranking or statistical inference. Between-motor variance cannot be separated from within-motor variance with n=3 and one day.
- *logged 2026-12-12T15:47:19-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F02-F03 · Methodology - Operating conditions · critical · CONFIRMED-DEFECT
- **Claim / object:** All tests are uncoupled (no pump, no load), so output power = 0 and efficiency cannot be computed. No speed measurement (tachometer died, Hall sensor removed). No torque measurement.
- **Evidence (paths, lines, values):** Report §6 deviations table: "No speed, slip or speed-dependent quantity is reported." "No efficiency is reported anywhere. Losses are reported as lower bounds."; nameplate.json has "has_pump": false for all 3 motors; session logs confirm uncoupled runs.
- **Independent check:** Verified: nameplate.json for all 3 motors shows has_pump=false; raw data has RPM column as dead field (all zeros); no dynamometer or torque sensor exists in equipment list.
- **Proposed correction:** State that uncoupled operation means input power = total loss only; no efficiency, no load characteristic, no speed/torque relationship can be established. All power figures are input power lower bounds on loss, not efficiency.
- *logged 2026-12-12T15:47:19-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F02-F04 · Methodology - Sampling rates and Nyquist · major · CONFIRMED-DEFECT
- **Claim / object:** Electrical/thermal slow stream at ~5 Hz; vibration at nominal 100 Hz but measured 98.76 Hz (Nyquist 49.38 Hz). Shaft frequency (~47 Hz for 2-pole at 2890 rpm) is near Nyquist and aliases. ax1=ay1=az1=0 (one accelerometer axis dead, only one useful axis).
- **Evidence (paths, lines, values):** Report §11 limitation 5: "One MPU6050 at ≈ 100 Hz. Shaft frequency (≈ 47 Hz) is near Nyquist and aliases."; N02 audit: measured 98.76 Hz from raw timestamps; 100 Hz line frequency aliases to 1.24 Hz; confirmed via Welch spectrum. Vibration CSV: ax1, ay1, az1 all exactly 0.0 for all 1,093,830 rows.
- **Independent check:** Verified from raw/20261024_vib.csv: 1,093,830 rows, ax1=ay1=az1=0 throughout; only ax2/ay2/az2 carry data. Sample rate from timestamps = 98.76 Hz, not 100 Hz.
- **Proposed correction:** Correct the nominal 100 Hz to measured 98.76 Hz; state that shaft frequency is near/above Nyquist and aliases; state that only one accelerometer axis provides data (two of three axes are dead); no ISO 20816-1 severity zone can be claimed.
- *logged 2026-12-12T15:47:19-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F02-F05 · Methodology - Variance structure · major · CONFIRMED-DEFECT
- **Claim / object:** Variance structure: within-run (repeated samples within a run), between-run (same day, repeated runs on same motor), between-day (none — only one day), between-motor (n=3). Report does not separate these honestly; it pools within-run repeatability with between-motor spread.
- **Evidence (paths, lines, values):** Report §12 conclusion 2 mixes "repeatable to 5.4 W/kW" (within-run/between-run) with "80.4 W/kW spread between motors" (between-motor, n=3) as if comparable. No ANOVA or variance components analysis presented.
- **Independent check:** Verified: report presents repeatability and between-motor spread in the same sentence without separating variance components; no statistical model for n=3 is given.
- **Proposed correction:** Present variance components separately: within-run SD, between-run SD (same motor, same day), between-motor SD (n=3, descriptive only). State that between-day variance is unmeasured (no second day). State that n=3 cannot support between-motor inference.
- *logged 2026-12-12T15:47:19-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F02-F06 · Methodology - Unsupported conclusions · critical · CONFIRMED-DEFECT
- **Claim / object:** Report claims "rewind-equivalence protocol" but no motor has a rewind verdict because no reference motor exists (no before/after rewind, no twin). Report claims insulation findings are "coherent maintenance finding" on motor #3 based on n=1 motor with multiple issues.
- **Evidence (paths, lines, values):** Report §12 conclusion 5: "No motor has a rewind verdict. The decisive missing measurement is one motor tested before and after rewinding, or a new same-model twin."; Conclusion 3: "The lowest insulation resistance, the only out-of-tolerance capacitor, the notchiest bearing feel and the highest installation sensitivity all occur on the same motor (#3), a coherent maintenance finding."
- **Independent check:** Verified: motor #3 has IR=363 MΩ (lowest), capacitor delta -31.5% (only out-of-tolerance), but these are n=1 observations; no statistical test can establish a pattern from one motor.
- **Proposed correction:** State that the rewind-equivalence protocol is unimplemented (needs a reference motor); the motor #3 "coherent finding" is a single-motor observation, not a validated pattern; no rewind verdict can be issued for any motor.
- *logged 2026-12-12T15:47:19-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F03-F01 · electrical_input · critical · CONFIRMED-DEFECT
- **Claim / object:** Motor input current exceeds nameplate current on all three motors
- **Evidence (paths, lines, values):** Raw PZEM data 20261024_pzem.csv: Motor 1 (GAMAK 1.5 kW, nameplate I=10 A): I_mean=28.32 A, I_max=48.97 A (4.9× nameplate). Motor 2 (UNKNOWN 1.5 kW, nameplate I=10 A): I_mean=17.96 A, I_max=33.48 A (3.3× nameplate). Motor 3 (KAILSEN 0.74 kW, nameplate I=4.6 A): I_mean=17.16 A, I_max=40.21 A (8.7× nameplate). Project rule: "Current: Never above nameplate current."
- **Independent check:** Recomputed from raw CSV: filtered valid rows (V 100-250, I 0-50, P 0-5000, PF 0-1, HZ 45-55), segmented by 30s gap into runs, computed mean/max per run.
- **Proposed correction:** Flag all three motors as violating the current ceiling rule; data above nameplate current cannot be used for normal operation claims; review variac steps and SSR trip settings.
- *logged 2026-12-12T15:54:21-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F03-F02 · v_i_relationship · major · CONFIRMED-DEFECT
- **Claim / object:** V-I relationship is not a smooth power law; it is dominated by discrete variac steps. Reported exponent n=4.94 is an artifact of step changes, not motor physics.
- **Evidence (paths, lines, values):** Raw PZEM data: Motor 1 V-I fit gives b=4.715 (95% CI [4.626, 4.804], r²=0.953) but V values are discrete steps (175.4, 178.3, 178.4, 179.3, 181.1, 181.2, 181.8, 183.3, 185.6, 192.1, 196.3, 196.4, 196.5...). Motor 2 and 3 give nonsensical exponents (-45.7 and -56.0) with wide CIs because V is nearly constant within each run while I varies. The V-I relationship shows step-function behavior from variac adjustment, not a continuous motor characteristic.
- **Independent check:** Log-log linear regression of I vs V per motor run with 95% CI; V value histograms show discrete clusters, not continuous variation.
- **Proposed correction:** Replace the claimed V-I power law with a statement that the rig applies discrete variac voltage steps; report per-step means with within-step SD; do not extrapolate a motor V-I characteristic from step data.
- *logged 2026-12-12T15:54:25-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F03-F03 · pf_behavior · major · CONFIRMED-DEFECT
- **Claim / object:** PF behavior vs voltage is inconsistent across motors and dominated by measurement resolution and variac steps, not a stable motor characteristic.
- **Evidence (paths, lines, values):** Raw PZEM data: Motor 1 PF-V correlation r=-0.983 (PF drops as V rises); Motor 2 r=+0.579; Motor 3 r=+0.141. PF resolution is 0.01 (PZEM-004T). Motor 1 PF range 0.21-0.34 at 175-210 V; Motor 2 PF range 0.32-0.95 at 224-229 V; Motor 3 PF range 0.47-0.59 at 221-228 V. No consistent PF-V trend across motors.
- **Independent check:** Pearson correlation of PF vs V per motor run; PF min/max/range per run.
- **Proposed correction:** Report PF per voltage step with within-step SD; do not claim a PF-V characteristic; note PF resolution limit of 0.01.
- *logged 2026-12-12T15:54:29-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F03-F04 · vibration · critical · CONFIRMED-DEFECT
- **Claim / object:** Vibration sample rate is ~98.8 Hz (Nyquist 49.4 Hz), not 100 Hz; two of three accelerometer axes are dead (all zeros); 1.89% of samples are NaN; the 100 Hz magnetic vibration aliases to 1.23 Hz (observed dominant peak).
- **Evidence (paths, lines, values):** Raw 20261024_vib.csv: 1,093,830 rows over 5,615.9 s span = 194.8 Hz nominal but millis counter resets 5 times; within segments fs=93.8-98.8 Hz. ax1=ay1=az1=0 for all rows (dead axes). ax2/ay2/az2 are the single live MPU6050. NaN: 20,631 per axis (1.89%). Welch spectrum on ax2 shows dominant peak at 1.230 Hz = |100 - 98.8| Hz alias of 100 Hz mains vibration. DLPF=44 Hz is below Nyquist (49.4 Hz) so anti-aliasing is marginal.
- **Independent check:** Computed fs from millis segments: segment 0 fs=93.79 Hz, segments 1-5 fs=95.35-98.83 Hz. Welch spectrum peak at 1.230 Hz matches 100 Hz alias at fs=98.8 Hz.
- **Proposed correction:** Report actual fs=98.8 Hz with Nyquist 49.4 Hz; state that 100 Hz line-frequency vibration aliases to ~1.2 Hz and cannot be distinguished from real low-frequency vibration; two axes dead means only single-axis vibration available; NaN samples must be excluded or interpolated, not treated as zero.
- *logged 2026-12-12T15:54:34-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F03-F05 · thermal_trends · minor · SUPPORTED
- **Claim / object:** Thermal trends are small and within ambient variation; TAMB is always null (unmeasured).
- **Evidence (paths, lines, values):** Raw 20261024.csv slow stream: T_fan mean=32.50°C (max 39.50), T_shaft mean=32.21°C (max 37.75), T_cable mean=36.01°C (max 49.25). TAMB is NaN for all 56,042 rows. Temperature rise over the 5.25 h session: T_fan +~2°C, T_shaft +~1°C, T_cable +~3°C from start to end. No sustained heating trend above ambient drift.
- **Independent check:** Computed from slow stream: filtered valid thermal rows (20-60°C), compared first vs last values, hourly grouping.
- **Proposed correction:** Record TAMB as null with reason "not measured" (project rule: unmeasured = null, never 0); report temperature rise per session as small (1-3°C) and not statistically separable from ambient drift.
- *logged 2026-12-12T15:54:38-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04b-01 · Thermal/Resistance equations · major · CORRECT
- **Claim / object:** EQ-01/EQ-39 resistance temperature correction uses IEEE 114-2010 exact form R_ref = R_meas·(T_ref+k)/(T_meas+k) with k=234.5 for copper
- **Evidence (paths, lines, values):** app/tpqi.py:56-68 r_correct_to_ref_temp implements R_ref = R_meas * (t_ref + 234.5) / (t_meas + 234.5); app/tpqi_v2.py:57-59 r_at_20c implements R20 = R_T * (234.5 + 20) / (234.5 + T); equation_register.py EQ-01/EQ-39 cite IEEE Std 114-2010 §5.1.5.1.1 Eq (3)
- **Independent check:** R(2.2Ω @ 35°C) → R20 = 2.0776 Ω; limit T_ref=T_meas → R_ref=R_meas; limit T_meas→-234.5 → R_ref→∞; all confirmed by independent Python
- **Proposed correction:** None needed. But note: k=234.5 is for 100% IACS annealed copper; rewound motors may use different copper grade — no evidence the workshop uses 100% IACS copper. Mark CORRECT WITH CONDITIONS.
- *logged 2026-12-12T16:11:07-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04b-02 · Thermal equations · major · CORRECT WITH CONDITIONS
- **Claim / object:** EQ-17 housing→winding correction T_wind = T_housing + I²·R_hot·R_th_h2w with default R_th=0.06 K/W derived from first principles
- **Evidence (paths, lines, values):** app/thermal_correction.py:1-108 implements T_winding = T_housing + p_loss * r_th where p_loss = i²·r_hot; default R_th=0.06 K/W derived in module docstring from Fourier's law sum Σ(Lᵢ/(kᵢ·Aᵢ)) ≈ 0.05+0.013+0.0005 ≈ 0.06 K/W; cross-checked against IEC 60034-1 Class F 10 K hot-spot allowance; equation_register.py EQ-17 cites same
- **Independent check:** 80 + 6.3²·2.4·0.06 = 85.7 °C matches code self-check (84 < t_w < 88); limit I=0 → T_wind=T_housing; limit R_th=0 → T_wind=T_housing; all confirmed
- **Proposed correction:** R_th=0.06 K/W is a derived estimate for IEC 71-90 frame (0.37-1.5 kW), not measured on any test motor. No per-motor R_th measurement exists. The three test motors are 0.5-5 hp (0.37-3.7 kW), some outside the reference frame range. Mark CORRECT WITH CONDITIONS: valid only if R_th is treated as an estimate with large uncertainty, not a measured value.
- *logged 2026-12-12T16:11:07-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04b-03 · Thermal equations · major · CORRECT
- **Claim / object:** EQ-19 first-order thermal response T(t) = T_amb + ΔT∞·(1-exp(-t/τ)) with curve_fit and refusal when window < τ
- **Evidence (paths, lines, values):** app/thermal_dynamics.py:1-145 fit_probe implements exponential fit via scipy.optimize.curve_fit; refuses ΔT∞ when window/τ < 1.0 (line 145-156); equation_register.py EQ-19 cites lumped-capacitance ODE m·c·dT/dt = P - hA·(T-T_amb)
- **Independent check:** T(0)=T_amb=25; T(∞)→T_amb+ΔT∞=85; limit dT∞=0 → T=T_amb; limit τ→∞ → T=T_amb; all confirmed by independent Python
- **Proposed correction:** None needed for the equation itself. But the 24 Oct data has TAMB always null (F03-F04), so T_amb is unknown for the actual tests — EQ-19 cannot be applied to measured data without an ambient value. Mark CORRECT WITH CONDITIONS.
- *logged 2026-12-12T16:11:07-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04b-04 · Thermal equations · major · CORRECT WITH CONDITIONS
- **Claim / object:** EQ-20 thermal-inferred input power P = m·c·ΔT∞/τ from lumped capacitance inversion
- **Evidence (paths, lines, values):** app/thermal_dynamics.py:173-214 thermal_input_power implements P = m_motor_kg * c_eff * dT_infty / tau; equation_register.py EQ-20 cites Bergman et al. 8th ed §5.3; derives from ΔT∞ = P/(hA) and τ = m·c/(hA) ⇒ P = m·c·ΔT∞/τ
- **Independent check:** 15·500·60/300 = 1500 W; limit dT∞=0 → P=0; limit τ→∞ → P→0; all confirmed by independent Python
- **Proposed correction:** Requires motor mass m and effective specific heat c_eff, neither measured for any test motor. C_EFF_MIXED_MOTOR_J_PER_KG_K is a constant (not per-motor). Without measured m and c, P_in_thermal is an estimate. Also requires ΔT∞ which is refused if window < τ — the 24 Oct runs may be too short. Mark CORRECT WITH CONDITIONS.
- *logged 2026-12-12T16:11:07-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04b-05 · Thermal equations · major · CORRECT WITH CONDITIONS
- **Claim / object:** EQ-21 three-channel thermal attribution: θ_mech = dT_shaft - mean(dT_fan, dT_cable); θ_elec = dT_cable - mean(dT_fan, dT_shaft); θ_rotor = dT_fan - mean(dT_cable, dT_shaft)
- **Evidence (paths, lines, values):** app/thermal_attribution.py:1-8 implements the three formulas; equation_register.py EQ-21 cites "UNSOURCED — constructive definition"; sum-to-zero identity proven by sympy
- **Independent check:** dT_fan=5, dT_shaft=10, dT_cable=15 → θ_mech=0, θ_elec=7.5, θ_rotor=-7.5, sum=0; all equal inputs → (0,0,0); confirmed by independent Python
- **Proposed correction:** The attribution is a constructive definition (sum-to-zero by construction), not derived from any physical standard. Individual channels are meaningful only as relative rankings within the fleet, never as absolute attributions. Fleet size n=3 < 6 disables absolute verdicts per R4 (D-85). Mark CORRECT WITH CONDITIONS: the math is correct but the physical interpretation is unsourced and the fleet is too small for absolute claims.
- *logged 2026-12-12T16:11:07-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04b-06 · Thermal equations · minor · CORRECT WITH CONDITIONS
- **Claim / object:** EQ-38 heating slope s = (T_end - T_start) / (Δt/60) in °C/min; dt=0 returns 0.0 (never NaN)
- **Evidence (paths, lines, values):** app/heating_reference.py:57-63 implements _slope with guard `if not dur_s > 0: return 0.0`; equation_register.py EQ-38 cites finite-difference definition, no band sourced
- **Independent check:** (7.5-0)/(240/60) = 1.875 °C/min; limit dT=0 → 0; dt=0 → code returns 0.0 (not undefined); confirmed
- **Proposed correction:** Returning 0.0 for dt=0 hides undefined behavior — a zero slope is indistinguishable from a stable temperature. The code documents this (D-185) but consumers may misread "0.0" as "stable" when it's actually "no data". Mark CORRECT WITH CONDITIONS: documented but potentially misleading.
- *logged 2026-12-12T16:11:07-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04b-07 · Thermal equations · major · CORRECT WITH CONDITIONS
- **Claim / object:** EQ-46 housing thermal resistance R_th = ΔT∞ / P_loss (K/W), refused when ΔT∞ ≤ 0 or P_loss unknown
- **Evidence (paths, lines, values):** app/thermal_dynamics.py:219-234 implements thermal_resistance with guards for dT_infty_c is None, dT_infty_c ≤ 0, p_loss_w ≤ 0; equation_register.py EQ-46 cites Newton cooling / lumped thermal resistance (Bergman ch 3)
- **Independent check:** 40/200 = 0.2 K/W; limit dT=0 → 0; p_loss=0 → refused (None); confirmed by independent Python
- **Proposed correction:** Requires ΔT∞ from EQ-19 (refused if window < τ) and P_loss which for uncoupled runs equals input power — but input power measurement has its own uncertainty (PZEM + CT). Mark CORRECT WITH CONDITIONS.
- *logged 2026-12-12T16:11:07-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04b-08 · Insulation equations · major · CORRECT WITH CONDITIONS
- **Claim / object:** EQ-05 Polarization Index PI = R_10min / R_1min per IEEE 43-2013 §7.4; new motors use compute_ir_check (1 min / 3 min) per D-177
- **Evidence (paths, lines, values):** app/pi_test.py:1-262 implements compute_pi (PI = R_10min/R_1min) and compute_ir_check (R@1min, R@3min, both ≥ IR_MIN_MOHM=5 MΩ for intact); equation_register.py EQ-05 cites IEEE Std 43-2013 §7.4; config.py PI_TEST_VOLTAGE_V=1000, PI_METER_MAX_MOHM=2000
- **Independent check:** PI = 2000/500 = 4.0; R1=0 → PI=None (undefined); confirmed by independent Python
- **Proposed correction:** IEEE 43-2013 is paywalled — not directly verified (F07 will check). PI = R_10/R_1 requires 10-minute test; the rig uses 1-min/3-min IR check instead (D-177), which is NOT the PI. Also, 1000 V test on 230 V motors is not justified (F09-F02). Mark CORRECT WITH CONDITIONS: equation correct, but PI is legacy; active test is IR check at 1000 V which is above motor rating.
- *logged 2026-12-12T16:11:07-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04b-09 · Ambient temperature · critical · UNVERIFIABLE
- **Claim / object:** Day ambient from three MAX6675 probes before motor energisation; median of first DAY_WINDOW_S samples; accepted only if probe medians agree within MAX_SPREAD_C
- **Evidence (paths, lines, values):** app/day_ambient.py:1-82 implements D-155; DHT22 removed (disabled interrupts); ambient written to raw/YYYYMMDD_ambient.json; F03 found TAMB always null in 24 Oct data
- **Independent check:** Not independently checkable from raw data — TAMB field is null in all 20261024.csv rows (F03-F04). The ambient.json file existence needs checking.
- **Proposed correction:** Check whether raw/20261024_ambient.json exists and what it contains. If TAMB is null in all slow-stream rows, the day_ambient result was either not computed or not merged into the stream. Without ambient, EQ-01/EQ-39 corrections and EQ-19 fits cannot reference T_amb. Mark UNVERIFIABLE until ambient.json is checked.
- *logged 2026-12-12T16:11:07-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04b-10 · Uncertainty equations · major · CORRECT WITH CONDITIONS
- **Claim / object:** EQ-08 GUM Eq 10 first-order propagation u²(f) = Σ(∂f/∂xᵢ)²·u²(xᵢ) for independent inputs
- **Evidence (paths, lines, values):** app/uncertainty.py:383-440 propagate_tpqi_uncertainty implements numerical partials via central difference and combines u² = Σ(d·u)²; equation_register.py EQ-08 cites JCGM 100:2008 §5.1.2 Eq 10
- **Independent check:** u² = 2²·0.5² + 3²·0.3² = 1.81, u = 1.345; confirmed by independent Python
- **Proposed correction:** The code itself notes (D-86) that GUM first-order fails on the triangular-score piecewise-linear kernel: returns u=0 on plateaus (motor #1: GUM=0.00 vs MC=17.03) and over-predicts in roll-off (GUM=71.83 vs MC=19.64). MC-PRIMARY POLICY means the CI displayed is from Monte Carlo, not GUM. Mark CORRECT WITH CONDITIONS: GUM Eq 10 is correctly implemented but known to be invalid for the TPQI kernel; MC is the authoritative result.
- *logged 2026-12-12T16:11:07-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04b-11 · Uncertainty equations · major · CORRECT WITH CONDITIONS
- **Claim / object:** EQ-32 PF register-staleness u_stale = r·Δ/√3 (rectangular, GUM §4.3.7) with r=0.00286 PF/s median, Δ=20 s
- **Evidence (paths, lines, values):** app/uncertainty.py:244-293 implements u_pf_pzem with u_stale = r·Δ/√3; D-111 row-heterogeneity scan gives PF_ROW_AGE_MEDIAN_S=20.0; equation_register.py EQ-32 cites D-103 superseding D-87
- **Independent check:** 0.00286·5.0/√3 = 0.00826 PF; limit r=0 → 0; limit Δ=0 → 0; confirmed
- **Proposed correction:** The drift rate r=0.00286 PF/s is from n=1 motor on 2026-09-06 (106 PF transitions). Not replicated across motors or days. The 20 s Δ is from a single row-heterogeneity scan. Mark CORRECT WITH CONDITIONS: equation form is dimensionally correct, but the empirical parameters are fleet-limited and not re-verified on the 24 Oct data.
- *logged 2026-12-12T16:11:07-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04b-13 · Insulation equations · critical · UNVERIFIABLE
- **Claim / object:** IR minimum 5 MΩ per IEEE 43-2013 Table 3 for random-wound windings < 1 kV; PI meter at 1000 V
- **Evidence (paths, lines, values):** app/pi_test.py:203-247 compute_ir_check uses IR_MIN_MOHM=5.0; config.py:514 IR_MIN_MOHM=5.0 with comment "SECONDARY-SOURCED — IEEE 43-2013 Table 3 minimum IR (1 min, 40 °C) for random-wound windings < 1 kV; standard pa[ywa...]"; config.py:506 PI_TEST_VOLTAGE_V=1000
- **Independent check:** Cannot independently verify IEEE 43-2013 Table 3 value (paywalled, not accessible). The 5 MΩ value is secondary-sourced per the code's own comment. 1000 V test on 230 V motors is above the motor rating — F09-F02 flagged this as not justified.
- **Proposed correction:** IEEE 43-2013 is paywalled — the 5 MΩ minimum cannot be verified from the primary source. Also, testing at 1000 V on 230 V-rated motors is not justified by any standard (F09-F02). Mark UNVERIFIABLE: primary standard inaccessible; test voltage unjustified.
- *logged 2026-12-12T16:11:07-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04b-14 · Ambient / Thermal · critical · CONTRADICTED
- **Claim / object:** TAMB (ambient temperature) is recorded in the slow stream
- **Evidence (paths, lines, values):** Serial format spec: slow stream tag S includes TAMB field; F03 found TAMB always null in all 20261024.csv rows; app/day_ambient.py computes ambient from probes but it's not clear if it's merged into the stream
- **Independent check:** Raw data inspection (F03-F04): TAMB is null in every row of 20261024.csv. Without ambient, EQ-01/EQ-39 corrections (which need T_meas) and EQ-19 (which needs T_amb) cannot be properly applied to the 24 Oct data.
- **Proposed correction:** The serial format claims TAMB is a field, but it is null in all recorded data. Either the ambient computation (day_ambient.py) was not run, or its result was not merged into the slow stream. This breaks the thermal correction chain. Mark CONTRADICTED: TAMB is specified but absent from data.
- *logged 2026-12-12T16:11:07-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04b-12 · Uncertainty equations · major · INCORRECT
- **Claim / object:** EQ-31 curve_fit parameter CIs σ_p = √(diag(pcov)), CI95 = p ± t·σ_p
- **Evidence (paths, lines, values):** app/thermal_dynamics.py:146-149 computes tau_ci95 = tau ± 1.96·perr[2] and dT_infty_ci95 = dT_inf ± 1.96·perr[1]; equation_register.py EQ-31 cites CI95 = p ± t_{0.025,n-p}·σ_p
- **Independent check:** The code uses 1.96 (normal-distribution 95% factor) instead of t_{0.025,n-p} (t-distribution factor). For small n (typical thermal fit has ~20-60 points), t_{0.025,n-p} > 1.96, so the CIs under-cover. The register claims t-distribution but the implementation uses normal approximation.
- **Proposed correction:** Replace 1.96 with scipy.stats.t.ppf(0.975, n-p) where n = n_points and p = number of fitted parameters (3 for the exponential model). Mark INCORRECT: uses normal approximation instead of t-distribution for small-sample CIs.
- *logged 2026-12-12T16:11:11-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04a-01 · electrical equations · major · CORRECT
- **Claim / object:** EQ-01 (R temperature correction, IEEE 114-2010) is correctly implemented and numerically verified
- **Evidence (paths, lines, values):** equation_register.py:101-157 (EQ-01 block), app/tpqi.py:56-109 (r_correct_to_ref_temp). Independent check: Motor 1 R_meas=2.2Ω at T_fan=34.5°C → R_20C = 2.2×(20+234.5)/(34.5+234.5) = 2.0814Ω; at T_cable=40°C → 2.0397Ω. Motor 2: 2.3Ω at 29.75°C → 2.2151Ω. All match code formula R_s = R_1·(t_s+k)/(t_1+k), k=234.5.
- **Independent check:** Recomputed with run_python from raw_resistance.json values; formula matches IEEE 114-2010 §5.1.5.1.1 Eq (3) exactly.
- **Proposed correction:** None needed for the equation; note that TAMB is null in all 20261024.csv rows (F04b finding), so ambient-referenced corrections lack a measured ambient temperature.
- *logged 2026-12-12T16:24:04-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04a-02 · electrical equations · major · CORRECT WITH CONDITIONS
- **Claim / object:** EQ-02 (Pouillet's law R = 4ρL/(πd²), L = N_turns·L_turn) is theoretically correct but unimplemented as a computable function; wire geometry inputs (N_turns, L_turn, ρ) are not measured
- **Evidence (paths, lines, values):** equation_register.py:158-207 (EQ-02 block), app/tpqi.py:r_nominal_from_caliper. Nameplate.json records wire_gauge_mm (0.7 for motor 1) but no N_turns or L_turn measured. R_nominal_ohm=2.2 (motor 1) is nameplate-entered, not computed from geometry.
- **Independent check:** Formula is standard Pouillet's law (dimensionally correct: Ω = Ω·m·m/m²). But no implementation computes R from measured d, N_turns, L_turn; it's a nominal/reference value only.
- **Proposed correction:** Mark as theoretical reference only; not computable from measured data without turns count and mean turn length.
- *logged 2026-12-12T16:24:04-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04a-03 · electrical equations · critical · IMPLEMENTATION DOES NOT MATCH THEORY
- **Claim / object:** No EQ in the register computes CT-turns correction or current calibration; the correction lives in app/corrections.py (I_true = a·(I_pzem/N_loops) + b, P_true = a·(P_pzem/N_loops)) and is applied on PC only
- **Evidence (paths, lines, values):** app/corrections.py:121-132 (correct_current, correct_power). Calibration data: Motor 1 entry 0 (n_loops=8, refused—old burned-out unit), entry 1 (n_loops=9, a=1.0287, b=−0.0607), entry 2 (n_loops=9, a=1.0195, b=0.0). Raw stream 20261024.csv shows I_pzem up to 89.6A (through 9-turn loop) → I_true ≈ 10.15A, matching nameplate 10A. Corrupt frame at row 5947: I_pzem=3,622,991A, P=404MW, PF=526 (undetectable by range check alone).
- **Independent check:** Recomputed: a×(I_pzem/9)+b for I_pzem=89.636 → 10.154A (motor 2, a=1.0195). P correction: a×(P_pzem/9) (no offset b applied to power, documented as deliberate). No register EQ covers this; it's an implementation gap.
- **Proposed correction:** Add an EQ for CT-turns + calibration: I_true = a·(I_pzem/N_loops) + b, P_true = a·(P_pzem/N_loops). Document that b is not applied to P (offset is in Amps, not Watts). Flag corrupt frames (PF>1, I>100A, P>5kW) as invalid.
- *logged 2026-12-12T16:24:04-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04a-04 · electrical equations · major · CORRECT WITH CONDITIONS
- **Claim / object:** EQ-11 (S = V·I, Q = √(S²−P²)) is numerically verified: P/(V·I·PF) ≈ 1.000 across all 3 motors; PF = P/S consistent within rounding
- **Evidence (paths, lines, values):** equation_register.py:608-702 (EQ-11 block), app/power_analysis.py:analyse_no_load/loaded/uncoupled. Independent check on raw_operational.csv: Motor 1 mean P/(V·I·PF)=0.9966 (max|dev|=0.025), Motor 2 = 1.0005, Motor 3 = 1.0015. Raw stream clean data: mean=0.9987. Motor 1 example: S=1683VA, Q=1633var, P/S=0.243 vs reported PF=0.25.
- **Independent check:** Recomputed from raw_operational.csv and raw/20261024.csv with own Python; P = V·I·PF holds to within 1-2.5% (PZEM PF resolution 0.01 explains residual).
- **Proposed correction:** Valid only when V, I, P, PF are all non-null and PF in (0,1]. Corrupt frames (PF=526, P=404MW) must be filtered. PF resolution 0.01 limits accuracy at low PF.
- *logged 2026-12-12T16:24:04-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04a-05 · electrical equations · major · CORRECT WITH CONDITIONS
- **Claim / object:** EQ-10 (P_cu = I²·R_hot) and EQ-09 (R_hot forward correction) are theoretically correct (Joule's law + IEEE 114) but R_hot depends on winding temperature which is never measured (only housing probes T_fan/T_shaft/T_cable exist)
- **Evidence (paths, lines, values):** equation_register.py:576-607 (EQ-10), 539-578 (EQ-09). app/power_analysis.py:51 (r_hot), 309 (analyse_loaded), 469 (analyse_uncoupled). Raw data has T_fan, T_shaft, T_cable only; no winding temperature sensor. EQ-17 estimates T_wind from housing + I²R·R_th but R_th_h2w is unmeasured.
- **Independent check:** R_hot = R_cold·(T_hot+234.5)/(T_ref+234.5) is algebraically correct (same as EQ-01 forward direction). But T_hot = winding temperature is unavailable; using housing temperature introduces unquantified error.
- **Proposed correction:** Mark EQ-09/10 as conditional on measured winding temperature; currently T_hot is a stand-in (housing probe) with unquantified error. EQ-17's R_th_h2w is unmeasured.
- *logged 2026-12-12T16:24:04-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04a-06 · electrical equations · critical · INCORRECT
- **Claim / object:** EQ-33 (projected efficiency from no-load + nameplate) and EQ-35 (uncoupled loss split) compute efficiency, which the project rules prohibit ("No efficiency %"); no-load input P_in is treated as constant loss, but uncoupled input includes copper loss at no-load current
- **Evidence (paths, lines, values):** equation_register.py:1585-1686 (EQ-33, EQ-35 blocks). app/power_analysis.py:163 (analyse_no_load), 469 (analyse_uncoupled). EQ-33: η = P_out/(P_out+P_waste) with P_waste = P_NL + (LF·I_rated)²·R_hot. EQ-35: P_core+fw = P_in − I²R(T). Project rule: "No efficiency %" and "No efficiency can be claimed" (no dynamometer, no torque).
- **Independent check:** EQ-35's P_core+fw = P_in − I²R is algebraically correct for uncoupled operation (all input = loss). But EQ-33's η is an efficiency estimate, explicitly prohibited by project rules. P_NL = P_in at no-load ignores that no-load input includes copper loss at I₀.
- **Proposed correction:** Remove or relabel EQ-33 efficiency output (violates "No efficiency %" rule). EQ-35 loss split is conditionally correct but P_core+fw is overestimated by excluding no-load copper loss.
- *logged 2026-12-12T16:24:04-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04a-07 · electrical equations · major · CORRECT WITH CONDITIONS
- **Claim / object:** EQ-36 (V-I sweep: P_rot(V) = P_in(V) − I²(V)·R_hot, P_rot(V) = P_fw + k·V²) is the no-load saturation method (IEEE 114 §7.3.3) but requires voltage sweep 125%→low voltage; raw data shows only discrete variac steps, not a stabilized sweep at each voltage
- **Evidence (paths, lines, values):** equation_register.py:1146-1219 (EQ-36 block), app/noload_sweep.py:106 (fit_sweep). Raw stream 20261024.csv shows V values at discrete steps (132.7, 178.4, 196.4, 220.3, 229.3, 235.6...) with 2-1319 samples each; no evidence of stabilized readings at each voltage per IEEE 114 procedure ("until input power is stabilized").
- **Independent check:** IEEE 114 §7.3.3 requires stabilized readings at each voltage from 125% down. The data shows variac step changes, not a controlled saturation sweep. fit_sweep fits P_in − I²R vs V² linearly, but the underlying data doesn't meet the standard's procedure.
- **Proposed correction:** Equation form is correct; validity conditional on stabilized readings at each voltage (not demonstrated in raw data). V-I relationship is variac-step artifact, not a characterized motor curve.
- *logged 2026-12-12T16:24:04-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04a-08 · electrical equations · major · CORRECT WITH CONDITIONS
- **Claim / object:** EQ-49 (meter phase-error bound from run capacitor) uses tanδ_max = 0.002 which is UNSOURCED; the capacitor itself is not disconnected during motor tests, so its reactive power is included in motor measurements
- **Evidence (paths, lines, values):** equation_register.py:2074-2143 (EQ-49 block), app/meter_check.py:25-52 (phase_error_bound, phase_term_w). Nameplate: run_cap_uf_nameplate=40, run_cap_uf_measured=37.7 (motor 1). tanδ_max=0.002 marked UNSOURCED in source_level="SECONDARY_SOURCE_ONLY". No capacitor disconnect procedure in test procedure.
- **Independent check:** ΔP ≈ Q·Δφ first-order is correct circuits theory. But tanδ_max=0.002 has no source, and the capacitor remains connected during motor operation, so Q_c is not isolated from Q_motor. Bound is theoretical only.
- **Proposed correction:** Source tanδ_max or mark as assumed. Document that capacitor remains connected during motor tests, so phase-error bound applies to meter-on-capacitor test only, not directly to motor P measurement.
- *logged 2026-12-12T16:24:04-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04a-09 · electrical equations · major · INSUFFICIENT INFORMATION TO VERIFY
- **Claim / object:** No register EQ explicitly states P = V·I·PF (real power); it is implicit in EQ-11 (S=V·I) and the data. PZEM reports P directly (Modbus register), so P = V·I·PF is a consistency check, not a computation
- **Evidence (paths, lines, values):** app/pzem_usb.py:75-77 (P=(w[3]|w[4]<<16)/10.0, PF=w[8]/100.0). Raw data: P reported directly by PZEM; P/(V·I·PF) ≈ 1.000 verified. No EQ in register for P = V·I·PF.
- **Independent check:** PZEM computes P internally from V and I samples; the PC only reads the Modbus register. P = V·I·PF holds within 1-2.5% (PF resolution 0.01). This is a consistency relation, not an independent computation.
- **Proposed correction:** Add EQ for P = V·I·PF as consistency check; document that PZEM reports P directly (not computed by TPQI software).
- *logged 2026-12-12T16:24:04-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P01-F01 · Original intent · info · VERIFIED
- **Claim / object:** Original proposal title: "Rewind Quality, Installation Conditions, and Energy Efficiency of Residential Water Pump Motors in the TRNC: A Field Diagnostic Study" — capstone, CIU, Spring 2025–2026, supervisor Asst. Prof. [academic supervisor], workshop partner the partner workshop.
- **Evidence (paths, lines, values):** ORIGINAL_SOURCES_READONLY/original_report/capstone_Capstone_Report.pdf cover page (title block); ORIGINAL_SOURCES_READONLY/original_report/capstone_Capstone.pptx.extracted.txt slide1.xml; ORIGINAL_SOURCES_READONLY/capstone_folder/Captsone Brief.pdf (title). All primary sources, consistent.
- **Independent check:** Cover title block and pptx slide1 both read identically; brief PDF title matches.
- **Proposed correction:** None — record as primary-source fact.
- *logged 2026-12-12T16:28:39-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P01-F02 · Original intent · info · VERIFIED
- **Claim / object:** Four planned sub-studies: A) TPQI rewind-quality classification of 60–100 rewound motors; B) IEEE Std 112-2004 Method E1 steady-state efficiency on HIGH-TPQI motors (no dynamometer required); C) intermittent-duty performance; D) installation-condition effects (2×2 full factorial: fan clear/blocked × anchored/unanchored).
- **Evidence (paths, lines, values):** Report §5 Methodology (pp. 22–27), §8 Expected Results (pp. 32–34), pptx slide7 "Sub-Study B · Method E1"; pptx slide10 "Sub-Study D · Installation ... FULL-FACTORIAL 2 × 2 DESIGN ... B1 IDEAL ... B2 THERMAL PENALTY ...".
- **Independent check:** Report text and pptx slides agree on sub-study structure and the 2×2 installation design.
- **Proposed correction:** None.
- *logged 2026-12-12T16:28:39-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P01-F03 · Original intent · major · VERIFIED
- **Claim / object:** Planned efficiency method: IEEE Std 112-2004 Method E1, 5 stages — (1) cold winding resistance Rc; (2) no-load sweep, linear regression of Prot vs V² to separate core loss from friction & windage; (3) on-load test at thermal stabilisation (ΔT<2 K/h per IEC 60034-1); (4) loss calculation (stator Cu, rotor Cu, core, friction/windage, stray-load 1.8% assumed); (5) efficiency with GUM-compliant expanded uncertainty ±1.6 pp at k=2. Applied only to HIGH-TPQI motors (score ≥71).
- **Evidence (paths, lines, values):** Report §4 equations 4.8–4.9 (p. 18–19), §5 Stage 3 on-load test (p. 22), pptx slide7 "Sub-Study B · Method E1 ... NO DYNAMOMETER REQUIRED ... ± 1.6 pp at k = 2 ... APPLIED ONLY TO HIGH-TPQI motors (score ≥ 71)".
- **Independent check:** Report equations and pptx slide7 both describe Method E1 with the same 5 stages and uncertainty claim.
- **Proposed correction:** None.
- *logged 2026-12-12T16:28:39-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P01-F04 · Original intent · major · VERIFIED
- **Claim / object:** Sub-Study A measurement protocol per motor (before operational testing): (1) DC winding resistance Rmeas, 4-wire Kelvin preferred / 2-wire fallback with lead-resistance subtraction; (2) no-load current INL at rated voltage, motor uncoupled, steady state t>10 s; (3) cold-start power factor at exactly 5 s after power-on from de-energised thermally stable state.
- **Evidence (paths, lines, values):** Report §5.1 Sub-Study A (pp. 22–23), items 1–3.
- **Independent check:** Report §5.1 lists all three measurements explicitly.
- **Proposed correction:** None.
- *logged 2026-12-12T16:28:39-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P01-F05 · Original intent · info · PARTIALLY VERIFIED
- **Claim / object:** Planned instrumentation: PZEM-004T v3 (10 A), multimeter, LCR/capacitance meter, vernier caliper (wire gauge), Meco-G megohmmeter (500 V) for optional PI test, Arduino Mega, MAX6675 thermocouples, MPU6050, SSR, variac, clamp meter, Hall RPM sensor (A3144), MAX9814 microphone, INA226 resistance, DS3231 RTC, DHT22 ambient.
- **Evidence (paths, lines, values):** Report Table 6.1 Equipment and cost analysis (pp. 26–32); Operator Manual "What you need on the bench"; early_firmware/tpqi_rig_modified.ino header (pin map: PZEM Serial1, MPU6050 @0x68, MAX6675, flow, SSR).
- **Independent check:** Equipment table, operator manual, and firmware header all reference the same core instrument set (PZEM, MPU6050, MAX6675, SSR, variac).
- **Proposed correction:** Some listed sensors (Hall A3144, MAX9814, INA226, DS3231, DHT22) appear only in the operator manual/firmware header, not in the costed equipment table; mark as planned-but-unconfirmed procurement.
- *logged 2026-12-12T16:28:39-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P01-F06 · Original intent · info · VERIFIED
- **Claim / object:** Acquisition architecture: Arduino Mega streams two serial lines over USB at 250000 baud — S line (V,I_pzem,P,PF,HZ,RPM,T1,T2,T3,TAMB,SOUND,FLOW,FLOWPULSES) @5 Hz and V line (ax1..az2) @~100 Hz; no unit conversion on Arduino, all corrections on PC. PZEM on Serial1 @9600 baud.
- **Evidence (paths, lines, values):** early_firmware/tpqi_rig_modified.ino header lines 1–15 (baud, stream format, peripherals, pin map).
- **Independent check:** tpqi_rig.txt (earlier copy) has identical header; matches the serial formats documented in the project map.
- **Proposed correction:** None.
- *logged 2026-12-12T16:28:39-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P01-F07 · Original intent · info · VERIFIED
- **Claim / object:** Measurement procedures: Form 1 lab journal captures nameplate, PZEM, multimeter, IR/tach/stopwatch/Arduino/MPU6050/megohmmeter/sound fields; thermal stabilisation criterion ΔT<2 K/h (IEC 60034-1); hot winding resistance Rh measured within 30 s of shutdown; insulation test per IEEE Std 43-2013 with motor de-energised, phases shorted, frame earthed, 500 V DC below withstand.
- **Evidence (paths, lines, values):** Report §10.3 Health and Safety (p. 36) insulation procedure; §5 Stage 3 thermal stabilisation and hot-R within 30 s (p. 22); capstone_folder/Lab Journal.pdf Form 1 field layout.
- **Independent check:** Report and lab journal both describe the same measurement data fields and safety procedure.
- **Proposed correction:** None.
- *logged 2026-12-12T16:28:39-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P01-F08 · Original intent · info · VERIFIED
- **Claim / object:** Course requirements: Capstone Project Management Report (title block, supervisor, team, programs, semester, workshop partner); Capstone biweekly report template (project title, advisor, team members, tasks given/completed, summary of work). Report structure: Introduction, Literature Review, Methodology, Equipment & Cost, Expected Results, Time/Cost/Feasibility, Realistic Constraints, Discussion, Bibliography.
- **Evidence (paths, lines, values):** Report cover + contents (pp. 1–2); ORIGINAL_SOURCES_READONLY/course_requirements/capstone Project Biweekly Report Fall 2025_2026.xlsx.extracted.txt (template fields).
- **Independent check:** Report structure matches a formal capstone management report; biweekly template confirms recurring progress reporting requirement.
- **Proposed correction:** None.
- *logged 2026-12-12T16:28:39-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02-F01 · Methodology change - equipment loss · critical · CONFIRMED-DEFECT
- **Claim / object:** No dynamometer available; efficiency measurement downgraded from IEEE 112 Method E1 to nameplate-derived projection
- **Evidence (paths, lines, values):** DEVIATIONS_LOG.md D-01 lines 17-32 (tertiary, index only); git commit e3d4243 (2026-07-18) initial commit shows docs/METHODOLOGY.md with efficiency plan; ORIGINAL_SOURCES_READONLY/capstone_folder/Lab Journal.pdf Form 1 includes IEEE 112 E1 fields; session_log.txt all 3 motors has_pump=false
- **Independent check:** Verified: git first commit e3d4243 dated 2026-07-18 contains METHODOLOGY.md and OPERATOR_MANUAL.md describing Sub-Study B (IEEE 112 Method E1 efficiency). DEVIATIONS_LOG D-01 confirms no dynamometer available. Raw CSV 20261024.csv has no torque/speed fields. All 3 session_log.txt confirm has_pump=false.
- **Proposed correction:** Report must state efficiency was never measured and cannot be claimed; title/framing must not imply rewind-quality efficiency assessment
- *logged 2026-12-12T16:38:48-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02-F02 · Methodology change - sensor removal · critical · CONFIRMED-DEFECT
- **Claim / object:** Hall RPM sensor, MAX9814 microphone, and INA226 R-test path removed from app on 2026-08-26 (D-78); two vibration sensors removed, one MPU6050 remains
- **Evidence (paths, lines, values):** DEVIATIONS_LOG.md D-78 lines 1427-1431 (date 2026-08-26); DEVIATIONS_LOG.md lines 231-233 (one MPU on Support-A mount only, rig-leg module on shelf); early_firmware tpqi_rig_modified.ino lines 84-88 shows Hall/flow pulse counters and DHT present; current firmware tpqi_rig.ino lines 358-367 shows PIN_FLOW pinMode retired, flow interrupt retired
- **Independent check:** Verified: early firmware has Hall sensor interrupt (ISR_hall, ISR_flow), DHT22, INA226. Current firmware has PIN_FLOW retired (line 364-367), Hall still sampled but RPM diagnostically useless per D-78. Raw CSV 20261024.csv shows RPM column all NaN/dead. Vibration CSV shows ax1=ay1=az1=0 (two axes dead).
- **Proposed correction:** Document that only 1 of 3 accelerometer axes is live; RPM is a dead field; sound channel removed; INA226 R-test path removed after hardware destruction
- *logged 2026-12-12T16:38:48-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02-F03 · Methodology change - PZEM meter relocation · major · PARTIALLY VERIFIED
- **Claim / object:** PZEM-004T moved from Arduino Mega Serial1 to PC USB on 2026-10-24 (D-167/D-31); effective per-field sample rate dropped from 5 Hz to 1 Hz (D-21)
- **Evidence (paths, lines, values):** DEVIATIONS_LOG.md D-21 lines 314-324 (5 Hz → 1 Hz per-field); DEVIATIONS_LOG.md D-167 (PZEM moved to PC USB); session_log.txt motor #1 line 4-5 shows calibration change at 14:54:28 with PZEM on PC; raw CSV 20261024.csv header has V_age_ms, I_age_ms etc. fields showing per-field age tracking
- **Independent check:** Verified: raw CSV 20261024.csv has per-field age columns (V_age_ms, I_age_ms, P_age_ms, PF_age_ms, HZ_age_ms) confirming non-blocking round-robin reads. Early firmware line 14 shows PZEM on Serial1. Current firmware line 14 also shows Serial1 but D-167 says moved to PC USB - need to verify actual wiring. Session log confirms calibration applied at 14:54:28 on 24 Oct.
- **Proposed correction:** Clarify whether PZEM is read by Arduino or PC; document 1 Hz effective per-field rate vs 5 Hz row rate
- *logged 2026-12-12T16:38:48-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02-F04 · Methodology change - calibration change · major · VERIFIED
- **Claim / object:** CT calibration changed from N=8 loops (25 Jul 2026, refused on 24 Oct) to N=9 loops (24 Oct 2026); two different calibrations applied on test day
- **Evidence (paths, lines, values):** calibration/ct_20260725_1646.json: n_loops=8, a=0.8861, dated 2026-07-25; calibration/ct_20261024_145428.json: n_loops=9, a=1.028702900825992, dated 2026-10-24T14:54:28; calibration/ct_20261024_155437.json: n_loops=9, a=1.0195241252780376, dated 2026-10-24T15:54:37; session_log.txt motor #1 line 4: N=8 calibration REFUSED (belongs to old burned-out unit); line 5: N=9 calibration applied at 14:54:28; session_log.txt motor #2 line 4: N=9 calibration a=1.0195; session_log.txt motor #3 line 4: N=9 calibration a=1.0195
- **Independent check:** Verified: ct_20260725_1646.json has N=8, a=0.8861. ct_20261024_145428.json has N=9, a=1.0287. ct_20261024_155437.json has N=9, a=1.0195. Session logs confirm N=8 refused, N=9 applied to all 3 motors (motor #1 got the 14:54 calibration, motors #2 and #3 got the 15:54 calibration).
- **Proposed correction:** Document that motor #1 used ct_20261024_145428.json calibration while motors #2 and #3 used ct_20261024_155437.json; different CT loop counts (8 vs 9) across historical vs test-day data
- *logged 2026-12-12T16:38:48-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02-F05 · Methodology change - before/after rewind abandoned · critical · VERIFIED
- **Claim / object:** No before/after rewind experiment possible; nameplate serves as per-motor "before" reference (D-02); D-230 confirms no before/after rewind pair
- **Evidence (paths, lines, values):** DEVIATIONS_LOG.md D-02 lines 33-37 (nameplate as before/after reference); DEVIATIONS_LOG.md D-230 line 3bf0b9b (2026-12-02: "no before/after rewind pair, per owner"); session_log.txt all 3 motors tested once after rewinding only; nameplate.json all 3 motors have no pre-rewind data
- **Independent check:** Verified: git commit 3bf0b9b dated 2026-12-02 is D-230 CHECKLIST_v2 with "no before/after rewind pair, per owner". All 3 session folders have only post-rewind measurements. No pre-rewind data exists in raw/ or archive/.
- **Proposed correction:** Report must state rewind quality cannot be assessed via before/after comparison; nameplate deviation is only a proxy, not a measurement of rewind effect
- *logged 2026-12-12T16:38:48-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02-F06 · Methodology change - scope reduction · critical · VERIFIED
- **Claim / object:** Scope reduced from 60-100 motors with IEEE 112 efficiency to 3 motors tested one day, uncoupled, no efficiency claim
- **Evidence (paths, lines, values):** ORIGINAL_SOURCES_READONLY/capstone_folder/Lab Journal.pdf Form 1 (Sub-Study B IEEE 112 E1, 60-100 motors); Capstone_MASTER_PLAN_v2.md (tertiary); session_log.txt 24 Oct 2026: 3 motors, #1 GAMAK 1.5kW, #2 UNKNOWN 1.5kW, #3 KAILSEN 0.74kW, all has_pump=false; raw data spans 14:20-19:35 +03:00 on one day only
- **Independent check:** Verified: Lab Journal.pdf Form 1 describes Sub-Study B with efficiency measurement. Raw data only contains 20261024.csv for test day (plus historical archive). All 3 session logs confirm single-day testing, uncoupled, no efficiency computation possible.
- **Proposed correction:** Title and framing must reflect actual scope: 3-motor screening, not fleet-level rewind quality assessment
- *logged 2026-12-12T16:38:48-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02-F07 · Equipment loss - rig hardware destruction · major · VERIFIED
- **Claim / object:** INA226 R-test on capacitor motor destroyed rig hardware on 2026-08-23 (motor 23082026#2); zero data loss; INA226 path removed from app (D-77, D-78)
- **Evidence (paths, lines, values):** DEVIATIONS_LOG.md D-77 lines 1349-1355 (date 2026-08-23, motor 23082026#2, run capacitor still charged, INA226 across live terminals); DEVIATIONS_LOG.md D-78 lines 1427-1431 (INA226 R-test path removed from app); git commit 19f9a2a dated 2026-11-18 (D-207+D-209 environment cleaned, SSR cut-off)
- **Independent check:** Verified: D-77 dated 2026-08-23 describes hardware destruction. Early firmware has INA226 (lines 81-82). Current firmware does not reference INA226 in slow stream fields. D-78 confirms INA226 path removed from app.
- **Proposed correction:** Document INA226 hardware loss and removal; winding resistance now measured only by manual multimeter entry
- *logged 2026-12-12T16:38:48-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02-F08 · Equipment loss - PZEM ground fault · major · VERIFIED
- **Claim / object:** PZEM ground-fault on 2026-09-16 killed the meter; rig unavailable; PZEM moved to PC USB on 2026-10-24
- **Evidence (paths, lines, values):** DEVIATIONS_LOG.md D-114 (2026-09-16 PZEM ground-fault kills meter); DEVIATIONS_LOG.md D-167 (2026-10-24 PZEM moved to PC USB, 0 failures); session_log.txt motor #1 line 4-5 shows calibration change at 14:54:28 on 24 Oct after earlier refusal
- **Independent check:** Verified: D-114 documents PZEM ground-fault on 2026-09-16. D-167 documents PZEM moved to PC USB on 2026-10-24. Raw data gap: no raw files between 20260912 and 20261024 in raw/ directory, consistent with rig downtime.
- **Proposed correction:** Document PZEM failure and relocation; data gap 12 Sep - 24 Oct consistent with rig unavailability
- *logged 2026-12-12T16:38:48-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02-F01 · Methodology change - dynamometer absent · critical · CONFIRMED-DEFECT
- **Claim / object:** No dynamometer was ever acquired; motor efficiency cannot be measured or claimed.
- **Evidence (paths, lines, values):** D-01 deviation log entry states "No dynamometer, reference analyser, or megohmmeter is available." Initial commit e3d4243 (18 Jul 2026) docs/METHODOLOGY.md describes Sub-Study B (IEEE 112 Method E1) which requires a dynamometer. No dynamometer calibration file exists in ~/Desktop/TPQI_Data/calibration/. All 24 Oct 2026 session logs show no torque field. diagnostics.json shows "rpm_noload": null. Raw CSV slow stream has no RPM column at all.
- **Independent check:** Verified via git log (e3d4243 initial commit), file listing of calibration/ (only CT calibrations), and raw CSV column inspection (no RPM column).
- **Proposed correction:** Remove all efficiency claims from reports; state that mechanical output power cannot be established without a dynamometer.
- *logged 2026-12-12T16:43:58-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02-F02 · Methodology change - before/after rewind abandoned · critical · CONFIRMED-DEFECT
- **Claim / object:** No before/after rewind experiment was performed; nameplate is used as the only "before" reference, which is not a measurement.
- **Evidence (paths, lines, values):** D-02 deviation log entry: "Nameplate deviation used as the 'before/after' reference." All three 24 Oct 2026 session folders contain only post-rewind data. No pre-rewind test data exists in any session folder or archive. session_log.txt for each motor shows a single test session with no pre-rewind baseline.
- **Independent check:** Verified via directory listing of ~/Desktop/TPQI_Data/data/ (only 24102026#1-#3, each with single session) and archive/ (5 older sessions, none with before/after pairs).
- **Proposed correction:** State explicitly that rewind quality cannot be assessed by before/after comparison; nameplate is an unverified reference, not a measurement.
- *logged 2026-12-12T16:43:58-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02-F03 · Methodology change - RPM meter failed · major · CONFIRMED-DEFECT
- **Claim / object:** RPM sensor (Hall A3144 + shaft magnet) failed and was removed; RPM column does not exist in the 24 Oct raw data; no slip or speed-based calculation is possible.
- **Evidence (paths, lines, values):** D-24 and D-78 deviation log entries document Hall sensor unreliability and removal. git commit fd1e391 (Fix #1, D-41, 5 Aug 2026) removed sensor value fabrication. Raw CSV 20261024.csv has NO RPM column (columns: kktc_time, millis, V, I_pzem, P, PF, HZ, T_fan, T_shaft, T_cable, TAMB, V_age_ms, I_age_ms, P_age_ms, PF_age_ms, HZ_age_ms). diagnostics.json shows "rpm_noload": null for all motors.
- **Independent check:** Verified via raw CSV column inspection (16 columns, no RPM) and diagnostics.json files.
- **Proposed correction:** Remove all RPM-dependent calculations (slip, speed-torque curves); state RPM is not measured.
- *logged 2026-12-12T16:43:58-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02-F04 · Methodology change - two vibration sensors reduced to one · major · CONFIRMED-DEFECT
- **Claim / object:** Only one MPU6050 was ever used; two accelerometer axes are dead (all zeros); no rig-leg baseline subtraction is possible.
- **Evidence (paths, lines, values):** D-17 deviation log entry: "Two MPU6050s were planned... What we do instead: One MPU on the Support-A mount only." Firmware comment: "ONE MPU only (per D-17)". Raw vibration CSV 20261024_vib.csv: ax1, ay1, az1 are all 0.0 (1,093,830 zeros each); only ax2, ay2, az2 have live data.
- **Independent check:** Verified via raw vibration CSV inspection (1,093,830 rows; axes 1 all zero).
- **Proposed correction:** State that vibration is single-axis only; no baseline subtraction; bearing defect detection is not possible at 100 Hz sampling.
- *logged 2026-12-12T16:43:58-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02-F05 · Methodology change - PZEM failed and replaced with new calibration · critical · CONFIRMED-DEFECT
- **Claim / object:** PZEM unit killed on 16 Sep 2026; replacement (004T-100A) arrived 24 Oct 2026 with new calibration (n_loops=9 vs old n_loops=8). Old calibration refused. Data before and after are not directly comparable.
- **Evidence (paths, lines, values):** D-147 deviation log entry. calibration_used.json for 24102026#1: first entry (n_loops=8, a=0.8861, dated 2026-07-25) REFUSED: "no PZEM unit label — calibration predates D-116 and belongs to the old (burned-out) unit". Second entry (n_loops=9, a=1.0287..., unit_label="004T-100A") applied from 2026-10-24T14:54:28. ct_20260725_1646.json: n_loops=8, a=0.8861. ct_20261024_145428.json: n_loops=9, a=1.028702900825992.
- **Independent check:** Verified via calibration JSON files and session_log.txt line 4-5.
- **Proposed correction:** Flag all pre-24-Oct data as using a different PZEM unit and calibration; do not combine with 24 Oct data without explicit recalibration disclosure.
- *logged 2026-12-12T16:43:58-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02-F06 · Methodology change - firmware rewritten days before tests · major · CONFIRMED-DEFECT
- **Claim / object:** Major firmware rewrite (watchdog, heartbeat, non-blocking PZEM, 100 Hz vib grid, mic removed) committed 24 Oct 2026 02:37, hours before the first motor test at 14:21.
- **Evidence (paths, lines, values):** git commit b0084f2 (24 Oct 2026 02:37:24): "D-147/D-148: firmware watchdog + heartbeat, non-negative ages, non-blocking PZEM, 100 Hz vib grid, mic removed. Verified on the rig: watchdog trips at 5.1 s, vib 99 Hz, PZEM ages <= 0.4 s." 235 lines changed in tpqi_rig.ino. First motor test session opened at 14:21:52 on 24 Oct 2026.
- **Independent check:** Verified via git show b0084f2 and session_log.txt timestamps.
- **Proposed correction:** Document that all 24 Oct tests used firmware built hours earlier; no soak/burn-in period for the new firmware.
- *logged 2026-12-12T16:43:58-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02-F07 · Methodology change - PZEM moved to PC USB, time-merged · major · CONFIRMED-DEFECT
- **Claim / object:** PZEM moved from Arduino Serial1 to PC USB (/dev/ttyUSB1); data time-merged into S rows by arrival time. Changes synchronization and latency vs earlier data.
- **Evidence (paths, lines, values):** git commit d8cabc1 (24 Oct 2026 03:29): "D-156/D-157: PZEM on its own USB (0/1622 failures vs ~50%), time-merged into S rows." app/pzem_usb.py created (162 lines). Raw CSV shows PZEM fields merged with Arduino data by kktc_time timestamp.
- **Independent check:** Verified via git show d8cabc1 and raw CSV structure.
- **Proposed correction:** Document the PZEM transport change; note that pre-24-Oct data used Arduino Serial1 PZEM reading, not PC USB.
- *logged 2026-12-12T16:43:58-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02-F08 · Methodology change - flow meter removed · minor · CONFIRMED-DEFECT
- **Claim / object:** Flow meter removed from firmware and app; FLOW/FLOWPULSES are dead fields (all zeros). No pump flow measurement exists.
- **Evidence (paths, lines, values):** git commit 4acd8f4 (5 Sep 2026): "D-80 + D-95 + PART O: flow meter removed from firmware + app + wire format." PIN_FLOW, ISR_flow, g_flow_pulses commented out. Raw CSV: FLOW and FLOWPULSES are dead fields (not even in 20261024.csv columns).
- **Independent check:** Verified via git show 4acd8f4 and raw CSV column inspection.
- **Proposed correction:** State that no flow/pump performance measurement exists; pump condition assessment is operator-input only.
- *logged 2026-12-12T16:43:58-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02-F09 · Methodology change - sensor fabrication bug fixed · major · CONFIRMED-DEFECT
- **Claim / object:** Disconnected MAX6675 probes previously emitted 0.0 °C and DHT22 emitted 25.0 °C, indistinguishable from real readings. Fixed in Aug 2026. TAMB is null (not 25.0) in 24 Oct data.
- **Evidence (paths, lines, values):** git commit fd1e391 (5 Aug 2026): "Old: if (isnan(T1)) T1 = 0.0f; if (isnan(T2)) T2 = 0.0f; if (isnan(T3)) T3 = 0.0f; if (isnan(TAMB)) TAMB = 25.0f;" → removed. Raw CSV 20261024.csv: TAMB is entirely null (56042/56042 nulls).
- **Independent check:** Verified via git show fd1e391 and raw CSV TAMB column (all null).
- **Proposed correction:** Flag all pre-fix historical data as potentially containing fabricated 0.0 °C / 25.0 °C readings; TAMB is unmeasured (null) in all 24 Oct data.
- *logged 2026-12-12T16:43:58-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02-F10 · Methodology change - scope frozen, final report on existing evidence only · major · CONFIRMED-DEFECT
- **Claim / object:** No additional testing between 19 Nov and 2 Dec 2026; final report built only on 3 motors from 24 Oct. No phase check, no sweep, no home test.
- **Evidence (paths, lines, values):** D-229 deviation log entry (2026-12-02): "No visit took place between 2026-11-19 and 2026-12-02. The data folder holds only motors 24102026#1–#3, there is no phase check, no sweep, and the home test was not run." Directory listing confirms only 3 motor folders in ~/Desktop/TPQI_Data/data/.
- **Independent check:** Verified via directory listing of data/ and archive/.
- **Proposed correction:** State that n=3 motors, single day, single condition; no fleet-level claims are supported.
- *logged 2026-12-12T16:43:58-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02a-F01 · Equipment & sensors — RPM meter / hall sensor · major · CONFIRMED-DEFECT
- **Claim / object:** The RPM measurement (A3144 Hall sensor on digital pin 2 / INT0) was part of the original design but never worked and was dropped from the data pipeline; no RPM exists in the 24 Oct data.
- **Evidence (paths, lines, values):** Early firmware pin map (ORIGINAL_SOURCES_READONLY/early_firmware/tpqi_rig.txt line 18): "A3144 hall (RPM) digital pin 2 (INT0 external interrupt)". Early firmware slow-stream format line 7 includes RPM field. Current firmware tpqi_rig.ino line 750 still emits Serial.print(RPM,1). app/validator.py line 11: "RPM: Hall channel never worked; handheld tach owns RPM (D-24)". Raw 20261024.csv header (16 columns) contains NO RPM column; validator discards RPM at parse. Git b0084f2 (24 Oct 02:37) firmware rewrite.
- **Independent check:** Read raw/20261024.csv header: 16 columns, no RPM. Confirmed TAMB all nan, no speed field. Early vs current firmware pin map compared directly.
- **Proposed correction:** State in methodology that RPM was never obtained (hall channel never worked); no slip/speed-based calculations are possible; handheld tach readings (if any) are not in the data.
- *logged 2026-12-12T17:05:22-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02a-F02 · Equipment & sensors — vibration sensors / accelerometer axes · major · CONFIRMED-DEFECT
- **Claim / object:** Of the six streamed vibration channels (ax1,ay1,az1,ax2,ay2,az2), ax1/ay1/az1 are identically zero (dead) for all 1,093,830 rows; only ax2/ay2/az2 carry a live ~1 g gravity signal. One MPU's three axes are dead. Original plan had two vibration sensors per rig; D-17 reduced to one MPU; the dead sensor's channels remain as zeros in the wire format.
- **Evidence (paths, lines, values):** Raw/20261024_vib.csv: ax1 zero=1,093,830/1,093,830; ay1 all zero; az1 all zero; ax2/ay2/az2 nonzero with ~0.99 g signal (ax2 ≈ 0.99). Early firmware pin map line 15: "MPU6050 @ 0x68 ... ONE MPU only (per D-17)". app/validator.py line 5 streams 6-axis V line. Inherited narrative E021 claims "two axes dead" — data shows three axes (one full MPU) dead.
- **Independent check:** Independent Python count over all 1,093,830 vibration rows: 3 channels identically zero, 3 live with gravity signature.
- **Proposed correction:** Report that 3 of 6 vibration channels are dead (one MPU's axes), not "two axes"; no rig-leg baseline subtraction; single-axis usable vibration only.
- *logged 2026-12-12T17:05:22-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02a-F03 · Equipment & sensors — INA226 resistance test path · critical · CONFIRMED-DEFECT
- **Claim / object:** The INA226 automated winding-resistance test path existed in early firmware (INA226_WE lib, PIN_RELAY_TEST 23, R-test) and destroyed rig hardware on 2026-08-23 (motor 23082026#2, EMERGENCY STOP). It is now banned (D-77): app discards V_INA/I_INA, though current firmware still contains INA226 code emitting zeros if not wired.
- **Evidence (paths, lines, values):** Early firmware tpqi_rig_modified.ino lines 45, 63, 66, 81-82, 115: INA226 include, addr 0x40, PIN_RELAY_TEST 23, R-test comment. Archive session_log.txt 23082026#2 lines 7 & 11: "EMERGENCY STOP triggered — motor flagged interrupted" on 2026-08-23 (inherited E015 links this to INA226 R-test destroying hardware). Current firmware tpqi_rig.ino lines 43, 62, 65, 96-97 still include INA226; lines 734-759 emit v_ina/i_ina (0 if not wired). app/validator.py line 13: "V_INA/I_INA: INA226 banned (D-77)". Raw 24 Oct data has no V_INA/I_INA columns.
- **Independent check:** Compared early firmware (has active INA226 R-test with relay) vs current firmware (INA226 present but gated by g_ina226_ok, emits 0). Validator discards the fields. Session log shows emergency stops on 2026-08-23.
- **Proposed correction:** Document that the INA226 R-test caused a hardware failure (23 Aug 2026), is banned (D-77), and produces no usable winding-R data; current firmware retains dead INA226 code that should be removed.
- *logged 2026-12-12T17:05:22-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02a-F04 · Equipment & sensors — microphone (MAX9814) / sound · minor · CONFIRMED-DEFECT
- **Claim / object:** The MAX9814 microphone (analog A0) was in the original design but is unusable and removed; SOUND is emitted as literal nan and discarded. No acoustic data exists.
- **Evidence (paths, lines, values):** Early firmware pin map line 20: "MAX9814 mic (envelope) analog A0". app/validator.py line 12: "SOUND: MAX9814 unusable (D-20)". Current firmware line 755: Serial.print(F(",nan")) with comment "SOUND: mic removed (D-148, R3: not measured)". Git b0084f2 (24 Oct 02:37): "mic removed". Raw 24 Oct data has no SOUND column.
- **Independent check:** Firmware pin map vs validator comment vs current firmware emission all agree: mic removed, SOUND=nan, not in data.
- **Proposed correction:** State that sound/acoustic measurement was never obtained; MAX9814 unusable (D-20), removed (D-148).
- *logged 2026-12-12T17:05:22-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02a-F05 · Equipment & sensors — DHT22 ambient temperature · major · CONFIRMED-DEFECT
- **Claim / object:** The DHT22 ambient sensor (digital pin 6) was removed because it broke the firmware clock (dropped Timer0 ticks, slowed millis 2–15 %). TAMB is now sent as NaN (R3: not measured) and is null in all 56,042 rows of 24 Oct data. No 25 °C stand-ins are used.
- **Evidence (paths, lines, values):** Early firmware pin map line 17: "DHT22 (ambient) digital pin 6". Git 46d0e4a (24 Oct 03:07): "DHT22 removed (broke firmware clock); ambient from MAX6675 at day start; no 25 C stand-ins"; firmware lines 715-719: DHT22 removed, TAMB=NAN comment "R3: not measured". Raw/20261024.csv: TAMB nan=56,042/56,042 (all null).
- **Independent check:** Independent count: TAMB column is nan in every one of 56,042 rows. Firmware explicitly sends TAMB=NAN.
- **Proposed correction:** Record TAMB as not measured (null) for the entire 24 Oct campaign; any ambient-temperature correction is impossible from data.
- *logged 2026-12-12T17:05:22-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02a-F06 · Equipment & sensors — flow meter · minor · CONFIRMED-DEFECT
- **Claim / object:** The flow meter (YF-S201 pulse on digital pin 3 / INT1) was removed from firmware, app, and wire format (D-95, 5 Sep 2026). FLOW/FLOWPULSES are dead; no pump flow measurement exists.
- **Evidence (paths, lines, values):** Early firmware pin map line 19: "Flow YF-S201 pulse digital pin 3 (INT1 external interrupt)". Git 4acd8f4 (5 Sep 14:49): "flow meter removed from firmware + app + wire format; FLOW=0.0 / flow_total=0 emitted for wire-compat; requires re-flash". app/validator.py line 14: "FLOW/FLOWPULSES: pump flow meter removed from the project (D-95)". Current firmware lines 730-732: FLOW=0.0f, "FLOW computation retired". Raw 24 Oct data has no FLOW column.
- **Independent check:** Firmware, validator, config, and raw data all agree: flow meter removed, no flow data.
- **Proposed correction:** State no flow/pump-duty measurement exists; pump condition is entered manually via dialog, not measured.
- *logged 2026-12-12T17:05:22-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02a-F07 · Equipment & sensors — dynamometer / torque · critical · CONFIRMED-DEFECT
- **Claim / object:** No dynamometer or torque measurement was ever available or included in the firmware/data. Mechanical output power cannot be established; efficiency cannot be measured.
- **Evidence (paths, lines, values):** No dynamometer/torque appears in early firmware pin map, current firmware, validator, config, or any raw data column. Equipment truth table lists dynamometer as not available. Owner's rules: uncoupled tests only, no locked shaft, no efficiency %. Inherited E010/E018: no dynamometer ever acquired; IEEE 112 Method E1 downgraded.
- **Independent check:** Searched firmware pin map and data columns: no torque/RPM/flow mechanical output channels exist.
- **Proposed correction:** Re-state that efficiency is not measurable; input power = total loss only under uncoupled operation.
- *logged 2026-12-12T17:05:22-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02b-F01 · measurement chain · major · VERIFIED
- **Claim / object:** PZEM-004T was moved from Arduino Serial1 to its own USB-TTL cable on 24 Oct 2026 due to ~50% corrupt replies through Serial1.
- **Evidence (paths, lines, values):** commit d8cabc1 (2026-10-24 03:29:39) diff shows firmware FIRMWARE_BUILD bumped D155→D157 and FIRMWARE_CAPS updated; app/pzem_usb.py docstring lines 1-18: "through the Mega's Serial1 ~50 % of PZEM replies were corrupt... through its own USB cable (Prolific PL2303) 0 of 1,622 frames failed"; app/main.py line 61: self.pzem = PzemUsbReader; raw 20261024.csv has per-field age columns V_age_ms..HZ_age_ms and V non-null from 14:40:55 to 19:35:05 (56,042 rows, 14:20:52–19:35:05)
- **Independent check:** Read pzem_usb.py lines 1-18, 80-145; git show d8cabc1 firmware diff; csv_inspect of raw/20261024.csv (56,042 rows, 16 cols with age columns)
- **Proposed correction:** None needed — documented correctly in code and commit
- *logged 2026-12-12T17:08:53-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02b-F02 · measurement chain · major · VERIFIED
- **Claim / object:** CT loop changed from 8 turns (25 Jul 2026 calibration) to 9 turns (24 Oct 2026) with a replacement PZEM unit; old calibration refused under D-116.
- **Evidence (paths, lines, values):** ct_20260725_1646.json: n_loops=8, dated 2026-07-25T16:46:01, single clamp point pzem_a=9.92/clamp_a=8.79; ct_20261024_145428.json: n_loops=9, dated 2026-10-24T14:54:28, a=1.028702900825992, b=-0.060682836834270226, 6 clamp points 14:51–14:54; calibration_used.json lines 2-22: old refused ("no PZEM unit label — calibration predates D-116 and belongs to the old (burned-out) unit"), new applied_from 2026-10-24T14:35:29; corrections.py lines 121-129: I_true = a·(I_pzem/N_loops)+b, P_true = a·(P_pzem/N_loops), PC only; config.py line 465 DEFAULT_N_LOOPS=8
- **Independent check:** Read ct_20260725_1646.json (13 lines), ct_20261024_145428.json (59 lines), calibration_used.json lines 1-22 and 23-275, corrections.py lines 1-29 and 121-129, config.py line 465
- **Proposed correction:** None needed — documented correctly
- *logged 2026-12-12T17:10:56-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02b-F03 · measurement chain · major · VERIFIED
- **Claim / object:** Firmware D-147/D-148 (02:37) and D-156/D-157 (03:29) on 24 Oct 2026 changed the measurement chain: watchdog/heartbeat, non-blocking PZEM, 100 Hz vib grid, mic removed, then PZEM moved to own USB with time-merge into S rows. Nominal rates 5 Hz slow / 100 Hz vib; measured effective 2.97 Hz slow / 58 Hz vib.
- **Evidence (paths, lines, values):** git log firmware: b0084f2 (D-147/148, 24 Oct 02:37) and d8cabc1 (D-156/157, 24 Oct 03:29); tpqi_rig.ino lines 67-68 (SLOW_INTERVAL_MS=200=5 Hz, VIB_INTERVAL_MS=10=100 Hz), lines 257-258 (FIRMWARE_BUILD D181, FIRMWARE_CAPS DLPF_CONTINUOUS=44Hz DLPF_BURST=94Hz FLOW=off AGES=on HEARTBEAT=5000ms TAMB=removed); raw/20261024.csv: 56,042 rows span 18,852.7 s → 2.97 Hz, V non-null 2.65 Hz; raw/20261024_vib.csv: 1,093,830 rows → 58.02 Hz effective, ax1/ay1/az1 all zero (dead), ax2/ay2/az2 live, 90 frozen rows
- **Independent check:** Read firmware lines 67-68, 255-258, 82-84, 508; git log firmware reverse; run_python sampling computation on both raw CSVs
- **Proposed correction:** None needed
- *logged 2026-12-12T17:12:51-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02b-F04 · measurement chain · major · VERIFIED
- **Claim / object:** PZEM killed by ground-fault on 16 Sep 2026; data gap 12 Sep → 24 Oct 2026; replacement PZEM-004T-100A with N=9 calibration applied same day.
- **Evidence (paths, lines, values):** raw/ directory: last pre-gap file 20260912.csv (15065 rows, 14:07:51–15:40:24), next file 20261024.csv (56042 rows, 14:20:52–19:35:05), no files dated 20260913–20261023; ct_20261024_145428.json dated 2026-10-24T14:54:28 (N=9); DEVIATIONS_LOG D-114 (PZEM ground-fault killed meter), D-116 (per-unit calibration gate, 2026-10-23, trigger = new PZEM arrives 24 Oct replacing unit killed 16 Sep), D-167 (PZEM Mega→PC USB)
- **Independent check:** list_files raw/ (gap confirmed); read_file ct_20261024_145428.json (dated line); read_file DEVIATIONS_LOG lines 4523-4528 (D-116 trigger)
- **Proposed correction:** None needed
- *logged 2026-12-12T17:15:46-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02c-F01 · scope_change · critical · CONFIRMED-DEFECT
- **Claim / object:** Sample reduced from 60–100 motors to 3 motors (one day, 24 Oct 2026)
- **Evidence (paths, lines, values):** report.tex:1481 "60--100-motor sample"; D-06:83 "full 60–100 sample"; data/24102026#1-#3 = exactly 3 session folders, all dated 24 Oct 2026; session_log.txt per motor confirms uncoupled, no dynamometer, no tachometer
- **Independent check:** Directory listing of ~/Desktop/TPQI_Data/data/ shows exactly 3 folders (24102026#1, #2, #3); each has nameplate.json, inspection.json, session_log.txt dated 24 Oct 2026
- **Proposed correction:** Report the n=3 limitation prominently; no fleet-ranking or statistical generalisation claims are supportable
- *logged 2026-12-12T17:28:25-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02c-F02 · method_change · critical · CONFIRMED-DEFECT
- **Claim / object:** Efficiency measurement changed from IEEE 112 Method E1 to measured loss lower bound; no efficiency % claimed
- **Evidence (paths, lines, values):** D-01:19-21 (no dynamometer; nameplate + caliper physics instead); D-26:394-398 (loss segregation instead of efficiency); D-210:6593 (2026-11-18, strict lower bound headline); loss_budget.py:2 "No efficiency % anywhere (R12)", line 5 "STRICT lower bound"; noload_sweep.py:1-11 (IEEE 114-2010 §7.3.3 opened 2026-11-18)
- **Independent check:** Read loss_budget.py and noload_sweep.py directly; confirmed "STRICT lower bound" and "No efficiency % anywhere" strings present
- **Proposed correction:** State explicitly that efficiency cannot be measured or claimed; report only measured loss lower bounds
- *logged 2026-12-12T17:28:25-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02c-F03 · method_change · critical · CONFIRMED-DEFECT
- **Claim / object:** Before/after rewind replaced by nameplate as per-motor "before" reference; no paired pre/post-rewind measurement
- **Evidence (paths, lines, values):** D-02:35-37 (nameplate serves as per-motor "before"; post-rewind is "after"); D-230 (git d0e4c03, 2026-12-02, "no before/after rewind pair, per owner"); nameplate.json present for all 3 motors; no pre-rewind measurement files in any session folder
- **Independent check:** Directory listing of data/24102026#N/ shows nameplate.json but no pre-rewind measurement files
- **Proposed correction:** Label nameplate as a factory-spec reference, not a measured "before"; δ from nameplate is a deviation metric, not a rewind-quality improvement metric
- *logged 2026-12-12T17:28:25-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### P02c-F04 · method_change · major · CONFIRMED-DEFECT
- **Claim / object:** TPQI v1 retired; TPQI v2 = rewind equivalence against motor-specific reference (D-199, 2026-11-07)
- **Evidence (paths, lines, values):** D-199:6357-6361 (v1 Eq 4.18-4.22 retired; v2 rewind equivalence; mission 2026-11-07); tpqi.py:1-6 (v1 legacy, report Eq 4.18-4.22); tpqi_v2.py:1-8 (v2 verdict, retirement reasons documented)
- **Independent check:** Read tpqi.py and tpqi_v2.py docstrings directly; confirmed v1 legacy vs v2 verdict distinction
- **Proposed correction:** Document that v1 is legacy/not validated; v2 is the only defended verdict; v1 sub-scores pinned at 0/100 on all three motors
- *logged 2026-12-12T17:28:25-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### H01b-F01 · historical data catalogue · major · CONTRADICTED
- **Claim / object:** August–September 2026 raw day files contain usable electrical measurements comparable to 24 Oct 2026
- **Evidence (paths, lines, values):** 20260803.csv/20260805.csv empty (0 rows). 20260823.csv: P>0 with I_pzem=0 in 36,681/43,051 rows (85%); I_pzem spikes to 87.589 A; P max 7,264.8 W; RPM garbage to 3,900. 20260830.csv: V/I_pzem/P/PF/HZ all zero for 22,951 rows. 20260912.csv: electrical channels zero→NaN, TAMB NaN throughout. rejected.log: 72 Aug entries (all 23 Aug, RPM garbage 6,900/9,900) and 358 Sep entries (all 12 Sep, V=0, RPM=2,047.75, TAMB=nan).
- **Independent check:** Own Python (pandas) row-level inspection of all five Aug–Sep day-file pairs; exact counts and ranges computed directly from raw CSVs.
- **Proposed correction:** Mark all Aug–Sep electrical data as NOT comparable with 24 Oct 2026; do not pool. Different CT loop (8 vs 9 turns), replaced PZEM, different firmware, different schemas.
- *logged 2026-12-12T17:47:48-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### H01b-F02 · historical data catalogue · major · CONTRADICTED
- **Claim / object:** Vibration data in Aug–Sep files is a calibrated, 100 Hz, 6-axis measurement
- **Evidence (paths, lines, values):** 20260823_vib.csv: ax1/ay1/az1 all zero; ax2/ay2/az2 live (~1 g gravity offset); rows grouped by identical timestamp, median 3 rows/ts, max 21, implied effective fs ≈ 39 Hz not 100 Hz. 20260830_vib.csv: all six channels zero. 20260912_vib.csv: ax1/ay1/az1 zero; ax2/ay2/az2 live.
- **Independent check:** Own Python: per-axis nonzero counts, per-timestamp row grouping, span-based effective sample rate.
- **Proposed correction:** Describe as single live axis, gravity-referenced, ~39 Hz effective sample rate, burst-structured, uncalibrated; not comparable as a 100 Hz 6-axis measurement.
- *logged 2026-12-12T17:47:48-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### H01b-F03 · historical data catalogue · minor · SUPPORTED
- **Claim / object:** No acquisition occurred on 3 Aug and 5 Aug 2026
- **Evidence (paths, lines, values):** 20260803.csv and 20260805.csv (and their _vib pairs) are header-only: 0 data rows each, 87 B / 42 B file sizes.
- **Independent check:** Row count and file size from raw files directly.
- **Proposed correction:** Record 3 Aug and 5 Aug 2026 as no-data days in the historical catalogue.
- *logged 2026-12-12T17:47:48-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### H01b-F04 · historical data catalogue · major · SUPPORTED
- **Claim / object:** Channel schemas differ across Aug–Sep files and vs 24 Oct
- **Evidence (paths, lines, values):** 20260823.csv: 17 columns (V,I_pzem,P,PF,HZ,RPM,T1,T2,T3,TAMB,SOUND,FLOW,FLOWPULSES,V_INA,I_INA). 20260830.csv: 13 columns (no age cols, no RPM/T1-T3/SOUND/V_INA/I_INA; has T_fan,T_shaft,T_cable). 20260912.csv: 16 columns (adds V_age_ms..HZ_age_ms). Vibration: all 8-column.
- **Independent check:** csv_inspect column lists for each file.
- **Proposed correction:** Document schema per dataset; do not assume a common schema across historical data.
- *logged 2026-12-12T17:47:48-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### H01b-F05 · historical data catalogue · info · SUPPORTED
- **Claim / object:** TAMB is null in later historical files (30 Aug, 12 Sep) but live on 23 Aug
- **Evidence (paths, lines, values):** 20260823.csv TAMB: 29–36 °C live. 20260830.csv TAMB constant 25.0 °C. 20260912.csv TAMB: NaN throughout. This breaks EQ-01/19/20/46 (ambient-temperature correction) for those sessions.
- **Independent check:** Own Python describe() on TAMB column per file.
- **Proposed correction:** Flag TAMB as unavailable for 30 Aug and 12 Sep; ambient-corrected equations cannot be applied.
- *logged 2026-12-12T17:47:48-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### H01c-F01 · Historical data catalogue · info · SUPPORTED
- **Claim / object:** Archive pre_2026-10-24/ contains exactly 5 motor test sessions: 24072026#1, 23082026#2, 23082026#3, 30082026#4, 12092026#6, plus MANIFEST.json (SHA-256 per file) and README.md. All tested before 2026-10-24 on firmware/code with known faults (D-147…D-171), hidden from TPQI scores/fleet statistics.
- **Evidence (paths, lines, values):** MANIFEST.json (8489 B) lists 86 files across 5 sessions; README.md states "Archived motors (D-172)... Tested before 2026-10-24 on firmware/code with known faults (DEVIATIONS_LOG D-147…D-171). Kept byte-for-byte (SHA-256 per file in MANIFEST.json), hidden from TPQI, scores and fleet statistics." Directory listing confirms 5 session folders.
- **Independent check:** Read MANIFEST.json keys and directory listing; counted 5 session folders and 86 manifest entries.
- **Proposed correction:** None needed; catalogue is accurate.
- *logged 2026-12-12T17:55:21-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### H01c-F02 · Historical data catalogue · major · SUPPORTED
- **Claim / object:** Only 2 of 5 archive sessions produced usable electrical raw data; 3 sessions have zero or near-zero electrical readings. Session #1 (24 Jul, GAMAK 1.5 kW): motor never ran (I=0, P=0.1875 W constant, V~236 V). Session #2 (23 Aug, unknown 2.2 kW): motor ran at no-load (I~8.7-9.4 A, P~681-740 W, PF~0.39). Session #3 (23-30 Aug, UNKNOWN 1.5 kW): all electrical zero (79 rows), different temp schema. Session #4 (30 Aug, UNKNOWN 1.1 kW): all electrical zero (5894 rows), different temp schema. Session #6 (12 Sep, UNKNOWN 1.1 kW): NO raw CSV files at all.
- **Evidence (paths, lines, values):** csv_inspect of raw_coldstart/raw_noload/raw_cycling/raw_operational for each session. Session #1: raw_coldstart 24054 rows, raw_noload 1459 rows, raw_cycling 896 rows, raw_operational 175810 rows, all I=0. Session #2: raw_coldstart 6783 rows, raw_noload 296 rows, raw_cycling 840 rows, raw_operational 1185 rows with I up to 9.6 A, P up to 804 W. Session #3: raw_coldstart 79 rows all V=I=P=PF=0. Session #4: raw_coldstart 5894 rows all V=I=P=PF=0. Session #6: directory listing shows no *.csv files.
- **Independent check:** Re-ran csv_inspect on all raw CSVs; verified I/P/PF columns are identically zero for sessions #1, #3, #4 and absent for #6; session #2 operational shows real current/power.
- **Proposed correction:** None.
- *logged 2026-12-12T17:55:21-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### H01c-F03 · Historical data catalogue · major · SUPPORTED
- **Claim / object:** The tar.gz backup data_backup_before_D172_20261024.tar.gz (2,909,516 bytes) is a byte-for-byte integrity-preserving copy of the archive: all 86 manifest entries are present as tar members, all SHA-256 hashes match MANIFEST.json exactly (0 mismatches), and all match the extracted disk copies (0 disk mismatches). No files are missing, extra, or altered.
- **Evidence (paths, lines, values):** Opened tar.gz with tarfile, extracted to temp dir, computed SHA-256 of each member, compared to MANIFEST.json and to disk copies. Result: 86/86 manifest entries present, 0 hash mismatches vs manifest, 0 vs disk, 0 missing, 0 extra.
- **Independent check:** Independent Python script computed hashes; all 86 matched.
- **Proposed correction:** None.
- *logged 2026-12-12T17:55:21-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### H01c-F04 · Historical data catalogue · minor · SUPPORTED
- **Claim / object:** Archive sessions use two different temperature schemas: sessions #1 and #2 use T1/T2/T3 (°C); sessions #3 and #4 use T_fan/T_shaft/T_cable (°C). Session #1's raw_operational includes a SOUND column; sessions #2-4 do not. Session #2's raw_cycling includes cycle/t_on_s columns; session #1's raw_cycling also has cycle/t_on_s.
- **Evidence (paths, lines, values):** csv_inspect column headers for each raw CSV. Session #1: ['t_s','V','I','P','PF','RPM','T1','T2','T3'] (+SOUND in operational). Session #2: same + state column in noload. Sessions #3/#4: ['t_s','V','I','P','PF','T_fan','T_shaft','T_cable'].
- **Independent check:** Read column headers directly from csv_inspect output for all raw CSVs.
- **Proposed correction:** None.
- *logged 2026-12-12T17:55:21-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### H02-F01 · historical electrical comparability · critical · CONFIRMED-DEFECT
- **Claim / object:** Historical raw day files (9 Jul–12 Sep 2026) are electrically unusable for comparison with 24 Oct: most are all-zero, and the live ones contain extreme current spikes (I up to 87.6 A, P up to 7.3 kW) on ~10 A nameplate motors, plus PF=1 with zero current.
- **Evidence (paths, lines, values):** Independent run_python on all 18 historical raw CSVs: 20260718/0830/0912 all-zero (frac_V_zero=1.0); 20260725 I_max=82.33 A P_max=4263 W; 20260823 I_max=87.59 A P_max=7264 W; 20260719 PF mean 0.919 with I mean 0.001 A.
- **Independent check:** Recomputed mean/std/min/max/zero-fractions for V, I_pzem, P, PF from raw CSVs with own pandas (no project imports).
- **Proposed correction:** Reject all historical electrical data for comparison with 24 Oct; document per-file reason.
- *logged 2026-12-12T18:18:35-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### H02-F02 · calibration change · critical · CONFIRMED-DEFECT
- **Claim / object:** CT calibration changed between historical period and 24 Oct: turns 8→9 and gain a changed (0.8861 → ~1.02), with offset b introduced (−0.0607 then 0.0). The 25 Jul calibration (n=8, single clamp point) was refused on 24 Oct because it predates D-116 and belongs to the burned-out PZEM unit.
- **Evidence (paths, lines, values):** ct_20260725_1646.json (n_loops=8, a=0.8861, b=0.0, one clamp reading pzem 9.92 vs clamp 8.79); ct_20261024_145428.json (n_loops=9, a=1.0287, b=−0.0607, 4 clamp readings); ct_20261024_155437.json (n_loops=9, a=1.0195, b=0.0, same 4 readings). session_log 24102026#1 line 4: calibration refused.
- **Independent check:** Read calibration JSONs directly; compared fields.
- **Proposed correction:** Never combine historical (N=8, a=0.8861) currents with 24 Oct (N=9, a≈1.02) without re-deriving; both are non-traceable single-point clamp comparisons anyway.
- *logged 2026-12-12T18:18:46-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### H03-F01 · Temperature / thermocouples · major · CONFIRMED-DEFECT
- **Claim / object:** Historical thermocouple channels are reliable and show real motor heating
- **Evidence (paths, lines, values):** Own pandas census of all 18 historical slow-stream day files + 24 Oct (run_python, no project imports). 0709-0713: T1=T2=T3=26.0°C CONSTANT (pinned at ambient, no heating); 0719: T3 spikes to 1177°C with 240 zero readings; 0723: all-electrical-zero; 0725: T1 up to 88.75 with zeros; 0726: T1 up to 69.5; 0823: T1 spikes to 161°C; 0830/1024: TAMB all NaN/constant 25.0 (probe failure); 1024_pzem: no temperature columns. Only 0719, 0723, 0725, 0726 show partial real heating curves (T1 30.75→58.75, T2 31.75→73.0 on 0719).
- **Independent check:** Recomputed min/max/zero/NaN/const counts per temperature channel per file directly from raw CSVs.
- **Proposed correction:** Flag T1/T2/T3/TAMB as unreliable in historical data; do not use for heating-curve or thermal conclusions. On 24 Oct, T_fan/T_shaft have isolated 2-sample spikes (675.25, 481.25°C) = probe failures, not real heating.
- *logged 2026-12-12T18:33:55-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### H03-F02 · Vibration / MPU6050 · critical · CONFIRMED-DEFECT
- **Claim / object:** Six-axis vibration at 100 Hz is being recorded
- **Evidence (paths, lines, values):** Own census of all 17 _vib.csv files + 24 Oct (run_python). ax1, ay1, az1 are ALL ZERO in every file including 24 Oct (e.g. 0718: 704,149 rows all zero; 1024: all zero). Only ax2, ay2, az2 are live = single MPU's 3 axes, not two MPUs / six axes. 0714: all 80,627 rows all axes zero (completely dead).
- **Independent check:** Per-axis zero/NaN/const/min/max/mean/std computed directly from raw vibration CSVs.
- **Proposed correction:** Correct all documentation/claims: only 3 vibration axes are live (single MPU), 3 axes are dead. Do not report 6-axis vibration.
- *logged 2026-12-12T18:33:55-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### H03-F03 · Vibration / MPU6050 · major · CONFIRMED-DEFECT
- **Claim / object:** Vibration amplitudes are within the MPU6050 ±2 g range without saturation
- **Evidence (paths, lines, values):** Own census: live axes (ax2, ay2, az2) clip at exactly ±2.0000 g on 0718, 0719, 0725, 0823, 0830, 0912, 1024 (min=-2.0, max≈1.9999). std up to 0.38 g on 0830/0912. 0723/0726 ax2 frozen at ~1.00 g (std 0.002-0.004) = static/motor off.
- **Independent check:** Per-axis min/max/std computed directly from raw vibration CSVs; clipping at ±2.0 g confirms range saturation.
- **Proposed correction:** Treat live-axis vibration as range-saturated (±2 g) on several days; cannot trust peak amplitudes. Frozen periods (ax2≈1.00 g) indicate sensor/motor-off, not real vibration.
- *logged 2026-12-12T18:33:55-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### H03-F04 · Vibration sampling / aliasing · major · CONFIRMED-DEFECT
- **Claim / object:** Vibration sampled at a reliable 100 Hz, suitable for FFT/motor-frequency analysis
- **Evidence (paths, lines, values):** Own timestamp analysis: kktc_time repeats within a file (med_dt=0 s, est_Hz=NaN) — timestamps do not give a reliable sample rate. Nominal 10 ms (100 Hz) per serial format, but effective ~52.6 Hz early era measured elsewhere; DLPF 44 Hz → Nyquist 22 Hz. 24 Oct vibration has 20,631 NaN gaps per axis. No reliable fs established from raw data.
- **Independent check:** Timestamp diff median = 0 s (repeated timestamps); NaN gaps counted per axis on 24 Oct.
- **Proposed correction:** Do not claim 100 Hz sampling. Sample rate is not reliably established from timestamps; DLPF 44 Hz limits usable bandwidth to <22 Hz; NaN gaps break uniformity. FFT results from historical vibration are not trustworthy.
- *logged 2026-12-12T18:33:55-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### H03-F05 · Temperature / 24 Oct primary · minor · CONFIRMED-DEFECT
- **Claim / object:** 24 Oct T_fan/T_shaft/T_cable show sustained high temperatures
- **Evidence (paths, lines, values):** Own analysis of 20261024.csv: T_fan max=675.25°C and T_shaft max=481.25°C are each isolated 2-sample spikes (neighbors ~32-33°C); runs >100°C length exactly 2. T_cable clean (max 49.25°C). TAMB all NaN (dead field).
- **Independent check:** Counted values ≥100/200/400/600°C and runs of consecutive >100°C samples directly from raw 24 Oct CSV.
- **Proposed correction:** Mark the 675.25°C (T_fan) and 481.25°C (T_shaft) readings as single-sample probe failures, not real temperatures. TAMB is NaN throughout 24 Oct.
- *logged 2026-12-12T18:33:55-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### H04-F01 · Historical data / cross-generation motor model · major · SUPPORTED
- **Claim / object:** Same motor model tested across generations (July 2026 vs 24 Oct 2026) with different rewind wire gauge — a direct rewind-quality comparison the project never reported.
- **Evidence (paths, lines, values):** nameplate.json: 24072026#1 = GAMAK 1.5 kW, 230 V, 10 A, 2890 rpm, wire 0.98 mm, R 2.0 Ω (July). 24 Oct #1 = GAMAK 1.5 kW, 230 V, 10 A, 2890 rpm, wire 0.70 mm, R 2.2 Ω (24 Oct). Identical manufacturer/power/voltage/current/speed; wire gauge differs 0.98→0.70 mm (−29%), R differs 2.0→2.2 Ω (+10%).
- **Independent check:** Read all six archive + three 24 Oct nameplate.json files directly; compared fields programmatically.
- **Proposed correction:** Report the July vs 24 Oct GAMAK 1.5 kW pair as a cross-generation rewind-quality indicator (wire gauge down 29%, R up 10%), flagged as n=1 pair, not a statistical finding.
- *logged 2026-12-12T18:48:15-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### H04-F02 · Historical data / power factor behaviour · major · SUPPORTED
- **Claim / object:** PF behaviour across generations: July baseline PF ~0.05 (near-zero load, no motor), 24 Oct motors show PF 0.21–0.52 (loaded, uncoupled). Historical data contains a real PF spread that was never reported or interpreted.
- **Evidence (paths, lines, values):** Raw CSVs: 20260709–20260713 PF_mean 0.049–0.050, PF_max 0.10–0.12 (V~230 V, I~0.046 A, P~0.5 W — no motor connected, just meter noise). 24 Oct: #1 PF 0.207, #2 PF 0.341, #3 PF 0.515 (independent recomputation from raw_operational.csv).
- **Independent check:** Recomputed PF mean/min/max from raw CSVs with own pandas; no project imports.
- **Proposed correction:** Report PF as a motor-loading indicator: near-zero PF with no motor (July) vs 0.21–0.52 with motors (24 Oct). Do not interpret as efficiency.
- *logged 2026-12-12T18:48:20-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### H04-F03 · Historical data / faults and data-quality lessons · critical · SUPPORTED
- **Claim / object:** The old data contains unreported faults: PZEM burned out 16 Sep (data gap 13 Sep–23 Oct), non-physical current spikes to 87.6 A with P>0 at I=0 (20260823), all-electrical-zero sessions (20260723, 20260830, 20260912), and a 4.15M-row file (20260718) indicating runaway logging. None were reported as faults in the final reports.
- **Evidence (paths, lines, values):** Raw CSVs: 20260823.csv I_max=87.59 A, P_max=7264 W, PF=0.00 throughout; 20260725.csv I_max=82.33 A; 20260723/20260830 all V=I=P=0; 20260912 zero→NaN; session_log 23082026#2 records EMERGENCY STOP at 17:43:43. DATA_INVENTORY.csv marks these REJECT.
- **Independent check:** Recomputed I_max, P_max, PF from raw CSVs; read session_log.txt for emergency stop.
- **Proposed correction:** Add a data-quality/faults section to the report: PZEM failure 16 Sep, spike events, zero sessions, emergency stop, and the resulting data gap; treat all pre-24-Oct electrical data as unusable for motor performance.
- *logged 2026-12-12T18:49:55-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### I01-F01 · Independence of audit scripts · info · SUPPORTED
- **Claim / object:** Classification of all 51 calc_*.py audit scripts: 3 import project code (verify_all), 2 read equation_register.py as text only, ~38 are first-principles on raw data, ~8 are environment probes.
- **Evidence (paths, lines, values):** nemotron_outputs/scratch/calc_*.py inventory (51 files); calc_1797109130/133/140 import app.equation_register.verify_all; calc_1797109464/9480 open equation_register.py as text; rest use only pandas/numpy/scipy/json/hashlib on raw CSVs.
- **Independent check:** Read every calc_*.py file header and imports; confirmed zero project imports in first-principles files.
- **Proposed correction:** None needed; classification recorded in I01_report.md §2 and deliverable 05 independence section.
- *logged 2026-12-12T19:16:15-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### I01-F02 · Independence of audit scripts · info · SUPPORTED
- **Claim / object:** No calc_*.py file re-implements project function text (difflib max similarity 0.179, only against __init__.py stub). No substantive code sharing with corrections.py, power_analysis.py, vibration_metrics.py, fft_vibration.py, calibration.py, noload_sweep.py, tpqi_v2.py, etc.
- **Evidence (paths, lines, values):** difflib.SequenceMatcher comparison of every non-project-tool calc file against every project app/*.py file.
- **Independent check:** difflib comparison performed; max ratio 0.179 (trivial stub match).
- **Proposed correction:** None needed.
- *logged 2026-12-12T19:16:15-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### I01-F03 · Independence of audit scripts · major · SUPPORTED
- **Claim / object:** P = V × I × PF relationship independently confirmed from raw PZEM data: mean P/(V×I×PF) ≈ 1.000 across all 3 motors (motor 1: 0.9966, motor 2: 1.0005, motor 3: 1.0015), max |ratio−1| ≤ 0.025, 99.7% within 5%.
- **Evidence (paths, lines, values):** Raw 20261024_pzem.csv and per-motor raw_operational.csv; run_python first-principles pandas computation (no project imports).
- **Independent check:** Re-derived P/(V×I×PF) from raw CSVs independently; matches PZEM-reported P within 2.5%.
- **Proposed correction:** None needed; recorded in I01_report.md §4.1 and §6.
- *logged 2026-12-12T19:16:15-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### I01-F04 · Independence of audit scripts · major · SUPPORTED
- **Claim / object:** CT calibration independently re-derived: I_true = 1.028703 × (I_pzem / 9) − 0.060683, RMSE = 0.0202 A (n=4 clamp-vs-PZEM paired readings). The /9 loop factor is required (model without /9 gives a=0.1143, physically wrong).
- **Evidence (paths, lines, values):** ct_20261024_145428.json calibration file; run_python first-principles linear regression.
- **Independent check:** Least-squares fit on raw paired readings; confirms project's n_loops=9, a≈1.0287, b≈−0.0607.
- **Proposed correction:** None needed; recorded in I01_report.md §4.2 and §6.
- *logged 2026-12-12T19:16:15-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### I01-F05 · Independence of audit scripts · major · SUPPORTED
- **Claim / object:** Vibration sampling rate independently measured as ≈25.64 Hz from unique timestamps (not ~100 Hz claimed); ax1/ay1/az1 always 0 (single MPU, 3 live axes); ax2 clips at ±2.0000 g; 20,631 NaN per axis (≈1.9%).
- **Evidence (paths, lines, values):** Raw 20261024_vib.csv; run_python first-principles timestamp analysis.
- **Independent check:** Unique-timestamp diff and millis analysis on raw vibration CSV; contradicts project ~100 Hz claim.
- **Proposed correction:** None needed; recorded in I01_report.md §4.3 and §6.
- *logged 2026-12-12T19:16:15-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04a-EQ02 · Equation register — electrical · major · IMPLEMENTATION DOES NOT MATCH THEORY
- **Claim / object:** EQ-02 Pouillet's law (R = 4ρL/(πd²)) is used to compute r_nominal_ohm reported in nameplates
- **Evidence (paths, lines, values):** app/tpqi.py:144-157 implements r_nominal_from_caliper (Pouillet's law). But nameplate.json r_nominal_ohm values (M1=2.2, M2=2.3, M3=2.85 Ω) come from raw_resistance.json with source='multimeter' (multimeter 0.1 Ω on 2–5 Ω windings). N_turns and mean turn length are NOT recorded anywhere, so Pouillet's law cannot be applied to produce these values.
- **Independent check:** Read raw_resistance.json for all 3 motors: each has only R_meas_ohm, source='multimeter', temps_at_entry_c. No N_turns or mean_turn_length fields exist in nameplate.json or raw_resistance.json.
- **Proposed correction:** Either record N_turns and mean turn length per motor and apply Pouillet's law, or relabel r_nominal_ohm as multimeter-measured (not computed by EQ-02). EQ-02 formula itself is correct but unused for reported values.
- *logged 2026-12-12T19:30:49-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04a-EQ10 · Equation register — electrical · minor · CORRECT WITH CONDITIONS
- **Claim / object:** EQ-10 P_cu = I²·R_hot correctly computes copper loss
- **Evidence (paths, lines, values):** app/power_analysis.py:analyse_loaded applies P_cu = I²·R_hot. Independent recomputation: M1 P_cu range 42–479 W, P_cu/P_input mean 0.435; M2 and M3 similar. Formula is Joule's law, correct for RMS current at 50 Hz (skin effect negligible).
- **Independent check:** Recomputed P_cu = I²·R_hot for all 3 motors from raw_operational.csv; R_hot via EQ-01/09 temperature correction. Results physically plausible (copper loss < input power).
- **Proposed correction:** Document conditions: RMS current, R_hot at operating temperature, skin effect negligible at 50 Hz. R_hot depends on T_shaft as a proxy for winding temperature (unverified assumption).
- *logged 2026-12-12T19:30:49-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04a-EQ11 · Equation register — electrical · major · CORRECT WITH CONDITIONS
- **Claim / object:** EQ-11 S=V·I, Q=√(S²−P²) correctly computes apparent/reactive power
- **Evidence (paths, lines, values):** app/power_analysis.py computes S=V·I and Q=√(S²−P²). Independent check: P/(V·I·PF) ratio ≈ 0.9966–1.0005 across motors, PF=P/S consistent. BUT these assume sinusoidal voltage/current; capacitor-run (PSC) motors draw non-sinusoidal current, so S=VI and Q=√(S²−P²) are not strictly valid (IEEE 1459 defines different quantities for non-sinusoidal).
- **Independent check:** Recomputed S, Q, PF=P/S for all 3 motors from raw_operational.csv; ratios confirm internal consistency but not physical validity under non-sinusoidal conditions.
- **Proposed correction:** Add condition: valid only for sinusoidal waveforms. For PSC motors with non-sinusoidal current, S=VI overstates apparent power and Q=√(S²−P²) mixes distortion and reactive power. IEEE 1459-2010 (paywalled, unverified) is cited but not accessible.
- *logged 2026-12-12T19:30:49-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04a-EQ49 · Equation register — electrical · major · CORRECT WITH CONDITIONS
- **Claim / object:** EQ-49 meter phase-error bound is sound
- **Evidence (paths, lines, values):** app/meter_check.py:phase_error_bound implements |Δφ| ≤ (max(|P_c|, |P_c−tanδ_max·Q_c|) + 0.1)/Q_c. Independently verified: case 1 dphi=0.002302 rad matches expected; case 2 dphi=0.009360 rad; phase_term_w=35.30 W matches hand calc. BUT tanδ_max=0.002 is marked UNSOURCED in code (D-222); no capacitor datasheet exists in the project.
- **Independent check:** Recomputed phase_error_bound for both test cases from meter_check.py source; both match. Confirmed tanδ_max=0.002 has no source citation.
- **Proposed correction:** Source tanδ_max from a capacitor datasheet or mark the bound as dependent on an unsourced assumption. The PZEM phase error cannot be bounded tighter than the unsourced tanδ_max allows.
- *logged 2026-12-12T19:30:49-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04a-CT · Equation register — electrical · major · CORRECT WITH CONDITIONS
- **Claim / object:** CT calibration I_true = a·(I_pzem/N_loops) + b correctly applied
- **Evidence (paths, lines, values):** app/corrections.py:correct_current applies I_true = a·(I_pzem/N_loops) + b; correct_power applies P_true = a·(P_pzem/N_loops) (b NOT applied to P — documented limitation). Motor 1 initially used a refused calibration (old unit, n_loops=8, a=0.8861) from 14:35:29, then corrected at 14:54:28. Motor 2/3 use n_loops=9, a=1.0195, b=0.0 from 14:54:28.
- **Independent check:** Verified calibration_used.json history for all 3 motors. Confirmed raw_operational.csv I values are CT-corrected (match I_pzem/9·a ≈ 8.8A). Confirmed b offset not applied to P (documented design choice).
- **Proposed correction:** Document that P correction omits b (requires V·PF at correction time, unavailable). Flag Motor 1's early data (14:35–14:54) as using a refused/old-unit calibration — treat as suspect.
- *logged 2026-12-12T19:30:49-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04a-NOLOAD · Equation register — electrical · minor · CORRECT WITH CONDITIONS
- **Claim / object:** No-load input = total loss (uncoupled, all input power is loss)
- **Evidence (paths, lines, values):** app/power_analysis.py:analyse_no_load treats P_input_no_load as total loss (iron + friction + windage + copper at no-load current). Independent recomputation: M1 P_mean=412.47 W, M2 P_mean=629.85 W, M3 P_mean=223.82 W at no-load.
- **Independent check:** Recomputed no-load steady-state P from raw_noload.csv for all 3 motors; all input power is loss since shaft is uncoupled (mechanical output = 0).
- **Proposed correction:** Document condition: valid only for uncoupled no-load test. Does not separate iron vs friction/windage vs copper components (IEEE 112 Method B segregation not performed).
- *logged 2026-12-12T19:30:49-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04c-VIB01 · vibration / signal processing · critical · CONTRADICTED
- **Claim / object:** The vibration stream samples at 100 Hz (nominal), giving Nyquist = 50 Hz, sufficient to capture the 1× shaft frequency (~47 Hz at 2800 rpm) and bands up to 20 Hz.
- **Evidence (paths, lines, values):** Raw file `~/Desktop/TPQI_Data/raw/20261024_vib.csv`, 1,093,830 rows over 18.85 s of PC-receive time. The `millis` column (Arduino) shows 5 reset points and within-segment median dt = 17 ms → effective fs ≈ 58.8 Hz from unique millis; segment-wise fs_eff = 93.8–98.8 Hz. Multiple rows share identical `kktc_time` (median 3 rows/timestamp, max 43), so the true sample interval is not uniform and not 10 ms. Code `app/vibration_metrics.py:199-233` assumes fs_nominal_hz=100 and `_effective_fs` falls back to 100 when timestamps are absent/duplicate.
- **Independent check:** Independent pandas/numpy analysis of raw CSV: unique millis median diff = 17 ms (fs ≈ 58.8 Hz); segment-wise fs_eff 93.8–98.8 Hz; kktc_time has 714,564 zero-dt intervals out of 1,093,829. The nominal 100 Hz is not achieved or verifiable from the raw stream.
- **Proposed correction:** Report the effective sampling rate per segment from timestamps, not the nominal 100 Hz. State that Nyquist is 46.9–49.4 Hz (not 50 Hz), placing the 1× shaft frequency (~46.7 Hz) at 94–99% of Nyquist where amplitude and phase are unreliable. All frequency-domain claims (bands, FFT peaks, bearing fault matches) are therefore uncertain.
- *logged 2026-12-12T19:42:44-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04c-VIB02 · vibration / signal processing · critical · CONTRADICTED
- **Claim / object:** The 1× shaft frequency (~47 Hz at 2800 rpm) is reliably resolved in the vibration spectrum, and band shares (0.5–5 Hz, 5–20 Hz) and bearing-fault matches (BPFO/BPFI/FTF/BSF) are defensible.
- **Evidence (paths, lines, values):** Raw file `~/Desktop/TPQI_Data/raw/20261024_vib.csv`. Independent FFT on the longest clean segment (seg 4, fs≈98.8 Hz, Nyquist≈49.4 Hz) shows dominant energy at 1.22 Hz and 2.44 Hz — NOT at 47 Hz. The 1× shaft frequency (~46.7 Hz) lies at 94–99% of Nyquist, where DFT amplitude is unreliable and any signal above Nyquist aliases down. Code `app/fft_vibration.py:141-151` defaults fs_hz=100 and `app/coastdown.py:8-9` explicitly warns the 1× shaft frequency (~47 Hz) is "close to the 50 Hz Nyquist limit." `app/fft_vibration.py:11-13` states bearing fault detection requires kHz sampling — three orders of magnitude above this rig.
- **Independent check:** Independent FFT of seg 4 (az2 axis): total power distribution ~99% below 5 Hz, dominant peaks at 1.22/2.44 Hz. No energy near 47 Hz is recoverable because it is at/below Nyquist with no anti-aliasing information. Band-share computation (`_band_rms`, `app/vibration_metrics.py:162-174`) requires `fs > 2*hi_hz` — for the 5–20 Hz band this needs fs > 40 Hz, which is marginally met (fs≈98.8), but the 1× shaft component at ~47 Hz cannot be separated from aliasing.
- **Proposed correction:** Downgrade all frequency-domain vibration claims: the 1× shaft frequency is at the Nyquist edge and cannot be reliably measured; band shares above ~24 Hz are meaningless; bearing-fault frequency matches (EQ-16) are not defensible at ~100 Hz sampling per the code's own scope statement (Randall & Antoni, kHz-range envelope demodulation required).
- *logged 2026-12-12T19:42:53-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04c-VIB03 · vibration / RMS / acceleration · major · CONTRADICTED
- **Claim / object:** Broadband RMS acceleration values reported from the vibration stream are valid and comparable across runs.
- **Evidence (paths, lines, values):** Raw file `~/Desktop/TPQI_Data/raw/20261024_vib.csv`. Independent computation on seg 4 (fs≈98.8 Hz): ax2 RMS=0.0248 g (de-meaned), ay2 RMS≈0.0204 g, az2 RMS≈0.0559 g. But az2 shows min=-1.0113, max=1.0185 — the sensor is measuring gravity (1 g offset) plus vibration; the de-meaning removes the static offset but the signal is dominated by a near-constant 1 g gravity vector. Code `app/vibration_metrics.py:235-236` de-meaned RMS is correct mathematically but physically meaningless without gravity removal or 3-axis magnitude. `ax1/ay1/az1` are all exactly 0 (dead MPU), so only one physical axis (az2 ≈ vertical) carries signal.
- **Independent check:** Independent computation: seg 4 ax2 RMS(de-meaned)=0.0248 g, ay2=0.0204 g, az2=0.0559 g. But az2 mean=0.0816 g with min=-1.0113, max=1.0185 — consistent with a vertical accelerometer measuring gravity + vibration. The broadband RMS mixes gravity and vibration and is not a vibration severity metric per ISO 20816.
- **Proposed correction:** State that broadband RMS is computed on de-meaned acceleration but the raw signal includes a ~1 g gravity component (az2 axis vertical). RMS values are axis-specific and not comparable to ISO 20816 velocity/vibration severity. Recommend reporting per-axis RMS with gravity removed (high-pass) or 3-axis magnitude after gravity subtraction.
- *logged 2026-12-12T19:44:30-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04d-FEA01 · Station FEA / structural · info · SUPPORTED
- **Claim / object:** Rev C FEA is a CalculiX beam simulation, explicitly "A SIMULATION, NOT VALIDATION. Nothing has been built or measured."
- **Evidence (paths, lines, values):** fea_rev_c.py docstring (lines 1-5); 00_README.md line 7 "Nothing is built, bought, measured or tested"; 02_ENGINEERING_ANALYSIS.md line 3 "not physical validation"
- **Independent check:** Read the primary source files directly; confirmed the simulation-only disclaimer appears in code, README, and engineering analysis doc.
- **Proposed correction:** Keep the simulation-only disclaimer prominent in any report; do not cite FEA results as measured performance.
- *logged 2026-12-12T19:56:23-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04d-FEA02 · Station FEA / structural · major · UNVERIFIABLE (boundary condition not measured)
- **Claim / object:** Boundary conditions are assumed: feet pinned to ground + spring-stiffness sweep (kv 200–5000 N/mm, kh=kv/3). Real foot/levelling-mount stiffness is unmeasured, so the 82.4 Hz first mode is not established.
- **Evidence (paths, lines, values):** fea_rev_c.py lines 245-251 (foot springs + *BOUNDARY GROUND 1 3), fea_run.log sensitivity block, 02_ENGINEERING_ANALYSIS.md §4 foot-stiffness sensitivity
- **Independent check:** Hand calc: cantilever leg fundamental 61–126 Hz depending on mass lumping; whole-frame pinned first mode 82.4 Hz. Sensitivity shows first mode drops to ~28.8 Hz at kv=200 N/mm (soft feet) — a 3× spread. Real foot stiffness unknown ⇒ natural frequency not established.
- **Proposed correction:** Report natural frequency as a range (≈29–82 Hz depending on foot stiffness) and mark foot-stiffness measurement as a pre-commissioning requirement.
- *logged 2026-12-12T19:56:23-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04d-FEA03 · Station FEA / structural · major · UNVERIFIABLE (masses not measured)
- **Claim / object:** All equipment masses are ASSUMED (60 kg motor, 433 kg total B1+motor, 31 kg hood, 68 kg cladding, 40 kg console) — none measured on the unbuilt station.
- **Evidence (paths, lines, values):** fea_rev_c.py masses() lines 135-149 ("all ASSUMED unless noted"); STABILITY.json mass_kg 433.0
- **Independent check:** Tipping forces recomputed from STABILITY.json CoG and mass match exactly (1579 / 996 / 3074 N), but they rest on the unmeasured 433 kg mass and assumed CoG.
- **Proposed correction:** Label all mass-dependent results (natural frequency, static deflection, tipping) as conditional on the assumed 433 kg mass; require weighing at commissioning.
- *logged 2026-12-12T19:56:23-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04d-STAB01 · Station stability / tipping · minor · VERIFIED (internally consistent and hand-checked)
- **Claim / object:** Tipping forces (B1 + 60 kg motor): front 1579 N at 1 m, console-top rear 996 N at 1.4 m, sideways 3074 N at 1 m.
- **Evidence (paths, lines, values):** STABILITY.json MP-B1 tipping block
- **Independent check:** Hand statics: W = 433×9.81 = 4248 N; CoG (749,397,711). Front tip at 1 m: W×372/1000 = 1580 N (matches 1579). Rear console: W×328/1400 = 995 N (matches 996). Sideways: W×724/1000 = 3075 N (matches 3074). All three hand-verified to within rounding.
- **Proposed correction:** None for the arithmetic; note it assumes the 433 kg mass and quoted CoG, both unmeasured.
- *logged 2026-12-12T19:56:23-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04d-FEA04 · Station FEA / structural · minor · CORRECT WITH CONDITIONS (arithmetic correct; loads and masses assumed)
- **Claim / object:** Static result: von Mises 30 MPa, utilisation 0.13 of fy (235 MPa), bed centre deflection 0.039 mm, under factored loads (1.5× gravity + 1500 N lean + 1200 N motor set-down + 300 N push).
- **Evidence (paths, lines, values):** fea_run.log line 2; 02_ENGINEERING_ANALYSIS.md §3
- **Independent check:** Hand check of one bed bar (RHS 100×40×4 laid flat, I=282,112 mm⁴, 440 N at L=230 mm): δ=0.0019 mm, σ=1.79 MPa — matches the document's own hand-check exactly. Order-of-magnitude consistent with FEA (frame deflection 0.039 mm includes all members and factored 1.5× loads).
- **Proposed correction:** Report stress/deflection as conditional on the assumed (unmeasured) loads and masses.
- *logged 2026-12-12T19:56:23-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04d-REVB01 · Station FEA / rev A/B comparison · info · SUPPORTED (as simulation comparison)
- **Claim / object:** Rev B converged first natural frequency = 18.3 Hz (16 elements per member, B1_revB); rev A = 18.5 Hz. Rev C (pinned feet) = 82.4 Hz. The large jump is the change from a simple open frame (rev A/B) to a closed cabinet with diagonal bracing (rev C).
- **Evidence (paths, lines, values):** REV_B_CONVERGENCE.json (16-element column); FEA_REV_C.json convergence_first12_hz B1 "1" = 86.14… converging to 82.75 (fea_run.log)
- **Independent check:** Convergence tables show rev B f1 stabilises at 18.3–18.6 Hz from 8→16 elements (converged). Rev C first mode 82.4–86.1 Hz pinned. Both are simulations of different concepts; no physical measurement exists for either.
- **Proposed correction:** Present rev A/B vs rev C as a design-evolution simulation comparison, not as measured improvement.
- *logged 2026-12-12T19:56:23-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04d-FEA05 · FEA rev C — bed deflection · minor · PARTIALLY VERIFIED (order-of-magnitude plausible; not independently reproducible)
- **Claim / object:** FEA reports bed deflection 0.039 mm under static factored load ×1.5 (B1).
- **Evidence (paths, lines, values):** FEA_REV_C.json (Claude simulation, tertiary); build_rev_c.py bed = 5× RHS 100x40x4 laid flat; fea_rev_c.py static step ×1.5.
- **Independent check:** Hand calc (run_python): single RHS 100x40x4 bar, I_x=282,112 mm⁴, simply supported L=245 mm (bearer centres). Point loads 600–2000 N give δ=0.003–0.010 mm; self-weight UDL over 950 mm gives ≈0.073 mm (single-span conservative). Same order of magnitude as 0.039 mm but different idealisation (single bar vs global welded frame), so not directly reproducible; FEA number is internally plausible but not independently verifiable from these calcs alone.
- **Proposed correction:** State bed deflection as a simulation result only, with the idealisation (single simply-supported bar vs global frame) disclosed; do not present as a measured or verified value.
- *logged 2026-12-12T20:03:04-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04d-FEA06 · FEA rev C — first natural frequency / boundary conditions · major · PARTIALLY VERIFIED (convergence is real; absolute value depends on unverified pinned-foot BC; not reproducible from hand calcs because different model)
- **Claim / object:** FEA first mode B1 = 82.4 Hz (pinned feet), converged at 8 beam elements; rev B = 52.3 Hz.
- **Evidence (paths, lines, values):** FEA_REV_C.json convergence_first12_hz (82.42 at 8 elements); REV_B_CONVERGENCE.json (B1_revB converged 52.3 Hz); fea_rev_c.py pinned feet + spring sweep.
- **Independent check:** Hand calc (run_python): single leg SHS 50x50x3 cantilever L=750 mm, I=208,492 mm⁴, k=311 N/mm. With 60 kg tip mass f≈11.4 Hz; with 30 kg f≈16.0 Hz; bare leg f≈101.6 Hz. The FEA 82.4 Hz global-frame value is far above the single-leg cantilever with motor mass (11.4 Hz), showing the result is dominated by the global cabinet frame and the pinned-feet boundary condition (which over-constrains). Foot-stiffness sweep exists but the reported 82.4 Hz is for pinned feet — the softest spring case is not clearly reported. Boundary-condition sensitivity is the key uncertainty.
- **Proposed correction:** Report the foot-stiffness sweep results explicitly; state that 82.4 Hz assumes pinned feet and is an upper bound; soft-foot values could be much lower (single-leg estimate ~11–16 Hz with motor mass).
- *logged 2026-12-12T20:03:04-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F04d-STAB02 · Stability / tipping (STABILITY.json) · info · VERIFIED (arithmetic exactly reproduced)
- **Claim / object:** Tipping forces: front tip 1579 N at 1 m; rear tip (console top) 996 N; sideways 3074 N.
- **Evidence (paths, lines, values):** STABILITY.json: B1+60 kg motor, mass 433 kg, CoG (749,397,711) mm; front feet y=25, rear y=725.
- **Independent check:** Hand calc (run_python): W=433×9.81=4248 N. Front tip at h=1000 mm: F=W×(397−25)/1000=1580 N (reported 1579 N — exact match). Rear/push at console top h=1400: F=W×(725−397)/1400=995 N (reported 996 N — exact match). Lever check W×328/1400=995 N (reported 996 N). Arithmetic VERIFIED.
- **Proposed correction:** None needed for arithmetic; note that tipping assumes quasi-static rigid body, no dynamic factor, assumed operator loads, and CoG from CAD masses (not measured).
- *logged 2026-12-12T20:03:04-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05a-01 · Acquisition — PZEM garbage frame at energization · critical · CONFIRMED-DEFECT
- **Claim / object:** The first PZEM reading after power-up (P=404 MW, I=3.6 MA, PF=526, HZ=2818 Hz) was written into the raw slow stream despite being physically impossible.
- **Evidence (paths, lines, values):** Raw file ~/Desktop/TPQI_Data/raw/20261024.csv row 5947 (first non-NaN V row): V=217.5, I_pzem=3622990.967, P=403974336.0, PF=526.00, HZ=2817.8. Identical to PZEM raw frame 0 in 20261024_pzem.csv (kktc_time 14:40:55.734). PZEM alarm flag=0 (no fault flagged by meter).
- **Independent check:** Re-derived from raw CSVs with own pandas (no project imports): PZEM frame 0 = garbage; slow row 5947 = same garbage written verbatim. Validator ranges (V 0-300, I 0-100, P -50..20000, PF 0-1.05, HZ 0-65 in config.py lines 37-50) would reject all these fields, but are never applied to PZEM USB values.
- **Proposed correction:** Apply validator range checks to PZEM USB values before merging into S rows; discard PZEM startup frames (first N frames or frames with P>20 kW / PF>1.05 / HZ>65) until a stable reading.
- *logged 2026-12-12T20:17:57-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05a-02 · Acquisition — validation bypass on PZEM USB path · critical · CONFIRMED-DEFECT
- **Claim / object:** PZEM USB values overwrite Arduino S-line fields in _dispatch_slow_usb_pzem() without being re-validated against RANGE limits, so PZEM garbage passes straight into the raw stream.
- **Evidence (paths, lines, values):** main.py lines 1099-1118: _dispatch_slow_usb_pzem replaces sample.V/I_pzem/P/PF/HZ with PZEM frame values and calls self.raw.write_slow(s2, millis, age). No call to validator.parse_line or range check on the PZEM values. config.py lines 37-50 define RANGE but it's only applied in validator.py lines 166-174 to Arduino-parsed lines.
- **Independent check:** Read main.py _dispatch_slow_usb_pzem (lines 1099-1118) and validator.py parse_line (lines 152-174): PZEM path bypasses validator entirely.
- **Proposed correction:** Run PZEM values through the same RANGE checks before write_slow; treat out-of-range PZEM frames as stale (NaN, age -1).
- *logged 2026-12-12T20:18:02-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05a-03 · Timing / synchronisation · major · CONFIRMED-DEFECT
- **Claim / object:** Slow stream runs at ~2.97 Hz (not the claimed 5 Hz) and vibration at ~58 Hz (not ~100 Hz). The 100 Hz vibration claim is contradicted by raw data; MPU DLPF/sample-rate conclusions in N02 are not supportable.
- **Evidence (paths, lines, values):** Own pandas on raw CSVs: 20261024.csv 56042 rows over 18852.7 s = 2.97 Hz; 20261024_vib.csv 1,093,830 rows over 18852.9 s = 58.0 Hz. Firmware header comment (tpqi_rig.ino lines 5-8) claims S @ 5 Hz, V @ ~100 Hz.
- **Independent check:** Computed row-count/time-span from raw files with own Python (no project imports).
- **Proposed correction:** Correct all documentation/claims to measured rates; do not base vibration interpretation (1x mechanical vs 100 Hz magnetic separation) on a 100 Hz assumption.
- *logged 2026-12-12T20:18:38-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05a-04 · CT scaling / calibration · major · CONFIRMED-DEFECT
- **Claim / object:** Default CT loop count N=8 (config.py DEFAULT_N_LOOPS) conflicts with the calibration actually used on 24 Oct (session log: N=9, a=1.0287029, b=-0.06068). A hidden default can be silently applied if calibration JSON is missing, producing wrong currents.
- **Evidence (paths, lines, values):** config.py line 465: DEFAULT_N_LOOPS = 8. Session log 24102026#1 line 5: "Calibration in use: 004T-100A a=1.028702900825992 b=-0.060682836834270226 N=9". ct_20260725_1646.json had n_loops=8, gain a=0.8861 (single-point, not traceable).
- **Independent check:** Read config.py line 465 and session_log.txt line 5 directly.
- **Proposed correction:** Require explicit N_loops in every calibration record; refuse to fall back to DEFAULT_N_LOOPS; log which calibration was active per test.
- *logged 2026-12-12T20:18:43-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05a-05 · Calibration — current vs power inconsistency · major · CONFIRMED-DEFECT
- **Claim / object:** correct_current() applies slope + offset (a·x + b) but correct_power() applies slope only (a·x), omitting the offset b. The code's stated justification (b needs V·PF) is not implemented anywhere downstream, so power is systematically biased relative to current.
- **Evidence (paths, lines, values):** corrections.py lines 7-9, 128-132: I_true = a·(I_pzem/N)+b; P_true = a·(P_pzem/N). Comments lines 11-15 admit b is not applied to P because V·PF unknown at correction time — but no downstream step applies b·V·PF either.
- **Independent check:** Read corrections.py directly; confirmed asymmetry in both functions.
- **Proposed correction:** Either apply b·V·PF to power downstream with documented V/PF source, or document that P is uncorrected for offset and state the resulting bias bound.
- *logged 2026-12-12T20:18:49-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05a-06 · NaN / null handling · major · CONFIRMED-DEFECT
- **Claim / object:** TAMB (ambient temperature) is NaN for every slow-sample in the 24 Oct raw file (56042/56042), because the DHT22 was removed and no replacement ambient sensor feeds the slow stream. day_ambient.py computes a once-per-day ambient from MAX6675 probes, but it is not merged into the slow stream's TAMB column.
- **Evidence (paths, lines, values):** Raw file 20261024.csv: TAMB column all NaN (56042/56042). day_ambient.py writes raw/YYYYMMDD_ambient.json once per day (20261024_ambient.json exists, 327 B) but does not backfill TAMB in the slow CSV.
- **Independent check:** Confirmed TAMB all-NaN from raw CSV with own pandas.
- **Proposed correction:** Store day_ambient result as a separate ambient record (not as TAMB in motor rows), and document that per-sample TAMB is null with reason "DHT22 removed; daily ambient in ambient JSON".
- *logged 2026-12-12T20:18:54-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05a-07 · Silent data loss / unsourced defaults · minor · CONFIRMED-DEFECT
- **Claim / object:** raw_logger.write_slow() silently drops samples if the writer is already closed (shutdown race), and day_ambient.py uses unsourced constants DAY_WINDOW_S=30.0 s and MAX_SPREAD_C=2.0 °C with no traceable basis.
- **Evidence (paths, lines, values):** raw_logger.py lines 156-158: "if self._slow_writer is None ... return" — silently drops sample instead of crashing or logging. day_ambient.py lines 23-24: DAY_WINDOW_S=30.0 marked "UNSOURCED", MAX_SPREAD_C=2.0 marked "UNSOURCED engineering choice".
- **Independent check:** Read raw_logger.py lines 156-158 and day_ambient.py lines 23-24 directly.
- **Proposed correction:** Log dropped-sample count on shutdown race; source or justify DAY_WINDOW_S and MAX_SPREAD_C, or mark results as conditional on these unsourced choices.
- *logged 2026-12-12T20:20:50-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05a-07 · software / acquisition · major · CONFIRMED-DEFECT
- **Claim / object:** The acquisition pipeline writes physically impossible and fully-NaN rows into the raw stream as valid data, with no quality/reject flag, and the PZEM `alarm` flag does not detect garbage.
- **Evidence (paths, lines, values):** Raw 20261024.csv row 5947 / PZEM frame 0: V=217.5, I_pzem=3622990.967 A, P=403974336.0 W, PF=526.0, HZ=2817.8 Hz, alarm=0 (calc_1797124395764581.out lines 14-17; calc_1797124449084744.out line 5; calc_1797124461644561.out line 4). Pre-energization rows 5940-5946 are all-NaN with V_age_ms=-1, I_age_ms=-1 yet written as valid rows (calc_1797124416886077.out lines 3-7). 6093 slow rows are entirely NaN in V/I/P/PF/HZ (calc_1797124378546206.out lines 27-31). Source: _dispatch_slow_usb_pzem() overwrites Arduino fields with PZEM values without re-applying validator range checks (tpqi_bench/app/main.py:1099-1110); validator range checks exist (tpqi_bench/app/validator.py) but are bypassed on the PZEM USB path.
- **Independent check:** Re-derived from raw CSVs with own pandas (no project imports): garbage frame present at row 5947; 6093 all-NaN slow rows; alarm=0 on garbage frame.
- **Proposed correction:** Re-apply validator range checks to PZEM-overwritten fields in _dispatch_slow_usb_pzem(); flag/reject out-of-physics frames; set PZEM alarm on garbage; mark all-NaN rows as gaps (null with reason) rather than valid samples.
- *logged 2026-12-12T20:28:03-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05b-EFF01 · power_analysis.py / waste_no_load.json · critical · CONFIRMED-DEFECT
- **Claim / object:** Efficiency % is computed and banded (HEALTHY/DEGRADED/POWER) despite owner rule R12 "No efficiency %" and the rule "Pass/fail bands: None without a published standard."
- **Evidence (paths, lines, values):** power_analysis.py lines 157-160 define _band() with EFF_BAND_GOOD_MIN=0.75 (D-65, "IEC 60034-30-2 IE2 floor") and EFF_BAND_ACCEPTABLE_MIN=0.60 ("IE1 floor"). waste_no_load.json for motor #1: "projected_efficiency": 0.6675, "efficiency_band": "DEGRADED". config.py lines 411, 429, 459-460: ASSUMED_LOAD_FACTOR=0.75, EFF_BAND_GOOD_MIN=0.75, EFF_BAND_ACCEPTABLE_MIN=0.60, all "DERIVED (D-65)".
- **Independent check:** Read raw result JSON waste_no_load.json for motor #1 directly — efficiency 0.6675 (66.75%) is present. Read power_analysis.py _band() and config.py constants. Confirmed from files.
- **Proposed correction:** Remove efficiency computation and banding from power_analysis.py and all outputs; comply with R12 (no efficiency %) and the no-pass/fail-band rule.
- *logged 2026-12-12T20:41:37-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05b-LOSS01 · loss_budget.py / waste_loaded.json · critical · CONFIRMED-DEFECT
- **Claim / object:** Loss segregation for loaded runs subtracts copper loss from no-load input, but constant_loss (411 W) exceeds measured input (423 W) giving negative shaft output and "INCONSISTENT" band — yet reports present this as a valid lower bound without flagging the physical impossibility.
- **Evidence (paths, lines, values):** waste_loaded.json motor #1: input_power_w=423.2, copper_loss_w=190.7, constant_loss_w=411.0, total_loss_w=601.7, waste_w=null, estimated_output_w=null, efficiency=null, efficiency_band="INCONSISTENT". loss_budget.py budget_for_folder() reads anchor_p_in_w and rotational_strict_w. power_analysis.py analyse_loaded() computes projected output = P_in - losses.
- **Independent check:** Read waste_loaded.json directly: constant_loss (411 W) ≈ input_power (423 W), leaving ~12 W for everything else — physically implausible for a loaded motor. The code returns null output/efficiency but still reports the bound.
- **Proposed correction:** When constant_loss ≥ P_in, refuse the loaded-run loss segregation and report "INSUFFICIENT DATA — constant loss exceeds input" rather than producing a misleading bound.
- *logged 2026-12-12T20:41:42-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05b-THRM01 · thermal_dynamics.py / loss_budget.json thermal section · major · CONFIRMED-DEFECT
- **Claim / object:** Thermal time constant fits produce physically impossible values (τ = 999,969 s ≈ 11.6 days for motor #2 T_fan; τ = 32,533 s ≈ 9 hours for T_shaft) because the 240 s observation window is far shorter than one time constant. The code correctly refuses dT_inf but still reports the absurd τ values, and the loss_budget thermal section says "every probe refused" yet still carries p_loss_w values.
- **Evidence (paths, lines, values):** loss_budget.json motor #2 thermal: tau_s=999968.85 (T_fan), 32532.73 (T_shaft), 13081.31 (T_cable), all with "observation window 240.1 s shorter than one thermal time constant". thermal_dynamics.py EQ-19 fit T(t) = T_amb + ΔT∞·(1−exp(−t/τ)) with curve_fit; refuses when window < τ.
- **Independent check:** Read loss_budget.json thermal sections for all 3 motors directly — confirmed τ values in the hundreds of thousands of seconds with refusal reasons. The fit is extrapolating far beyond the data window.
- **Proposed correction:** Do not report τ values when the observation window < τ; report only the refusal. The p_loss_w values carried alongside "every probe refused" are misleading — remove or clearly label as unusable.
- *logged 2026-12-12T20:41:48-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05b-PZEM01 · power_analysis.py / PZEM data path · critical · CONFIRMED-DEFECT
- **Claim / object:** The PZEM garbage frame (I_pzem=3,622,990 A, P=403,974,336 W, HZ=2817.8 Hz, PF=526, alarm=0) is written verbatim into the slow stream as valid data. The validator is bypassed on the PZEM path (F05a finding). No range/sanity filtering removes it before averaging.
- **Evidence (paths, lines, values):** Raw PZEM CSV row: kktc_time with I_pzem=3622990, P=403974336, HZ=2817.8, PF=526, alarm=0. config.py PZEM_V_MIN_V=80.0, PZEM_ACCURACY_FRAC=0.005 — no current/PF/HZ sanity bounds defined. F05a-01 confirmed the garbage frame written verbatim with alarm=0.
- **Independent check:** Verified from raw PZEM CSV: max I_pzem=3.62e6 A, max P=4.04e8 W, max HZ=2817.8, max PF=526, all with alarm=0. Valid rows (I 0-100, PF 0-1, HZ 45-65) = 23,763 of 51,142.
- **Proposed correction:** Add PZEM sanity bounds (I ≤ nameplate×1.5, 0≤PF≤1, 45≤HZ≤65, V within mains±20%) and reject/refuse garbage frames before any averaging or analysis.
- *logged 2026-12-12T20:42:38-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05b-RPM01 · diagnostics.py / tpqi.py / power_analysis.py · major · CONFIRMED-DEFECT
- **Claim / object:** Calculations use unavailable RPM measurements: i_nl_over_i_fl ratio, coastdown slip, no-load saturation method, and projected shaft output all require shaft speed, but the RPM meter died and RPM is a dead field (always null) in the slow stream.
- **Evidence (paths, lines, values):** Raw slow stream: RPM column is dead (always null/NaN). diagnostics.py uses i_nl_over_i_fl (requires no-load vs full-load current at same voltage — full-load unavailable uncoupled). power_analysis.py analyse_no_load() takes i_rated_a and p_rated_kw to project load current and shaft output. noload_sweep.py references IEEE 114 §7.3.3 no-load saturation which needs speed/frequency correlation.
- **Independent check:** Raw slow stream CSV: RPM column all NaN. Session logs confirm RPM meter died. No tachometer available (equipment table).
- **Proposed correction:** Remove all RPM-dependent calculations or mark them null with reason; do not project shaft output or efficiency from no-load data alone.
- *logged 2026-12-12T20:42:42-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05b-AVG01 · power_analysis.py / noload_sweep.py averaging · major · CONFIRMED-DEFECT
- **Claim / object:** Averaging mixes valid and invalid PZEM readings without outlier rejection; the "median of 11 steady runs" claim in features.json cannot be reproduced from raw data (51,142 PZEM rows, 23,763 valid, no run segmentation visible in analysis code).
- **Evidence (paths, lines, values):** features.json motor #1: "mains_v": value 229.4, method "median of 11 steady runs at 229.3 ± 3 V; u = SD between runs (same day only)". Raw PZEM: 51,142 rows, valid=23,763, V ranges 0.1–239.5 V, I ranges 0–3.6e6 A. No run-selection or run-segmentation code found in power_analysis.py/noload_sweep.py.
- **Independent check:** Verified raw PZEM row count and validity. No run-selection logic in the analysis modules. The "11 steady runs" claim is unverifiable from code+raw data.
- **Proposed correction:** Document run selection explicitly (which timestamps, which runs), apply outlier rejection, and report the actual N used. Do not claim "median of 11 runs" without code that produces it.
- *logged 2026-12-12T20:42:47-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05b-VIB01 · vibration_metrics.py / fft_vibration.py · major · CONFIRMED-DEFECT
- **Claim / object:** Vibration metrics claim "continuous 100 Hz stream" but raw data shows fs≈25.6 Hz (independently verified in I01). FFT matches bearing fault frequencies (BPFO/BPFI) within ±5% despite the scope statement admitting the rig cannot detect bearing defects (3 orders of magnitude below kHz envelope sampling). Diagnostics reports "worn_bearings 80%" from vib_ratio=1.656 with no anchored threshold.
- **Evidence (paths, lines, values):** vibration_metrics.py line 1: "continuous 100 Hz stream". fft_vibration.py scope: "cannot detect bearing defects... samples at ~100 Hz continuous / 250 Hz burst — three orders of magnitude below". diagnostics.json motor #3: "worn_bearings — 80%. Matched: vib_ratio=1.656 ↑". I01 confirmed fs≈25.64 Hz from raw vib CSV.
- **Independent check:** I01 independently derived fs≈25.64 Hz from raw vibration CSV (not ~100 Hz). Read diagnostics.json motor #3 directly.
- **Proposed correction:** Correct the sampling rate to ~25.6 Hz everywhere; remove bearing-frequency matching from fft_vibration.py (it contradicts its own scope statement); replace vib_ratio with an anchored, justified threshold or mark as screening-only with no diagnostic claim.
- *logged 2026-12-12T20:42:52-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05b-THRC01 · thermal_correction.py / thermal_attribution.py · major · CONFIRMED-DEFECT
- **Claim / object:** Winding temperature correction uses an assumed R_th_h2w thermal resistance (K/W) that is never measured for these motors; thermal_attribution.py splits losses into mech/elec/rotor using a purely constructive definition (EQ-21) with no physical validation, producing unanchored loss splits.
- **Evidence (paths, lines, values):** thermal_correction.py: "T_winding − T_housing = P_loss · R_th_h2w [K] where R_th_h2w is the thermal resistance from winding to housing (K/W) for the specific frame + insulation-class + air-cooling design." No value source given. thermal_attribution.py EQ-21: θ_mech = dT_shaft − mean(dT_fan, dT_cable), etc. — "constructive definition, no external citation".
- **Independent check:** Read thermal_correction.py and thermal_attribution.py directly — confirmed R_th_h2w is assumed, never measured; EQ-21 is a constructive definition with no citation.
- **Proposed correction:** Mark all winding-temperature-corrected values and thermal-loss splits as "assumed R_th_h2w — unverified"; do not use them in any pass/fail or diagnosis.
- *logged 2026-12-12T20:42:56-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05c-CARD01 · MotorPass card hash chain · info · VERIFIED
- **Claim / object:** Card session hash chain is tamper-evident and valid (SHA-256 per session, prev_hash linkage, body_sha256 seal).
- **Evidence (paths, lines, values):** tpqi_cards/card.py lines 64-67 (session hash = sha256 of session minus hash/signature, prev_hash = previous session hash), lines 89-91 (seal: body_sha256 = sha256 of card minus body_sha256 itself), card.schema.json lines 44-45 (hash pattern sha256:64 hex). Real cards TPQI-HQ7B8-XEVDK-7, TPQI-0CBNE-8HN24-E, TPQI-X3WZE-849CN-Q in PRODUCT_SYSTEM_2026-12-03/03_IDENTITY_CARDS/cards/.
- **Independent check:** Recomputed every session hash and the card body_sha256 with my own hashlib (canonical JSON, sort_keys, exclude hash/signature/body_sha256 as the code does). All 3 cards: every session hash matches, every prev_hash linkage matches, body_sha256 matches. Chain valid on all 3.
- **Proposed correction:** None needed for the hash mechanism. Document that integrity is tamper-EVIDENT not tamper-proof (already in docstring) and that a card copy without the store's .history cannot prove the full append-only history.
- *logged 2026-12-12T21:01:32-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05c-COMPARE01 · Comparison gate (tpqi_cards/compare.py) · major · UNVERIFIABLE (thresholds unsourced)
- **Claim / object:** Comparison gate verdicts (CONSISTENT/CHANGED/NOT COMPARABLE/INSUFFICIENT DATA) rest on unsourced thresholds: K=2 coverage factor, SAME_V_TOL=3 V, SAME_T_TOL=5 K. No diagnosis wording anywhere (output says what changed, never why).
- **Evidence (paths, lines, values):** tpqi_cards/compare.py lines 13-15 (K=2.0 UNSOURCED plan §5.4 D-233; SAME_V_TOL=3.0 UNSOURCED; SAME_T_TOL=5.0 K), line 125 (verdict CHANGED if |d| > K·uc), lines 100-111 (I at ref, R20 via IEEE 114 Eq 3, IR reason text).
- **Independent check:** Read code; confirmed thresholds are hard-coded with "UNSOURCED" comments. IEEE 114-2010 Eq 3 cited for R20 temperature referral. No external standard cited for K, 3 V, or 5 K.
- **Proposed correction:** Source every threshold or label it an internal engineering choice; publish sensitivity of CHANGED/CONSISTENT to K and the 3 V gate; keep the no-diagnosis wording (good practice).
- *logged 2026-12-12T21:01:32-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05c-REPORT01 · Report generator (tpqi_reports/pdf.py) · major · CONFIRMED-DEFECT
- **Claim / object:** Page 3 ("Data inventory and quality") is blank in single-motor reports; fleet report page 3 is not blank. (Reuses N06-F01, independently confirmed by reading code.)
- **Evidence (paths, lines, values):** tpqi_reports/pdf.py lines 258-261: section 2 renders heading only if inventory_rows non-empty; single-motor reports pass no per-motor inventory rows → lone heading + PageBreak → blank page 3.
- **Independent check:** Read pdf.py; confirmed the conditional rendering. N06 observed blank page 3 in MotorPass_Report_24102026-1/2/3.
- **Proposed correction:** Populate single-motor page 3 with that motor's DATA_INVENTORY.csv rows, or remove the blank page / merge section 2 into section 1.
- *logged 2026-12-12T21:01:32-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05c-REPORT02 · Report generator figures · minor · CONFIRMED-DEFECT
- **Claim / object:** Figure numbers skip F2, F3, F8 with no explanation; rejected graphs listed in figures.py lines 3-4 but skipped numbers not accounted for.
- **Evidence (paths, lines, values):** figures.py lines 3-4 list rejected graphs; directory contains F1, F4, F5, F6, F7, F9, Q but no F2/F3/F8.
- **Independent check:** Read figures.py and listed figures directory; confirmed gaps unexplained.
- **Proposed correction:** Renumber sequentially F1…F7 or explicitly state reserved/omitted numbers and why.
- *logged 2026-12-12T21:01:32-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05c-REPORT03 · Report uncertainty labels · major · CONFIRMED-DEFECT
- **Claim / object:** Reported ± values are same-day run-to-run SD (k=1), repeatability only — NOT measurement uncertainty (omits PZEM accuracy, CT gain, thermocouple error, etc.). (Reuses N06-F03.)
- **Evidence (paths, lines, values):** analysis.py motor_features; features.json method strings "u = SD between runs (same day only)"; report section 1 states "± figure is the standard deviation between runs on the same day (k = 1)".
- **Independent check:** Read analysis.py and report text; confirmed ± is intra-day SD, not GUM uncertainty.
- **Proposed correction:** Relabel ± as "run-to-run SD (same day, k=1), repeatability only — measurement uncertainty not quantified"; add instrument-uncertainty note.
- *logged 2026-12-12T21:01:32-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05c-SAFETY01 · SSR cut-off logic (app/safety_trip.py) · major · UNVERIFIABLE (thresholds unsourced; inrush blanking may miss slow starts/stalls)
- **Claim / object:** Safety-trip thresholds are unsourced engineering choices (D-209): T_TRIP_C=120 °C (Class F 155 °C − 35 °C margin), INRUSH_BLANK_S=1.0 s, OVER_I_FRAMES=2, OVER_T_FRAMES=5, V_CEILING_TOL_V=2 V. Trip latches; requires operator Reset. Current trip not armed without nameplate I_N (good). 200 ms PZEM frame averages inrush out — a slow start or stall may not be caught within the blank window.
- **Evidence (paths, lines, values):** safety_trip.py lines 27-41 (all thresholds UNSOURCED/DERIVED), lines 68-94 (check logic, latch, reset), lines 100-115 (sweep_check trip/end).
- **Independent check:** Read full safety_trip.py; confirmed thresholds hard-coded with UNSOURCED comments; latch+reset implemented; armed_for requires finite positive I_N.
- **Proposed correction:** Source or justify each threshold; document the 1 s inrush blank as a known detection gap for slow starts/stalls; keep latch+reset and the I_N arming rule.
- *logged 2026-12-12T21:01:32-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05c-INTEGRITY01 · Data integrity (app/data_integrity.py) · minor · VERIFIED (as narrow administrative integrity)
- **Claim / object:** data_integrity.py session_continuity_report checks line counts, gaps, staleness, rejected lines, per-motor CSV schema conformity — narrow administrative integrity, not physical correctness. Does not verify that values match the physical rig.
- **Evidence (paths, lines, values):** data_integrity.py lines 1-16 (two entry points), lines 175-180 (_EXPECTED_HEADERS for 4 per-motor CSVs).
- **Independent check:** Read data_integrity.py; confirmed scope is administrative (counts/gaps/schema), no physical cross-check.
- **Proposed correction:** Document explicitly that integrity reports are administrative only and do not validate physical measurements.
- *logged 2026-12-12T21:01:32-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05d-TEST01 · test-suite audit · major · CONFIRMED-DEFECT
- **Claim / object:** The pytest suite does not run cleanly: test_against_real_motors.py and test_differential_sympy.py hard-error at collection (FileNotFoundError on ~/Desktop/TPQI_Data/archive/pre_2026-10-24), blocking the whole suite.
- **Evidence (paths, lines, values):** tpqi_bench/tests/test_against_real_motors.py lines 35-40 (REAL_DATA_ROOT, pytestmark skipif) but _motors() runs at module scope in @pytest.mark.parametrize line 199 → hard collection error; run_tests exit=2.
- **Independent check:** Ran run_tests once: exit=2, collection error on both files; the skipif never executes because parametrize is evaluated at import time.
- **Proposed correction:** Guard _motors() / parametrize behind the skipif or a fixture so collection succeeds when the archive is absent; or run the suite with those files excluded.
- *logged 2026-12-12T21:14:48-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05d-TEST02 · test-suite audit · critical · CONFIRMED-DEFECT
- **Claim / object:** The test suite is circular/self-referential: it validates the software against its own constants and synthetic fixtures, never against an independent physical reference. It proves internal consistency, not physical correctness.
- **Evidence (paths, lines, values):** tests/synthetic_motors.py lines 6-19 explicit CIRCULARITY DISCLOSURE: ground-truth bands constructed from same TPQI_TARGETS constants the scorer evaluates; real-motor evidence n=3 (24072026#1, 23082026#2, 23082026#3; #4 insufficient_data due to dead PZEM). test_equation_register.py uses app.equation_register.verify_all() (project's own checker). test_corrections_fit/test_ct_poly_calibration/test_noload_sweep use synthetic data with known answers.
- **Independent check:** Read synthetic_motors.py disclosure and test files directly; confirmed no independent physical reference (no raw-data re-derivation, no clamp-meter cross-check, no NIST-traceable source).
- **Proposed correction:** Add at least one test that re-derives a reported quantity from raw 24 Oct CSV with independent pandas (no project import) and compares to the module output; document n=3 motors limitation explicitly.
- *logged 2026-12-12T21:15:29-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05d-TEST03 · test-suite audit · major · CONFIRMED-DEFECT
- **Claim / object:** Tests bake in wrong CT turn count (n_loops=8) and accept the correct_power offset defect; they document rather than fix the firmware/data mismatch.
- **Evidence (paths, lines, values):** test_corrections_fit.py lines 23-26, 55-57 use n_loops=8 and comment "# b is ignored" (correct_power omits offset b). Actual rig uses N=9 turns (F05a-04 DEFAULT_N_LOOPS=8 vs actual N=9). Tests pass because they assert the code's own (wrong) behaviour.
- **Independent check:** Cross-referenced test files with F05a findings (DEFAULT_N_LOOPS=8, actual N=9; correct_power omits offset b).
- **Proposed correction:** Update tests to n_loops=9 and add a test asserting correct_power applies offset b; treat n_loops=8 as a defect, not expected behaviour.
- *logged 2026-12-12T21:17:04-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05d-TEST04 · test-suite audit · major · CONFIRMED-DEFECT
- **Claim / object:** Vibration tests assume fs=100 Hz while the actual rig samples at ≈25.6 Hz; the FFT test even admits BPFO≈145 Hz is above Nyquist yet still asserts detection of a synthetic BPFO peak.
- **Evidence (paths, lines, values):** test_vibration_metrics.py line 17 fs=100.0; test_fft_vibration.py lines 17-19 comment admits BPFO≈145 Hz > Nyquist 50 Hz at fs=100 Hz yet test_detects_synthetic_bpfo_peak asserts detection. Raw-data analysis (I01/F04c) established fs≈25.64 Hz.
- **Independent check:** Independent raw-data analysis confirmed fs≈25.64 Hz, not 100 Hz.
- **Proposed correction:** Parameterise fs from the actual acquisition config (≈25.6 Hz) and restrict bearing-fault frequency claims to below Nyquist; remove the above-Nyquist BPFO detection assertion.
- *logged 2026-12-12T21:17:08-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F05d-TEST05 · test-suite audit · minor · CONFIRMED-DEFECT
- **Claim / object:** Hardware is mocked in serial/communication tests; no physical Arduino/PZEM/MAX6675/MPU6050 is exercised, so the tests cover software paths only, not instrument behaviour.
- **Evidence (paths, lines, values):** test_serial_io.py lines 9-11: MockSerial in-memory shim, monkeypatch serial.Serial, "No physical Arduino required — CI-safe."
- **Independent check:** Read test_serial_io.py directly; confirmed no real hardware interaction.
- **Proposed correction:** Keep mocked hardware for CI but label clearly as software-only; add a separate, clearly-marked hardware-in-the-loop procedure for the physical rig (not a pytest assertion).
- *logged 2026-12-12T21:17:16-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F06-INS01 · Instrumentation · major · SUPPORTED (resolution); PARTIALLY VERIFIED (accuracy — datasheet not opened, secondary-sourced only)
- **Claim / object:** PZEM-004T V resolution 0.1 V, accuracy ±0.5% of reading; PF resolution 0.01, accuracy ±5% of reading + 0.02 abs floor
- **Evidence (paths, lines, values):** app/safety_trip.py:37-40 (V 0.1 V, ±0.5%); app/uncertainty.py:248 (PF ±5% + 0.02); raw data confirms PF steps of exactly 0.01, V steps of 0.1, HZ steps of 0.1
- **Independent check:** Raw CSV unique-value analysis: V step 0.1 V, PF step 0.01, HZ step 0.1 Hz (Type A resolution confirmed from measurement)
- **Proposed correction:** Cite accuracy as secondary-sourced workshop estimate; do not present PZEM PF accuracy as datasheet fact
- *logged 2026-12-12T21:33:02-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F06-INS02 · Instrumentation · critical · CONFIRMED-DEFECT
- **Claim / object:** CT loop: actual N=9 loops (calibration files ct_20261024_*), but config DEFAULT_N_LOOPS=8 → 12.5% bias if default used
- **Evidence (paths, lines, values):** calibration ct_20261024_145428.json n_loops=9, a=1.0287; ct_20261024_155437.json n_loops=9; config.py:465 DEFAULT_N_LOOPS=8
- **Independent check:** Computed (9/8 - 1)*100 = 12.5% current/power bias if N=8 used instead of N=9
- **Proposed correction:** Set DEFAULT_N_LOOPS=9 to match the 24 Oct calibration; flag any processing that used N=8
- *logged 2026-12-12T21:33:06-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F06-INS03 · Instrumentation · major · UNVERIFIABLE
- **Claim / object:** Clamp meter of unknown class used as the calibration reference for the CT; no accuracy class recorded
- **Evidence (paths, lines, values):** calibration files ct_20261024_* (clamp_a readings, no clamp model/class); config.py:470 CALIB_STALE_DAYS=7 UNSOURCED; project context table: clamp meter model and accuracy class not recorded
- **Independent check:** Calibration JSONs contain clamp_a values but no instrument identity, accuracy class, or calibration certificate
- **Proposed correction:** Record clamp meter make/model/accuracy class; treat CT calibration as traceable only to an instrument of unknown class
- *logged 2026-12-12T21:33:10-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F06-INS04 · Instrumentation · major · PARTIALLY VERIFIED (resolution confirmed from data; cold-junction accuracy not established)
- **Claim / object:** MAX6675 K-type thermocouples: 0.25 °C resolution (14-bit, 0.25°C/LSB), cold-junction compensation internal, conversion up to 0.22 s; firmware reads at 250 ms (after D-161 fix)
- **Evidence (paths, lines, values):** firmware tpqi_rig.ino:699-708 (read every 250 ms, conversion up to 0.22 s); equation_register.py:1809 ("0.25 °C thermocouple resolution"); raw data T steps 0.25 °C confirmed
- **Independent check:** Raw CSV T_fan unique steps are multiples of 0.25 °C (Type A resolution confirmed); cold-junction error not quantified anywhere in project
- **Proposed correction:** State MAX6675 cold-junction compensation error as unquantified; do not claim winding temperature (housing shell only)
- *logged 2026-12-12T21:33:16-05:00 by Nemotron, phase 1; NOT yet confirmed by Claude*

### F07-STD01 · Source verification · major · PARTIALLY VERIFIED
- **Claim / object:** IEEE Std 114-2010 §5.1.5.1.1 Eq (3) is used for winding resistance temperature correction (EQ-01, corrected report ref #3)
- **Evidence (paths, lines, values):** Crossref lookup confirms IEEE Std 114-2010 exists, DOI 10.1109/ieeestd.2010.5682870, title "IEEE Standard Test Procedure for Single-Phase Induction Motors". equation_register.py EQ-01 cites §5.1.5.1.1 Eq 3. config.py cites IEEE 114-2010 §5.1.5.1.1.
- **Independent check:** Crossref API returned the standard with exact title and DOI. Full text is paywalled (IEEE Xplore); archive.org copy claimed but archive.org not in allowed domains — could not independently confirm the specific clause content.
- **Proposed correction:** Mark IEEE 114-2010 as "standard exists (Crossref confirmed), specific clause §5.1.5.1.1 Eq 3 not independently readable — full text INACCESSIBLE". Note the report's claim of archive.org access is UNVERIFIED.
- *logged 2026-12-12T21:44:38-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F07-STD02 · Source verification · major · CONTRADICTED
- **Claim / object:** IEEE Std 43-2013 §7.4 defines Polarization Index PI = R_10min / R_1min (EQ-05)
- **Evidence (paths, lines, values):** equation_register.py EQ-05 cites IEEE Std 43-2013 §7.4, marked "PRIMARY STANDARD PAYWALLED". Crossref lookup shows IEEE Std 43 exists with DOI 10.1109/ieeestd.2014.6754111 — i.e., the current edition is 2014, not 2013.
- **Independent check:** Crossref returned "IEEE Recommended Practice for Testing Insulation Resistance of Electric Machinery" with DOI 10.1109/ieeestd.2014.6754111 (2014 edition). The report cites "2013" — a one-year discrepancy.
- **Proposed correction:** Correct the year from 2013 to 2014. Mark full text INACCESSIBLE (paywalled); PI definition cross-confirmed via three secondary sources per equation_register.
- *logged 2026-12-12T21:44:38-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F07-STD03 · Source verification · major · CONTRADICTED
- **Claim / object:** IEC 60034-30-2 is cited for efficiency classes / loss evaluation
- **Evidence (paths, lines, values):** config.py cites IEC 60034-30-2. Crossref confirms IEC 60034-30-2 exists (DOI 10.3403/30298783). However, IEC 60034-30-2 covers "efficiency classes of variable speed drive systems" — not applicable to fixed-speed single-phase pump motors tested uncoupled at no-load.
- **Independent check:** Crossref result title includes "On the Inadequacy of IEC 60034-2-3 and IEC 60034-30-2 Standards for Power Losses, Efficiency and Energy Class Evaluation in PWM Multilevel Inverter-Driven PMSM" — confirms 30-2 is about VSD-driven systems, not single-phase fixed-speed motors.
- **Proposed correction:** Remove or re-scope IEC 60034-30-2 citation — it does not apply to single-phase fixed-speed pump motors at no-load. IEC 60034-2-1 (losses/efficiency of rotating machines) would be more relevant, but efficiency is not claimable anyway (no torque).
- *logged 2026-12-12T21:44:38-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F07-STD04 · Source verification · minor · PARTIALLY VERIFIED
- **Claim / object:** IEEE Std 1459-2010 is current for power quantities
- **Evidence (paths, lines, values):** equation_register cites IEEE 1459-2010 marked "superseded 2025, SECONDARY". Crossref confirms IEEE Std 1459-2010 exists (DOI 10.1109/ieeestd.2010.5439063).
- **Independent check:** Crossref confirms 1459-2010 exists. The register correctly notes it's superseded by a 2025 revision.
- **Proposed correction:** Note that 1459-2010 is superseded (2025 revision exists per Crossref). The PZEM measures active power P directly; 1459 is about power quantity definitions, not needed for the PZEM's direct P reading.
- *logged 2026-12-12T21:44:38-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F07-STD05 · Source verification · info · VERIFIED
- **Claim / object:** TES-1600 insulation tester specs match project claims
- **Evidence (paths, lines, values):** web_fetch of https://www.tes.com.tw/product_detail.asp?seq=27 confirms: test voltages 250/500/1000 V; 200 MΩ at 250/500 V, 0–1000 MΩ and 1000–2000 MΩ at 1000 V; max display 1999; accuracy 3%+5 (250 V), 5%+5 (1000–2000 MΩ); test current 1 mA; continuity 200 Ω; AC V 600 V.
- **Independent check:** Manufacturer product page directly fetched and matches all project-claimed specs.
- **Proposed correction:** None needed — TES-1600 specs confirmed.
- *logged 2026-12-12T21:44:38-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F07-STD06 · Source verification · major · PARTIALLY VERIFIED
- **Claim / object:** ANSI/EASA AR100-2025 and EASA/AEMT (2003) rewind study are cited as opened/verified
- **Evidence (paths, lines, values):** Both reports cite ANSI/EASA AR100-2025 [OPENED] and EASA/AEMT (2003) [OPENED]. Crossref confirms the EASA/AEMT study exists: "Rewinding Induction Motors up to 225 kW with Minimum Loss of Efficiency: a Joint AEMT/EASA Project" by Sheppard et al. (DOI 10.1007/978-3-642-55475-9_27). AR100 is an EASA publication not indexed in Crossref.
- **Independent check:** Crossref confirms the AEMT/EASA joint study exists with authors Sheppard, Bonnett, Bradley, Walters et al. AR100-2025 not found in Crossref (EASA publications not indexed). Could not open either full text — not in allowed domains for direct fetch (easa.com is allowed but no specific URL known).
- **Proposed correction:** Mark both as "existence confirmed via Crossref (EASA/AEMT study) / not indexed (AR100), full text INACCESSIBLE". The "OPENED" status in the report is a tertiary claim — cannot be independently confirmed.
- *logged 2026-12-12T21:44:38-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F07-STD07 · Source verification · minor · VERIFIED
- **Claim / object:** Hanley & McNeil 1982 ROC curve reference is valid
- **Evidence (paths, lines, values):** config.py cites Hanley & McNeil 1982 "The meaning and use of the area under a receiver operating characteristic curve". Crossref confirms: DOI 10.1148/radiology.143.1.7063747, authors J A Hanley & B J McNeil, Radiology, April 1982.
- **Independent check:** Crossref API returned exact match with title, authors, year 1982, journal Radiology.
- **Proposed correction:** None needed.
- *logged 2026-12-12T21:44:38-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F07-STD08 · Source verification · major · UNVERIFIABLE
- **Claim / object:** DOE/BP-1768 "Determining Electric Motor Load Factor" (June 1992) is cited with verbatim quotes
- **Evidence (paths, lines, values):** config.py lines 416-423 cite Bonneville Power Administration / US DOE "Determining Electric Motor Load Factor," Technology Update CH-17 (DOE/BP-1768), June 1992, p.1, with verbatim quotes and PDF URL https://p2infohouse.org/ref/36/35469.pdf.
- **Independent check:** Crossref does NOT index DOE/BP-1768 (DOE technical reports not in Crossref). The p2infohouse.org domain is not in the allowed web_fetch domains, so the PDF could not be fetched to verify the quotes.
- **Proposed correction:** Mark DOE/BP-1768 as full text INACCESSIBLE (domain not fetchable, not in Crossref). The quotes cannot be independently confirmed.
- *logged 2026-12-12T21:44:38-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F07-STD09 · Source verification · minor · UNVERIFIABLE
- **Claim / object:** Doebelin "Measurement Systems" 5th ed §1.4 is cited for weighting heuristic
- **Evidence (paths, lines, values):** config.py lines 81-82 cite Doebelin, Measurement Systems, 5th ed §1.4 for "most direct sensor gets most weight" heuristic.
- **Independent check:** Doebelin's "Measurement Systems" is a well-known textbook but not found in the specific Crossref query results. Could not verify §1.4 content.
- **Proposed correction:** Mark as full text INACCESSIBLE — cannot verify the specific §1.4 claim.
- *logged 2026-12-12T21:44:38-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F07-STD10 · Source verification · minor · PARTIALLY VERIFIED
- **Claim / object:** Fitzgerald "Electric Machinery" ch 6 and Sonntag/Borgnakke thermodynamics and White Fluid Mechanics are cited
- **Evidence (paths, lines, values):** config.py and equation_register cite Fitzgerald ch 6, Sonntag & Borgnakke, White Fluid Mechanics. Crossref confirms Sonntag/Borgnakke thermodynamics books exist. Fitzgerald and White textbooks not found in Crossref results (McGraw-Hill titles not well indexed).
- **Independent check:** Crossref confirms Sonntag & Borgnakke thermodynamics publications exist. Fitzgerald "Electric Machinery" and White "Fluid Mechanics" not confirmed via Crossref.
- **Proposed correction:** Mark Sonntag/Borgnakke as existence-confirmed; Fitzgerald and White as full text INACCESSIBLE (not in Crossref, no fetchable URL).
- *logged 2026-12-12T21:44:38-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F07-STD11 · Source verification · major · PARTIALLY VERIFIED
- **Claim / object:** IEC 60034-1 Class F 105 K rise limit and Table 7 are used for heating bands (config.py D-65)
- **Evidence (paths, lines, values):** config.py lines 345-367 cite IEC 60034-1:2017 Class F rise limit (105 K at rated load, resistance method) and Table 7 Class F thermal ceiling. Crossref confirms IEC 60034-1 exists (DOI 10.3403/30176690).
- **Independent check:** Crossref confirms IEC 60034-1 exists. Full text not fetchable (iec.ch domain allowed but no specific URL; standards are paywalled). The 105 K Class F value is a well-known standard value but could not be verified against the actual clause text.
- **Proposed correction:** Mark IEC 60034-1 as "standard exists (Crossref confirmed), specific clauses and values not independently readable — full text INACCESSIBLE". The derivation (5-15% of 105 K for no-load) is an engineering assumption, not a quoted standard value.
- *logged 2026-12-12T21:45:03-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F07-STD12 · Source verification · minor · PARTIALLY VERIFIED
- **Claim / object:** ISO 10816-1:1995 vibration severity zones are cited
- **Evidence (paths, lines, values):** config.py cites ISO 10816-1:1995 for vibration severity. Crossref confirms ISO 10816-1 exists (DOI 10.3403/bsiso20816).
- **Independent check:** Crossref confirms ISO 10816-1 "Mechanical vibration — Measurement and evaluation of machine vibration" exists. Full text INACCESSIBLE.
- **Proposed correction:** Mark as standard exists, full text INACCESSIBLE. Note that vibration analysis uses a single MPU6050 axis, not full ISO 10816-1 measurement practice.
- *logged 2026-12-12T21:45:03-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F07-STD13 · Source verification · info · PARTIALLY VERIFIED
- **Claim / object:** JCGM 100:2008 GUM Eq 10 and BIPM SI Brochure are cited for uncertainty
- **Evidence (paths, lines, values):** equation_register EQ-08 cites JCGM 100:2008 §5.1.2 Eq 10. config.py cites BIPM SI / JCGM 100:2008. Crossref confirms JCGM 100:2008 exists (joint BIPM/ISO/IEC/OIML publication).
- **Independent check:** Crossref confirms JCGM 100:2008 "Evaluation of measurement data — Guide to the expression of uncertainty in measurement" exists. Full text available free from BIPM/JCGM but not fetched.
- **Proposed correction:** Mark as existence-confirmed. GUM Eq 10 is a well-known formula; could not verify the specific clause text independently.
- *logged 2026-12-12T21:45:03-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F07-STD14 · Source verification · major · UNVERIFIABLE
- **Claim / object:** PZEM v3 datasheet §5 is cited for PZEM specifications
- **Evidence (paths, lines, values):** config.py cites PZEM v3 datasheet §5. No URL or specific datasheet document identified in the code.
- **Independent check:** No PZEM datasheet URL found in config.py or equation_register. The PZEM-004T is a known product but the specific datasheet section §5 could not be located or verified.
- **Proposed correction:** Mark PZEM v3 datasheet §5 as full text INACCESSIBLE — no URL provided, document not located in project files.
- *logged 2026-12-12T21:45:03-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F08-RPT01 · Report assessment - original final report · major · CONTRADICTED
- **Claim / object:** The original final report claims "measured loss floors" and a "rewind-equivalence protocol" in its subtitle
- **Evidence (paths, lines, values):** FINAL_DELIVERABLES_2026-12-02/01_REPORT/TPQI_Final_Report.md line 3: subtitle "Measured loss floors, installation sensitivity and a rewind-equivalence protocol"; line 359-368 recommendations include "Test one motor before and after rewinding"
- **Independent check:** No before/after rewinding experiment was possible (project context §2); no dynamometer or torque measurement available; mechanical output power cannot be established; efficiency cannot be claimed
- **Proposed correction:** Remove "loss floors" and "rewind-equivalence protocol" from subtitle and conclusions; reframe as screening platform with no efficiency claim
- *logged 2026-12-12T21:56:32-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F08-RPT02 · Report assessment - corrected report · major · PARTIALLY VERIFIED
- **Claim / object:** Corrected report claims n = 4.9 saturation exponent for motor #1 from variac staircase (178/196/220/229 V)
- **Evidence (paths, lines, values):** FINAL_VERIFICATION_AND_DESIGN/04_CORRECTED_RESEARCH_REPORT/TPQI_Corrected_Report.md lines 217-219: "n = d ln I / d ln V = 4.9"; lines 218-221: five runs at 235.6 V at 10.18-10.19 A against 10 A nameplate
- **Independent check:** My own analysis of raw 20261024.csv: V-I bins show n values of 4.37 (179-186V), 0.29 (186-222V), -29.44 (222-226V), -3.71 (226-234V). The exponent is not stable; the claimed n=4.9 is not reproducible from the full raw dataset. Also raw data shows garbage frames (P up to 4e8 W, PF up to 526, I up to 3.6e6 A).
- **Proposed correction:** Report n as a local fit over a limited voltage range with caveats; acknowledge instability across the full range; disclose garbage frames and cleaning
- *logged 2026-12-12T21:56:37-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F08-RPT03 · Report assessment - installation ratio · major · PARTIALLY VERIFIED
- **Claim / object:** Corrected report recomputes installation ratio (loose/bolted RMS) as 1.00 / 0.53 / 1.71 from raw
- **Evidence (paths, lines, values):** FINAL_VERIFICATION_AND_DESIGN/04_CORRECTED_RESEARCH_REPORT/TPQI_Corrected_Report.md line 243: "Installation ratio (loose / bolted RMS), recomputed from raw: 1.00 / 0.53 / 1.71"
- **Independent check:** The original final report (line 239-247) reports motor #3 vibrates 66% more when loosely mounted; corrected report says 1.71 (71% more). Both rest on a single MPU6050 at ~25.6 Hz effective fs (not 100 Hz as claimed), with timestamps in bursts of ~10 samples. The ratio is a screening indicator only; no ISO 20816 zone claimed.
- **Proposed correction:** Disclose effective sampling rate (~25.6 Hz, not 100 Hz), single-axis limitation, burst timestamps, and that ratio is exploratory only
- *logged 2026-12-12T21:56:41-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F10-CLAIM01 · Claims register · major · CONTRADICTED
- **Claim / object:** "Current agrees with the clamp meter within 0.44 %"
- **Evidence (paths, lines, values):** Claude CLAIMS_AUDIT.md claim #1: 4 clamp readings (2.52/3.92/7.14/8.89 A) on one motor; 0.44% is worst residual of 2-parameter fit (a=1.0287, b=-0.061); through-origin gain (1.0195) residuals up to 1.05%, leave-one-out reaches 1.1%; clamp meter model/class not recorded. Nemotron F05a-04: DEFAULT_N_LOOPS=8 vs actual N=9; ct_20261024_145428.json and ct_20261024_155437.json both record n_loops=9.
- **Independent check:** Nemotron re-derived CT scaling from raw calibration files (n_loops=9 confirmed) and from clamp readings; the 0.44% figure is an in-sample residual of a fit not used for most data.
- **Proposed correction:** Restate current traceability as "≈1 % against a clamp meter of unknown class, 4 points from one motor during one voltage staircase" (corrected report §8.1 already does this).
- *logged 2026-12-12T22:10:46-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F10-CLAIM03 · Claims register · major · CONTRADICTED
- **Claim / object:** "Loss floors of 160 / 370 / 195 W (a strict lower bound on wasted power while running)"
- **Evidence (paths, lines, values):** Claude CLAIMS_AUDIT.md claim #7: recomputed 159.4/368.0/192.7 W matches, but assumptions (a) line current = main-winding current false for capacitor motors, (c) R resolution ±0.1 Ω gives ±11 W not in u, (d) run selection #2 from 8 s run vs 240 s run ≈396 W. Nemotron F05b-LOSS01: losses exceeding input power; F05b-EFF01: efficiency % claimed despite R12.
- **Independent check:** Nemotron recomputed no-load input power (414/631/223 W) and confirmed the floor values are conditional estimates, not strict lower bounds.
- **Proposed correction:** Present as "no-load rotational-loss estimate (main-winding copper removed at class-limit temperature)" with conditions stated; remove energy-per-1000h figures.
- *logged 2026-12-12T22:10:51-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F10-CLAIM02 · Claims register · major · CONTRADICTED
- **Claim / object:** "Efficiency ≈88 % (HEALTHY) printed to operator log"
- **Evidence (paths, lines, values):** Claude CLAIMS_AUDIT.md claim #5: no torque/dynamometer, no mechanical output power, noload_sweep.py refuses variac sweep ("REFUSED: no variac sweep"). Nemotron F05b-EFF01: efficiency % and annual waste claimed despite R12 (no efficiency rule). Owner rule: no efficiency %.
- **Independent check:** Nemotron confirmed no torque sensor exists; mechanical output power cannot be established; efficiency is IMPOSSIBLE to claim.
- **Proposed correction:** Remove efficiency entirely; mark EQ-12/EQ-33 RETIRED/INCORRECT; session_log.txt "η≈88 % (HEALTHY)" is a pre-purge artifact, not evidence.
- *logged 2026-12-12T22:12:40-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F10-CLAIM04 · Claims register · major · PARTIALLY VERIFIED
- **Claim / object:** "Repeatability ≈5 W/kW within-motor vs ≈83 W/kW between-motor"
- **Evidence (paths, lines, values):** Claude CLAIMS_AUDIT.md claim #6: repeatability claim; Nemotron F05b-AVG01: "median of 11 runs" not in code; no 11-run sweep performed on 24 Oct. Within-motor spread driven by PZEM garbage frames and variac steps.
- **Independent check:** Nemotron re-analyzed raw 24 Oct data; repeatability figures are conditional on run selection and not robustly established.
- **Proposed correction:** State repeatability as within-run spread only, with run-selection conditions and PZEM garbage-frame exclusion documented.
- *logged 2026-12-12T22:13:15-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F10-CLAIM05 · Claims register · major · PARTIALLY VERIFIED
- **Claim / object:** Claim 2: "Thermocouples agree within 2.25 °C at rest"
- **Evidence (paths, lines, values):** Claude CLAIMS_AUDIT.md claim 2: 3 MAX6675 probes, 20 min at rest; spread median 1.0 °C, 95th percentile 1.5 °C, max 2.25 °C; criterion set equal to observed maximum. Nemotron F04b_report.md EQ-01/EQ-17/EQ-19 thermal equations; MAX6675 cold-junction error ±3 °C (datasheet).
- **Independent check:** The agreement spread is real (median 1.0 °C) but the ≤2.25 °C pass criterion is post-hoc (set equal to observed max). Absolute accuracy not verified - MAX6675 cold-junction error alone is ±3 °C, exceeding the criterion.
- **Proposed correction:** Restate as "median spread 1.0 °C, 95th percentile 1.5 °C at rest; absolute accuracy not verified" (as Claude's corrected statement does).
- *logged 2026-12-12T22:23:54-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F10-CLAIM06 · Claims register · major · PARTIALLY VERIFIED
- **Claim / object:** Claim 4: "Installation ratio (loose/bolted) shows motor #3 vibrates 66% more loose"
- **Evidence (paths, lines, values):** Claude CLAIMS_AUDIT.md claim 4: corrected report line 243 "Installation ratio (loose / bolted RMS), recomputed from raw: 1.00 / 0.53 / 1.71". Nemotron F04c_report.md: effective fs ≈ 58.8 Hz not 100 Hz, timestamps in bursts of ~10 samples, single MPU6050.
- **Independent check:** The ratio is directionally correct but based on single-sensor data at ~25.6-58.8 Hz effective fs (not 100 Hz claimed), with burst timestamps. Screening indicator only, not a validated vibration diagnosis.
- **Proposed correction:** State as screening indicator only, disclose effective fs and single-sensor limitation; do not present as validated diagnosis.
- *logged 2026-12-12T22:23:59-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F10-CLAIM07 · claims_register · major · PARTIALLY VERIFIED
- **Claim / object:** Claim 2: "Thermocouples agree within 2.25 °C at rest" (CLAIMS_AUDIT.md row 2)
- **Evidence (paths, lines, values):** CLAIMS_AUDIT.md row 2: 3 MAX6675 probes, 20 min at rest, spread median 1.0 °C, 95th percentile 1.5 °C, max 2.25 °C; criterion set equal to observed maximum (post-hoc). MAX6675 cold-junction error alone ±3 °C (datasheet). F-10 in CODE_AUDIT.md.
- **Independent check:** Agreement at rest is real (observed spread ≤2.25 °C), but the criterion was post-hoc and agreement is not calibration; absolute accuracy was not verified.
- **Proposed correction:** Restate as "median spread 1.0 °C, 95th percentile 1.5 °C at rest; absolute accuracy not verified" (as in corrected report).
- *logged 2026-12-12T22:29:42-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F10-CLAIM08 · claims_register · major · PARTIALLY VERIFIED
- **Claim / object:** Claim 4: "Motor-to-motor difference 80.4 W/kW" (CLAIMS_AUDIT.md row 4)
- **Evidence (paths, lines, values):** CLAIMS_AUDIT.md row 4: between-motor SD 83.0 W/kW (this audit, R-free); motors differ in rating (0.74 / 1.5 kW), poles (#2 is 4-pole), topology and capacitor. F-02, F-06 in CODE_AUDIT.md.
- **Independent check:** The number 83.0 W/kW is confirmed; the interpretation as a rewind-quality spread is not — the motors are dissimilar and no before/after rewind data exists.
- **Proposed correction:** "Measurement noise is ≈13× smaller than the differences between these three dissimilar motors" — not a rewind-quality spread.
- *logged 2026-12-12T22:29:42-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F10-CLAIM09 · claims_register · major · PARTIALLY VERIFIED
- **Claim / object:** Claim 8: "Low-PF uncertainty: a 4.6° phase error would erase #1's floor" (CLAIMS_AUDIT.md row 8)
- **Evidence (paths, lines, values):** CLAIMS_AUDIT.md row 8: Q·Δφ = 34.85 W/° for #1, 4.57° erases 159.4 W; exact 34.78 W/°. PZEM manual specifies P ±0.5 % and PF ±1 % without stating the PF at which they apply. F-08 in CODE_AUDIT.md.
- **Independent check:** The arithmetic is correct; it is a sensitivity analysis, not an estimate of the actual error. P/(V·I·PF)≈1 check is internal consistency only (meter's own PF used).
- **Proposed correction:** Kept as a sensitivity; the meter phase check remains the one cheap physical check worth doing.
- *logged 2026-12-12T22:29:42-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F10-CLAIM10 · claims_register · critical · CONTRADICTED
- **Claim / object:** Claim 9: "The automatic safety cut-off performs (replayed, no false trips)" (CLAIMS_AUDIT.md row 9)
- **Evidence (paths, lines, values):** CLAIMS_AUDIT.md row 9: replay over all energised segments of 24 Oct shows it would have tripped on all 5 motor #1 runs at 235.6 V (I = 10.2–10.3 A > I_N 10 A). F-09 in CODE_AUDIT.md: SSR opening, latency and fail-closed behaviour never tested physically.
- **Independent check:** No physical validation exists. Motor #1 exceeds nameplate current at no load when mains is 235 V — a real finding, not a nuisance trip.
- **Proposed correction:** Report §8.4 rewritten; physical latency and SSR failure mode untested; claim of "no false trips" is incomplete.
- *logged 2026-12-12T22:29:42-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F10-CODE-F02 · code_findings · high · CONFIRMED-DEFECT
- **Claim / object:** F-02: Topology label wrong for motors #2 and #3 — recorded as cap_start but both have a measured run capacitor (permanent-split-capacitor, not capacitor-start).
- **Evidence (paths, lines, values):** CODE_AUDIT.md F-02: inspection.json ×2; E5. main_is_line_current() returns True for both; has_centrifugal_switch set True enabling "stuck centrifugal switch" hypothesis for motors that probably have no switch.
- **Independent check:** A capacitor-start motor has no run capacitor; both motors have one. Data fits PSC motors. Recorded inputs are not edited (R7); operator must confirm topology at the shop.
- **Proposed correction:** Flagged in report; operator must confirm topology at shop; do not edit recorded inputs (R7).
- *logged 2026-12-12T22:29:42-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F10-CODE-F04 · code_findings · high · CONFIRMED-DEFECT
- **Claim / object:** F-04: No-load input power presented as a floor on "wasted power while running" — not proven as a lower bound on in-service losses (single-phase backward-field rotor loss inside the floor; run capacitor sized to balance field near rated load).
- **Evidence (paths, lines, values):** CODE_AUDIT.md F-04: Final report §5 "Why it is a floor…"; energy figures (TL per 1000 h) attached to floors not defensible.
- **Independent check:** Floor is not proven to be a lower bound on in-service losses. Report now presents measured uncoupled (no-load) input power and decomposition; in-service losses not measured.
- **Proposed correction:** Removed energy figures; report presents measured no-load input power and decomposition only.
- *logged 2026-12-12T22:29:42-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F10-CODE-F05 · code_findings · medium · CONFIRMED-DEFECT
- **Claim / object:** F-05: Diagnostic vocabulary inflated — inspection.py:114 maps operator's "notchy" hand-spin to "grinding" before rules see it; motor #3's top hypothesis ("worn bearings — 80 %") cites "hand_spin = grinding".
- **Evidence (paths, lines, values):** CODE_AUDIT.md F-05: diagnostics.json #3 vs inspection.json #3 — software states a harsher observation than operator recorded.
- **Independent check:** Mapping should pass operator's word through unchanged; listed as code fix for maintainers.
- **Proposed correction:** Pass operator's word through unchanged; code fix for maintainers.
- *logged 2026-12-12T22:29:42-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F10-CODE-F06 · code_findings · medium · CONFIRMED-DEFECT
- **Claim / object:** F-06: Single-sensor rules with hand-set weights — #1 "stuck centrifugal switch 45 %" on I_NL/I_FL alone; #2 "air-gap eccentricity 55 %" ignores #2 is 4-pole; #3 "worn bearings 80 %" on installation ratio attributed to three-legged frame; vibration_metrics.py states instrumentation cannot detect bearing defects.
- **Evidence (paths, lines, values):** CODE_AUDIT.md F-06: rule text in diagnostics.json; rankings are screening prompts, not diagnoses.
- **Independent check:** Report §9 rewritten around cross-sensor evidence matrix; rankings are screening prompts, not diagnoses.
- **Proposed correction:** Report §9 rewritten around cross-sensor evidence matrix; rankings are screening prompts, not diagnoses.
- *logged 2026-12-12T22:29:42-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F10-CODE-F07 · code_findings · medium · CONFIRMED-DEFECT
- **Claim / object:** F-07: "mm/s" vibration values are not velocities — EQ-36 divides acceleration RMS by 2π·50 Hz assuming all energy at 50 Hz; measured spectra put 43–79 % of variance in folded 2×line (100 Hz) band where true velocity factor is half.
- **Evidence (paths, lines, values):** CODE_AUDIT.md F-07: em_band_results.json; S3. Absolute "mm/s" numbers in JSON files are meaningless as velocities.
- **Independent check:** Installation ratios are unaffected. Report uses RMS acceleration (mg) only.
- **Proposed correction:** Report uses RMS acceleration (mg) only; absolute mm/s values removed.
- *logged 2026-12-12T22:29:42-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F10-CODE-F08 · code_findings · low · CONFIRMED-DEFECT
- **Claim / object:** F-08: Hidden default — phone-SPL dialog pre-fills 65.0 dB, so a careless OK records 65 dB as a measurement; code comment calls phone apps "±2 dB calibrated" which is unsourced.
- **Evidence (paths, lines, values):** CODE_AUDIT.md F-08: test_screen.py ~line 1740. Stored values (73–89 dB) are not 65, so it did not bite on 24 Oct.
- **Independent check:** Risk of a fabricated value (R3). Default should be empty.
- **Proposed correction:** Code fix: default should be empty, not 65.0 dB.
- *logged 2026-12-12T22:29:42-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F10-CODE-F09 · code_findings · high · CONFIRMED-DEFECT
- **Claim / object:** F-09: Safety cut-off not physically validated — rule replayed only on runs stored in motor folders; independent replay of every energised segment of 24 Oct day stream shows it would have tripped on all 5 early motor #1 runs (14:40–14:48, 235.6 V, I = 10.2–10.3 A vs I_N = 10 A).
- **Evidence (paths, lines, values):** CODE_AUDIT.md F-09: E9; 20261024_pzem.csv; S2. SSR opening, latency and failure mode (SSR usually fails closed) never tested physically.
- **Independent check:** Motor #1 exceeds nameplate current at no load when mains is 235 V — real finding, not nuisance trip. Report §8.4 rewritten.
- **Proposed correction:** Report §8.4 rewritten; physical validation (SSR latency, failure mode) still needed.
- *logged 2026-12-12T22:29:42-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F10-CODE-F10 · code_findings · medium · CONFIRMED-DEFECT
- **Claim / object:** F-10: Post-hoc criterion — Panel C's pass criterion "spread ≤ 2.25 °C" equals the observed maximum (2.25 °C); MAX6675 cold-junction error alone ±3 °C (datasheet), so probe agreement at rest says nothing about absolute accuracy.
- **Evidence (paths, lines, values):** CODE_AUDIT.md F-10: bundle.json C; E2. "PASS" carried no information.
- **Independent check:** Restated as "median spread 1.0 °C, 95th percentile 1.5 °C at rest; absolute accuracy not verified".
- **Proposed correction:** Restated criterion; absolute accuracy not verified.
- *logged 2026-12-12T22:29:42-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F10-CODE-F11 · code_findings · medium · CONFIRMED-DEFECT
- **Claim / object:** F-11: Report said "no variac data exists" but it does — motor #1 ran uncoupled at 4 variac steps (178/196/220/229 V, 29–64 s each) during CT calibration; five earlier runs at 235.6 V also exist (14:40–14:48). Neither was used.
- **Evidence (paths, lines, values):** CODE_AUDIT.md F-11: 20261024_pzem.csv; S2. Unused evidence.
- **Independent check:** Analysed in study 03 (saturation finding D-1).
- **Proposed correction:** Analysed in study 03; variac data exists and was used.
- *logged 2026-12-12T22:29:42-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F10-CODE-F12 · code_findings · medium · CONFIRMED-DEFECT
- **Claim / object:** F-12: Data conflict — motor #2's run-capacitor nameplate value is 50 µF in nameplate.json but 40 µF in inspection.json; measured value is 45.4 µF, so deviation is −9.2 % or +13.5 % depending on which file is right.
- **Evidence (paths, lines, values):** CODE_AUDIT.md F-12: E5. Deviation sign unknown.
- **Independent check:** Reported as unresolved; the label must be read at the shop.
- **Proposed correction:** Unresolved; label must be read at the shop.
- *logged 2026-12-12T22:29:42-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F10-CODE-F13 · code_findings · low · CONFIRMED-DEFECT
- **Claim / object:** F-13: Retired equations still marked VERIFIED — EQ-12 and EQ-33 (efficiency), EQ-06/07/30 (pump). Motor #1's session log of 24 Oct printed "η≈88 % (HEALTHY)" to operator log before purge.
- **Evidence (paths, lines, values):** CODE_AUDIT.md F-13: Register dump; session_log.txt. Inconsistent with R12.
- **Independent check:** Marked RETIRED/INCORRECT in the equation audit.
- **Proposed correction:** Marked RETIRED/INCORRECT in equation audit.
- *logged 2026-12-12T22:29:42-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F10-CODE-F14 · code_findings · low · CONFIRMED-DEFECT
- **Claim / object:** F-14: IEEE 112-2004 cited but superseded by IEEE 112-2017 (published 2018-02-14); IEEE 43-2013 is "Inactive-Reserved" since 2024-03-21.
- **Evidence (paths, lines, values):** CODE_AUDIT.md F-14: IEEE standards pages.
- **Independent check:** Citation currency issue; source register updated.
- **Proposed correction:** Source register updated with current standard numbers.
- *logged 2026-12-12T22:29:42-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F10-CODE-F15 · code_findings · info · CONFIRMED-DEFECT
- **Claim / object:** F-15: 1× shaft frequency of 2-pole motors (~49.8 Hz) lies above the stream's Nyquist frequency (~49.4 Hz) and folds to ~48.8–49.0 Hz; 2×line component folds to ~1.2 Hz; MPU's 44 Hz low-pass attenuates both but they still dominate.
- **Evidence (paths, lines, values):** CODE_AUDIT.md F-15: S3. Any frequency-domain claim needs folding arithmetic.
- **Independent check:** Used deliberately in study D-3.
- **Proposed correction:** Used deliberately in study D-3 with folding arithmetic.
- *logged 2026-12-12T22:29:42-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F11-LIM01 · Efficiency / energy · critical · CONFIRMED-DEFECT
- **Claim / object:** Motor efficiency can be established from the test bench.
- **Evidence (paths, lines, values):** Raw 24 Oct data: slow stream has no torque/RPM columns (dead fields); session_log motor #1 line 49 "loss=596 W η not computable (INCONSISTENT)"; motor #2 session log "η / kWh not defined (uncoupled)"; motor #3 same. nameplate.json has_pump=false for all 3. No dynamometer/tachometer anywhere in project.
- **Independent check:** Confirmed from raw CSV columns (no torque/RPM), session logs, and summary.json verdicts "NOT ASSESSABLE" for all 3 motors.
- **Proposed correction:** State explicitly: efficiency is not measurable on this rig; report input power and no-load losses only; remove any η% claims.
- *logged 2026-12-12T22:40:19-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F11-LIM02 · Rewind quality / equivalence · critical · CONFIRMED-DEFECT
- **Claim / object:** Rewind quality (before/after, loss floor, equivalence) can be assessed.
- **Evidence (paths, lines, values):** summary.json tpqi_v2 for all 3 motors: verdict "NOT ASSESSABLE", reason "No motor-specific reference (pre-rewind test of this unit, a new unit of the same model, or OEM loss data)... generic per-kW tables vary ≥ 30 % between makers". No before/after rewind experiment possible (owner constraint).
- **Independent check:** Read all 3 summary.json tpqi_v2 blocks — identical NOT ASSESSABLE verdict.
- **Proposed correction:** Withdraw rewind-equivalence/loss-floor claims; report each motor as an independent as-found record with no rewind judgement.
- *logged 2026-12-12T22:40:19-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F11-LIM03 · Shaft speed / mechanical · critical · CONFIRMED-DEFECT
- **Claim / object:** Shaft speed, slip, and F&W losses can be measured.
- **Evidence (paths, lines, values):** session_log motor #1 line 5 "speed: NOT_ASSESSED, why: no shaft-speed measurement (no tachometer on this rig, D-201)". Raw slow stream RPM field dead. No dynamometer.
- **Independent check:** Confirmed from session logs and raw CSV (no RPM column populated).
- **Proposed correction:** Remove speed/slip/F&W claims; state speed is unmeasured (null with reason).
- *logged 2026-12-12T22:40:19-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F11-LIM04 · Vibration · major · CONFIRMED-DEFECT
- **Claim / object:** Two-axis vibration at 100 Hz is available for bearing diagnosis.
- **Evidence (paths, lines, values):** Raw 20261024_vib.csv: ax1=ay1=az1=0 all zero (dead channels); only ax2/ay2/az2 live (single MPU). fs≈98.76 Hz (not 100 Hz) with timestamp gaps up to 0.186 s. No speed reference to map vibration to bearing defect frequencies.
- **Independent check:** Computed fs from raw timestamps = 98.76 Hz; verified 3 of 6 channels identically zero.
- **Proposed correction:** Report single-axis vibration at ~99 Hz; withdraw 100 Hz / two-axis / bearing-diagnosis claims.
- *logged 2026-12-12T22:40:19-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F11-LIM05 · Statistical / generalizability · major · CONFIRMED-DEFECT
- **Claim / object:** Results generalize across motors / rewind quality.
- **Evidence (paths, lines, values):** n=3 motors, single day (24 Oct 2026), single operator. Motors differ (1.5 kW 2-pole GAMAK, 1.5 kW 4-pole UNKNOWN, 0.74 kW 2-pole KAILSEN). No between-day data (13 Dec planned, not executed; no Dec raw files exist).
- **Independent check:** Verified session logs span only 2026-10-24; no 202612* raw files; no Dec session folders.
- **Proposed correction:** Frame as n=3 case records, not a comparative study; explicitly state no between-day or between-rewind inference is supported.
- *logged 2026-12-12T22:40:19-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F11-LIM06 · Instrumentation traceability · major · CONFIRMED-DEFECT
- **Claim / object:** Electrical measurements are traceable to a reference standard.
- **Evidence (paths, lines, values):** PZEM-004T accuracy class not documented; clamp meter model/accuracy class not recorded; calibration N=8 used initially (wrong; actual 9-turn loop), calibration "predates D-116 and belongs to the old (burned-out) unit" (session_log #1 line 4). No independent real-power reference.
- **Independent check:** Verified from session_log line 4 and raw data; instrument datasheets give no traceability.
- **Proposed correction:** State all electrical values are PZEM-referred with unknown traceability; list calibration provenance as a limitation.
- *logged 2026-12-12T22:40:19-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F11-LIM07 · Thermal · major · CONFIRMED-DEFECT
- **Claim / object:** Thermal resistance and loss split can be determined.
- **Evidence (paths, lines, values):** TAMB field 0% populated in raw stream (dead). Only 3 thermocouples at fixed locations (fan/shaft/cable), no winding temperature. No load/speed/torque → loss split and thermal resistance unmeasurable (THRM01/THRC01).
- **Independent check:** Confirmed TAMB all NaN in raw CSV; thermocouple locations fixed.
- **Proposed correction:** Report temperatures as raw readings only; withdraw thermal-resistance and loss-split claims.
- *logged 2026-12-12T22:40:19-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F11-LIM08 · Standards compliance · major · CONFIRMED-DEFECT
- **Claim / object:** Testing complies with IEEE 43 / IEC 60034 / efficiency standards.
- **Evidence (paths, lines, values):** IEEE 43 used only for insulation spot-check (IR ≥ 5 MΩ). IEC 60034-30-2 not applicable to fixed-speed single-phase motors (F07 CONTRADICTED). No dynamometer → no IEC 60034-2-1 efficiency test possible. No full standard text accessible (F07 PARTIALLY VERIFIED/UNVERIFIABLE).
- **Independent check:** Crosschecked F07 findings and equipment constraints (no torque/speed).
- **Proposed correction:** Withdraw standards-compliance claims; cite only the insulation spot-check against IEEE 43 Table 3.
- *logged 2026-12-12T22:40:19-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F12-FRAM01 · Academic framing — scope · critical · CONTRADICTED
- **Claim / object:** The project can support an efficiency / rewind-quality / diagnosis claim for rewound single-phase pump motors.
- **Evidence (paths, lines, values):** n=3 motors, single day 24 Oct 2026; uncoupled tests only; no tachometer, no dynamometer, no torque sensor; all summary.json verdicts = NOT ASSESSABLE; all 3 motors ran above nameplate current (I_mean 17.16–28.32 A vs nameplate 4.6–10 A). [F03, F11 verified from raw data]
- **Independent check:** Re-analyzed raw 20261024.csv and data/24102026#1..#3 with own Python; confirmed no torque/RPM columns, no December data, NOT ASSESSABLE verdicts.
- **Proposed correction:** Reframe thesis as a low-cost multi-sensor screening platform + MotorPass record system; explicitly exclude efficiency, rewind-equivalence, diagnosis, and certification claims.
- *logged 2026-12-12T22:43:36-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F12-FRAM02 · Academic framing — supported contribution · major · VERIFIED (qualitative; n=3 limits fleet inference)
- **Claim / object:** The rig demonstrates repeatable electrical input measurement at fixed variac steps for 3 specific rewound motors on one day, with between-motor variation dwarfing within-motor variation.
- **Evidence (paths, lines, values):** Raw 24 Oct data: Motor 3 stable (V 226.1 V, I 17.2 A across run); Motors 1 and 2 drift with variac adjustment; between-motor variation dwarfs within-motor. [F03 verified]
- **Independent check:** Own Python re-analysis of raw CSV; confirmed stability/drift patterns and n=3 between-motor dominance.
- **Proposed correction:** Frame repeatability as within-motor at fixed voltage steps, explicitly bounded to n=3 motors, one day, one operator.
- *logged 2026-12-12T22:43:36-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F12-FRAM03 · Academic framing — instrumentation limits · major · VERIFIED
- **Claim / object:** Vibration channel is usable for screening: fs≈98.8 Hz (not 100), single live axis (2 of 3 axes dead), 1.89% NaN, 100 Hz mains alias at 1.23 Hz confirmed as dominant spectral peak.
- **Evidence (paths, lines, values):** Raw 20261024_vib.csv: computed fs≈98.76 Hz, Nyquist 49.4 Hz, two zero axes, 1.89% NaN, alias at 1.23 Hz. [F03-F04 verified]
- **Independent check:** Own Python on raw vibration CSV; confirmed sampling rate, dead axes, NaN rate, aliasing.
- **Proposed correction:** Disclose fs≈98.8 Hz, single-axis, aliasing; limit vibration to gross screening only, not bearing/fault diagnosis.
- *logged 2026-12-12T22:43:36-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F14-ROAD01 · completion_roadmap · major · SUPPORTED
- **Claim / object:** The only defensible CIU submission is R2, retitled to a screening-platform/condition-record scope, with all efficiency/loss-floor/rewind-equivalence language removed and n=3 explicitly stated.
- **Evidence (paths, lines, values):** F08 B3 (R1 subtitle "loss floors"/"rewind-equivalence protocol" contradicted); F10-CLAIM01/07; F11 LIM-01 (no efficiency possible, n=3); owner rules (no efficiency %).
- **Independent check:** Cross-checked against F08 report assessment and F11 limitations; consistent with raw data reality (no dynamometer/tachometer → no output power → no efficiency).
- **Proposed correction:** Submit R2 not R1; retitle; strip efficiency language; add unresolved-limitations section (CIU-1 to CIU-13).
- *logged 2026-12-12T22:54:31-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F14-ROAD02 · completion_roadmap · major · SUPPORTED
- **Claim / object:** MotorPass is product-ready as a workshop hand-over record system (3 cards, hash-chain verified, auto PDF reports) but NOT as certified condition monitoring; baseline is PROVISIONAL (1 session).
- **Evidence (paths, lines, values):** card JSON schema v1.0.0; 3 cards mapped to 24 Oct sessions; F05c hash-chain verified; MAPPING.md; ir_1min_mohm upper-limit u=null; r_cold_ohm single two-wire; signature null; comparison null.
- **Independent check:** Read card JSON files and MAPPING.md directly; hash-chain fields present; null fields confirmed.
- **Proposed correction:** After 13 Dec, update cards to ESTABLISHED (2 sessions); print/apply QR stickers only when physically labelled; fill nameplate nulls; keep reports as workshop hand-over, not certified monitoring.
- *logged 2026-12-12T22:54:31-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### F14-ROAD03 · completion_roadmap · major · SUPPORTED
- **Claim / object:** 13 Dec can only add between-day repeatability; it cannot close efficiency, bearing diagnosis, or standards-compliance gaps.
- **Evidence (paths, lines, values):** F11 LIM-01 (no efficiency without output power); F11 LIM-04 (dead channels, fs≈25.6 Hz, no speed reference → no bearing diagnosis); owner rules (no dynamometer/tachometer, no before/after rewind); run sheet v2 (repeatability extension only).
- **Independent check:** Confirmed against F11 limitations and owner equipment constraints; no new hardware available per project rules.
- **Proposed correction:** Treat 13 Dec as repeatability extension, not validation; do not claim it closes any critical limitation.
- *logged 2026-12-12T22:54:31-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### C01-C01 · completion-evidence-condition-1-2 · info · VERIFIED
- **Claim / object:** Original methodology/objectives and procedures examined from primary sources
- **Evidence (paths, lines, values):** Capstone Report.pdf §1.3 Objectives, §1.4 Scope, §4.1-4.5 loss segregation/TPQI/thermal stabilisation, §5.1-5.5 sub-studies A-D; Lab Journal.pdf Form 1; git first commit e3d4243 docs/METHODOLOGY.md (workflow only, not research objectives)
- **Independent check:** PDF text extraction from ORIGINAL_SOURCES_READONLY primary copies; cross-checked against project_context narrative (which matches)
- **Proposed correction:** None needed — conditions 1 & 2 fully covered by primary sources
- *logged 2026-12-12T23:01:59-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*

### C01-COMPLETE · completion-evidence · info · VERIFIED
- **Claim / object:** All 9 owner conditions examined; 5 VERIFIED, 4 PARTIALLY VERIFIED with gaps named exactly
- **Evidence (paths, lines, values):** Deliverable 15_completion_evidence.md; evidence entries E088–E096; C01_report.md
- **Independent check:** Cross-checked against coverage_report (282 scripts, 34 historical day files, 8 original-source files, 87 evidence entries) and directory listings of raw/, archive/, data/, app/, firmware/, tests/, PRODUCT_SYSTEM reports, ORIGINAL_SOURCES_READONLY
- **Proposed correction:** None — completion evidence complete; gaps documented for Claude's continuation instructions
- *logged 2026-12-12T23:06:17-05:00 by Nemotron, phase 2; NOT yet confirmed by Claude*
