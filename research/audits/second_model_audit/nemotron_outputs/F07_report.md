# F07 Report — Source and Standard Verification

## Summary

Four reference sets were audited: corrected research report §17 (14 refs), FINAL_DELIVERABLES report §14 (14 refs), app/config.py source strings, and equation_register.py sources. 23 distinct references were identified.

**Verification results:**
- VERIFIED (bibliographic): 2 — Hanley & McNeil 1982 (DOI 10.1148/radiology.143.1.7063747); TES-1600 manufacturer datasheet (fetched from tes.com.tw, all specs confirmed)
- PARTIALLY VERIFIED: 10 — standards exist per Crossref but full text INACCESSIBLE (paywalled, no URL, domain not fetchable)
- CONTRADICTED: 2 — IEEE 43-2013 (actual edition 2014, DOI 10.1109/ieeestd.2014.6754111); IEC 60034-30-2 (covers VSD-driven systems, not fixed-speed single-phase pump motors)
- UNVERIFIABLE: 7 — Doebelin §1.4, DOE/BP-1768 (quotes cannot be confirmed), Fitzgerald ch 6, White Fluid Mechanics, Griffiths §7.1.2, PZEM v3 datasheet §5 (no URL), MAX6675, MPU6050

## Key issues

1. **IEEE 43 year error:** equation_register EQ-05 cites "IEEE Std 43-2013" but Crossref shows the current edition is 2014.
2. **IEC 60034-30-2 misapplied:** covers variable-speed drive systems, not fixed-speed single-phase pump motors at no-load.
3. **"[OPENED]" tags unverified:** The report's claim that standards were opened/read cannot be independently confirmed; full texts are inaccessible.
4. **DOE/BP-1768 quotes unverifiable:** p2infohouse.org not in allowed fetch domains; not in Crossref.
5. **archive.org IEEE 114-2010 claim:** not independently confirmable.

## Detailed findings

See `FULL_INDEPENDENT_ENGINEERING_AUDIT/07_source_standard_verification.md` for the full master reference register and per-reference findings F07-STD01 through F07-STD14.

## Evidence

All crossref lookups and web fetches performed in this session. Key identifiers:
- IEEE 114-2010: DOI 10.1109/ieeestd.2010.5682870
- IEEE 43-2014: DOI 10.1109/ieeestd.2014.6754111
- IEC 60034-30-2: DOI 10.3403/30298783
- Hanley & McNeil 1982: DOI 10.1148/radiology.143.1.7063747
- EASA/AEMT joint study: DOI 10.1007/978-3-642-55475-9_27
- TES-1600: https://www.tes.com.tw/product_detail.asp?seq=27 (fetched, specs confirmed)