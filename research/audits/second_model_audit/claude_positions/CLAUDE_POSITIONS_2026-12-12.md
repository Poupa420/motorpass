# Claude's positions, 12 Dec 2026 (for Nemotron to challenge in phase 2)

Written before any Nemotron session ran, because tomorrow's safety decisions cannot wait. Each line gives the evidence I checked. **None of this is independent: Nemotron must re-check it.**

## A. The 11 questions on the MotorPass PDF reports

**Q1. Page 3 "Data inventory and quality" is blank. CONFIRMED DEFECT.**
- `tpqi_reports/pdf.py:258-263` prints the heading. It adds the table only `if inventory_rows:`, then a page break.
- `motor_report()` passes `None` (`tpqi_reports/__init__.py`), so every per-motor report has a page with only a heading.
- Only the fleet report fills it.
- **Fix:** give each motor report its own inventory rows (the files used, rows, gaps, invalid rows), or remove the section.

**Q2. Figure numbers skip. CONFIRMED (presentation).**
- `figures.for_motor()` returns a subset of the fleet set but keeps the fleet numbering.
- **Fix:** renumber per report.

**Q3. Do the ± values express measurement uncertainty? NO. CONFIRMED.**
- `analysis.py:267-270`: `u = SD between runs (same day only)`. For single readings, `u = meter resolution` (`:282`).
- That is run-to-run repeatability, not uncertainty.
- Missing: the meter accuracy (PZEM class), the CT-gain uncertainty, the clamp meter's unknown class, and the phase error.
- **Fix:** relabel as "run-to-run SD (same day)" and add a separate Type B budget, or state that it is absent.

**Q4. Does the current calibration validate active power? ONLY PARTLY.**
- The kettle and clamp calibration fixes the **current gain at PF ≈ 1**. Because P = V·I·PF, the same gain scales P, so P is consistent at PF ≈ 1.
- At the motors' PF of 0.2–0.5, P is dominated by the meter's **phase** error. That was never measured (the phase check is still pending).
- So P at no load is **not validated**.

**Q5. PF resolution. CONFIRMED CONCERN.**
- The PZEM reports PF in steps of 0.01. At PF 0.20 that is ±0.005, i.e. **±2.5 % of reading** from resolution alone, before the accuracy class.
- The reports do not show this.

**Q6. 2000 MΩ. CONFIRMED.**
- The tester's top range is 2 GΩ (equipment records). `pi_test.py:141-146` already bands it as `OVER_RANGE`.
- The cards and reports print "2000 MΩ · PASS".
- **Fix:** print "≥ 2000 MΩ (over-range)".

**Q7. Folded 100 Hz. OPEN, a real challenge.**
- The firmware sets the MPU6050 digital low-pass filter to **44 Hz bandwidth** (`tpqi_rig.ino:86, 318`).
- A 100 Hz force is therefore **attenuated before sampling**, then aliased by the ~99 Hz stream.
- The "44–79 % magnetic share" is a share of the *filtered* signal. It is not the share of the real vibration, and its magnitude depends on the filter's response at 100 Hz, which has not been quantified.
- The interpretation "a 100 Hz component is present" is plausible. A **percentage of the vibration energy is not supportable** without the filter correction.
- **Nemotron:** check the timestamps, the alias frequency and the filter attenuation.

**Q8. n = 4.94. Interpretation only.**
- From 5 voltage levels on one motor, it is an **observed strongly nonlinear V–I relationship** (power law, ±0.1 = SE of the slope).
- "Saturation" is the physically expected interpretation. It is not a measured B–H result.
- **Fix:** wording "consistent with core saturation".

**Q9. 1000 V DC insulation test on 230 V motors. QUESTIONABLE.**
- The project's own notes cite IEEE 43 §5.1 as 500 V DC for < 1000 V windings. SECONDARY: the standard was not opened.
- Records conflict: one says "fixed at 1000 V", another "250 / 500 / 1000 V selectable".
- The software's megger step only asks for numbers. **It never tells the operator to disconnect the motor from the rig.**
- **Tomorrow:** check the tester's selector and use 500 V if available. Motor unplugged from the rig, winding-to-frame, capacitor discharged afterwards.

**Q10. ±3 V comparison gate. An internal choice, labelled `UNSOURCED` in the code (`analysis.py:29`).**
- It is defensible only as an engineering choice: about 1.3 % of 230 V.
- For motor #1 (I ∝ V^4.9), 3 V is about 6 % in current, so the gate is loose for that motor.

**Q11. Traceability. Mostly YES for numbers, NO for uncertainty.**
- Each PDF lists the SHA-256 of its raw files, and features are computed from the raw streams.
- But the ± values do not carry the meter or calibration uncertainty (Q3).
- The "magnetic share" depends on an unquantified filter (Q7).

## B. Corrections to MY OWN run sheet of 12 Dec (v1), now fixed in `FINAL_DAY_2026-12-13/01_RUN_SHEET_v2.md`

1. **Variac: verify the rating plate, then GO** (corrected 12 Dec at the owner's instruction: the variac is not known to be faulty; its rating is simply undocumented. GO for a motor when its rated output current suits that motor and the installation checks pass, under supervision).
   - v1 told you to feed every motor through it.
   - The only recorded rating is the shopping-list requirement "≥ 2 A". Motors #1 and #2 draw 8.6–8.9 A at no load, and several times that at start.
   - A variac is an autotransformer: **no galvanic isolation**, and its output can exceed mains.
2. **Insulation test:** confirm make, model and voltage settings; motor disconnected from the rig; supervisor; capacitor discharge method defined.
3. **Kettle test** validates only this path: software over-current detection → `M0` command → SSR opens, with a resistive load.
   - It does **not** validate: an SSR failing short (SSRs typically fail closed), motor inrush or inductive behaviour, the temperature trip, the sweep trips, or the response time with a motor.
4. **CT calibration** with kettle and clamp validates the current gain at PF ≈ 1 against a clamp meter of **unknown model and class**. Read the model off the meter tomorrow.
5. **Capacitor discharge:** v1 said "discharge" without a method. A defined method (bleed resistor or the supervisor's method) is required, or the step is NO-GO.
