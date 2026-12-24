# F04a Report — Equation Register: Electrical

**Task:** F04a — phase 1, mode AB  
**Auditor:** Nemotron (independent)  
**Method:** Independent Python (`run_python`), no project modules imported for verification. Equations read from `tpqi_bench/app/equation_register.py` and referenced source modules. Recomputed from raw 24 Oct 2026 data.  
**Status:** COMPLETE

## Electrical equations audited

| ID | Name | Verdict |
|---|---|---|
| EQ-02 | Pouillet's law R = 4ρL/(πd²) | IMPLEMENTATION DOES NOT MATCH THEORY |
| EQ-09 | Cold R corrected to hot temperature | CORRECT WITH CONDITIONS |
| EQ-10 | Ohmic copper loss P = I²·R_hot | CORRECT WITH CONDITIONS |
| EQ-11 | Apparent/reactive power S = VI, Q | CORRECT WITH CONDITIONS |
| EQ-49 | Meter phase-error bound | CORRECT WITH CONDITIONS |
| CT calibration | I_true = a·(I_pzem/N) + b | CORRECT WITH CONDITIONS |
| No-load input | P_loss = P_input (uncoupled) | CORRECT WITH CONDITIONS |
| V-I curve | P = V·I·PF across variac steps | CORRECT WITH CONDITIONS |

## Key independent results

- **EQ-02:** Formula correct, but reported `r_nominal_ohm` (M1=2.2, M2=2.3, M3=2.85 Ω) come from multimeter (`raw_resistance.json`, source='multimeter'), not Pouillet's law. `N_turns` and mean turn length are unrecorded → EQ-02 cannot produce the reported values.
- **EQ-10:** P_cu = I²·R_hot verified. M1: P_cu range 42–479 W, P_cu/P_input mean 0.435.
- **EQ-11:** S=VI, Q=√(S²−P²) internally consistent (P/(V·I·PF) ≈ 0.997–1.0005), but assumes sinusoidal waveforms; PSC motors draw non-sinusoidal current.
- **EQ-49:** Math verified (dφ = 0.002302/0.009360 rad; phase_term_w = 35.30 W matches hand calc), but tanδ_max=0.002 is UNSOURCED.
- **CT calibration:** I_true = a·(I_pzem/N)+b correctly applied. Motor 1 early data (14:35–14:54) used a **refused** old-unit calibration → suspect. b offset not applied to P (documented limitation).
- **No-load input:** All input power is loss (uncoupled). M1=412 W, M2=630 W, M3=224 W.
- **V-I curve:** P/(V·I·PF) ≈ 1.000 across variac steps.

## Deliverable

`FULL_INDEPENDENT_ENGINEERING_AUDIT/04_independent_equation_register.md` — contains the F04a electrical section plus the preserved F04b thermal/resistance/insulation/uncertainty section.

## Findings logged

F04a-EQ02, F04a-EQ10, F04a-EQ11, F04a-EQ49, F04a-CT, F04a-NOLOAD (6 findings).

## Evidence logged

E065 — raw 24 Oct 2026 data, nameplates, resistance, calibration history; all electrical equation verdicts assigned.
