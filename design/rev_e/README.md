# MotorPass Rev E (previous design)

Replaced by [Rev F](../rev_f/README.md), which can load a motor and measure efficiency. [Why, and all versions](../README.md).

Design only: nothing here has been built, tested or certified. Renders are not photographs and the finite-element results are simulations.

- **MP-B1**: base station for uncoupled single-phase pump motors, 0.37 to 3.0 kW. 1591 x 737 x 1682 mm, about 285 kg of made parts.
- **MP-E1**: MP-B1 plus a removable water module, a provision for loaded pump tests. 2163 mm long, about 323 kg.

![MP-B1](renders/hero_b1.jpg)

| What | Where |
|---|---|
| Assemblies: FreeCAD, STEP; parts list and priced lines | [`engineering/cad_B1/`](engineering/cad_B1/), [`engineering/cad_E1/`](engineering/cad_E1/) |
| Drawing sets (PDF) | [`engineering/drawings/`](engineering/drawings/) |
| Requirements, results, open misses | [`REQUIREMENTS.md`](engineering/REQUIREMENTS.md), [`RESULTS_FOR_REPORT.md`](engineering/RESULTS_FOR_REPORT.md) |
| CalculiX input decks | [`engineering/fea/`](engineering/fea/) |
| Blender files | [`blender/`](blender/) |
| Renders: product, orthographic, exploded, section, sensors, electrical tower, maintenance | [`renders/`](renders/) |
| Six animations | [`videos/`](videos/) |
| Three concepts compared before choosing C | [`concepts/`](concepts/) |

All geometry comes from one file, `scripts/spec_final.py`. Rebuild with `sh engineering/tools/run_all.sh` (FreeCAD, CalculiX, Python with NumPy and Matplotlib) and `sh scripts/render_final.sh` (Blender 5.2).

Costs are published list prices for 17 of 36 lines (MP-B1) and 17 of 41 (MP-E1), read on 24 December 2026. They are not a total.
