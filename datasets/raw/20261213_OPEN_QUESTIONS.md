# Shop day 13 Dec 2026 — open questions (answer at home)

Decided at the shop (operator, 2026-12-13):
- Topology entered TODAY is correct for every motor (#1 cap_start_cap_run, #2 split_phase, #3 PSC, #4 PSC).
  So the 24 Oct topology for #2 (cap_start) and #3 (cap_start) was the wrong entry.
- Variac sweep done on #4 only. #1–#3: sweep SKIPPED by choice (retests; headline loss bound comes from the mains runs).
- Probe positions today: Housing 1 = terminal/cable exit, Housing 2 = shaft end, Housing 3 = fan exit (D-246, remap later).
- Phone dB values entered are the MAXIMUM, not the average (D-246).

To answer at home:
1. #2 rated power: today 1.1 kW, 24 Oct 1.5 kW. Which is on the nameplate? (photo)
2. #2 run-cap nameplate: today 45 µF, 24 Oct 50 µF. Which is right?
3. #2 is split_phase but a 45 µF capacitor was measured. What capacitor is it (start cap)? Should the run-cap fields be empty?
4. Background (motor OFF) phone dB minimum at the shop, for the street-noise correction.
5. Kettle cut-off test was NOT done today; write it on sheet A.
6. Housing 3 NaN / loose SPI wire and the probe swap; write it on sheet A.
7. #3 run cap 12.9 µF vs 20 µF nameplate (-35 %, was 13.7 µF on 24 Oct). Told the shop?
8. #4 cycling BORDERLINE (PF drift 14 %). Anything seen during the run?
9. NO USB (operator decision): data stays on this computer; Claude makes a second local copy after #4. Photograph all paper sheets.
10. #4 sweep ceiling = mains 236 V (multimeter, 2026-12-13).

## Update 2026-12-18 (D-250)
RESOLVED: probe swap (handled in code), sound readings (AVG used), supervisor, variac/clamp/megger recorded, #4 = the 'LD#3UB 7:05 PM' recording, coast-down done.
STILL OPEN: Q1/Q2/Q3 (#2 kW, run-cap nameplate, which capacitor on a split-phase), Q4 motor-off background dB (none recorded → no subtraction), Q7 told the shop about #3's capacitor?

## 2026-12-20 update (D-252)
- Q1/Q2 (#2 kW and cap nameplate): still UNRESOLVED from the records — handled by UNKNOWN-RATING mode (rank same at 1.1 and 1.5). Resolve from the nameplate photo in Google Photos.
- Q4 background dB: ANSWERED (phone MIN, recording started before switch-on) — D-251.
- Sweep skip #1–#3: RECORDED in skips.json.
- STILL OPEN: Q3 (which capacitor on the split-phase #2), Q7 (shop told about #3's −35 % capacitor?), PZEM phase check at low PF (existing equipment: motor run capacitor alone, D-222).
