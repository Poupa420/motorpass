# MotorPass Rev E1.2 - final engineering numbers (Chapter 8, section 3.3)

Status of every number: **calculated or simulated, not tested. Nothing has been built.**
Geometry: `scripts/spec_final.py` revision E1.2 (hash in `engineering/spec_final.sha256`). Reproduce: `sh engineering/tools/run_all.sh`.
Sources: [J] `RESULTS_B1.json`, [P] `cad_B1/parts.json`, [C] `cad_*/clearance.json`, [S] `cad_*/COST_SUMMARY.json`, [H] hand calculation shown here.

## 1. Geometry and mass
| Item | Value | Source |
|---|---|---|
| Overall L x D x H, MP-B1 | 1591 x 737 x 1682 mm | [P] |
| Overall L x D x H, MP-E1 | 2163 x 737 x 1682 mm | cad_E1/parts.json |
| Motor foot level (bed height) | 850 mm | spec_final.py |
| Made parts + glazing mass, B1 / E1 | 285 / 323 kg (bought devices not included: no published mass) | [J] mass_B1, mass_E1 |
| Inertia base without motor | 122 kg (target 120-160) | [J] |
| Overlaps among made solids | 4 x 3.8 cm3: the two welded flats of each fail-safe C-hook; no other | [P] overlaps_cm3 |
| Base to fixed structure, lifting eyes removed | no pair closer than 15 mm | [C] |

## 2. Frame on its feet (CalculiX B32R beams, rigid welds, sheet panels not modelled)
| Quantity | Value | Target | Source |
|---|---|---|---|
| First frame mode, feet studs pinned at floor | 61.5 Hz (mesh 2/4/8: 63.1 / 62.0 / 61.5) | > 30 Hz | [J] frame_modes_Hz_on_feet_studs |
| First mode if leg ends were pinned without studs (optimistic bound) | 89.6 Hz | - | [J] |
| Largest deflection, four factored load cases | 0.094 mm (300 N push case) | <= 1 mm | [J] static_load_cases |
| Peak von Mises in the welded tubes, all cases | 7.6 MPa (converged: 7.5 / 7.6 / 7.6 for mesh 4/8/16, lean case) | <= 141 MPa | [H] from fea/*.dat, tube elements only |

**The raw model peak is not converged.** In the 1500 N lean case it reads 48.6 / 77.8 / 102 MPa at meshes 4/8/16. The location is the single
pinned node under the levelling-foot stud at the loaded front-left corner (x 465, y 65, z 0): a point-support singularity, so it must not be quoted as a stress.
Value to rely on, hand calculation at that stud (reactions from the same model, loads already x1.5): axial N = 3020 N, horizontal H = 20 N, lever 60 mm;
M16 stress area 157 mm2, core diameter 13.55 mm (Z = 244 mm3) (standard ISO 898-1 values from memory, not opened: UNSOURCED);
sigma = N/A + H*L/Z = 19.2 + 4.8 = **24 MPa**, limit 141 MPa. Foot-pad and thread strength not analysed.

## 3. Inertia base and isolation
| Quantity | Value | Target | Source |
|---|---|---|---|
| First bending mode (homogeneous concrete block 960 x 540 x 100; tray stiffness ignored) | 385 Hz | > 150 Hz | [J] base_bending_Hz |
| Buffers | 4 x D50x40, static 80 N/mm, 540 x 380 mm centres | - | spec_final.py |
| Six rigid-body modes, 45 kg motor, static stiffness | 4.2 - 9.4 Hz, vertical 6.8 Hz | vertical 7-8, others <= 12, none < 4 | [J] rigid_modes k80_x1.0 |
| Same, dynamic stiffness 1.5 x static | 5.2 - 11.6 Hz, vertical 8.3 Hz | same | [J] k80_x1.5 |
| Static deflection, 45 kg motor | 5.4 mm | 3.5-5.5 mm | [J] |

Residual misses (keep them in the report): vertical mode 6.8-8.3 Hz against 7-8; 60 kg motor lowest mode 3.99 Hz (< 4) and deflection 5.9 mm;
8 kg motor highest mode 12.5 Hz at 1.5 x stiffness (> 12) and deflection 4.3 mm. The horizontal stiffness was assumed to be half the axial value,
and no supplier publishes the buffer stiffness: **each buffer must be load-tested before it is accepted (80 N/mm, band 75-85).**

## 4. Tipping (rigid body, pivot on foot centres, made parts only, safety factor target 1.5)
| Case | Lowest SF at 300 N | Push giving SF 1.5 | Source |
|---|---|---|---|
| Complete station, hood closed, push at 1600 mm | 1.71 | 342 N | [J] tipping |
| Complete station, hood open, push at 1600 mm | 1.74 | 348 N | [J] |
| Frame + base without tower, hood open, 1250 mm | 1.65 | 330 N | [J] |
| Inertia base removed, no tower, hood open, 1250 mm | **0.57 (fails)** | **113 N** | [J] |
| Inertia base removed, no tower, hood closed, 1250 mm | **0.78 (fails)** | **156 N** | [J] |
| Tower tied, inertia base removed, hood open, 1600 mm | **0.91 (fails)** | **182 N** | [J] |
| Tower alone, not tied, 1600 mm | **0.19 (fails)** | **38 N** | [J] |

The station stands under its own weight in every case, including base removed.

## 5. Tower tie (hand bound) [J] tower_tie
Two bent flats 60 x 8 mm, one M10 each end. 300 N at 1600 mm, x1.5: 70-105 MPa bending (limit 141), bolt stress <= 19 MPa.
6 mm flat gave up to 188 MPa, so 8 mm is used. Not analysed: the 1.5 mm tower wall (needs a backing plate), rivet-nut pull-out in the 3 mm leg wall.

## 6. Bed
Clamp rail deflection 0.004 mm (60 kg motor) and 0.009 mm (1200 N set-down), target <= 0.05 mm; simply supported hand formula [J].

## 7. Operating limits (also on the GA drawing)
1. The tower must be tied to the frame before use; it is never left free-standing.
2. With the inertia base removed, push no more than 110 N (hood open, without tower).
3. Buffer stiffness is load-tested before purchase acceptance.
4. Lifting eyes are removed after installation.

## 8. Cost (priced lines only; this is NOT a total) [S], `SOURCES.csv` (price, URL, date per row)
| TRY, lines priced / lines | B1 | E1 |
|---|---|---|
| Raw steel | 15 007 (8/10) | 16 878 (8/11) |
| Sum of priced lines | 32 951 (17/36) | 34 822 (17/41) |
| Bought parts | 14 926 (4/9) | 14 926 (4/13) |
| Electrical | 3 018 (5/17) | 3 018 (5/17) |
| Owned items | 0 | 0 |
| Lines without a published price | 19 | 24 |

Published list prices, mixed VAT basis, one bought and one electrical line unconfirmed. Freight, KKTC import charges, VAT and labour hours: not established.
No delivered total can be stated.
Corrected 2026-12-24: two bought enclosures, filter grilles and M16/M25 glands left over from an earlier concept were removed; levelling feet 6 -> 10 (4 are on the tower); one polycarbonate sheet covers hood and splash shields (1.8 of 6.25 m2).

## 9. Not verified
Weld strength and fatigue; guard containment; electrical safety, earthing and IP rating; thermal behaviour; buffer and concrete properties; any measurement.

Known design gap: the gas-strut studs of the hood sit on the polycarbonate end sheets with no tube or plate behind them. Add a backing plate before any build. Some stills were rendered before the tower tie bracket was thickened from 6 to 8 mm; the CAD and the drawings are the reference.
