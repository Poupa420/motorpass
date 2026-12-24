# Source-verification register (2 December 2026)

Each reference in the 2 Dec final report was checked on six points:
1. Does it exist?
2. Is the identifier (edition, year, publisher) right?
3. Is it current?
4. Was it opened in this project?
5. Does it support the specific statement attached to it?
6. Is it appropriate to the measurement?

Existence and edition were checked today by web search. Content claims marked "earlier session" were read on 18–19 Nov 2026 and **not re-opened today**.

| # | Reference as cited | Exists / ID correct | Current? | Supports the statement? | Appropriate? | Action |
|---|---|---|---|---|---|---|
| 1 | ANSI/EASA AR100-2025, *Recommended Practice for the Repair of Rotating Electrical Apparatus* | Yes (EASA) | Current | IR acceptance via IEEE 43; "rewind preserves characteristics": yes (opened in an earlier session) | Yes | Keep |
| 2 | EASA/AEMT (2003), *The Effect of Repair/Rewinding on Motor Efficiency* | Yes. The full title adds "EASA/AEMT Rewind Study and Good Practice Guide". Copies hosted by IECEx and ACEEE. | Reaffirmed by EASA's 2019 IE3 study | Supports "good practice preserves efficiency (±0.2 %)". **It tested larger three-phase motors**, not small single-phase pump motors. | **Indirect only** | Keep; add "three-phase, larger motors; transfer to small single-phase motors is not established" |
| 3 | IEEE Std 114-2010, single-phase induction motor test procedure (§5.1.5.1.1, §7.3.3, §7.4) | Yes | Status not re-checked today | Copper correction and no-load V² method: yes (opened 18 Nov, archive.org public-resource copy) | Yes (single-phase) | Keep |
| 4 | IEEE Std 112-2004 (Table 1, specified temperatures) | Yes | **Superseded by IEEE 112-2017** (approved 2017-12-06, published 2018-02-14) | Table 1 values used by analogy for single-phase | Polyphase standard applied by analogy | **Correct the citation** to "IEEE 112-2004 (superseded by 112-2017; values not re-checked against 2017)" |
| 5 | IEC 60034-1, class F limits (via Nidec/Leroy-Somer TN11) | Yes (current edition 2022, referenced by national adoptions) | — | Class temperature: SECONDARY. The 15 % rewind tolerance attributed to IEC/NEMA via EASA: **SECONDARY, not verified today** | Yes | Keep SECONDARY; state the 15 % origin as "IEC 60034-1 efficiency tolerance −15 %(1−η) for ≤ 150 kW, as quoted secondarily" |
| 6 | IEEE Std 43-2013, insulation resistance | Yes | **Inactive-Reserved since 2024-03-21**; revision PAR active | 5 MΩ minimum for random-wound windings below 1 kV: SECONDARY via AR100 | Scope excludes fractional-hp machines; ours are 0.74–1.5 kW, so OK. **Test voltage:** the project used 1000 V (fixed megger) on 230 V windings. The recommended test voltage for windings < 1000 V is **not verified today** (from memory: 500 V). | Note the inactive status. Flag that 1000 V may exceed the recommended value for 230 V windings. IR at 1000 V would be the same or lower, so the PASS stands. |
| 7 | JCGM 100:2008 (GUM) | Yes | Current | Uncertainty propagation: yes | Yes | Keep |
| 8 | JCGM 101:2008 (GUM Suppl. 1) | Yes | Current | Monte Carlo: SECONDARY | Yes | Keep |
| 9 | Innovators Guru, PZEM-004T V3.0 manual | Third-party-hosted copies exist; no official manufacturer page found | — | Verified today from hosted copies: **80–260 V range, P ±0.5 %, PF ±1 % with 0.01 resolution**, 0.4 W starting power. The report's "±0.5 % on P and I" is right for P. **PF accuracy is ±1 %**, which the report omitted. | Accuracy at low PF is **not specified** | Correct the PF accuracy; state "PF at which accuracy applies is not specified" |
| 10 | Fitzgerald, Kingsley, Umans, *Electric Machinery*, single-phase chapter | Yes (McGraw-Hill, several editions) | Edition not stated | Double-revolving-field theory: yes (standard content) | Yes | **Add the edition**, or keep SECONDARY |
| 11 | C. G. Veinott, *Theory and Design of Small Induction Motors*, McGraw-Hill, 1959 | Yes | Out of print | Backward-field loss at no load: SECONDARY | Yes | Keep SECONDARY |
| 12 | KIB-TEK tariff PDF (1 June 2026), 12.092 TL/kWh, 251–500 kWh band | Opened 18 Nov 2026 | Tariffs change | Yes | Only meaningful for in-service losses, which were **not measured** | **Remove from the headline results.** Energy figures are withdrawn (claims audit #7). |
| 13 | Maxim/ADI MAX6675 datasheet | Yes (analog.com) | Current | Verified today: **0.25 °C resolution; cold-junction compensation error ±3 °C; 8 LSB conversion error**. The report used the resolution as if it were accuracy (bundle C criterion). | Yes | Correct: resolution ≠ accuracy |
| 14 | ISO 20816-1:2016 (context only) | Yes | Current | Report correctly states it is **not applicable** at 100 Hz sampling. **Code cites it as the source of the installation ratio (EQ-13), which it does not define.** | — | Correct EQ-13's source to "project metric, unsourced" |
| — | Code-only references: Randall 2011 (Wiley); DeCarlo 1997 *Psych. Methods* 2(3):292–307; Kendall 1938 *Biometrika* 30:81–93; Oppenheim & Schafer 3rd ed.; Duda, Hart & Stork 2nd ed.; Bergman et al. | All are real standard texts or papers | — | Each supports a textbook definition only (kurtosis, Kendall τ, DFT, naive Bayes, conduction) | Yes | Keep |

**Citations added in the corrected report** (all existing texts, each tied to one statement):
- IEEE Std 112-2017 (supersedes 112-2004).
- The PZEM-004T manual's PF accuracy line.
- The MAX6675 datasheet's cold-junction error.

**No new paper is cited.** A search for a published study directly comparable to this bench (low-cost, single-phase, workshop, uncoupled) was not done exhaustively. The report says so instead of citing a loosely related paper.
