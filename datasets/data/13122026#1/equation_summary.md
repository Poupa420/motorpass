# Equation summary — 13122026#1

_Generated: 2026-12-13T16:28:27+03:00_

Every equation registered in `app/equation_register.py`,
with this motor's specific inputs plugged in.
Source classification per row: VERIFIED / SECONDARY_SOURCE_ONLY / UNSOURCED.
Missing inputs emit `—` — nothing fabricated (R3).

| ID | Source | Domain | Name | Value / expression | Note |
|---|---|---|---|---|---|
| EQ-01 | VERIFIED | electrical | Winding resistance temperature correction (IEEE 114-2010 §5.1.5.1.1 Eq 3) | R@18.5 → R@20 = 2.213 Ω (T = housing probe at R entry) · IEEE 114 §5.1.5.1.1 Eq (3) | primary text on disk |
| EQ-02 | VERIFIED | electrical | Nominal winding resistance from wire geometry (Pouillet's law) | — (not evaluated: turn count / mean turn length not recorded) · = 4·ρ·L/(π·d²) | textbook (Griffiths §7.1.2) |
| EQ-03 | UNSOURCED | scoring | Triangular sub-score (TPQI proxy scoring kernel) | S_Ra=100.0, S_Ic=0.0, S_PF=100.0 · triangular kernel (UNSOURCED) | project-internal |
| EQ-04 | UNSOURCED | scoring | TPQI composite (report Eq 4.18–4.22) | TPQI = 70.0 → MED · 0.40·S_Ra + 0.30·S_Ic + 0.30·S_PF | project-internal |
| EQ-05 | SECONDARY_SOURCE_ONLY | insulation | Polarization Index (IEEE 43-2013) | PI not taken (D-177) — megger INTACT · Winding INTACT — insulation ≥ 2000 MΩ at 1 min and ≥ 2000 MΩ at 3 min (IEEE 43 min 5 MΩ). No short to frame. | IEEE 43-2013 Table 3 minimum (SECONDARY) |
| EQ-06 | VERIFIED | hydraulic | Hydraulic power delivered to a fluid stream | P = ρ·g·H·Q  (needs flow measurement) | textbook; not evaluated — no flow meter (D-95) |
| EQ-07 | VERIFIED | hydraulic | Gauge pressure (bar) to equivalent head of water (m) | 1 bar → 10.197 m of water head · BIPM + CGPM | public sources |
| EQ-08 | VERIFIED | uncertainty | GUM Eq 10 — first-order uncertainty propagation, independent inputs | — (GUM propagator; see uncertainty block) · u²(f) = Σᵢ (∂f/∂xᵢ)² · u²(xᵢ) | JCGM 100:2008 (public) |
| EQ-09 | VERIFIED | electrical | Cold winding R corrected to hot operating temperature | R_hot = R_cold · (T_hot + 234.5)/(T_cold + 234.5) · reuses EQ-01 formula | IEEE 114 primary on disk |
| EQ-10 | VERIFIED | loss | Ohmic dissipation in the stator winding (copper loss) | P_cu(I_NL) = 159.83 W · I²·R | Joule (textbook) |
| EQ-11 | SECONDARY_SOURCE_ONLY | electrical | Apparent power and reactive power (single-phase) | S = V·I = 1960.4 VA · IEEE 1459-2010 §3 (SEC) | identity is textbook |
| EQ-12 | VERIFIED | loss | Loss segregation and efficiency estimate under load | — (P_loss = P_cu + P_const; run PART H sweep for P_fw) · IEEE 114 §7.4 primary on disk | definition |
| EQ-13 | SECONDARY_SOURCE_ONLY | vibration | Installation sensitivity ratio (Sub-Study D) | vib_unanchored/vib_anchored  (Sub-Study D) | ISO 20816-1 §5.3 (SECONDARY per D-93) |
| EQ-14 | UNSOURCED | statistical | Cycle-to-cycle drift percentage | — (cycling drift %; needs cycling_test.json) · peak-to-peak drift metric (UNSOURCED) | project-internal |
| EQ-15 | VERIFIED | vibration | Discrete Fourier transform of a windowed real signal | — (Hann-windowed real FFT) · textbook | Oppenheim & Schafer §8.1 |
| EQ-16 | VERIFIED | vibration | Rolling-element bearing fault frequencies (kinematic) | — (bearing kinematic identities; N/A on this rig per D-84) · textbook | Randall 2011 ch 5.2 |
| EQ-17 | SECONDARY_SOURCE_ONLY | thermal | Winding temperature estimated from housing temperature at steady state | — (not evaluated on this page: needs the operational I and T_housing) · T_h + I²·R·R_th | IEC 60034-1 Class F (SEC per D-92) |
| EQ-18 | VERIFIED | scoring | Naive-Bayes fault ranking in log domain with log-sum-exp normaliser | Σ log(P(x|H)) | Duda/Hart textbook |
| EQ-19 | VERIFIED | thermal | First-order thermal response of a lumped mass with convective cooling | T(t) = T_amb + ΔT∞·(1−e^{-t/τ}) | textbook Bergman ch 5.3 |
| EQ-20 | VERIFIED | thermal | Thermal-inferred input power (lumped capacitance inversion) | — (needs τ, ΔT∞ from fit) · P = m·c·ΔT∞/τ | textbook |
| EQ-21 | UNSOURCED | thermal | Three-channel thermal attribution (mechanical / electrical / rotor) | — (per-run θ_mech / θ_elec / θ_rotor triple) · sum-to-zero identity | project-internal (UNSOURCED) |
| EQ-22 | UNSOURCED | thermal | Cooling-effectiveness index | CEI = (T_fan−T_amb) / (mean(T_cable,T_shaft)−T_amb) | project-internal (UNSOURCED) |
| EQ-23 | VERIFIED | loss | No-load loss segregation by V² extrapolation | — (no-load V² sweep; needs multi-voltage capture) · OLS: (P_in − I²R) vs V² | IEEE 114 §7.3.3 primary on disk |
| EQ-24 | SECONDARY_SOURCE_ONLY | loss | Three-way electrical loss decomposition for single-phase cross-validation | — (three-way loss decomposition; needs PART H sweep) · P_residual = P_in − P_stator − P_fw | Veinott ch5-6 (SEC per D-92) |
| EQ-25 | SECONDARY_SOURCE_ONLY | vibration | Broadband RMS acceleration (DC-removed) | — (broadband/crest/kurtosis/velocity; needs vibration_metrics.json) · textbook | Randall/DeCarlo/numpy |
| EQ-26 | VERIFIED | vibration | Crest factor | — (broadband/crest/kurtosis/velocity; needs vibration_metrics.json) · textbook | Randall/DeCarlo/numpy |
| EQ-27 | VERIFIED | vibration | Kurtosis (Pearson's 4th standardised moment) | — (broadband/crest/kurtosis/velocity; needs vibration_metrics.json) · textbook | Randall/DeCarlo/numpy |
| EQ-28 | VERIFIED | vibration | Trapezoidal integration of acceleration to velocity | — (broadband/crest/kurtosis/velocity; needs vibration_metrics.json) · textbook | Randall/DeCarlo/numpy |
| EQ-29 | VERIFIED | statistical | Kendall's tau-b rank correlation with tie correction | — (Kendall τ-b; needs ≥4 paired fleet scores) · scipy.stats.kendalltau | Kendall Biometrika 1938 public |
| EQ-30 | SECONDARY_SOURCE_ONLY | hydraulic | Pump shutoff head from gauge pressure | H = 10.197·P_bar | ANSI/HI 1.3 §1.3 (SECONDARY per D-92) |
| EQ-31 | VERIFIED | statistical | Nonlinear least-squares parameter standard errors and CIs | — (curve_fit pcov 95 % CI; used by PART D4 / H2) · 1.96·√diag(pcov) | scipy public docs |
| EQ-32 | VERIFIED | uncertainty | PZEM PF register-staleness standard uncertainty (D-103, supersedes D-87 broken form) | — | no evaluator for this EQ id |
| EQ-33 | VERIFIED | loss | Projected loaded efficiency from no-load loss + nameplate (D-26) | — | no evaluator for this EQ id |
| EQ-34 | VERIFIED | loss | Annual wasted energy from loss power and operating hours | — | no evaluator for this EQ id |
| EQ-35 | VERIFIED | loss | Uncoupled run: all input is loss; core+friction+windage = P_in − I²R(T); specific loss W/kW | — | no evaluator for this EQ id |
| EQ-36 | UNSOURCED | vibration | Live vibration tile / Sub-D value: v ≈ a_rms / (2π·50 Hz) (approximation, not an integrated velocity) | — | no evaluator for this EQ id |
| EQ-37 | SECONDARY_SOURCE_ONLY | vibration | Sound ratio from two phone dB SPL readings: p/p₀ = 10^(L/20) | — | no evaluator for this EQ id |
| EQ-38 | VERIFIED | thermal | Housing heating slope ΔT / Δt (°C/min) | — | no evaluator for this EQ id |
| EQ-39 | VERIFIED | electrical | Winding resistance referred to 20 °C from the temperature it was read at | — | no evaluator for this EQ id |
| EQ-40 | SECONDARY_SOURCE_ONLY | loss | Rewind loss increase RLI vs a motor-specific reference; verdict by 95 % CI vs τ | — | no evaluator for this EQ id |
| EQ-41 | VERIFIED | loss | Strict lower bound on no-load rotational loss at the top sweep point | — | no evaluator for this EQ id |
| EQ-42 | VERIFIED | loss | Friction & windage = V→0 intercept of (P_in − I²R(T)) vs V², lower voltage range (secondary split) | — | no evaluator for this EQ id |
| EQ-43 | VERIFIED | loss | Rated stator copper ESTIMATE (never in the lower bound, D-219) | — | no evaluator for this EQ id |
| EQ-44 | UNSOURCED | loss | Loss budget lower bound | — | no evaluator for this EQ id |
| EQ-45 | VERIFIED | loss | Yearly energy and cost of a loss | — | no evaluator for this EQ id |
| EQ-46 | SECONDARY_SOURCE_ONLY | thermal | Housing thermal resistance from the exponential heating fit | — | no evaluator for this EQ id |
| EQ-47 | UNSOURCED | vibration | Coast-down time from the vibration envelope (rank-only) | — | no evaluator for this EQ id |
| EQ-48 | SECONDARY_SOURCE_ONLY | loss | Seeded-fault check: input rise from a series wire ΔR | — | no evaluator for this EQ id |
| EQ-49 | SECONDARY_SOURCE_ONLY | electrical | Meter phase-error bound from a run capacitor; its effect at the motor's PF | — | no evaluator for this EQ id |

_source citations: see `app/equation_register.py` / `project_context/EQUATION_REGISTER.md`._
