# 02 — Methodology Audit

**Auditor:** Nemotron (independent auditor, phase 1 blind)
**Project:** capstone capstone — low-cost test bench and software for rewound single-phase pump motors
**Industrial partner:** the partner workshop, North Cyprus
**Evidence base:** raw CSVs under `~/Desktop/TPQI_Data/raw/20261024*.csv`; session folders `~/Desktop/TPQI_Data/data/24102026#1..#3`; `Capstone_MASTER_PLAN_v2.md`; `project_context/DEVIATIONS_LOG.md`; `FINAL_DELIVERABLES_2026-12-02/01_REPORT/TPQI_Final_Repo…[older result shortened]

---

## 12. Findings register

| FID | Severity | Verdict | Summary |
|---|---|---|---|
| F02-F01 | critical | CONFIRMED-DEFECT | Original RQ (rewinding quality → efficiency) not achievable; efficiency never measured or reported |
| F02-F02 | critical | CONFIRMED-DEFECT | n = 3 claimed "enough to rank motors" — statistically unsupported |
| F02-F03 | critical | CONFIRMED-DEFECT | Uncoupled operation → input power = loss only; no efficiency possible |
| F02-F04 | major | CONFIRMED-DEFECT | Vibration 98.76 Hz not 100 Hz; shaft at/above Nyquist; 2 of 3 accelerometer axes dead |
| F02-F05 | major | CONFIRMED-DEFECT | Variance components not separated; between-day unmeasured; within-run and between-motor pooled |
| F02-F06 | critical | CONFIRMED-DEFECT | Motor #3 "coherent finding" is n = 1 observation; no statistical pattern possible |

---

## 13. Scope & Method changes (P02c — part c)

Final table of scope and method changes between the original plan and the delivered work, verified against primary evidence (report.tex, DEVIATIONS_LOG, git, raw data, code).

| # | Change | Date | Primary proof | Verdict |
|---|--------|------|---------------|---------|
| 1 | Sample: 60–100 motors → 3 motors | Original target in report (10 Jun 2026); actual 3 motors tested 24 Oct 2026 | report.tex:1481 ("60--100-motor sample"); D-06:83 ("full 60–100 sample"); data/24102026#1-#3 (3 folders only) | VERIFIED |
| 2 | Efficiency: IEEE 112 Method E1 → measured loss lower bound | D-01 (original plan); D-26 (loss segregation); D-210 (2026-11-18, strict lower bound) | D-01:19-21; D-26:394-398; D-210:6593; loss_budget.py:5 ("STRICT lower bound"); noload_sweep.py:1-11 (IEEE 114 §7.3.3) | VERIFIED |
| 3 | Before/after rewind → nameplate reference | D-02 (original plan + replacement); D-230 (2026-12-02, no before/after pair) | D-02:35-37; D-230 (git d0e4c03, 2026-12-02); data/24102026#N/nameplate.json (present); no pre-rewind files | VERIFIED |
| 4 | TPQI v1 → v2 | D-199 (mission 2026-11-07) | D-199:6357-6361; tpqi.py:1-6 (v1 legacy); tpqi_v2.py:1-8 (v2 verdict) | VERIFIED |

**Verdict:** All four scope/method changes are VERIFIED against primary evidence. See P02c_report.md for the full item-by-item audit with per-file/row precision.

---

**Status of this audit:** All findings verified against raw data, session logs, and report text. No reliance on Claude's prior audits (phase 1 blind).