---
title: "After the final workshop day: what to do with the data"
---

# After the day (evening of 13 Dec, at home)

Every step reads the raw data and never changes it.

## 1. Link each new test to its motor card (10 min, no rig needed)

Do this for each new `13122026#N` folder:

1. Run `cd tpqi_bench`, then `./tpqi.sh`, then press **6** (MotorPass Workshop, real data).
2. Click **⌨ Type motor ID** and type the card ID (#1 `TPQI-HQ7B8-XEVDK-7`, #2 `TPQI-0CBNE-8HN24-E`, #3 `TPQI-X3WZE-849CN-Q`). Click **Open motor**.
3. Click **▶ Test this motor**. The instrument lines are red because the rig is unplugged; that is expected. Click **Continue**.
4. Click **Use a test that is already recorded** and choose the `13122026#N` folder.
   - **Do NOT** press *Standard test* (it opens the rig program).
5. The screens that follow are:
   - **Results:** the tiles.
   - **Compare:** the **first real CONSISTENT / CHANGED / NOT COMPARABLE verdict** for this motor.
   - **Report:** click *Make the PDF report*.
   - **Done:** click *Copy card to USB*.

**Check:** on the Compare screen, every "NOT COMPARABLE" line says *why* (voltage, station, mounting). Write the reasons down; they belong in the report.

## 2. Back up and verify (5 min)

- The USB copy made at the shop is backup #1. Copy `Desktop/TPQI_Data` again to a second place, such as cloud storage or another disk.

## 3. What Claude can do next from the new data (no rig needed)

Ask in the next session:

> "Analyse the 13 Dec retests: between-day repeatability, V–I curves for #2 and #3, the meter phase check, the hardware cut-off result, the topology answers. Update the corrected report and the MotorPass cards, and put the measured dimensions into the rev C station drawings."

That work:

- re-runs `FINAL_VERIFICATION_AND_DESIGN/tools/independent_verify.py` and `sensor_study.py` on both days;
- extends `tpqi_reports` to a two-day fleet report (the fleet command is written for 24 Oct only; per-motor reports already work for any day);
- adds a §9.6 "between-day repeatability" and the phase-check / cut-off results to `TPQI_Corrected_Report`;
- enters the measured A / B / H and the shop dimensions into `PARAMS` in `REV_C_INDUSTRIAL_2026-12-07/tools/build_rev_c.py`, rebuilds the CAD, drawings and cost list, and clears the [W] marks.
