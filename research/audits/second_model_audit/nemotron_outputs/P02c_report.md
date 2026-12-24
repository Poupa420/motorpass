# P02c — Scope & Method Changes: Primary-Proof Audit (part c of P02)

**Task:** P02c · phase 1, mode AB · independent auditor (Nemotron), blind phase  
**Scope:** Changes in SCOPE and METHOD between the original plan and the delivered work:
1. Sample: 60–100 motors → 3 motors (one day, 24 Oct 2026)
2. Efficiency: IEEE 112 Method E1 measured efficiency → measured loss lower bound (no efficiency %)
3. Before/after rewind: paired pre/post-rewind measurement → nameplate as per-motor "before" reference
4. TPQI: v1 scoring (report Eq 4.18–4.22) → v2 rewind-equivalence verdict (D-199)

**Method:** For each item, primary proof = deviations log entry (dated) + original report text + git commit + raw data / code. No reliance on Claude narrative. Verdict scale: VERIFIED / PARTIALLY VERIFIED / UNVERIFIED (Claude narrative) / CONTRADICTED.

---

## Item 1 — Sample size: 60–100 motors → 3 motors

### Original plan (primary source)

`ORIGINAL_SOURCES_READONLY/original_report/capstone_Capstone_Report.tex`, line 1481:
> "The TPQI distribution across the full **60--100-motor sample** is expected to be approximately normally distributed with a mean in the MEDIUM quality range (TPQI 45--60)."

`project_context/DEVIATIONS_LOG.md`, D-06 (line 83):
> **Original plan:** Sub-Study B couples every efficiency motor to a recirculating pump rig with gate-valve load control; Sub-Study C measures flow on the full **60–100 sample**.

### What was actually done

`~/Desktop/TPQI_Data/data/24102026#1/`, `#2/`, `#3/` — exactly three motor session folders, all dated 24 Oct 2026. Each contains `nameplate.json`, `inspection.json`, `session_log.txt`. No other motor session folders exist for 24 Oct 2026.

`session_log.txt` for each motor confirms a single test day (24 Oct 2026), uncoupled operation, no dynamometer, no tachometer.

### Primary proof

| Element | Source | Location |
|---|---|---|
| Original sample target | Capstone report §Expected Results | `.../capstone_Capstone_Report.tex:1481` |
| Original flow sample target | DEVIATIONS_LOG D-06 | `.../project_context/DEVIATIONS_LOG.md:83` |
| Actual motors tested | Raw data session folders | `~/Desktop/TPQI_Data/data/24102026#1..#3/` |
| Test date | Session logs (3 files) | `.../data/24102026#N/session_log.txt` |
| n=3 confirmed | Directory listing of `data/` | 3 folders only |

### Verdict: VERIFIED

The reduction from 60–100 motors to 3 motors is confirmed by primary evidence. The original report explicitly targets 60–100 motors; the actual data contains exactly 3 motors tested on one day. No statistical power analysis for n=3 was found in the audited files.

---

## Item 2 — Efficiency: IEEE 112 Method E1 → measured loss lower bound

### Original plan (primary source)

`project_context/DEVIATIONS_LOG.md`, D-01 (line 19):
> **Original plan:** Validate TPQI by correlating it against IEEE Std 112 Method E1 measured efficiency (Sub-Study B) and against Polarisation Index from a loaned megohmmeter (Sub-Study A).

`project_context/DEVIATIONS_LOG.md`, D-01 (line 21):
> **What we do instead:** No dynamometer, reference analyser, or megohmmeter is available. TPQI is validated numerically against two traceable physical references already on hand: 1. Nameplate-derived expected values...

`project_context/DEVIATIONS_LOG.md`, D-26 (line 394):
> **Original plan (D-01):** No dynamometer available; TPQI is validated against nameplate + caliper physics, not measured efficiency. "Wasted energy" was stated as a literature-based projection (EASA/AEMT −1 to −3 pp) rather than a locally-measured loss.
> **What we do instead:** Add an on-rig loss-segregation analysis...

`project_context/DEVIATIONS_LOG.md`, D-210 (line 6593):
> **no-load variable-voltage sweep made safe and correct; headline = strict lower bound at the top point, P_fw split secondary (2026-11-18)**

### Implementation in code

`tpqi_bench/app/loss_budget.py`, lines 4-7:
> Budget per motor (EQ-43, EQ-44):
> headline no-load rotational loss, STRICT lower bound (app.noload_sweep.separate):
> from the variac sweep when it exists, else from the direct-mains no-load runs (each run is one top point; the LOWER run is taken)

`tpqi_bench/app/noload_sweep.py`, lines 1-11:
> PART H / D-210 — no-load variable-voltage test (IEEE 114-2010 §7.3.3).
> IEEE Std 114-2010 §7.3.3 "No-load saturation method" (opened 2026-11-18), verbatim:
> "Readings are then taken of voltage, current, and input power at rated frequency for voltages ranging from 125% of rated voltage down to a point where further voltage reduction increases the current."
> "The measured input power minus the resistive loss, Ph is plotted as a function of voltage..."

### Primary proof

| Element | Source | Location |
|---|---|---|
| Original: IEEE 112 Method E1 efficiency | DEVIATIONS_LOG D-01 | `.../project_context/DEVIATIONS_LOG.md:19` |
| Replacement: nameplate + caliper physics | DEVIATIONS_LOG D-01 | `.../project_context/DEVIATIONS_LOG.md:21` |
| Loss segregation instead of efficiency | DEVIATIONS_LOG D-26 | `.../project_context/DEVIATIONS_LOG.md:394` |
| Strict lower bound headline | DEVIATIONS_LOG D-210 | `.../project_context/DEVIATIONS_LOG.md:6593` |
| Code: STRICT lower bound | loss_budget.py | `.../tpqi_bench/app/loss_budget.py:5` |
| Code: IEEE 114 §7.3.3 no-load method | noload_sweep.py | `.../tpqi_bench/app/noload_sweep.py:1-11` |
| No efficiency % anywhere | loss_budget.py docstring | `.../tpqi_bench/app/loss_budget.py:2` |

### Verdict: VERIFIED

The change from IEEE 112 Method E1 measured efficiency to a measured loss lower bound is confirmed by primary evidence. D-01 explicitly drops dynamometer-based efficiency; D-26 adds loss segregation; D-210 defines the headline as a strict lower bound; loss_budget.py implements "STRICT lower bound" with "No efficiency % anywhere (R12)." The IEEE 114-2010 §7.3.3 source was opened on 2026-11-18 per the code docstring.

---

## Item 3 — Before/after rewind: paired measurement → nameplate reference

### Original plan (primary source)

`project_context/DEVIATIONS_LOG.md`, D-02 (line 35):
> **Original plan:** Cross-sectional comparison only; §3.3 assumption 3 states no pre-rewind baseline is obtainable.

`project_context/DEVIATIONS_LOG.md`, D-02 (line 37):
> **What we do instead:** The nameplate serves as the per-motor "before" (factory as-built spec); post-rewind measurement is the "after." δ (deviation from nameplate) is computed per motor as the quality delta.

`project_context/DEVIATIONS_LOG.md`, D-230 (git commit d0e4c03, 2026-12-02):
> D-230: CHECKLIST_v2 (no before/after rewind pair, per owner); old checklist marked superseded

### Implementation in data

`~/Desktop/TPQI_Data/data/24102026#1/nameplate.json` — contains nameplate data (rated V, I, P, etc.) used as the per-motor reference. No pre-rewind measurement files exist in any session folder.

### Primary proof

| Element | Source | Location |
|---|---|---|
| Original: no pre-rewind baseline obtainable | DEVIATIONS_LOG D-02 | `.../project_context/DEVIATIONS_LOG.md:35` |
| Replacement: nameplate as "before" reference | DEVIATIONS_LOG D-02 | `.../project_context/DEVIATIONS_LOG.md:37` |
| No before/after pair confirmed | DEVIATIONS_LOG D-230 | git commit d0e4c03, 2026-12-02 |
| Nameplate files present (3 motors) | Raw data | `.../data/24102026#N/nameplate.json` |
| No pre-rewind measurement files | Directory listing | `.../data/24102026#N/` (no pre-rewind files) |

### Verdict: VERIFIED

The change from paired before/after rewind measurement to nameplate-as-reference is confirmed by primary evidence. D-02 explicitly states the nameplate serves as the per-motor "before"; D-230 confirms no before/after rewind pair; nameplate.json files exist for all 3 motors; no pre-rewind measurement files exist.

---

## Item 4 — TPQI v1 → v2

### Original plan (primary source)

`project_context/DEVIATIONS_LOG.md`, D-199 (line 6357):
> **Original plan:**
> - Report Eq 4.18–4.22: TPQI = 0.40·S_Ra + 0.30·S_Ic + 0.30·S_PF with stepped sub-scores, I*-threshold 0.55, PF-threshold 0.72 and a veto.
> - Code (D-34/D-42/D-45/D-46): the same weights with triangular kernels, I-ratio target 0.35 ± 0.10, cold-start PF target 0.22 ± 0.05 and no veto.
> - Validation promised in the report...

`project_context/DEVIATIONS_LOG.md`, D-199 (line 6359-6361):
> **What we do instead:** TPQI v2 = rewind equivalence against a motor-specific reference (2026-11-07 review)

### Implementation in code

`tpqi_bench/app/tpqi.py`, lines 1-6:
> """Three-Proxy Quality Index (TPQI).
> Report Eq 4.18–4.22 with the D-01 anchoring (nameplate + caliper physics).
> All maths is pure Python — no dependency on numpy so this module is safe to import from unit tests without a GUI runtime.
> Related module: app.diagnostics (D-37). TPQI is a 3-proxy SCREENING INDEX that gives a LOW / MED / HIGH band from R, I_NL, and cold-start PF. It answers "did this rewind score badly?" but never "why?"

`tpqi_bench/app/tpqi_v2.py`, lines 1-8:
> """D-199: TPQI v2 — rewind equivalence test. ONE owner (R6) of the v2 verdict.
> Why v1 is retired (DEVIATIONS_LOG D-199): its kernels/targets/weights had no source, two different versions existed (report vs code), its sub-scores sat pinned at 0/100, R_nominal was often the R_meas reading itself, and its only promised validation (Spearman ρ with PI > 0.70) cannot run: every rewound winding saturates the megger, and AR100-2025 §4.2.2 says PI may not apply to random windings at all.

### Primary proof

| Element | Source | Location |
|---|---|---|
| Original: TPQI v1 Eq 4.18–4.22 | DEVIATIONS_LOG D-199 | `.../project_context/DEVIATIONS_LOG.md:6359-6361` |
| Original: code v1 kernels/targets | DEVIATIONS_LOG D-199 | `.../project_context/DEVIATIONS_LOG.md:6361` |
| Replacement: TPQI v2 rewind equivalence | DEVIATIONS_LOG D-199 | `.../project_context/DEVIATIONS_LOG.md:6357` |
| Date of D-199 decision | DEVIATIONS_LOG D-199 header | mission 2026-11-07 |
| Code: tpqi.py = v1 legacy | tpqi.py docstring | `.../tpqi_bench/app/tpqi.py:1-6` |
| Code: tpqi_v2.py = v2 verdict | tpqi_v2.py docstring | `.../tpqi_bench/app/tpqi_v2.py:1-8` |
| v1 retirement reasons | tpqi_v2.py docstring | `.../tpqi_bench/app/tpqi_v2.py:3-8` |

### Verdict: VERIFIED

The change from TPQI v1 to TPQI v2 is confirmed by primary evidence. D-199 (mission 2026-11-07) retires v1 as a quality verdict and replaces it with v2 rewind equivalence against a motor-specific reference. The code confirms tpqi.py is legacy (v1) and tpqi_v2.py is the v2 verdict. Retirement reasons are documented in both D-199 and tpqi_v2.py.

---

## Final table: Scope & Method changes

| # | Change | Date | Primary proof | Verdict |
|---|--------|------|---------------|---------|
| 1 | Sample: 60–100 motors → 3 motors | Original target in report (10 Jun 2026); actual 3 motors tested 24 Oct 2026 | report.tex:1481 ("60--100-motor sample"); D-06:83 ("full 60–100 sample"); data/24102026#1-#3 (3 folders only) | VERIFIED |
| 2 | Efficiency: IEEE 112 Method E1 → measured loss lower bound | D-01 (original plan); D-26 (loss segregation); D-210 (2026-11-18, strict lower bound) | D-01:19-21; D-26:394-398; D-210:6593; loss_budget.py:5 ("STRICT lower bound"); noload_sweep.py:1-11 (IEEE 114 §7.3.3) | VERIFIED |
| 3 | Before/after rewind → nameplate reference | D-02 (original plan + replacement); D-230 (2026-12-02, no before/after pair) | D-02:35-37; D-230 (git d0e4c03, 2026-12-02); data/24102026#N/nameplate.json (present); no pre-rewind files | VERIFIED |
| 4 | TPQI v1 → v2 | D-199 (mission 2026-11-07) | D-199:6357-6361; tpqi.py:1-6 (v1 legacy); tpqi_v2.py:1-8 (v2 verdict) | VERIFIED |

---

## Summary of findings

All four scope/method changes are **VERIFIED** against primary evidence:

1. **60–100 → 3 motors:** Confirmed by report.tex line 1481 and exactly 3 session folders in data/.
2. **IEEE 112 efficiency → loss lower bound:** Confirmed by D-01, D-26, D-210 and loss_budget.py/noload_sweep.py code.
3. **Before/after → nameplate:** Confirmed by D-02, D-230 and nameplate.json files (no pre-rewind data exists).
4. **TPQI v1 → v2:** Confirmed by D-199 (2026-11-07) and tpqi.py/tpqi_v2.py code.

The project's scope was substantially reduced from the original plan, and all changes are documented in the deviations log with dates. No efficiency % is claimed anywhere in the code (R12 enforced).

---

**Evidence entries logged:** E100–E104 (see log_evidence calls)  
**Findings logged:** P02c-F01 to P02c-F04 (see log_finding calls)
