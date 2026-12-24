"""Rev E B1 verification. SIMULATION, NOT VALIDATION. python3 phase2.py  (run from tools/, needs ../cad_B1, ../cad_E1)."""
import json
import math
import sys

import fea

sys.dont_write_bytecode = True
g = 9.81
M = {v: json.load(open(f"../cad_{v}/parts.json"))["parts"] for v in ("B1", "E1")}
parts, _ = fea.load_spec("../../scripts/spec_final.py", "B1")
import spec_final as SF  # noqa: E402  (on sys.path after load_spec)

CX, CY = SF.CX, SF.CY
R = {"note": "SIMULATION / hand calculation. Nothing built or tested. Bought devices have no published mass and are left out."}


def body(sel, extra=()):
    """mass kg, CG mm, inertia kg m2 about CG. extra: (kg, cg, (Ix,Iy,Iz) kg mm2)."""
    # bought items are drawn as solid blocks: their modelled mass is meaningless, only made parts and glazing sheet count
    items = [(p["kg"], p["cg"], [x * p["kg"] for x in p["i_per_kg"]]) for p in sel
             if p["kg"] and (p["make"] == "made" or p["mat"].startswith("glazing"))] + list(extra)
    m = sum(i[0] for i in items)
    cg = [sum(i[0] * i[1][k] for i in items) / m for k in range(3)]
    I = [sum(i[2][k] + i[0] * sum((i[1][j] - cg[j]) ** 2 for j in range(3) if j != k) for i in items) / 1e6 for k in range(3)]
    return m, cg, I


def show(sel, **kw):
    m, cg, _ = body(sel)
    return dict(kg=round(m, 1), cg_mm=[round(c) for c in cg], **kw)


# ---- mass and CG (made parts; glazing panels bought but with a density)
for v in ("B1", "E1"):
    st = [p for p in M[v] if p["make"] != "ref"]
    R[f"mass_{v}"] = dict(total_with_density=show(st), **{grp: show([p for p in st if p["group"] == grp])
                          for grp in sorted({p["group"] for p in st if p["kg"] and (p["make"] == "made" or p["mat"].startswith("glazing"))})})

# ---- moving body on four buffers
moving = [p for p in M["B1"] if p["group"] in ("ibase", "clamp") and p["make"] != "ref"]
mounts_at = [(CX + dx, CY + dy, 694) for dx in (-SF.MOUNT_DX, SF.MOUNT_DX) for dy in (-SF.MOUNT_DY, SF.MOUNT_DY)]
R["rigid_modes"] = {}
for motor in (8, 45, 60):
    zc, r, ln = SF.BED + 96, 110.0, 300.0
    m, cg, I = body(moving, [(motor, (CX, CY, zc), (motor * r * r / 2, motor * (3 * r * r + ln * ln) / 12, motor * (3 * r * r + ln * ln) / 12))])
    row = dict(moving_kg=round(m, 1), cg_mm=[round(c) for c in cg], inertia_kgm2=[round(x, 2) for x in I], cases={})
    for kv in (75, 80, 85):   # design 80 N/mm; 75-85 = proposed load-test acceptance band
        for dyn in (1.0, 1.5):
            row["cases"][f"k{kv}_x{dyn}"] = fea.rigid_modes(m, I, cg, [(p, kv * dyn / 2, kv * dyn / 2, kv * dyn) for p in mounts_at])
    row["static_deflection_mm_k75_80_85"] = [round(m * g / (4 * k), 2) for k in (75, 80, 85)]
    R["rigid_modes"][f"motor_{motor}kg"] = row

# ---- inertia base first bending (homogeneous concrete block, tray steel stiffness ignored)
mb = body([p for p in moving if p["group"] == "ibase"])[0]
rho = mb / 1000 / (960 * 540 * 100)
R["base_bending_Hz"] = {"x".join(map(str, n)): round(fea.block_modes(f"../fea/base_{n[0]}", (960, 540, 100), n, rho=rho, nmodes=4)[0], 1)
                        for n in ((8, 5, 1), (16, 10, 2), (24, 14, 2))}

# ---- clamp rail deflection (hand: simply supported on seat rails 240 apart, two loads 50 from supports)
def rail_defl(total_on_rail):
    F, a, L, I = total_on_rail / 2, 50.0, 240.0, (60 - 11) * 24 ** 3 / 12
    return round(F * a * (3 * L * L - 4 * a * a) / (24 * 210000 * I), 4)


R["clamp_rail_deflection_mm"] = dict(motor_60kg=rail_defl(60 * g / 2), set_down_1200N=rail_defl(1200 / 2))

# ---- frame
mem, names = fea.frame_members([p for p in parts if p["group"] == "frame"]), []
for p in parts:
    if p["group"] == "frame" and p.get("area"):
        us, vs = [q[0] for q in p["pts"]], [q[1] for q in p["pts"]]
        w = (p["a"] + p["b"]) / 2
        rising = (min(us), min(vs)) in p["pts"]
        ends = [(min(us), min(vs) if rising else max(vs)), (max(us), max(vs) if rising else min(vs))]
        e = [(w, u, v) if p["plane"] == "yz" else (u, w, v) for u, v in ends]
        mem.append((e[0], e[1], 30, 30, 2, (1, 0, 0) if p["plane"] == "yz" else (0, 1, 0)))
for x in (465, 990, 1515):
    for y in (65, 685):
        mem.append(((x, y, 806 if x != 990 else 806), (x, y, 836), 50, 50, 3, (0, 1, 0)))
studs = [((x, y, 0), (x, y, 60), 14, 14, 0, (0, 1, 0)) for x in (465, 990, 1515) for y in (65, 685)]

kg = lambda sel: sum(p["kg"] or 0 for p in sel if p["make"] == "made" or p["mat"].startswith("glazing"))  # noqa: E731
hood_kg = kg([p for p in M["B1"] if p["group"] == "hood"])
deck_kg = kg([p for p in M["B1"] if p["group"] == "frame" and p["name"].startswith("deck")])
shelf_kg = kg([p for p in M["B1"] if p["name"].startswith(("lower shelf", "shelf front"))])
other_kg = kg([p for p in M["B1"] if p["group"] == "frame" and p["make"] == "made"]) - deck_kg - shelf_kg - 66.0
top = [(x, y, 821) for x in (600, 990, 1380) for y in (65, 685)]
low = [(x, y, 180) for x in (600, 990, 1380) for y in (65, 685)]
masses = [(hood_kg + deck_kg + max(other_kg, 0), top), (shelf_kg + 5.0, low)]    # 5 kg: instruments on the shelf (assumed)
R["frame_lumped_kg"] = dict(on_top_surround=round(hood_kg + deck_kg + max(other_kg, 0), 1), on_shelf=round(shelf_kg + 5, 1))
full, pins = mem + studs, [s[0] for s in studs]
R["frame_modes_Hz_on_feet_studs"] = {n: fea.beam_run(f"../fea/frame_stud_n{n}", full, masses=masses, pins=pins, nseg=n, nmodes=8)[:6] for n in (2, 4, 8)}
pins_leg = [(x, y, 60) for x in (465, 990, 1515) for y in (65, 685)]
R["frame_modes_Hz_legs_pinned_no_studs"] = fea.beam_run("../fea/frame_legpin", mem, masses=masses, pins=pins_leg, nseg=4, nmodes=8)[:6]

buf = [(CX + dx, CY + dy, 648) for dx in (-SF.MOUNT_DX, SF.MOUNT_DX) for dy in (-SF.MOUNT_DY, SF.MOUNT_DY)]
m_mov = body(moving)[0]
R["static_load_cases_factor_1.5"] = {}
cases = {"LC1_base_plus_60kg_motor": [(p, 3, -(m_mov + 60) * g / 4) for p in buf],
         "LC2_set_down_1200N_front_buffers": [(p, 3, -m_mov * g / 4 - (600 if p[1] < CY else 0)) for p in buf],
         "LC3_LC1_plus_lean_1500N_front_corner": [(p, 3, -(m_mov + 60) * g / 4) for p in buf] + [((465, 65, 836), 3, -1500)],
         "LC4_LC1_plus_push_300N_front_top": [(p, 3, -(m_mov + 60) * g / 4) for p in buf] + [((990, 65, 821), 2, 300)]}
for name, loads in cases.items():
    R["static_load_cases_factor_1.5"][name] = {n: fea.beam_run(f"../fea/{name}_n{n}", full, masses=masses, pins=pins, loads=loads, nseg=n)
                                               for n in (4, 8, 16)}


# ---- tipping (pivot on foot centres; F horizontal at height h)
def opened(p):
    if p["group"] != "hood":
        return p
    y, z = SF.rot(p["cg"][1], p["cg"][2], SF.HOOD_OPEN)
    return dict(p, cg=[p["cg"][0], y, z])


def tip(sel, xs, ys, F=300.0, h=1600.0):
    m, cg, _ = body(sel)
    arms = {"push_to_rear": ys[1] - cg[1], "push_to_front": cg[1] - ys[0], "push_to_right": xs[1] - cg[0], "push_to_left": cg[0] - xs[0]}
    sf = {k: round(m * g * a / (F * h), 2) for k, a in arms.items()}
    return dict(kg=round(m, 1), cg_mm=[round(c) for c in cg], force_N=F, height_mm=h, safety_factor=sf,
                tipping_force_N=int(F * min(sf.values())), safe_force_N_at_SF_1p5=int(F * min(sf.values()) / 1.5))


st = [p for p in M["B1"] if p["make"] != "ref" and p["kg"]]
tower = [p for p in st if p["group"] in ("tower", "door", "elec")]
frame_only = [p for p in st if p["group"] in ("frame", "hood")]
base_on = [p for p in st if p["group"] not in ("tower", "door", "elec")]
FX, FY = (465, 1515), (65, 685)
R["tipping"] = {"tower_alone_300N_at_1600": tip(tower, (20, 400), (110, 610)),
                "station_tied_hood_closed_300N_at_1600": tip(st, (20, 1515), FY),
                "station_tied_hood_open_300N_at_1600": tip([opened(p) for p in st], (20, 1515), FY),
                "bench_without_tower_hood_open_300N_at_1250": tip([opened(p) for p in base_on], FX, FY, h=1250),
                "frame_hood_only_base_removed_hood_open_300N_at_1250": tip([opened(p) for p in frame_only], FX, FY, h=1250),
                "frame_hood_only_base_removed_hood_closed_300N_at_1250": tip(frame_only, FX, FY, h=1250),
                "tied_station_base_removed_hood_open_300N_at_1600": tip([opened(p) for p in st if p["group"] not in ("ibase", "clamp", "lifting")], (20, 1515), FY),
                "station_self_stability_hood_open_cg": show([opened(p) for p in base_on])}
# ---- tower tie bracket (hand bound): bent flat, 60 high x t, 2 x M10; push 300 N at 1600; lever 60 mm in plan between bolt and bend
mt, cgt, _ = body(tower)
tie = {}
for label, M_Nm, share in (("one_tie_takes_all_no_self_weight", 480.0, 1 / 0.64), ("two_ties_no_self_weight", 480.0, 0.64 / (0.64 ** 2 + 0.3 ** 2)),
                           ("two_ties_with_tower_self_weight", 480.0 - mt * g * (cgt[1] - 110) / 1000, 0.64 / (0.64 ** 2 + 0.3 ** 2))):
    F = 1.5 * M_Nm * share
    tie[label] = dict(top_tie_force_N_factored=round(F), bolt_stress_MPa=round(F / 58, 1),
                      bracket_bending_MPa={f"t{t}": round(F * 60 / (60 * t * t / 6)) for t in (6, 8)})
R["tower_tie"] = dict(limit_MPa=141, note="cantilever bound, both load directions; tower sheet 1.5 mm and leg wall pull-out not analysed", cases=tie)
json.dump(R, open("../RESULTS_B1.json", "w"), indent=1)
print(json.dumps(R, separators=(",", ":")))
