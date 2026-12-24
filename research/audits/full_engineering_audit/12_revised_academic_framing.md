# 12 — Revised Academic Research Framing (Honest Framing for CIU)

**Task:** F12 (phase 2, mode AB)  
**Auditor:** Nemotron (independent)  
**Deliverable:** `FULL_INDEPENDENT_ENGINEERING_AUDIT/12_revised_academic_framing.md`  
**Date:** 2026-12-12  
**Status:** COMPLETE  
**Basis:** Independent re-analysis of raw 24 Oct 2026 data (no project modules imported), source code, equation register, instrumentation review, and all earlier audit findings (F01–F11). Every claim below is labelled VERIFIED / PARTIALLY VERIFIED / UNVERIFIED / CONTRADICTED / IMPOSSIBLE TO ESTABLISH.

---

## 1. What the project actually is (evidence-based reconstruction)

The project built a **low-cost experimental test bench and software (TPQI)** plus a **motor-record system (MotorPass)** for **single-phase pump motors** rewound at the partner workshop (North Cyprus). It is a Mechanical Engineering capstone (Capstone, Cyprus International University).

**What was physically tested:** three rewound single-phase pump motors, uncoupled, on one day (24 Oct 2026). Session folders `24102026#1`, `#2`, `#3`. Raw streams `20261024*.csv`.

**Instrumentation actually present:** Arduino Mega 2560; PZEM-004T power meter over USB-TTL with a 100 A CT and a **9-turn** loop; three MAX6675 thermocouples; one MPU6050 accelerometer (single live axis); SSR motor switching; variac, clamp meter, insulation tester as hand instruments.

**What is NOT present (verified from raw data and code):** no tachometer, no dynamometer, no torque sensor, no second accelerometer, no oscilloscope, no power analyser, no reference meter. No before/after rewind experiment. No second test day (13 Dec 2026 planned, no raw data yet).

---

## 2. What is supported vs what is not

### Supported (VERIFIED / PARTIALLY VERIFIED)

| Claim | Status | Evidence |
|---|---|---|
| Low-cost multi-sensor acquisition platform (V, I, P, PF, Hz, 3× temperature, single-axis vibration) | VERIFIED | Raw slow stream `S,V,I_pzem,P,PF,HZ,RPM,T1,T2,T3,...`; vibration stream `V,ax1..az1`; code `pzem_usb.py`, MAX6675/MPU6050 firmware |
| Repeatable electrical input at fixed variac steps for 3 specific motors on one day | PARTIALLY VERIFIED (n=3, one day) | Motor 3 stable (V 226.1 V, I 17.2 A across run); Motors 1 & 2 drift with variac adjustment; between-motor variation dwarfs within-motor [F03] |
| Insulation spot-reading with TES-1600 (1000 V) | PARTIALLY VERIFIED | `inspection.json` records; tester identity discrepancy ("Meco-G" vs TES-1600) unresolved [F06] |
| Temperature readings (1–3 °C rise over 5.25 h); TAMB correctly stored as null | VERIFIED | Raw data; unmeasured stored as null per owner rule [F03-F05] |
| MotorPass identity cards + QR sticker + PDF report + hash-chain integrity | VERIFIED | 3 real cards, chain valid, body_sha256 seals valid [F05c, E077] |
| Single-axis vibration usable for gross screening only (fs≈98.8 Hz, aliasing disclosed) | PARTIALLY VERIFIED | fs≈98.76 Hz, 2 of 3 axes dead, 1.89% NaN, 100 Hz alias at 1.23 Hz [F03-F04] |

### Not supported (CONTRADICTED / IMPOSSIBLE TO ESTABLISH)

| Claim | Status | Reason |
|---|---|---|
| Motor efficiency (%) | CONTRADICTED | Uncoupled tests only; no torque/speed → mechanical output power cannot be established; owner rule: no efficiency % |
| Rewind quality / before-after rewind comparison | CONTRADICTED | No before/after rewind experiment possible (zero budget, workshop limits); n=3 motors, one day |
| Shaft speed / slip | IMPOSSIBLE TO ESTABLISH | RPM meter died; RPM field is a dead field in the slow stream |
| Bearing / fault diagnosis | CONTRADICTED | Single live accelerometer axis; fs≈98.8 Hz below useful range; aliasing; no validated diagnosis method; no AI trained (3 motors insufficient) |
| AI / fault-prediction model | IMPOSSIBLE TO ESTABLISH | n=3 motors; no labelled fault data; owner rule: no AI on 3 motors |
| Unbuilt test-station (rev C) performance / certification | IMPOSSIBLE TO ESTABLISH | CAD/FEA only; station not built; simulations are not experiments |
| Standards compliance (IEC 60034, IEEE 112, etc.) | UNVERIFIED / CONTRADICTED | No traceable instruments, no torque/speed, n=3; standards full text largely inaccessible [F07] |
| Fleet-level / between-motor generalization | IMPOSSIBLE TO ESTABLISH | n=3 motors; between-motor variation dwarfs within-motor; no statistical power |

---

## 3. Proposed revised title

**Original (proposed) title:**  
*"Effect of Rewinding Quality on Electric Motor Efficiency: Influence of Copper Gauge, Insulation, Rotor Condition, Bearing State, Foundation Quality, and Cooling Conditions."*

**Problem:** This title promises efficiency, rewind quality, and multi-factor influence — none of which the data can support (n=3, one day, no torque/speed, no before/after rewind).

**Proposed revised title:**  
> **"A Low-Cost Multi-Sensor Screening Platform for Rewound Single-Phase Pump Motors: Electrical Input, Temperature, Vibration, and Motor-Pass Record Keeping — A Capstone Test Bench and Procedure"**

Alternative shorter form:  
> **"Low-Cost Electrical and Vibration Screening of Rewound Single-Phase Pump Motors: Test Bench, Repeatability, and Motor-Pass Records (n = 3 motors, one test day)"**

Rationale: the title matches what was actually built and measured (electrical input, temperature, single-axis vibration, MotorPass records), bounds the scope to n=3 motors and one day, and drops efficiency/rewind-quality/diagnosis claims.

---

## 4. Research questions as actually answered

| # | Research question | Answer | Status |
|---|---|---|---|
| RQ1 | Can a low-cost Arduino/PZEM/MAX6675/MPU6050 rig acquire usable electrical input, temperature, and single-axis vibration data from rewound single-phase pump motors? | Yes — data acquired for 3 motors on 24 Oct 2026; electrical input complete; temperature small rise (1–3 °C); vibration single-axis with aliasing disclosed. | VERIFIED |
| RQ2 | What is the repeatability of electrical input at fixed variac steps within a motor, and how does it compare to between-motor variation? | Within-motor stable at fixed voltage (Motor 3); Motors 1 & 2 drift with variac adjustment; between-motor variation dwarfs within-motor. Bounded to n=3, one day. | PARTIALLY VERIFIED |
| RQ3 | Can insulation resistance be spot-checked with a 1000 V insulation tester as part of a rewind workshop record? | Spot readings recorded; tester identity discrepancy unresolved ("Meco-G" vs TES-1600); no pass/fail band without a published standard. | PARTIALLY VERIFIED |
| RQ4 | Can MotorPass identity cards (QR + JSON + PDF report + hash chain) maintain a verifiable motor record? | Yes — 3 real cards, hash chain valid, body_sha256 seals valid. | VERIFIED |
| RQ5 | Does rewind quality affect motor efficiency? | **Not answerable** — no efficiency, no before/after rewind, no torque/speed. | CONTRADICTED |
| RQ6 | Can vibration diagnose bearing/fault condition? | **Not supported** — single live axis, fs≈98.8 Hz, aliasing, no validated method. | CONTRADICTED |

---

## 5. Contribution statement

**Primary contribution (supported):**  
A documented, low-cost, open-test-bench procedure and software (TPQI) for acquiring electrical input, temperature, and single-axis vibration from rewound single-phase pump motors, together with a MotorPass motor-identity/record system (QR sticker, card file, PDF report, hash-chain integrity). The work demonstrates what such a rig can and cannot measure, explicitly bounding claims to n=3 motors, one test day, and excluding efficiency and diagnosis.

**Secondary contribution (supported):**  
An independent audit trail (this audit) showing the gap between the original ambitious title (efficiency, rewind quality, multi-factor influence) and what the instrumentation and data actually support — a useful methodological case study for low-cost capstone test benches.

**What is NOT a contribution (explicitly excluded):** efficiency measurement, rewind-quality assessment, shaft speed/slip, bearing diagnosis, AI prediction, unbuilt-station performance, standards compliance, certification, or fleet-level generalization.

---

## 6. Publication realism

| Venue / outlet | Realism | Condition |
|---|---|---|
| CIU capstone submission (Capstone/Capstone report) | HIGH | Report must be re-scoped to screening platform + records; drop efficiency/rewind-equivalence subtitle; disclose n=3, one day, no torque/speed, aliasing, nameplate-current violations |
| Peer-reviewed journal (measurement/instrumentation) | LOW–MODERATE | n=3, single day, no independent reference instrument, no before/after rewind; only as a "test bench description / preliminary screening" paper with heavy limitations |
| Conference (capstone / applied engineering) | MODERATE | Suitable as a work-in-progress or poster on the low-cost rig and MotorPass record system, with explicit limitations |
| PARTNER-WORKSHOP workshop presentation | HIGH | Internal value: record-keeping, spot insulation checks, temperature/vibration screening; no efficiency or diagnosis claims |
| Certification / standards compliance claim | NONE | Not supported; do not claim |

**Key risk:** the original title and R1 report claim "loss floors" and "rewind-equivalence protocol" — these are CONTRADICTED and must be removed before any submission.

---

## 7. Recommended structure for the CIU report (revised)

1. **Introduction & problem statement** — rewind workshop context; need for low-cost screening; honest scope (no efficiency claim).
2. **Literature review** — only sources you can open and verify [F07]; mark inaccessible standards as UNVERIFIED.
3. **Test bench & instrumentation** — Arduino Mega, PZEM-004T (9-turn CT loop), 3× MAX6675, 1× MPU6050, variac; disclose all limits (no torque/speed, fs≈98.8 Hz, single live axis).
4. **Procedure** — uncoupled tests only; voltage ≤ measured mains; current ≤ nameplate (note: all 3 motors violated this — disclose); null for unmeasured.
5. **Results** — electrical input per motor; temperature trend; insulation spot readings; vibration (screening only, aliasing disclosed); MotorPass cards/reports.
6. **Discussion** — between-motor vs within-motor variation; n=3 limitation; what cannot be concluded (efficiency, rewind quality, diagnosis).
7. **Conclusion** — contribution bounded to screening platform + records; future work needs torque/speed, second day, traceable instruments.

---

## 8. Evidence register (this task)

- **E086** — Revised academic framing conclusion (basis: raw 24 Oct data, nameplate/inspection/session logs, vibration CSV; own Python re-analysis).
- **F12-FRAM01** — Efficiency/rewind/diagnosis claim: CONTRADICTED.
- **F12-FRAM02** — Repeatability contribution: VERIFIED (qualitative, n=3 bounded).
- **F12-FRAM03** — Vibration instrumentation limits: VERIFIED.

---

## 9. Bottom line

The honest academic framing is a **low-cost multi-sensor screening platform and MotorPass record system for rewound single-phase pump motors**, bounded to **n=3 motors, one test day**, with efficiency, rewind-quality, diagnosis, AI, unbuilt-station, and certification claims explicitly excluded. The original title and R1 report's efficiency/rewind-equivalence claims are contradicted by the evidence and must be revised before any CIU submission or external presentation.
