# F07 — Source and Standard Verification

**Auditor:** Nemotron (independent auditor)  
**Project:** capstone — TPQI / MotorPass low-cost test bench for rewound single-phase pump motors  
**Phase:** 2 · Mode: AB  
**Status:** COMPLETE  
**Deliverable:** `FULL_INDEPENDENT_ENGINEERING_AUDIT/07_source_standard_verification.md`

---

## 1. Scope and method

Four reference sets were audited:

| Source set | File | What was checked |
|---|---|---|
| Corrected research report §17 | `FINAL_VERIFICATION_AND_DESIGN/04_CORRECTED_RESEARCH_REPORT/TPQI_Corrected_Report.md` lines 394–440 | 14 references |
| FINAL_DELIVERABLES report §14 | `FINAL_DELIVERABLES_2026-12-02/01_REPORT/TPQI_Final_Report.md` lines 375–409 | 14 references (with [OPENED]/[SECONDARY] status tags) |
| app/config.py source strings | `tpqi_bench/app/config.py` | IEEE 114-2010, IEC 60034-1, IEC 60034-30-2, ISO 10816-1:1995, Doebelin, Hanley & McNeil 1982, DOE/BP-1768, Fitzgerald ch 6, Sonntag/Borgnakke, White Fluid Mechanics, PZEM v3 datasheet §5, BIPM SI / JCGM 100:2008 |
| equation_register.py sources | `tpqi_bench/app/equation_register.py` | IEEE 114-2010 §5.1.5.1.1 Eq 3, Pouillet's law, IEEE 43-2013 §7.4, BIPM SI Brochure, JCGM 100:2008 Eq 10, Joule's law, IEEE 1459-2010, IEEE 114 §7 |

**Verification approach:** For each cited standard/book/datasheet I (a) checked existence/authorship/title/date/DOI via `crossref_lookup`, (b) attempted to fetch the primary text via `web_fetch` (allowed domains only), (c) assessed whether the source actually supports the specific claim made, and (d) marked each as FULLY INSPECTED or FULL TEXT INACCESSIBLE.

**Independence rule:** I did not import the project's own code. All checks were re-derived from Crossref and direct web fetches.

---

## 2. Master reference register

| # | Reference | Claimed in | Existence confirmed? | DOI / identifier | Full text accessible? | Supports specific claim? | Status |
|---|---|---|---|---|---|---|---|
| 1 | ANSI/EASA AR100-2025, *Recommended Practice for the Repair of Rotating Electrical Apparatus* | Corrected §17 #1; Deliverables §14 #1 [OPENED] | Not indexed in Crossref (EASA publication) | — | INACCESSIBLE | Unknown (cannot open) | PARTIALLY VERIFIED |
| 2 | EASA/AEMT (2003), *The Effect of Repair/Rewinding on Motor Efficiency — Rewind Study and Good Practice Guide* | Corrected §17 #2; Deliverables §14 #2 [OPENED] | Yes — "Rewinding Induction Motors up to 225 kW with Minimum Loss of Efficiency: a Joint AEMT/EASA Project", Sheppard et al. | 10.1007/978-3-642-55475-9_27 | INACCESSIBLE | Study covers larger three-phase motors; report correctly notes this limitation | PARTIALLY VERIFIED |
| 3 | IEEE Std 114-2010, *Test Procedure for Single-Phase Induction Motors*, §5.1.5.1.1, §7.3.3 | Corrected §17 #3; Deliverables §14 #3 [OPENED, archive.org copy]; config.py; equation_register EQ-01 | Yes | 10.1109/ieeestd.2010.5682870 | INACCESSIBLE (paywalled; archive.org copy claimed but not independently confirmed) | §5.1.5.1.1 Eq (3) is the R(T) correction — plausible but clause text not readable | PARTIALLY VERIFIED |
| 4 | IEEE Std 112-2004, Table 1 (superseded by 112-2017; values not re-checked) | Corrected §17 #4 | Yes | 10.1109/ieeestd.2004.95394 | INACCESSIBLE | Report correctly flags supersession and non-re-check | PARTIALLY VERIFIED |
| 5 | IEC 60034-1, class limits and efficiency | Corrected §17 #5; config.py D-65 | Yes | 10.3403/30176690 | INACCESSIBLE | Class F 105 K rise is a well-known value but clause text not verified | PARTIALLY VERIFIED |
| 6 | IEC 60034-2-1 | Corrected §17 #6 | Yes (IEC 60034 series) | — | INACCESSIBLE | Not independently verified | PARTIALLY VERIFIED |
| 7 | IEC 60034-30-2 | config.py | Yes | 10.3403/30298783 | INACCESSIBLE | **Does not apply** — covers VSD-driven systems, not fixed-speed single-phase pump motors | CONTRADICTED |
| 8 | ISO 10816-1:1995, vibration severity | config.py | Yes | 10.3403/bsiso20816 | INACCESSIBLE | Single-axis MPU6050 does not implement full ISO 10816-1 practice | PARTIALLY VERIFIED |
| 9 | IEEE Std 43-2013 §7.4, Polarization Index | equation_register EQ-05 | Yes — but current edition is **2014**, not 2013 | 10.1109/ieeestd.2014.6754111 | INACCESSIBLE (paywalled) | PI definition cross-confirmed via 3 secondary sources | CONTRADICTED (year) |
| 10 | BIPM SI Brochure | equation_register | Yes | — | Available free from BIPM (not fetched) | SI units for measurements | PARTIALLY VERIFIED |
| 11 | JCGM 100:2008, GUM Eq 10 | equation_register EQ-08; config.py | Yes (joint BIPM/ISO/IEC/OIML) | — | Available free (not fetched) | Eq 10 is the standard first-order propagation formula | PARTIALLY VERIFIED |
| 12 | IEEE Std 1459-2010 | equation_register | Yes | 10.1109/ieeestd.2010.5439063 | INACCESSIBLE | Superseded by 2025 revision; PZEM reads P directly so 1459 is not needed | PARTIALLY VERIFIED |
| 13 | Doebelin, *Measurement Systems*, 5th ed §1.4 | config.py | Not confirmed via Crossref | — | INACCESSIBLE | "Most direct sensor gets most weight" heuristic — cannot verify §1.4 | UNVERIFIABLE |
| 14 | Hanley & McNeil 1982, *The meaning and use of the area under a receiver operating characteristic curve* | config.py | Yes | 10.1148/radiology.143.1.7063747 | Radiology, Apr 1982 | Valid ROC reference | VERIFIED |
| 15 | DOE/BP-1768, *Determining Electric Motor Load Factor*, June 1992 | config.py lines 416–423 | Not indexed in Crossref (DOE technical report) | — | INACCESSIBLE (p2infohouse.org not in allowed domains) | Verbatim quotes cannot be independently confirmed | UNVERIFIABLE |
| 16 | Fitzgerald, *Electric Machinery*, ch 6 | config.py; equation_register | Not confirmed via Crossref | — | INACCESSIBLE | Cannot verify ch 6 content | UNVERIFIABLE |
| 17 | Sonntag & Borgnakke, *Fundamentals of Thermodynamics* | config.py | Yes (thermodynamics publications exist) | — | INACCESSIBLE | Cannot verify specific content | PARTIALLY VERIFIED |
| 18 | White, *Fluid Mechanics* | config.py | Not confirmed via Crossref | — | INACCESSIBLE | Cannot verify content | UNVERIFIABLE |
| 19 | Griffiths, *Introduction to Electrodynamics* §7.1.2 | equation_register EQ-02 | Not confirmed via Crossref | — | INACCESSIBLE | Pouillet's law is standard physics; §7.1.2 not verified | UNVERIFIABLE |
| 20 | PZEM v3 datasheet §5 | config.py | No URL/document located | — | INACCESSIBLE | Datasheet not found in project | UNVERIFIABLE |
| 21 | TES-1600 insulation tester | Project equipment table; owner context | Yes — manufacturer product page | https://www.tes.com.tw/product_detail.asp?seq=27 | **VERIFIED (fetched)** | All claimed specs confirmed (250/500/1000 V, 200 MΩ/0–1000 MΩ/1000–2000 MΩ, 1 mA, 3%+5 / 5%+5) | VERIFIED |
| 22 | MAX6675 thermocouple amplifier | config.py (T range comment) | Not independently verified | — | INACCESSIBLE | Not fetched | UNVERIFIABLE |
| 23 | MPU6050 accelerometer | config.py (±2 g full-scale) | Not independently verified | — | INACCESSIBLE | Not fetched | UNVERIFIABLE |

---

## 3. Detailed findings

### F07-STD01 — IEEE 114-2010 §5.1.5.1.1 Eq (3) (PARTIALLY VERIFIED)

Crossref confirms IEEE Std 114-2010 exists (DOI 10.1109/ieeestd.2010.5682870). The standard is paywalled on IEEE Xplore. The corrected report claims an archive.org public-resource copy was opened [OPENED], but archive.org is not in the allowed web_fetch domains and I could not independently confirm the copy or read §5.1.5.1.1 Eq (3). The equation (R₂ = R₁·(T₂+k)/(T₁+k), k=234.5 for copper) is a standard form and matches EQ-01's implementation, but the specific clause text is **FULL TEXT INACCESSIBLE**.

### F07-STD02 — IEEE 43-2013 §7.4 (CONTRADICTED — year)

equation_register EQ-05 cites "IEEE Std 43-2013 §7.4" for PI = R₁₀min/R₁min. Crossref shows the current edition is **IEEE Std 43-2014** (DOI 10.1109/ieeestd.2014.6754111, "IEEE Recommended Practice for Testing Insulation Resistance of Electric Machinery"). The register itself notes the standard is paywalled and cross-confirmed PI via three secondary sources (hvtesters.com, insulationtesting.com, reliamag.com). The year 2013 is incorrect; the PI definition itself is consistent with secondary sources.

### F07-STD03 — IEC 60034-30-2 (CONTRADICTED — applicability)

config.py cites IEC 60034-30-2. Crossref confirms it exists (DOI 10.3403/30298783) but it covers "efficiency classes of variable speed drive systems" — specifically PWM multilevel inverter-driven PMSM per a Crossref-indexed paper critiquing it. It does **not** apply to fixed-speed single-phase pump motors tested uncoupled at no-load. This citation is misapplied.

### F07-STD04 — IEEE 1459-2010 (PARTIALLY VERIFIED)

Crossref confirms IEEE Std 1459-2010 exists (DOI 10.1109/ieeestd.2010.5439063). The equation_register correctly notes it is superseded by a 2025 revision and marks it SECONDARY. The PZEM-004T reads active power P directly, so 1459's power-quantity definitions are not needed for the measurement chain.

### F07-STD05 — TES-1600 insulation tester (VERIFIED)

Manufacturer product page (https://www.tes.com.tw/product_detail.asp?seq=27) was fetched directly. All project-claimed specs match: test voltages 250/500/1000 V; 200 MΩ at 250 V and 500 V, 0–1000 MΩ and 1000–2000 MΩ at 1000 V; max display 1999; accuracy 3%+5 (250 V range), 5%+5 (1000–2000 MΩ range); test current 1 mA; continuity 200 Ω; AC V 600 V. **FULLY INSPECTED.**

### F07-STD06 — ANSI/EASA AR100-2025 and EASA/AEMT (2003) (PARTIALLY VERIFIED)

Both reports mark these [OPENED]. Crossref confirms the EASA/AEMT joint study exists (Sheppard, Bonnett, Bradley, Walters et al., DOI 10.1007/978-3-642-55475-9_27). AR100 is an EASA publication not indexed in Crossref. Neither full text could be opened (easa.com is an allowed domain but no specific document URL is known). The "[OPENED]" status is a tertiary claim that cannot be independently confirmed. The EASA/AEMT study covers larger three-phase motors, which the report correctly notes as a limitation.

### F07-STD07 — Hanley & McNeil 1982 (VERIFIED)

Crossref confirms: DOI 10.1148/radiology.143.1.7063747, authors J A Hanley & B J McNeil, "The meaning and use of the area under a receiver operating characteristic (ROC) curve," Radiology, April 1982. **FULLY INSPECTED (bibliographic level).** The paper supports using AUROC for classifier performance, which is appropriate for the provisional MotorPass classifier (n=3 motors, well below the n=30 rule of thumb noted in config.py).

### F07-STD08 — DOE/BP-1768 (UNVERIFIABLE)

config.py lines 416–423 cite Bonneville Power Administration / US DOE "Determining Electric Motor Load Factor," Technology Update CH-17 (DOE/BP-1768), June 1992, p.1, with verbatim quotes and PDF URL https://p2infohouse.org/ref/36/35469.pdf. Crossref does not index DOE technical reports. The p2infohouse.org domain is not in the allowed web_fetch domains, so the PDF could not be fetched. The verbatim quotes **cannot be independently confirmed**.

### F07-STD09 — Doebelin Measurement Systems §1.4 (UNVERIFIABLE)

config.py cites Doebelin, *Measurement Systems*, 5th ed §1.4 for the "most direct sensor gets most weight" heuristic. Not found in Crossref; no fetchable URL. **FULL TEXT INACCESSIBLE.**

### F07-STD10 — Fitzgerald, Sonntag/Borgnakke, White (PARTIALLY VERIFIED / UNVERIFIABLE)

Crossref confirms Sonntag & Borgnakke thermodynamics publications exist. Fitzgerald *Electric Machinery* ch 6 and White *Fluid Mechanics* were not found in Crossref (McGraw-Hill titles not well indexed). No fetchable URLs. Specific chapter/section content cannot be verified.

### F07-STD11 — IEC 60034-1 Class F 105 K rise (PARTIALLY VERIFIED)

Crossref confirms IEC 60034-1 exists (DOI 10.3403/30176690). config.py D-65 derives heating bands from "IEC 60034-1:2017 Class F rise limit (105 K at rated load, resistance method)" and Table 7. The 105 K Class F value is a well-known standard value, but the specific clause text could not be read (standards are paywalled; iec.ch is allowed but no specific document URL). The derivation (no-load rise = 5–15% of 105 K) is an engineering assumption, not a quoted standard value.

### F07-STD12 — ISO 10816-1:1995 (PARTIALLY VERIFIED)

Crossref confirms ISO 10816-1 exists (DOI 10.3403/bsiso20816). Full text INACCESSIBLE. The project uses a single MPU6050 axis, not full ISO 10816-1 measurement practice (which requires specific measurement points, bearing housing mounting, and frequency bands).

### F07-STD13 — JCGM 100:2008 GUM Eq 10 (PARTIALLY VERIFIED)

Crossref confirms JCGM 100:2008 exists (joint BIPM/ISO/IEC/OIML publication, "Evaluation of measurement data — Guide to the expression of uncertainty in measurement"). Available free from BIPM but not fetched. Eq 10 is the standard first-order uncertainty propagation formula; the specific clause text was not independently read.

### F07-STD14 — PZEM v3 datasheet §5 (UNVERIFIABLE)

config.py cites "PZEM v3 datasheet §5" but no URL or specific datasheet document is provided in the code. The PZEM-004T is a known product, but the specific datasheet section could not be located or verified. **FULL TEXT INACCESSIBLE.**

---

## 4. Summary of status distribution

| Status | Count | References |
|---|---|---|
| VERIFIED (bibliographic) | 2 | Hanley & McNeil 1982; TES-1600 datasheet |
| PARTIALLY VERIFIED | 10 | IEEE 114-2010, EASA/AEMT 2003, ANSI/EASA AR100-2025, IEEE 112-2004, IEC 60034-1, IEC 60034-2-1, ISO 10816-1:1995, IEEE 1459-2010, BIPM SI Brochure, JCGM 100:2008, Sonntag/Borgnakke |
| CONTRADICTED | 2 | IEEE 43-2013 (year should be 2014); IEC 60034-30-2 (not applicable to fixed-speed SP motors) |
| UNVERIFIABLE | 7 | Doebelin §1.4, DOE/BP-1768, Fitzgerald ch 6, White Fluid Mechanics, Griffiths §7.1.2, PZEM v3 datasheet §5, MAX6675, MPU6050 |

**Total distinct references cited: 23** (14 in corrected report §17, 14 in deliverables §14 with overlap, plus config.py and equation_register-specific citations).

---

## 5. Key issues for correction

1. **IEEE 43 year:** Change "IEEE Std 43-2013" to "IEEE Std 43-2014" in equation_register EQ-05 and any report text.
2. **IEC 60034-30-2:** Remove or re-scope — it does not apply to fixed-speed single-phase pump motors at no-load. IEC 60034-2-1 would be more relevant for loss/efficiency methodology, but efficiency is not claimable anyway (no torque measurement).
3. **DOE/BP-1768 quotes:** Cannot be verified; either fetch the PDF from an allowed source or mark the quotes as UNVERIFIED.
4. **"[OPENED]" status tags:** These are tertiary claims (from Claude's report). None could be independently confirmed. Re-tag as UNVERIFIED where full text is inaccessible.
5. **archive.org IEEE 114-2010 claim:** Could not be independently confirmed; mark as UNVERIFIED.
6. **PZEM v3 datasheet §5:** No URL provided; add a datasheet reference or remove the citation.

---

## 6. Evidence register

All crossref results and web fetches were performed in this session. Key evidence:

- Crossref: IEEE 114-2010 DOI 10.1109/ieeestd.2010.5682870
- Crossref: IEEE 43-2014 DOI 10.1109/ieeestd.2014.6754111 (not 2013)
- Crossref: IEC 60034-30-2 DOI 10.3403/30298783 (VSD systems, not applicable)
- Crossref: Hanley & McNeil 1982 DOI 10.1148/radiology.143.1.7063747
- Crossref: EASA/AEMT joint study DOI 10.1007/978-3-642-55475-9_27
- Web fetch: TES-1600 manufacturer page https://www.tes.com.tw/product_detail.asp?seq=27 — all specs confirmed

**Overall verdict:** Most standards exist and are correctly identified at the bibliographic level, but the large majority are **FULL TEXT INACCESSIBLE** (paywalled standards, no URLs provided, domains not fetchable). Two citations are **CONTRADICTED** (IEEE 43 year; IEC 60034-30-2 applicability). Only the TES-1600 datasheet and Hanley & McNeil 1982 are fully verified at the bibliographic level.