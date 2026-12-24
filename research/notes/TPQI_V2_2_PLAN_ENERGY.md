# TPQI v2.2 — energy-loss attribution (2026-11-18, supersedes TPQI_V2_1_PLAN_2026-11-07)

Rule set: R1–R12 (R12 = the owner's hard limits: existing equipment only, uncoupled, never above mains or I_N, automatic SSR cut-off, no efficiency %, losses as a LOWER BOUND). Deviations D-207 … D-220.

## Method (one line each, every equation registered and verified, R9)

| Quantity | Equation | Owner | Status |
|---|---|---|---|
| Safety: SSR opens at I > I_N (2 fresh frames after a 1 s blank), probe > 120 °C (5 frames), sweep V > ceiling + 2 V or current jump > 25 %; latched | — | `app/safety_trip.py` (D-209) | built, replayed on every recorded run |
| Variac sweep, ceiling = min(measured mains, V_rated), 10 V steps to 80 V, ≥ 20 s hold | IEEE 114 §7.3.3 (opened) | `app/noload_sweep.py`, wizard (D-210) | built, dry-run |
| **Headline:** strict lower bound on no-load rotational loss = P_in − I²R(T_upper) − 2u at the top point | EQ-41 | `noload_sweep.separate` | VERIFIED |
| P_fw intercept (secondary), core + backward-field rotor loss | EQ-42 | same | VERIFIED |
| Rated stator copper ESTIMATE (never in the bound) | EQ-43 | `app/loss_budget.py` (D-211/D-219) | VERIFIED |
| Loss budget lower bound | EQ-44 | `loss_budget.budget_for_folder` | UNSOURCED construction |
| Energy kWh / TL / USD; within-class ranking on the measured anchor | EQ-45 | `loss_budget.energy`, `scripts/energy_report.py` (D-212) | VERIFIED |
| Thermal resistance R_th = ΔT∞ / P | EQ-46 | `thermal_dynamics.thermal_resistance` (D-213) | SECONDARY |
| Coast-down from the vibration envelope (rank-only) | EQ-47 | `app/coastdown.py`, `scripts/coastdown_report.py` (D-214) | UNSOURCED |
| Mechanical triangulation (P_fw / θ_mech / coast-down, ≥ 2 of 3) | — | `app/triangulation.py` (D-214) | built |
| Seeded-fault check | EQ-48 | `loss_budget.seeded_fault_check`, `scripts/seeded_fault.py` (D-215) | built, not run |

## Step 2 inventory (2026-11-18)

| Module | Exists | Tested | Reachable from UI | Action |
|---|---|---|---|---|
| `noload_sweep.py` + `ui/noload_sweep_wizard.py` | yes | yes | yes (menu) | reworked (D-210) |
| `cross_validation.py` | yes | yes | yes (menu) | reads `intercept_w` = resolved P_fw only |
| `thermal_dynamics.py` (exp fit) | yes | yes | via reports | R_th added (D-213) |
| `thermal_attribution.py` (EQ-21) | yes | yes | via reports | θ_mech feeds the triangulation (D-214) |
| `equation_summary_page.py` | yes | yes | yes (menu + auto) | unchanged |
| `data_integrity.py` | yes | yes | yes (menu) | unchanged |
| `historical_replay.py` | yes | yes | yes (menu) | unchanged |
| `vibration_metrics.py` (crest, kurtosis) | yes | yes | yes | screening context only |
| `residential_impact.py` (efficiency-based) | yes | yes | **no caller** | RETIRED (D-208) |
| `sub_b_efficiency.py` (pump as dynamometer) | yes | yes | no longer (uncoupled only) | RETIRED (D-208) |

## Not done / open (needs the shop)

1. Variac sweeps on real motors (bundle panel G).
2. Seeded-fault run (panel J).
3. A ≥ 30 min run for thermal closure (panel H thermal).
4. Customer running hours, shop rewind count, TL/USD (`energy_inputs.json`).
5. Court 2026-11-14 condition 2 (second-day cold R) and condition 3 (before/after or twin reference).

Deferred until after the workshop (owner's amendment 5): deep deletion of the retired efficiency code (Sub-B, `analyse_no_load` / `analyse_loaded` η bands, `residential_impact`).
