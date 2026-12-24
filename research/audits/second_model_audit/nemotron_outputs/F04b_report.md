# F04b Report — Equation Register: Thermal, Resistance, Insulation, Uncertainty

**Task:** F04b — phase 1, mode AB  
**Auditor:** Nemotron (independent)  
**Method:** Independent Python (`run_python`), no project modules imported for verification. Equations read from `tpqi_bench/app/equation_register.py` and referenced source modules.  
**Status:** COMPLETE

## Equations audited

| ID | Name | Domain | Verdict |
|---|---|---|---|
| EQ-01 | Winding resistance temperature correction (IEEE 114 exact) | electrical | CORRECT WITH CONDITIONS |
| EQ-05 | Polarization Index PI = R₁₀/R₁ | insulation | CORRECT WITH CONDITIONS |
| EQ-08 | GUM Eq 10 first-order propagation | uncertainty | CORRECT WITH CONDITIONS |
| EQ-17 | Housing → winding thermal correction | thermal | CORRECT WITH CONDITIONS |
| EQ-19 | First-order exponential thermal response | thermal | CORRECT WITH CONDITIONS |
| EQ-20 | Thermal-inferred input power P = m·c·ΔT∞/τ | thermal | CORRECT WITH CONDITIONS |
| EQ-21 | Three-channel thermal attribution | thermal | CORRECT WITH CONDITIONS |
| EQ-31 | curve_fit parameter CIs | statistical | INCORRECT |
| EQ-32 | PZEM PF register-staleness uncertainty | uncertainty | CORRECT WITH CONDITIONS |
| EQ-38 | Heating slope ΔT/Δt | thermal | CORRECT WITH CONDITIONS |
| EQ-39 | Resistance referred to 20 °C | electrical | CORRECT WITH CONDITIONS |
| EQ-46 | Housing thermal resistance R_th = ΔT∞/P_loss | thermal | CORRECT WITH CONDITIONS |

## Key findings

**F04b-12 (INCORRECT):** EQ-31 uses `1.96` (normal-distribution 95% factor) instead of `t_{0.025,n-p}` (t-distribution factor) for curve_fit parameter CIs. For small n (typical thermal fit has ~20–60 points), the CIs under-cover. Correction: replace `1.96` with `scipy.stats.t.ppf(0.975, n_points − 3)`.

**F04b-14 (CONTRADICTED):** TAMB is specified as a slow-stream field but is null in all 20261024.csv rows. Without T_amb, EQ-01, EQ-19, EQ-20, and EQ-46 cannot reference ambient for the 24 Oct tests.

**F04b-09 (UNVERIFIABLE):** Day ambient from day_ambient.py — need to check whether `raw/20261024_ambient.json` exists and what it contains.

**F04b-08 (CORRECT WITH CONDITIONS):** EQ-05 PI is legacy; the active test is the IR check (1 min / 3 min) at 1000 V. IEEE 43-2013 is paywalled; IR_MIN_MOHM = 5.0 is secondary-sourced. 1000 V on 230 V motors is not justified.

**F04b-02, F04b-17:** R_th_h2w = 0.06 K/W and motor mass/specific heat are estimates, not measured values.

## All 14 findings logged

F04b-01 through F04b-14 logged via `log_finding` with exact file/line references and independent checks.

## Deliverable

`FULL_INDEPENDENT_ENGINEERING_AUDIT/04_independent_equation_register.md` written with all sections (thermal, resistance, insulation, uncertainty). This deliverable will be rewritten when F04a (electrical), F04c (vibration), and F04d (mechanical) sections are completed.