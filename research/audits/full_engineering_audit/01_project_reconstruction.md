# 01 — Project Reconstruction and Decision Timeline

**Task:** F01 · phase 1, mode AB · independent auditor (Nemotron), blind phase  
**Status:** COMPLETE  
**Evidence class labels:** OBSERVATION / CALCULATION / INTERPRETATION / HYPOTHESIS  
**Source documents used:** Capstone_MASTER_PLAN_v2.md; START_HERE.md; project_context/DEVIATIONS_LOG.md (D-01…D-237); project_context/EQUIPMENT_TRUTH_2026-11-14.md; project_context/PROJECT_STATE_2026-11-19.md; project_context/GOAL_TRACEABILITY_MATRIX.md; FIN…[older result shortened]

## 4. Original intent (primary sources) — Nemotron independent reconstruction

**Sources (all primary, read-only copies in ORIGINAL_SOURCES_READONLY/):**
- original_report/capstone_Capstone_Report.pdf (54 p, 10 Jun 2026) — the Capstone Project Management Report
- original_report/capstone_Capstone.pptx.extracted.txt — presentation slides
- capstone_folder/Captsone Brief.pdf — one-page project brief
- capstone_folder/Capstone Presentation.pptx.extracted.txt — presentation slides
- capstone_folder/Lab Journal.pdf — Form 1 measurement record
- capstone_folder/wiring_physical.html — physical wiring / breadboard layout
- early_firmware/tpqi_rig_modified.ino — earliest Arduino firmware (250000 baud serial)
- early_firmware/tpqi_rig.txt — identical-header earlier firmware copy
- git first commit e3d4243 (18 Jul 2026): docs/METHODOLOGY.md, docs/OPERATOR_MANUAL.md
- course_requirements/capstone Project Biweekly Report ...xlsx.extracted.txt — biweekly template
- capstone_brief_notes/*.md — TERTIARY (AI-assisted), NOT used as evidence

### 4.1 Original proposal title
"Rewind Quality, Installation Conditions, and Energy Efficiency of Residential Water Pump Motors in the TRNC: A Field Diagnostic Study" — capstone, Cyprus International University, Spring 2025–2026.
- Team: [student] (Mechanical Engineering, Lead), [teammate] (Civil Engineering), [teammate] (Biomedical Engineering).
- Supervisor: Asst. Prof. [academic supervisor].
- Workshop partner: the partner workshop, Lefkoşa, KKTC.
- Status: VERIFIED — report cover title block, pptx slide1, and brief PDF title all read identically.

### 4.2 Research questions / objectives (as stated)
- Problem statement: nearly every residential building in the TRNC relies on an induction-motor water pump; when motors fail they are rewound at local workshops with no standardised post-rewind quality verification; most installations sit unbolted with cooling-fan intakes partially blocked by dust.
- Objective: quantify how rewind quality and installation conditions affect energy efficiency / input power of residential pump motors; build a low-cost diagnostic test station (TPQI).
- Scope: single-phase residential pump motors; uncoupled bench testing; field diagnostic study in the TRNC.

### 4.3 Planned sub-studies (four)
**Sub-Study A — TPQI rewind-quality classification:** apply the TPQI protocol to a full sample of 60–100 rewound motors. Per motor, before any operational testing: (1) DC winding resistance Rmeas (4-wire Kelvin preferred; 2-wire fallback with lead-resistance subtraction); (2) no-load current INL at rated voltage, motor uncoupled, steady state t > 10 s; (3) cold-start power factor at exactly 5 s after power-on from a de-energised, thermally stable state. (Report §5.1, pp. 22–23.)
**Sub-Study B — IEEE Std 112-2004 Method E1 efficiency:** on HIGH-TPQI motors only (score ≥ 71). Five stages: (1) cold winding resistance Rc; (2) no-load sweep, linear regression of Prot vs V² to separate core loss from friction & windage (Prot = kFe·V² + Pfw); (3) on-load test at thermal stabilisation (ΔT < 2 K/h per IEC 60034-1); PZEM reads Pin, V, I, PF, speed n; hot winding resistance Rh within 30 s of shutdown; (4) loss calculation (stator Cu, rotor Cu, core, friction/windage, stray-load 1.8% assumed); (5) efficiency with GUM-compliant expanded uncertainty ±1.6 pp at k = 2. "NO DYNAMOMETER REQUIRED." (Report §4 eqs 4.8–4.9 pp. 18–19; §5 Stage 3 p. 22; pptx slide7.)
**Sub-Study C — Intermittent-duty performance:** hypothesis that LOW-TPQI motors show significantly higher input-power deviation, higher peak-cycle temperature, lower flow-adjusted efficiency than HIGH-TPQI motors. Expected LOW–HIGH difference: 5–15 pp in δPin, 8–18 °C in ΔT, 10–20% in Pspec. (Report §8.3, p. 33.)
**Sub-Study D — Installation-condition effects:** full-factorial 2×2 design — fan clear vs 60% blocked × rigid concrete anchored vs unanchored steel frame. Conditions B1 (ideal: concrete + fan clear) through B4; expected vRMS and ΔT per condition. (Report §8.4 Table 8.2 p. 34; pptx slide10.)

### 4.4 Instrumentation design (planned)
PZEM-004T v3 (10 A), multimeter, LCR/capacitance meter, vernier caliper (wire gauge), Meco-G 500 V megohmmeter (optional PI test), Arduino Mega, MAX6675 thermocouples, MPU6050, SSR, variac, clamp meter, Hall RPM sensor (A3144), MAX9814 microphone, INA226 resistance, DS3231 RTC, DHT22 ambient.
- Status: PARTIALLY VERIFIED — Table 6.1 costed equipment + operator manual + firmware header agree on the core set (PZEM, MPU6050, MAX6675, SSR, variac). Several sensors (Hall A3144, MAX9814, INA226, DS3231, DHT22) appear only in the operator manual / firmware header, not in the costed Table 6.1 — planned but unconfirmed procurement.

### 4.5 Measurement procedures
- Thermal stabilisation: ΔT < 2 K/h per IEC 60034-1 before on-load test.
- Hot winding resistance Rh measured within 30 s of shutdown.
- Insulation test per IEEE Std 43-2013: motor de-energised, phases shorted, frame earthed, 500 V DC below withstand.
- Lab journal Form 1 captures nameplate, PZEM, multimeter, IR/tach/stopwatch/Arduino/MPU6050/megohmmeter/sound fields. (Report §5, §10.3; Lab Journal.pdf Form 1.)

### 4.6 Acquisition architecture
Arduino Mega streams two serial lines over USB at 250000 baud:
- S line: V, I_pzem, P, PF, HZ, RPM, T1, T2, T3, TAMB, SOUND, FLOW, FLOWPULSES @ 5 Hz
- V line: ax1, ay1, az1, ax2, ay2, az2 @ ~100 Hz
No unit conversion on Arduino; all corrections (÷N loops, clamp calibration, RMS, band notes) on PC. PZEM on Serial1 @ 9600 baud. (tpqi_rig_modified.ino header lines 1–15; tpqi_rig.txt identical.)

### 4.7 CIU course requirements
- Capstone Project Management Report: title block, supervisor, team members, programs, semester, workshop partner. Report structure: Introduction, Literature Review, Methodology, Equipment & Cost, Expected Results, Time/Cost/Feasibility, Realistic Constraints, Discussion, Bibliography.
- Capstone biweekly report template: project title, advisor, team members, tasks given previous week, sign-off, summary of work to be carried out.

### 4.8 Gap between original intent and delivered scope
The original plan required a dynamometer-free IEEE 112 Method E1 efficiency measurement (Sub-Study B) on a 60–100 motor sample (Sub-Study A), plus intermittent-duty (C) and insta…[truncated]

## 9. Key conclusions for the reconstruction

1. **The project underwent a major scope reduction** from an ambitious "efficiency before/after rewind" study to a "low-cost electrical, thermal and vibration assessment of rewound motors" — forced by zero budget, equipment failures (dynamometer, tachometer, PZEM ground-fault), and workshop constraints. All changes are documented.
2. **The 24 Oct 2026 test day is the only valid experimental evidence** with the current rig and firmware. Historical data is archived, not comparable, and hidden from fleet statistics.
3. **The products diverged from the original research:** the academic report (efficiency-focused) was superseded by a product focus (MotorPass cards, reports, workshop UI, CAD station design). The station (rev C) is designed but unbuilt.
4. **The deviations log is the authoritative change-control record** and should be treated as part of the methodology, not as an afterthought.
5. **Original intent (primary sources):** the original proposal was a 60–100 motor field diagnostic study with four sub-studies (TPQI classification, IEEE 112 Method E1 efficiency, intermittent-duty performance, installation-condition 2×2 effects). The delivered scope is a small fraction of this — three uncoupled motors, one day, no efficiency, no rewind comparison.

---

## 10. Scope & Method changes (P02c — part c)

Final table of scope and method changes between the original plan and the delivered work, verified against primary evidence (report.tex, DEVIATIONS_LOG, git, raw data, code).

| # | Change | Date | Primary proof | Verdict |
|---|--------|------|---------------|---------|
| 1 | Sample: 60–100 motors → 3 motors | Original target in report (10 Jun 2026); actual 3 motors tested 24 Oct 2026 | report.tex:1481 ("60--100-motor sample"); D-06:83 ("full 60–100 sample"); data/24102026#1-#3 (3 folders only) | VERIFIED |
| 2 | Efficiency: IEEE 112 Method E1 → measured loss lower bound | D-01 (original plan); D-26 (loss segregation); D-210 (2026-11-18, strict lower bound) | D-01:19-21; D-26:394-398; D-210:6593; loss_budget.py:5 ("STRICT lower bound"); noload_sweep.py:1-11 (IEEE 114 §7.3.3) | VERIFIED |
| 3 | Before/after rewind → nameplate reference | D-02 (original plan + replacement); D-230 (2026-12-02, no before/after pair) | D-02:35-37; D-230 (git d0e4c03, 2026-12-02); data/24102026#N/nameplate.json (present); no pre-rewind files | VERIFIED |
| 4 | TPQI v1 → v2 | D-199 (mission 2026-11-07) | D-199:6357-6361; tpqi.py:1-6 (v1 legacy); tpqi_v2.py:1-8 (v2 verdict) | VERIFIED |

**Verdict:** All four scope/method changes are VERIFIED against primary evidence. See P02c_report.md for the full item-by-item audit with per-file/row precision.

---

**Status of this reconstruction:** Based on direct reading of source documents. VERIFIED where paths/lines cited; PARTIALLY VERIFIED where tester identity or some deviation dates are unclear; IMPOSSIBLE TO ESTABLISH for pre-June-2026 planning (superseded documents not available).