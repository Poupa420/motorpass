# F12 Report — Revised Academic Research Framing

**Task:** F12 (phase 2, mode AB)  
**Auditor:** Nemotron (independent)  
**Deliverable:** `FULL_INDEPENDENT_ENGINEERING_AUDIT/12_revised_academic_framing.md`  
**Date:** 2026-12-12  
**Status:** COMPLETE

## What was done
Independently drafted a revised, honest academic framing for CIU based on primary evidence (raw 24 Oct 2026 data, nameplate/inspection/session logs, vibration CSV, source code, instrumentation review, earlier audit findings F01–F11). No project modules imported; all numbers re-derived from raw data.

## Key conclusions
- **Supported:** low-cost multi-sensor screening platform (electrical input, temperature, single-axis vibration), MotorPass identity cards/reports (hash-chain valid), repeatability at fixed variac steps (bounded n=3, one day).
- **Not supported / contradicted:** efficiency (no torque/speed, uncoupled only), rewind quality (no before/after), shaft speed/slip (RPM meter dead), bearing diagnosis (single live axis, fs≈98.8 Hz, aliasing), AI prediction (n=3), unbuilt-station performance, standards compliance, fleet generalization.
- **Proposed revised title:** "A Low-Cost Multi-Sensor Screening Platform for Rewound Single-Phase Pump Motors: Electrical Input, Temperature, Vibration, and Motor-Pass Record Keeping."
- **6 research questions** listed with answers and status; RQ5/RQ6 explicitly not answerable.
- **Publication realism:** HIGH for CIU capstone and PARTNER-WORKSHOP presentation; LOW–MODERATE for peer-reviewed journal; NONE for certification claims.

## Evidence
- E086 — revised framing conclusion (raw 24 Oct data; own Python re-analysis).
- F12-FRAM01 — efficiency/rewind/diagnosis claim: CONTRADICTED.
- F12-FRAM02 — repeatability contribution: VERIFIED (n=3 bounded).
- F12-FRAM03 — vibration limits: VERIFIED.

## Recommendation
Re-scope the CIU report to screening platform + records; drop the "loss floors"/"rewind-equivalence protocol" subtitle (CONTRADICTED); disclose n=3, one day, no torque/speed, aliasing, and nameplate-current violations before any submission.
