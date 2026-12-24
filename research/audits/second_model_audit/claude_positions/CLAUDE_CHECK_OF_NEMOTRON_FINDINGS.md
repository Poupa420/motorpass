# Claude's check of Nemotron findings (evidence decides)

| Finding | Nemotron verdict | Claude check | Evidence | Status |
|---|---|---|---|---|
| N09-F01 variac rating / isolation | SAFETY-NO-GO | **Agree that the rating is undocumented; disagree with NO-GO as the classification** (owner, 12 Dec): the variac is not shown to be unsafe. It is VERIFY FIRST, then GO within the documented limits | `Capstone_Shopping_List.html` "≥ 2 A" is the only rating on record; nameplates 10 / 10 / 4.6 A; the 24 Oct no-load currents are 8.9 / 8.6 / 1.9 A | PARTLY CONFIRMED: undocumented rating confirmed; reclassified VERIFY FIRST → GO (run sheet v2 step 0) |
| N09-F02 clamp meter / insulation tester unspecified | major | **Agree** | Equipment records give no clamp model; the tester voltage records conflict | CONFIRMED (v2 step 0) |
| N09-F03 kettle test scope | major | **Agree** | `app/safety_trip.py`: resistive load, software path only | CONFIRMED (v2 task 2) |
| N09-F04 sweep has no ceilings | major | **Partly agree** | The software already enforces a ceiling of min(mains, V_rated), trips on V > ceiling, a current jump or rise, and I > I_N (`app/ui/noload_sweep_wizard.py` lines 1-14, `app/safety_trip.py`). The *sheet* did not state them | PARTLY CONFIRMED: ceilings now written in v2 step 0 |
| N09-F05 supervisor / isolation / emergency not named | major | **Agree** | v1/v2 named no person, isolation point or phone | CONFIRMED: added to v2 step 0 |
| N09-F06 shelf motor presented as a comparison | minor, disputed | **Disagree** | v1 line 77 says "a new card … more V–I curves", and the MUST section says it does **not** give a between-day comparison | REJECTED (misreading) |

**Nemotron process errors to watch:**
- The task table in `09_final_day_review.md` §1 lists tasks that v1 does not contain, such as "repeat standard test on #1 (repeatability)", "record nameplates 20 min" and "90 min block". It paraphrased instead of quoting.
- It audited v1, which is marked SUPERSEDED, not v2.
