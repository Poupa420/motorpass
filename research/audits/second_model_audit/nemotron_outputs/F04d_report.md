# F04d Report — Mechanical/structural: station FEA, modal, stiffness, stability (rev C + rev A/B)

**Auditor:** Nemotron (independent)  
**Phase:** 1, mode AB  
**Status:** Complete

## 1. Scope

Audit of the rev C (industrial redesign) mechanical/structural analysis and the rev A/B comparison:
- `PRODUCT_SYSTEM_2026-12-03/REV_C_INDUSTRIAL_2026-12-07/tools/fea_rev_c.py` (CalculiX B32R beam model: static ×1.5, modal 25 modes, forced response, mesh convergence, foot-stiffness sweep)
- `tools/stability.py` + `15_ANALYSIS/STABILITY.json` (quasi-static tipping)
- `15_ANALYSIS/FEA_REV_C.json` (results)
- `15_ANALYSIS/revB_verification/REV_B_CONVERGENCE.json` (rev A/B convergence)
- `tools/build_rev_c.py` PARAMS (geometry, sections, masses)

**Key constraint:** all FEA is simulation only — nothing has been built or measured; geometry = centre-lines of `build_rev_c.py`. Boundary conditions (pinned feet), foot stiffness, joint stiffness and masses are assumed/CAD-derived, not measured.

## 2. Independent hand calculations (run_python, no project modules imported)

### 2.1 Bed bar deflection (RHS 100×40×4 laid flat)
- I_x = 282,112 mm⁴; A = 1,056 mm²
- Simply supported, L = 245 mm (bearer centres), point load 600–2000 N: δ = 0.003–0.010 mm, σ_max = 2.6–8.7 MPa (f_y = 235 MPa)
- Self-weight UDL (5 bars, 950 mm): δ ≈ 0.073 mm (single-span conservative)
- FEA reports bed deflection 0.039 mm → same order of magnitude, but different idealisation (single bar vs global welded frame), so not directly reproducible.

### 2.2 Leg natural frequency (cantilever, SHS 50×50×3, L = 750 mm)
- I = 208,492 mm⁴; k = 3EI/L³ = 311 N/mm
- Tip mass 60 kg: f ≈ 11.4 Hz; tip mass 30 kg: f ≈ 16.0 Hz; bare leg: f ≈ 101.6 Hz
- FEA global-frame first mode = 82.4 Hz (pinned feet) → far above single-leg-with-motor estimate, showing the result is dominated by the global cabinet frame and the over-constrained pinned-foot BC.

### 2.3 Tipping force (B1 + 60 kg motor, mass 433 kg, CoG (749, 397, 711) mm)
- W = 4248 N; front feet y = 25 mm; rear feet y = 725 mm
- Front tip at h = 1000 mm: F = W·(397−25)/1000 = 1580 N (STABILITY reports 1579 N — exact match)
- Rear/push at console top h = 1400 mm: F = W·(725−397)/1400 = 995 N (reports 996 N — exact match)
- Sideways at 1 m: F ≈ 3074 N (reports 3074 N — exact match)
- **Arithmetic VERIFIED exactly.** Tipping assumes quasi-static rigid body, no dynamic factor, assumed operator loads, CoG from CAD (not measured).

## 3. FEA results assessment

| Quantity | FEA (Claude) | Independent check | Verdict |
|---|---|---|---|
| B1 first mode (pinned) | 82.4 Hz, converged at 8 elements | Convergence real; absolute value BC-dependent (pinned = upper bound) | PARTIALLY VERIFIED |
| Bed deflection | 0.039 mm | Same order as hand calc (0.003–0.073 mm), different idealisation | PARTIALLY VERIFIED |
| Max VM stress | 30 MPa (0.13·f_y) | Not independently reproducible (global frame) | UNVERIFIABLE |
| Rev B first mode | Published 55.7 Hz | REV_B_CONVERGENCE.json shows 52.3 Hz converged | CONTRADICTED (6.5% overstatement) |
| Forced response | Relative amplitudes at probes | 1 N arbitrary probe; no measured excitation | UNVERIFIABLE |
| Tipping (front/rear/sideways) | 1579 / 996 / 3074 N | Exactly reproduced | VERIFIED |

## 4. Findings logged

- F04d-FEA01 (major, CONTRADICTED): rev B first mode published as 55.7 Hz; convergence file shows 52.3 Hz
- F04d-FEA02 (major, UNVERIFIABLE): FEA results are simulation only; nothing built/measured; BCs not physically verified
- F04d-FEA03 (major, PARTIALLY VERIFIED): pinned-foot BC over-constrains; single-leg with motor ≈ 11–16 Hz vs FEA 82.4 Hz; foot-stiffness sweep softest case not clearly reported
- F04d-FEA04/FEA05 (minor, PARTIALLY VERIFIED): bed deflection order-of-magnitude plausible, not independently reproducible
- F04d-FEA06 (major, PARTIALLY VERIFIED): first natural frequency / boundary-condition sensitivity
- F04d-REVB01 (major, CONTRADICTED): rev B convergence misreported
- F04d-STAB01/STAB02 (info, VERIFIED): tipping arithmetic exactly reproduced

## 5. Evidence logged

- E068: independent hand calculations (bed deflection, leg frequency, tipping) vs FEA_REV_C.json, STABILITY.json, REV_B_CONVERGENCE.json, build_rev_c.py

## 6. Bottom line

The rev C structural analysis is internally consistent as a simulation, but its absolute values (82.4 Hz, 0.039 mm, 30 MPa) depend on unverified boundary conditions (pinned feet) and cannot be validated against anything physical — nothing has been built or measured. The rev B published value (55.7 Hz) is contradicted by its own convergence file (52.3 Hz). The tipping arithmetic is exactly correct but rests on CAD masses/CoG and quasi-static assumptions. No measured stiffness, damping, foot stiffness, or natural frequency exists; the station's real-world dynamic behaviour is **IMPOSSIBLE TO ESTABLISH** with available evidence.

## 7. Corrections proposed (for Claude to confirm)

1. Rev B first mode: correct 55.7 Hz → 52.3 Hz (per REV_B_CONVERGENCE.json) wherever published.
2. Report the foot-stiffness sweep softest-spring case explicitly; state 82.4 Hz assumes pinned feet (upper bound).
3. Disclose that all FEA values are simulation-only, not measured or validated.
4. Keep tipping numbers but label them quasi-static, CAD-mass-based, no dynamic factor.
