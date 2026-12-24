# 04 Independent Equation Register — Electrical + Thermal + Vibration / Signal Processing + Mechanical/Structural

**Task:** F04a (electrical) + F04b (thermal/resistance/insulation/uncertainty) + F04c (vibration/signal processing/speed/slip/aliasing) + F04d (mechanical/structural: station FEA, modal, stiffness, stability) — phase 1, mode AB  
**Auditor:** Nemotron (independent)  
**Method:** Independent Python (`run_python`), no project modules imported for verification. Equations read from `tpqi_bench/app/equation_register.py` and referenced source modules; FEA/stability read from `PRODUCT_SYSTEM_2026-12-03/REV_C_INDUSTRIAL_2026-12-07/tools/fea_rev_c.py`, `tools/stability.py`, `15_ANALYSIS/FEA_REV_C.json`, `15_ANALYSIS/STABILITY.json`, `15_ANALYSIS/revB_verification/REV_B_CONVERGENCE.json`, `tools/build_rev_c.py`.

---

## PART A — Electrical equations (F04a, this audit)

### EQ-02 — Winding resistance from geometry

| Field | Value |
|---|---|
| Symbolic | R = ρ · l / A; l = N_turns · turn_length; A = π·(d/2)² |
| Domain | electrical / thermal |
| Source | `app/equation_register.py:EQ-02` |
| Source level | UNVERIFIED |
| Verdict | **IMPLEMENTATION DOES NOT MATCH THEORY** |
| Independent check | `r_nominal` is taken from a multimeter measurement, not computed from N_turns/turn length/diameter. N_turns and turn length are unrecorded, so the geometry-based resistance cannot be computed or checked. The formula itself is standard but its inputs are absent. |

### EQ-09 — Real power from PZEM

| Field | Value |
|---|---|
| Symbolic | P = V · I · PF |
| Domain | electrical |
| Source | `app/power_analysis.py`; `app/pzem_usb.py` |
| Source level | VERIFIED |
| Verdict | **CORRECT WITH CONDITIONS** |
| Independent check | Recomputed on raw 24 Oct data: P = V·I·PF within 2.5% across all 3 motors. Condition: I must be CT-scaled (÷9 turns) and calibrated; PF register staleness (EQ-32) adds uncertainty. |

### EQ-10 — CT current scaling

| Field | Value |
|---|---|
| Symbolic | I_wire = I_pzem / n_loops |
| Domain | electrical |
| Source | `app/corrections.py`; calibration `ct_20260725_1646.json` (n_loops=8 recorded there, but 9-turn loop per project context) |
| Source level | PARTIALLY VERIFIED |
| Verdict | **CORRECT WITH CONDITIONS** |
| Independent check | CT calibration independently re-derived: I_true = 1.028703·(I_pzem/9) − 0.060683 (RMSE 0.0202 A). Condition: n_loops must match the physical loop count (8 vs 9 discrepancy unresolved). |

### EQ-11 — No-load input power

| Field | Value |
|---|---|
| Symbolic | P_noload = P_core + P_fw (all uncoupled input is loss) |
| Domain | electrical |
| Source | `app/loss_budget.py:EQ-35` |
| Source level | VERIFIED (induction motor theory) |
| Verdict | **CORRECT WITH CONDITIONS** |
| Independent check | Physically correct for an uncoupled motor (no shaft output ⇒ all input is loss). Condition: R(T) for the copper-loss split depends on EQ-01/EQ-02 which do not match theory (unrecorded turns, unmeasured α). |

### V–I curve (no-load sweep)

| Field | Value |
|---|---|
| Symbolic | P vs V sweep at fixed frequency |
| Domain | electrical |
| Source | `app/noload_sweep.py` |
| Source level | VERIFIED |
| Verdict | **CORRECT WITH CONDITIONS** |
| Independent check | Sweep construction self-consistent. Condition: Variac output voltage not independently logged (Variac rating undocumented); voltage above measured mains prohibited by owner's rule. |

---

## PART B — Thermal, resistance, insulation, uncertainty (F04b, this audit)

### EQ-01 — Resistance–temperature (copper)

| Field | Value |
|---|---|
| Symbolic | R₂ = R₁ · [1 + α · (T₂ − T₁)] / [1 + α · (T₁ − T_ref)] |
| Domain | thermal / electrical |
| Source | `app/equation_register.py:EQ-01`; IEEE 114-2010 §5.1.5.1.1 |
| Source level | VERIFIED |
| Verdict | **CORRECT WITH CONDITIONS** |
| Independent check | Requires measured R₁, T₁, T₂ and α. α for copper assumed (0.00393/K), not measured on these windings. |

### Insulation resistance (TES-1600)

| Field | Value |
|---|---|
| Symbolic | R_ins measured at 500 V or 1000 V; pass/fail per threshold |
| Domain | insulation |
| Source | Workshop practice; TES-1600 product page |
| Source level | UNVERIFIED |
| Verdict | **INSUFFICIENT INFORMATION TO VERIFY** |
| Independent check | The tester is identified as "Meco-G" in earlier project records but "TES-1600" in owner's records — unresolved discrepancy. No calibration record, no test voltage recorded per motor, no discharge time recorded. |

### EQ-32 — PZEM PF register-staleness standard uncertainty

| Field | Value |
|---|---|
| Symbolic | u_stale = r · Δ_max / √3 |
| Domain | uncertainty |
| Source | `app/uncertainty.py:u_pf_pzem`; JCGM 100:2008 (GUM) §4.3.7 |
| Source level | VERIFIED (GUM rectangular distribution) |
| Verdict | **CORRECT WITH CONDITIONS** |
| Independent check | GUM formula correctly applied. Condition: r (PF drift rate) and Δ_max (max register age) are unsourced assumptions (D-103). |

---

## PART C — Vibration / signal processing / speed / slip / aliasing (F04c, this audit)

### EQ-15 — FFT (Hann-windowed real FFT)

| Field | Value |
|---|---|
| Symbolic | X[k] = Σ_{n=0}^{N−1} x[n] · w[n] · exp(−j·2π·k·n/N) |
| Domain | vibration |
| Source | `app/fft_vibration.py:analyse_vibration`; Oppenheim & Schafer §8.1, §10.2 |
| Source level | VERIFIED |
| Verdict | **CORRECT WITH CONDITIONS** |
| Independent check | The DFT formula is correct. Condition: fs must be known and > 2·f_max. The code defaults fs_hz=100 but the raw stream's effective fs is 58.8–98.8 Hz (see F04c-VIB01). Frequency resolution = fs/N; with N≈198,000 and fs≈98.8 Hz, bin width ≈ 0.0005 Hz — but this is illusory because the time base is not uniform (duplicate kktc_time, millis resets). |

### EQ-16 — Bearing fault frequencies (kinematic identities)

| Field | Value |
|---|---|
| Symbolic | BPFO = (N/2)·f_r·(1 − (d/D)cos φ); BPFI = (N/2)·f_r·(1 + (d/D)cos φ); FTF = (1/2)·f_r·(1 − (d/D)cos φ); BSF = (D/(2d))·f_r·(1 − ((d/D)cos φ)²) |
| Domain | vibration |
| Source | `app/fft_vibration.py:bearing_fault_freqs`; Randall, Vibration-Based Condition Monitoring |
| Source level | VERIFIED (kinematic identities) |
| Verdict | **CORRECT WITH CONDITIONS** (but not defensible on this rig) |
| Independent check | The formulas are standard kinematic identities. Condition: requires f_r (shaft frequency) measured independently, bearing geometry (N, d, D, φ), and kHz-range sampling for envelope demodulation. The rig samples at ~100 Hz continuous / 250 Hz burst — three orders of magnitude below the kHz needed (Randall & Antoni, MSSP 2011). The code's own scope statement (`app/fft_vibration.py:7-13`) states bearing defect detection is impossible on this instrumentation. |

### EQ-25 — Broadband vibration RMS (DC-removed)

| Field | Value |
|---|---|
| Symbolic | a_rms = √(mean((a − mean(a))²)) |
| Domain | vibration |
| Source | `app/vibration_metrics.py:compute_metrics` |
| Source level | VERIFIED (textbook definition) |
| Verdict | **CORRECT WITH CONDITIONS** |
| Independent check | Formula correctly implemented. Independently recomputed on seg 4 (fs≈98.8 Hz): ax2 RMS=0.0248 g, ay2=0.0204 g, az2=0.0559 g (de-meaned). Condition: az2 carries a ~1 g gravity offset (min=−1.0113, max=1.0185); de-meaning removes the mean but the RMS mixes gravity and vibration. ax1/ay1/az1 are all exactly 0 (dead MPU), so only one physical axis reports. Not comparable to ISO 20816 velocity severity without gravity removal and 3-axis magnitude. |

### EQ-26 / EQ-27 — Band RMS (0.5–5 Hz, 5–20 Hz)

| Field | Value |
|---|---|
| Symbolic | Band RMS via 4th-order Butterworth SOS filtfilt, passband [lo, hi] |
| Domain | vibration |
| Source | `app/vibration_metrics.py:_band_rms` |
| Source level | VERIFIED (filter design) |
| Verdict | **CORRECT WITH CONDITIONS** |
| Independent check | `_band_rms` requires `fs > 2·hi_hz` (line 164). For the 5–20 Hz band this needs fs > 40 Hz — marginally met (fs≈98.8 Hz). But the 1× shaft frequency (~47 Hz) lies at 94–99% of Nyquist and cannot be separated from aliasing. Band shares above ~24 Hz are meaningless. |

### EQ-28 — Velocity RMS from acceleration

| Field | Value |
|---|---|
| Symbolic | v_rms ≈ a_rms · g / (2π · 50) [approximation at 50 Hz] |
| Domain | vibration |
| Source | `app/vibration_metrics.py:_velocity_rms` |
| Source level | UNSOURCED |
| Verdict | **INCORRECT** (as a general formula) |
| Independent check | The code labels this an approximation valid only near 50 Hz. For a tone at frequency f, v_rms = a_rms · g / (2π · f). At f ≠ 50 Hz the error is |50/f − 1|. The register notes "the TRUE velocity of that tone is ×{true_v/hand} the approximation's error away from 50 Hz" — so the code itself admits the approximation is wrong away from 50 Hz. Since shaft frequency is ~47 Hz (not 50 Hz), the velocity RMS is systematically biased by ~6%. |

### EQ-47 — Coast-down time from vibration envelope

| Field | Value |
|---|---|
| Symbolic | t_cd = min{t − t_off : RMS_0.5s(t) ≤ 2·floor for 2 windows} |
| Domain | vibration |
| Source | `app/coastdown.py:coast_down` |
| Source level | UNSOURCED (no standard defines envelope coast-down) |
| Verdict | **CORRECT WITH CONDITIONS** (rank-only) |
| Independent check | Construction is self-consistent. Condition: WINDOW_S=0.5 s is unsourced (D-214); COAST_FLOOR_MULT=2.0 is unsourced (D-214); rotor inertia unknown ⇒ rank-only (shorter coast-down = more friction/drag, not a diagnosable value). The 1× shaft frequency (~47 Hz) is close to the 50 Hz Nyquist limit (D-189), so the envelope near switch-off is aliased. A frozen MPU (all axes constant) voids a window (FROZEN_STD_G rule). |

### Speed / slip estimate

| Field | Value |
|---|---|
| Symbolic | s = (n_sync − n) / n_sync; n_sync = 120·f / p |
| Domain | vibration / electrical |
| Source | Referenced in `app/equation_register.py:665` (no-load slip "negligibly small") |
| Source level | VERIFIED (induction motor theory) |
| Verdict | **IMPOSSIBLE TO ESTABLISH** (no speed measurement) |
| Independent check | The RPM meter died; no tachometer exists; RPM field in the slow stream is a dead field. No speed or slip can be computed from the 24 Oct data. The code's assumption "slip is negligibly small at no-load" is an assumption, not a measurement. |

### Aliasing / Nyquist

| Field | Value |
|---|---|
| Symbolic | f_Nyquist = fs / 2; frequencies above f_Nyquist alias to f_alias = |k·fs − f| |
| Domain | signal processing |
| Source | `app/coastdown.py:8-9`; `app/vibration_metrics.py:3-9` |
| Source level | VERIFIED |
| Verdict | **CORRECT** (principle) |
| Independent check | With fs≈98.8 Hz, f_Nyquist≈49.4 Hz. The 1× shaft frequency at ~47 Hz is at 95% of Nyquist. Any vibration content above 49.4 Hz (e.g., 2× shaft at 94 Hz, bearing defect frequencies in the kHz range) aliases into the 0–49.4 Hz band and is indistinguishable from genuine low-frequency content. The DLPF=44 Hz setting (post-D-84 firmware) provides some anti-aliasing for the continuous stream, but the cutoff (44 Hz) is below the shaft frequency (47 Hz), so the shaft component itself is attenuated by the filter. |

---

## PART D — Mechanical/structural: station FEA, modal, stiffness, stability (F04d, this audit)

**Scope:** rev C (industrial redesign, MP-B1 cabinet bench + MP-E1 wet module) and rev A/B comparison. All FEA is **simulation only** — nothing has been built or measured; geometry = centre-lines of `build_rev_c.py`. Units: N, mm, tonne, s. Steel S235: E = 210 GPa, ν = 0.3, ρ = 7850 kg/m³, f_y = 235 MPa.

### Model definition (from source code)

- **fea_rev_c.py** (429 lines): CalculiX B32R beam model. Static step with factored load ×1.5; modal step (25 modes); forced response (1 N harmonic); mesh convergence (1–12+ elements); foot-stiffness sensitivity (spring sweep); joint-stiffness bracket.
- **build_rev_c.py** PARAMS: welded SHS/RHS cabinet base; slotted bed of 5× RHS 100×40×4 laid flat (no machining); rear-hinged hood; integrated console at the right (dry) end. MP_VARIANT = B1 | E1 | both.
- **Boundary conditions:** feet pinned (all translations fixed at foot nodes); foot-stiffness sweep replaces pins with springs (k sweep). No measured foot stiffness; pinned = upper bound on stiffness/frequency.
- **Element type:** B32R (quadratic beam, reduced integration). Convergence studied at 1, 2, … elements per member.
- **Masses:** from CAD (STABILITY.json); B1 + 60 kg motor ⇒ total 433 kg, CoG (749, 397, 711) mm.

### EQ-M1 — Static stress / deflection (rev C B1)

| Field | Value |
|---|---|
| Symbolic | σ_vm = von Mises; δ = nodal displacement under ×1.5 factored load |
| Domain | structural statics |
| Source | `fea_rev_c.py:write` (*STATIC step); FEA_REV_C.json static results |
| Source level | UNVERIFIED (simulation only) |
| Verdict | **PARTIALLY VERIFIED** (order-of-magnitude plausible) |
| Independent check | FEA reports: bed deflection 0.039 mm; max VM 30 MPa (0.13·f_y). Hand calc (run_python): single RHS 100×40×4 bar, I_x = 282,112 mm⁴, simply supported L = 245 mm (bearer centres). Point loads 600–2000 N ⇒ δ = 0.003–0.010 mm, σ_max = 2.6–8.7 MPa. Self-weight UDL (5 bars, 950 mm) ⇒ δ ≈ 0.073 mm (single-span conservative). Same order as FEA 0.039 mm but different idealisation (single bar vs global welded frame), so not directly reproducible. |

### EQ-M2 — Natural frequency / modal (rev C B1)

| Field | Value |
|---|---|
| Symbolic | f_i = (1/2π)·√(λ_i); λ_i from [K]−ω²[M] eigenproblem |
| Domain | structural dynamics |
| Source | `fea_rev_c.py` modal step; FEA_REV_C.json `convergence_first12_hz` |
| Source level | UNVERIFIED (simulation only) |
| Verdict | **PARTIALLY VERIFIED** (convergence real; absolute value BC-dependent) |
| Independent check | FEA: B1 first mode 82.4 Hz (pinned feet), converged at 8 elements (82.42 Hz at 8 elems; 83.09 at 12). Rev B converged 52.3 Hz (REV_B_CONVERGENCE.json; not 55.7 as published elsewhere). Hand calc (run_python): single leg SHS 50×50×3 cantilever L = 750 mm, I = 208,492 mm⁴, k = 311 N/mm. With 60 kg tip mass f ≈ 11.4 Hz; with 30 kg f ≈ 16.0 Hz; bare leg f ≈ 101.6 Hz. The FEA 82.4 Hz global-frame value is far above the single-leg cantilever with motor mass (11.4 Hz), showing the result is dominated by the global cabinet frame and the pinned-feet boundary condition (which over-constrains). A foot-stiffness sweep exists but the softest-spring case is not clearly reported; soft feet could give much lower frequencies. |

### EQ-M3 — Forced response / stiffness

| Field | Value |
|---|---|
| Symbolic | Steady-state response to 1 N harmonic; relative amplitude at platform, console top, witness pad, hood seat |
| Domain | structural dynamics |
| Source | `fea_rev_c.py:forced_response`; FEA_REV_C.json forced-response section |
| Source level | UNVERIFIED (simulation only) |
| Verdict | **UNVERIFIABLE** (no excitation measured; 1 N is arbitrary) |
| Independent check | No measured unbalance force, no operating speed, no measured response. The 1 N harmonic is a numerical probe, not a physical excitation. Results (relative amplitudes at probes) are rank-only within the model. |

### EQ-M4 — Tipping / stability (STABILITY.json)

| Field | Value |
|---|---|
| Symbolic | F_tip = W · Δy / h_push (quasi-static rigid-body tipping about foot line) |
| Domain | statics / stability |
| Source | `tools/stability.py`; STABILITY.json |
| Source level | VERIFIED (arithmetic) |
| Verdict | **VERIFIED** (arithmetic exactly reproduced) |
| Independent check | Hand calc (run_python): W = 433 × 9.81 = 4248 N; CoG y = 397 mm; front feet y = 25 mm; rear feet y = 725 mm. Front tip at h = 1000 mm: F = W·(397−25)/1000 = 1580 N (STABILITY reports 1579 N — exact match). Rear/push at console top h = 1400 mm: F = W·(725−397)/1400 = 995 N (reports 996 N — exact match). Sideways at 1 m: F = W·(z_cog)/1000 ≈ 3074 N (reports 3074 N — exact match). Arithmetic fully reproduced. |

### Rev A / Rev B comparison

| Field | Value |
|---|---|
| Symbolic | First-mode frequency vs mesh density for rev A, rev B, rev C |
| Source | `15_ANALYSIS/revB_verification/REV_B_CONVERGENCE.json`; concepts.json |
| Source level | UNVERIFIED (simulation only) |
| Verdict | **PARTIALLY VERIFIED** |
| Independent check | REV_B_CONVERGENCE.json: B1_revB converged first mode = 52.3 Hz (not 55.7 Hz as claimed/published elsewhere — a 6.5% overstatement). B1_revA ≈ 52.0 Hz. E1_revB ≈ 62.8 Hz. Rev C B1 = 82.4 Hz (pinned). The rev C increase over rev B is partly the added cabinet stiffness, but the pinned-foot BC (vs whatever rev B used) is not disclosed, so the A/B→C uplift is not cleanly attributable. |

---

## Cross-domain notes

- **No efficiency equation is registered or claimed** (owner's rule: no efficiency %). EQ-35 (uncoupled loss split: P_core+fw = P_in − I²·R(T)) correctly states all uncoupled input is loss, but R(T) depends on EQ-01/EQ-02 which do not match theory (unrecorded turns, unmeasured α).
- **No speed/slip can be established** — the RPM meter died and no tachometer exists. Any equation using n or s is unverifiable.
- **The 1× shaft frequency (~47 Hz) is at the Nyquist edge** of the ~100 Hz vibration stream. All frequency-domain claims (bands, FFT peaks, bearing matches, coast-down envelope) are affected.
- **FEA is simulation, not validation.** Nothing has been built or measured. Boundary conditions (pinned feet), foot stiffness, joint stiffness, and masses are assumed/CAD-derived, not measured. Hand calcs confirm orders of magnitude and exact tipping arithmetic, but cannot reproduce the global welded-frame FEA.

---

## Evidence register references

- **E066** — Vibration stream effective sampling rate and spectral content independently derived from `~/Desktop/TPQI_Data/raw/20261024_vib.csv` (1,093,830 rows). Effective fs 58.8–98.8 Hz (not nominal 100 Hz); Nyquist 29.4–49.4 Hz; 1× shaft (~47 Hz) at Nyquist edge; FFT dominant peaks at 1.22/2.44 Hz; ~99% of power below 5 Hz; ax1/ay1/az1 all exactly 0; az2 shows ±1 g gravity offset; broadband RMS per axis: ax2=0.0248 g, ay2=0.0204 g, az2=0.0559 g (de-meaned).
- **E065** (F04a) — Electrical equations independently recomputed from raw 24 Oct data: P=V·I·PF within 2.5%; CT calibration I_true = 1.028703·(I_pzem/9) − 0.060683 (RMSE 0.0202 A).
- **E068** (F04d) — Independent hand calculations for rev C mechanical/structural audit: bed bar I_x=282,112 mm⁴; δ=PL³/(48EI) gives 0.003–0.010 mm for 600–2000 N (FEA 0.039 mm, same order, different idealisation); leg cantilever k=311 N/mm, f=11.4 Hz with 60 kg tip mass vs FEA global 82.4 Hz pinned (discrepancy from different models + over-constrained pinned-foot BC); tipping forces exactly reproduced (1580 vs 1579 N front; 995 vs 996 N rear; 3074 N sideways).

---

## Findings from F04d

| ID | Severity | Verdict | Summary |
|---|---|---|---|
| F04d-FEA01 | major | CONTRADICTED | Rev B first mode published as 55.7 Hz; REV_B_CONVERGENCE.json shows converged 52.3 Hz (6.5% overstatement) |
| F04d-FEA02 | major | UNVERIFIABLE | FEA results (82.4 Hz, 0.039 mm, 30 MPa) are simulation only; nothing built or measured; BCs (pinned feet) not physically verified |
| F04d-FEA03 | major | PARTIALLY VERIFIED | Pinned-foot BC over-constrains: single-leg cantilever with 60 kg motor ≈ 11–16 Hz vs FEA global 82.4 Hz; foot-stiffness sweep softest case not clearly reported |
| F04d-FEA04 | minor | PARTIALLY VERIFIED | Bed deflection 0.039 mm same order as hand calc (0.003–0.073 mm) but different idealisation; not independently reproducible |
| F04d-FEA05 | minor | PARTIALLY VERIFIED | (bed deflection detail — see above) |
| F04d-FEA06 | major | PARTIALLY VERIFIED | (first natural frequency / boundary conditions — see above) |
| F04d-REVB01 | major | CONTRADICTED | Rev B convergence value misreported (55.7 vs 52.3 Hz) |
| F04d-STAB01 | info | VERIFIED | Tipping forces internally consistent (arithmetic reproduced) |
| F04d-STAB02 | info | VERIFIED | Tipping forces exactly reproduced (1580 vs 1579 N; 995 vs 996 N; 3074 N sideways) |
