# F03 Report — Experimental Evidence Audit

**Task:** F03 (phase 1, mode AB)  
**Auditor:** Nemotron (independent)  
**Deliverable:** `03_experimental_evidence_audit.md` (written via write_deliverable)  
**Status:** COMPLETE

## Summary of work

Independently re-analyzed the 24 Oct 2026 raw data (`~/Desktop/TPQI_Data/raw/20261024*.csv` and `data/24102026#1..#3`) using my own Python (run_python), no project modules imported.

## Key results

**Electrical input (V, I, P, PF):** All three motors operated above nameplate current:
- Motor 1 (GAMAK 1.5 kW, nameplate 10 A): I_mean=28.32 A, I_max=48.97 A (4.9× nameplate)
- Motor 2 (UNKNOWN 1.5 kW, nameplate 10 A): I_mean=17.96 A, I_max=33.48 A (3.3× nameplate)
- Motor 3 (KAILSEN 0.74 kW, nameplate 4.6 A): I_mean=17.16 A, I_max=40.21 A (8.7× nameplate)

**V-I relationship:** Not a smooth motor characteristic. Dominated by discrete variac steps. Motor 1 exponent b=4.715 (95% CI [4.626, 4.804], r²=0.953) is a step artifact. Motors 2 and 3 give nonsensical negative exponents (−45.7, −56.0) because V is nearly constant while I varies.

**PF vs voltage:** Inconsistent across motors (r=−0.983, +0.579, +0.141). No consistent PF–V characteristic. PF resolution 0.01 not represented in reported uncertainty.

**Repeatability:** Motor 3 stable (V 226.1 V, I 17.2 A across run). Motors 1 and 2 show large within-run drift from variac adjustment. Between-motor variation dwarfs within-motor variation (n=3 motors).

**Thermal:** Small rise (1–3 °C over 5.25 h). TAMB always null (unmeasured, correctly stored as null).

**Vibration (CRITICAL):** Sample rate ~98.8 Hz (not 100 Hz), Nyquist 49.4 Hz. Two of three accelerometer axes dead (all zeros). 1.89% NaN samples. 100 Hz magnetic vibration aliases to 1.23 Hz — confirmed as dominant spectral peak. DLPF=44 Hz is below Nyquist, marginal anti-aliasing.

**Historical archive:** Not comparable (different firmware, meter, software; known faults D-147…D-171; some sessions incomplete/emergency-stopped).

## Findings logged

5 findings logged via log_finding:
- F03-F01 (critical, CONFIRMED-DEFECT): All 3 motors exceed nameplate current
- F03-F02 (major, CONFIRMED-DEFECT): V-I exponent is variac-step artifact
- F03-F03 (major, CONFIRMED-DEFECT): PF–V inconsistent, resolution-limited
- F03-F04 (critical, CONFIRMED-DEFECT): Vibration fs=98.8 Hz, 2 axes dead, 1.89% NaN, 100 Hz alias at 1.23 Hz
- F03-F05 (minor, SUPPORTED): Small thermal trends, TAMB always null

## Bottom line

Valid electrical input measurements for 3 uncoupled rewound motors on one day, but: no efficiency can be claimed (uncoupled, no torque/speed), all motors violate nameplate current rule, V-I/PF characteristics are step artifacts, vibration is severely limited, n=3 motors supports no fleet-level claims. Strongest supported contribution: repeatable electrical input at discrete voltage levels for 3 specific motors on one day.

## Next

Proceed to F04a (equation register — electrical section).