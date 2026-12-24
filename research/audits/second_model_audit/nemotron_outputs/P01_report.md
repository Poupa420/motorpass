# P01 Report — Original Intent and Methodology from Primary Sources

**Task:** P01 · phase 1, mode AB · independent auditor (Nemotron), blind phase  
**Purpose:** Reconstruct the original proposal title, research questions/objectives, planned experimental methodology, instrumentation design, measurement procedures, acquisition architecture, and CIU course requirements — from PRIMARY sources only (earliest versions first). capstone_brief_notes/*.md treated as TERTIARY (not used as evidence).

## Sources examined (primary)

| Source | Type | Role |
|---|---|---|
| ORIGINAL_SOURCES_READONLY/original_report/capstone_Capstone_Report.pdf (54 p, 10 Jun 2026) | Primary (report) | Title, objectives, scope, sub-studies, methodology, equations, equipment, expected results, constraints, bibliography |
| ORIGINAL_SOURCES_READONLY/original_report/capstone_Capstone.pptx.extracted.txt | Primary (slides) | Sub-study B Method E1; sub-study D 2×2 design |
| ORIGINAL_SOURCES_READONLY/capstone_folder/Captsone Brief.pdf | Primary (brief) | Problem statement |
| ORIGINAL_SOURCES_READONLY/capstone_folder/Capstone Presentation.pptx.extracted.txt | Primary (slides) | Same as above |
| ORIGINAL_SOURCES_READONLY/capstone_folder/Lab Journal.pdf | Primary (form) | Form 1 measurement fields |
| ORIGINAL_SOURCES_READONLY/capstone_folder/PARTNER-WORKSHOP Letters/Industry Endorsement Letter.pdf | Primary (letter) | Workshop endorsement (binary; text not extracted by tool) |
| ORIGINAL_SOURCES_READONLY/capstone_folder/PARTNER-WORKSHOP Letters/Letter of Technical Collaboration.pdf | Primary (letter) | Technical collaboration (binary; text not extracted) |
| ORIGINAL_SOURCES_READONLY/capstone_folder/wiring_physical.html | Primary (wiring) | Physical wiring/breadboard layout |
| ORIGINAL_SOURCES_READONLY/early_firmware/tpqi_rig_modified.ino | Primary (firmware) | Serial format, baud, pin map |
| ORIGINAL_SOURCES_READONLY/early_firmware/tpqi_rig.txt | Primary (firmware copy) | Identical header to modified.ino |
| git first commit e3d4243 (18 Jul 2026): docs/METHODOLOGY.md, docs/OPERATOR_MANUAL.md | Primary (repo) | Kanban/Scrum/Lean methodology; operator manual |
| ORIGINAL_SOURCES_READONLY/course_requirements/capstone Project Biweekly Report ...xlsx.extracted.txt | Primary (template) | Biweekly report fields |
| capstone_brief_notes/*.md | TERTIARY (AI-assisted) | NOT used as evidence |

## Reconstructed original intent

### 1. Original proposal title
"Rewind Quality, Installation Conditions, and Energy Efficiency of Residential Water Pump Motors in the TRNC: A Field Diagnostic Study" — capstone, Cyprus International University, Spring 2025–2026. Team: [student] (Mechanical Engineering, Lead), [teammate] (Civil Engineering), [teammate] (Biomedical Engineering). Supervisor: Asst. Prof. [academic supervisor]. Workshop partner: the partner workshop, Lefkoşa, KKTC. (VERIFIED — report cover + pptx slide1 + brief PDF title all agree.)

### 2. Research questions / objectives (as stated in the report)
- Problem: residential TRNC buildings rely on induction-motor water pumps; when motors fail they are rewound at local workshops with no standardised post-rewind quality verification; most installations sit unbolted with cooling-fan intakes partially blocked by dust.
- Objective: quantify how rewind quality and installation conditions affect energy efficiency / input power of residential pump motors; build a low-cost diagnostic test station (TPQI).
- Scope: single-phase residential pump motors; uncoupled bench testing; field diagnostic study in the TRNC.

### 3. Planned sub-studies (four)
- **Sub-Study A — TPQI rewind-quality classification:** apply TPQI protocol to a full sample of 60–100 rewound motors. Per motor: (1) DC winding resistance Rmeas (4-wire Kelvin preferred; 2-wire fallback with lead-resistance subtraction); (2) no-load current INL at rated voltage, motor uncoupled, steady state t>10 s; (3) cold-start power factor at exactly 5 s after power-on from de-energised thermally stable state. (VERIFIED — report §5.1 pp. 22–23.)
- **Sub-Study B — IEEE Std 112-2004 Method E1 efficiency:** on HIGH-TPQI motors only (score ≥71). Five stages: (1) cold winding resistance Rc; (2) no-load sweep, linear regression of Prot vs V² to separate core loss from friction & windage (Prot = kFe·V² + Pfw); (3) on-load test at thermal stabilisation (ΔT<2 K/h per IEC 60034-1); PZEM reads Pin, V, I, PF, speed n; hot winding resistance Rh within 30 s of shutdown; (4) loss calculation (stator Cu, rotor Cu, core, friction/windage, stray-load 1.8% assumed); (5) efficiency with GUM-compliant expanded uncertainty ±1.6 pp at k=2. "NO DYNAMOMETER REQUIRED." (VERIFIED — report §4 eqs 4.8–4.9 pp. 18–19; §5 Stage 3 p. 22; pptx slide7.)
- **Sub-Study C — Intermittent-duty performance:** hypothesis that LOW-TPQI motors show significantly higher input-power deviation, higher peak-cycle temperature, lower flow-adjusted efficiency than HIGH-TPQI motors. Expected LOW–HIGH difference: 5–15 pp in δPin, 8–18 °C in ΔT, 10–20% in Pspec. (VERIFIED — report §8.3 p. 33.)
- **Sub-Study D — Installation-condition effects:** full-factorial 2×2 design — fan clear vs 60% blocked × rigid concrete anchored vs unanchored steel frame. Conditions B1 (ideal: concrete + fan clear) through B4. Expected vRMS and ΔT per condition. (VERIFIED — report §8.4 Table 8.2 p. 34; pptx slide10.)

### 4. Instrumentation design (planned)
PZEM-004T v3 (10 A), multimeter, LCR/capacitance meter, vernier caliper (wire gauge), Meco-G 500 V megohmmeter (optional PI test), Arduino Mega, MAX6675 thermocouples, MPU6050, SSR, variac, clamp meter, Hall RPM sensor (A3144), MAX9814 microphone, INA226 resistance, DS3231 RTC, DHT22 ambient. (PARTIALLY VERIFIED — Table 6.1 costed equipment + operator manual + firmware header agree on core set; several sensors appear only in manual/firmware header, not in the costed table.)

### 5. Measurement procedures
- Thermal stabilisation: ΔT < 2 K/h per IEC 60034-1 before on-load test.
- Hot winding resistance Rh measured within 30 s of shutdown.
- Insulation test per IEEE Std 43-2013: motor de-energised, phases shorted, frame earthed, 500 V DC below withstand.
- Lab journal Form 1 captures nameplate, PZEM, multimeter, IR/tach/stopwatch/Arduino/MPU6050/megohmmeter/sound fields. (VERIFIED — report §5, §10.3; Lab Journal.pdf Form 1.)

### 6. Acquisition architecture
Arduino Mega streams two serial lines over USB at 250000 baud:
- S line: V, I_pzem, P, PF, HZ, RPM, T1, T2, T3, TAMB, SOUND, FLOW, FLOWPULSES @ 5 Hz
- V line: ax1, ay1, az1, ax2, ay2, az2 @ ~100 Hz
No unit conversion on Arduino; all corrections (÷N loops, clamp calibration, RMS, band notes) on PC. PZEM on Serial1 @ 9600 baud. (VERIFIED — tpqi_rig_modified.ino header lines 1–15; tpqi_rig.txt identical.)

### 7. CIU course requirements
- Capstone Project Management Report: title block, supervisor, team members, programs, semester, workshop partner. Report structure: Introduction, Literature Review, Methodology, Equipment & Cost, Expected Results, Time/Cost/Feasibility, Realistic Constraints, Discussion, Bibliography.
- Capstone biweekly report template: project title, advisor, team members, tasks given previous week, sign-off, summary of work to be carried out. (VERIFIED — report cover/contents pp. 1–2; biweekly xlsx template fields.)

## Key gap between original intent and what was delivered
The original plan required a dynamometer-free IEEE 112 Method E1 efficiency measurement (Sub-Study B) on a 60–100 motor sample (Sub-Study A), plus intermittent-duty and installation-condition sub-studies (C, D). The actual execution (per the project handoff and prior audits) reduced this to three uncoupled motors tested on one day (24 Oct 2026), with no dynamometer, no tachometer, no before/after rewind, and no efficiency claim possible. This is a major scope reduction, not a minor deviation.

## Evidence register (log_evidence entries)
Each finding above is logged via log_finding P01-F01…P01-F08 with exact file paths, line/page references, and independent checks.
