"""FreeCAD build of Rev F from spec.py.   freecadcmd build.py
Writes MotorPass_revF.FCStd, STEP (assembly, made parts, one per plate), parts.json, views.json, dxf/*.dxf."""
import json
import math
import os
import sys

import FreeCAD as App
import Part
import TechDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import spec as S  # noqa: E402

V, RHO = App.Vector, 7.85e-6
doc = App.newDocument("MotorPass_revF")
ITEMS = []          # (no, name, group, make, shape)


def add(no, name, group, make, shape, color=(0.7, 0.7, 0.72)):
    ITEMS.append((no, name, group, make, shape, color))


def wire_of(outline):
    if isinstance(outline, (int, float)):
        return Part.Wire(Part.Circle(V(0, 0, 0), V(0, 0, 1), outline).toShape())
    return Part.makePolygon([V(*p, 0) for p in outline] + [V(*outline[0], 0)])


def flat(p):
    """2D plate extruded to +Z."""
    s = Part.Face(wire_of(p["outline"])).extrude(V(0, 0, p["t"]))
    for c in p["cuts"]:
        if c[0] == "hole":
            tool = Part.makeCylinder(c[3] / 2, p["t"] + 2, V(c[1], c[2], -1))
        else:
            _, x, y, w, ln, ang = c
            h = (ln - w) / 2
            tool = Part.makeBox(2 * h, w, p["t"] + 2, V(-h, -w / 2, -1))
            for sgn in (-1, 1):
                tool = tool.fuse(Part.makeCylinder(w / 2, p["t"] + 2, V(sgn * h, 0, -1)))
            tool.rotate(V(0, 0, 0), V(0, 0, 1), ang)
            tool.translate(V(x, y, 0))
        s = s.cut(tool)
    return s


def placed(s, where):
    pl, off, du, dv = where
    s = s.copy()
    if pl == "yz":          # (u, v, w) -> (Y, Z, X)
        s.transformShape(App.Matrix(0, 0, 1, off, 1, 0, 0, du, 0, 1, 0, dv, 0, 0, 0, 1))
    elif pl == "xy":
        s.translate(V(du, dv, off))
    elif pl == "xy_flip":   # turned 180 degrees about Z
        s.rotate(V(0, 0, 0), V(0, 0, 1), 180)
        s.translate(V(du, dv, off))
    return s


def tube(b):
    a, c = V(*b["p0"]), V(*b["p1"])
    d = c - a
    ln = d.Length
    d.normalize()
    up = V(0, 0, 1) if abs(d.z) < 0.9 else V(1, 0, 0)
    v = up - d * up.dot(d)
    v.normalize()
    u = v.cross(d)

    def sec(w, h):
        q = [a + u * (i * w / 2) + v * (j * h / 2) for i, j in ((1, -1), (1, 1), (-1, 1), (-1, -1))]
        return Part.Face(Part.makePolygon(q + [q[0]]))
    return sec(b["w"], b["h"]).cut(sec(b["w"] - 2 * b["t"], b["h"] - 2 * b["t"])).extrude(d * ln), ln


def cyl(x0, x1, r, y=0.0, z=0.0, r2=None):
    return Part.makeCylinder(r, x1 - x0, V(x0, y, S.ZS + z), V(1, 0, 0))


def box(lo, hi):
    return Part.makeBox(*[h - l for l, h in zip(lo, hi)], V(*lo))


def motor(fr, xsh, facing):
    """IEC envelope. facing = -1: shaft points to -X (motor under test); +1: shaft points to +X (brake)."""
    f = S.FRAMES[fr]
    s = -facing
    lo, hi = sorted((xsh, xsh + s * f["L"]))
    ac = 1.95 * f["H"]
    body = cyl(lo + 6, hi - 6, ac / 2)
    sh = cyl(*sorted((xsh - s * f["E"], xsh)), f["D"] / 2)
    x1, x2 = xsh + s * f["C"], xsh + s * (f["C"] + f["B"])
    a0, a1 = sorted((x1, x2))
    feet = [box((a0 - 18, sy * f["A"] / 2 - 22, S.ZS - f["H"]), (a1 + 18, sy * f["A"] / 2 + 22, S.ZS - f["H"] + 11)) for sy in (-1, 1)]
    legs = [box((a0 - 10, sy * f["A"] / 2 - 6, S.ZS - f["H"] + 11), (a1 + 10, sy * f["A"] / 2 + 6, S.ZS - 0.35 * f["H"])) for sy in (-1, 1)]
    tb = box(((lo + hi) / 2 - 55, -50, S.ZS + ac / 2 - 6), ((lo + hi) / 2 + 55, 50, S.ZS + ac / 2 + 48))
    return Part.makeCompound([body, sh, tb] + feet + legs)


meta = []
os.makedirs(os.path.join(HERE, "step"), exist_ok=True)
os.makedirs(os.path.join(HERE, "dxf"), exist_ok=True)
GR = {"F01": "cradle", "F02": "cradle", "F03": "cradle", "F04": "cradle", "F05": "cradle", "F06": "mount", "F07": "mount", "F08": "mount", "F09": "mount",
      "F10": "torque", "F11": "torque", "F12": "torque"}
for no, p in S.P.items():
    s = flat(p)
    s.exportStep(os.path.join(HERE, "step", f"{no}.step"))
    for w in p["place"]:
        add(no, p["name"], GR[no], "made", placed(s, w), (0.35, 0.45, 0.55))
    q = p.get("qty_make", p["qty"])
    meta.append(dict(no=no, name=p["name"], qty=q, t=p["t"], kg_each=round(s.Volume * RHO, 3), section=f"plate {p['t']:g} mm", length=None, volume=s.Volume))
seen = {}
for b in S.BARS:
    s, ln = tube(b)
    if b["no"] == "B02" and b["p0"][0] in S.X_KEEP:
        s = s.cut(Part.makeCylinder(7, 60, V(b["p0"][0], 0, b["p0"][2] - 30)))
    add(b["no"], b["name"], "bed" if b["no"][0] == "B" else "stand", "made", s, (0.25, 0.3, 0.36))
    key = (b["no"], round(ln, 1))
    if key not in seen:
        seen[key] = dict(no=b["no"], name=b["name"], qty=0, t=b["t"], kg_each=round(s.Volume * RHO, 3), section=b["sec"], length=round(ln, 1), volume=s.Volume)
        meta.append(seen[key])
    seen[key]["qty"] += 1


def angle(lo, a, t, ln, axis, su, sv):
    """equal angle a x a x t, length ln along axis 'x' or 'y'; corner at lo, legs towards su (horizontal) and sv (vertical)."""
    x, y, z = lo
    if axis == "y":
        b1 = box((min(x, x + su * a), y, min(z, z + sv * t)), (max(x, x + su * a), y + ln, max(z, z + sv * t)))
        b2 = box((min(x, x + su * t), y, min(z, z + sv * a)), (max(x, x + su * t), y + ln, max(z, z + sv * a)))
    return b1.fuse(b2)


zp = S.ZS - 100                                         # cradle plate top face
for x, su in ((S.X_NDE + S.T_DISC, 1), (S.X_DE, -1)):       # disc to cradle plate, under the plate
    for s in (-1, 1):
        a = angle((x, s * S.cleat_u - 25, zp), 40, 5, 50, "y", su, 1)
        add("A01", "Angle cleat 40x40x5 x 50", "cradle", "made", a, (0.35, 0.45, 0.55))
for x, su in ((S.X_NDE - 19, -1), (S.X_DE + S.T_DISC + 1.5, -1)):   # roller plate to rail
    for s in (-1, 1):
        a = angle((x, s * 125 - 18, S.ZR), 40, 5, 36, "y", su, 1)
        add("A02", "Angle cleat 40x40x5 x 36", "cradle", "made", a, (0.35, 0.45, 0.55))
meta += [dict(no="A01", name="Angle cleat, disc to cradle plate", qty=4, t=5, kg_each=0.147, section="L 40x40x5", length=50, volume=0),
         dict(no="A02", name="Angle cleat, roller plate to rail", qty=4, t=5, kg_each=0.106, section="L 40x40x5", length=36, volume=0)]
# bearings, bolts, stop stud, load cell, link
for x0 in (S.X_NDE, S.X_DE):
    for s in (-1, 1):
        add("E01", "Bearing 6201-2Z", "cradle", "bought", cyl(x0, x0 + 10, S.R_ROLL, s * S.YR, S.ZRO).cut(cyl(x0 - 1, x0 + 11, 6, s * S.YR, S.ZRO)), (0.85, 0.85, 0.88))
        a, b = (x0 - 19 - 8, x0 + 10 + 6) if x0 == S.X_NDE else (x0 - 6, x0 + 10 + 1.5 + 8 + 10)
        add("E02", "Bolt M12", "cradle", "bought", cyl(a, b, 6, s * S.YR, S.ZRO), (0.6, 0.6, 0.6))
xa = S.X_NDE + 5
add("E03", "Load cell 10 kg", "torque", "bought", box((xa - 9, S.ARM - 6.35, S.ZR + 14), (xa + 80, S.ARM + 6.35, S.ZR + 26.7)), (0.9, 0.75, 0.2))
add("E04", "Load cell spacer 6 mm", "torque", "bought", box((92, S.ARM - 6.35, S.ZR + 8), (xa + 80, S.ARM + 6.35, S.ZR + 14)))
add("E05", "Link M5 with two rod ends", "torque", "bought", Part.makeCylinder(3, S.HA - 26.7, V(xa, S.ARM, S.ZR + 26.7)), (0.8, 0.8, 0.85))
add("E06", "Stop bolt M8", "torque", "bought", cyl(S.X_NDE - 16, S.X_NDE + 40, 4, S.STOP_Y), (0.8, 0.8, 0.85))
for x in S.X_KEEP:
    add("E16", "Keeper bolt M8 countersunk", "cradle", "bought", Part.makeCylinder(4, 112, V(x, 0, S.ZS - 212)))
# coupling, hood
add("E07", "Jaw coupling size 28", "drive", "bought", Part.makeCompound([cyl(S.X_HUB1, S.X_HUB1 + S.HUB_L, 32).cut(cyl(S.X_HUB1 - 1, S.X_HUB1 + 90, 14)), cyl(S.X_HUB1 + S.HUB_L + 1.5, S.X_HUB1 + S.HUB_L + S.SPIDER, 29),
                                                                        cyl(S.X_DUT_END, S.X_DUT_END + S.HUB_L, 32).cut(cyl(S.X_DUT_END - 1, S.X_DUT_END + 90, S.FRAMES[S.DUT]["D"] / 2))]), (0.85, 0.35, 0.2))
hw, z0, z1 = S.HW, S.HZ0, S.ZS + S.HH
hood = box((S.HX0, -hw, z0), (S.HX1, hw, z1)).cut(box((S.HX0 - 1, -hw + 1.5, z0 - 1), (S.HX1 - 1.5, hw - 1.5, z1 - 1.5)))
hood = hood.cut(cyl(S.HX1 - 3, S.HX1 + 3, 82)).cut(box((S.HX1 - 3, -82, z0 - 1), (S.HX1 + 3, 82, S.ZS)))
add("H01", "Coupling hood, perforated 1.5 mm", "guard", "made", hood, (0.95, 0.75, 0.1))
kg_h = 1.5e-3 * ((2 * (z1 - z0) + 2 * hw) * (S.HX1 - S.HX0) + 0.6 * 2 * hw * (z1 - z0)) * 1e-6 * 7850 * 0.6
meta.append(dict(no="H01", name="Coupling hood, folded, perforated 40 % open", qty=1, t=1.5, kg_each=round(kg_h, 2), section="perforated 1.5 mm", length=None, volume=0))
add("E08", "Guard interlock switch", "guard", "bought", box((S.HX0 + 30, hw + 2, S.ZR), (S.HX0 + 70, hw + 32, S.ZR + 90)), (0.2, 0.4, 0.8))
# motors
add("M01", "Brake machine 3 kW 2-pole, frame 100L", "machines", "bought", motor("100L", S.BR_SH, 1), (0.2, 0.42, 0.62))
add("REF", f"Motor under test (frame {S.DUT} shown)", "machines", "ref", motor(S.DUT, S.xsh, -1), (0.55, 0.6, 0.62))
# cabinet, resistor cage, panel, feet
add("E09", "Cabinet 600x400x200", "electrical", "bought", box(*S.CAB), (0.86, 0.86, 0.84))
lo, hi = S.CAGE
cage = box(lo, hi).cut(box(tuple(q + 1.5 for q in lo), tuple(q - 1.5 for q in hi)))
add("H02", "Resistor cage, perforated 1.5 mm", "electrical", "made", cage, (0.75, 0.75, 0.72))
kg_c = 1.5e-9 * 2 * ((hi[0] - lo[0]) * (hi[1] - lo[1]) + (hi[0] - lo[0]) * (hi[2] - lo[2]) + (hi[1] - lo[1]) * (hi[2] - lo[2])) * 7850 * 0.6
meta.append(dict(no="H02", name="Resistor cage, folded, perforated 40 % open", qty=1, t=1.5, kg_each=round(kg_c, 2), section="perforated 1.5 mm", length=None, volume=0))
for k in range(4):
    add("E10", "Brake resistor 40 ohm 1000 W", "electrical", "bought", box((lo[0] + 50, lo[1] + 15, lo[2] + 20 + 50 * k), (lo[0] + 390, lo[1] + 80, lo[2] + 55 + 50 * k)), (0.8, 0.7, 0.3))
plo, phi = S.PANEL
add("E11", "Operator panel 300x200x80", "electrical", "bought", box(plo, phi), (0.86, 0.86, 0.84))
add("E12", "Display", "electrical", "bought", box((plo[0] + 20, phi[1], plo[2] + 80), (plo[0] + 185, phi[1] + 4, plo[2] + 180)), (0.05, 0.08, 0.12))
add("E13", "Emergency stop", "electrical", "bought", Part.makeCylinder(20, 30, V(plo[0] + 250, phi[1], plo[2] + 130), V(0, 1, 0)), (0.85, 0.1, 0.1))
for x, r, c in ((plo[0] + 50, 11, (0.1, 0.6, 0.2)), (plo[0] + 100, 11, (0.75, 0.1, 0.1)), (plo[0] + 150, 14, (0.1, 0.1, 0.1))):
    add("E14", "Start, stop, load knob", "electrical", "bought", Part.makeCylinder(r, 15, V(x, phi[1], plo[2] + 40), V(0, 1, 0)), c)
for x in S.XL:
    for s in (-1, 1):
        add("E15", "Levelling foot M12", "stand", "bought", Part.makeCylinder(25, 30, V(x, s * 230, 0)), (0.15, 0.15, 0.15))

groups = {}
for n, (no, name, g, make, s, col) in enumerate(ITEMS):
    if g not in groups:
        groups[g] = doc.addObject("App::Part", "G_" + g)
    o = doc.addObject("Part::Feature", f"{no}_{n:03d}")
    o.Label, o.Shape = f"{no} {name}", s
    groups[g].addObject(o)
doc.recompute()
doc.saveAs(os.path.join(HERE, "MotorPass_revF.FCStd"))
station = [i for i in ITEMS if i[3] != "ref"]
Part.makeCompound([i[4] for i in station]).exportStep(os.path.join(HERE, "MotorPass_revF_assembly.step"))
Part.makeCompound([i[4] for i in ITEMS if i[3] == "made"]).exportStep(os.path.join(HERE, "MotorPass_revF_made_parts.step"))

# interference: every pair of solids that should not touch
clash = []
for i, a in enumerate(ITEMS):
    for b in ITEMS[i + 1:]:
        if a[4].BoundBox.intersect(b[4].BoundBox):
            try:
                v = a[4].common(b[4]).Volume
            except Exception:
                v = -1
            if v > 20 or v < 0:
                clash.append([a[0] + " " + a[1], b[0] + " " + b[1], round(v)])
bad = [i[0] for i in ITEMS if not i[4].isValid()]


def proj(sel, d):
    d = V(*d); d.normalize()
    u = (V(0, 1, 0) if abs(d.z) > 0.99 else V(0, 0, 1)).cross(d); u.normalize()
    w = d.cross(u)
    c = Part.makeCompound(sel).copy()
    c.transformShape(App.Matrix(u.x, u.y, u.z, 0, w.x, w.y, w.z, 0, d.x, d.y, d.z, 0, 0, 0, 0, 1), True)
    r = TechDraw.projectEx(c, V(0, 0, 1))
    return [[[round(q.x, 1), round(q.y, 1)] for q in e.discretize(Deflection=0.4)] for i in (0, 1, 3) if r[i] and not r[i].isNull() for e in r[i].Edges if e.Length > 0.8]


D = {"front": (0, 1, 0), "top": (0, 0, 1), "left": (-1, 0, 0), "right": (1, 0, 0), "iso": (1, 1.3, 0.8)}
sets = {"GA": [i[4] for i in ITEMS]}
for g in groups:
    sets[g] = [i[4] for i in ITEMS if i[2] == g and i[3] != "ref"]
sets["frame"] = [i[4] for i in ITEMS if i[2] in ("bed", "stand")]
sets["measure"] = [i[4] for i in ITEMS if i[2] in ("cradle", "torque", "drive", "machines", "mount", "bed")]
json.dump({n: {v: proj(sel, d) for v, d in D.items()} for n, sel in sets.items()}, open(os.path.join(HERE, "views.json"), "w"))
bb = Part.makeCompound([i[4] for i in station]).BoundBox
json.dump(dict(overall_mm=[round(bb.XLength), round(bb.YLength), round(bb.ZLength)], made_kg=round(sum(m["kg_each"] * m["qty"] for m in meta), 1),
               parts=meta, clash=clash, invalid=bad), open(os.path.join(HERE, "parts.json"), "w"), indent=1)


# DXF (R12, 1:1 mm, layer CUT)
def dxf(no, p):
    e = []

    def ent(kind, *kv):
        e.append(f"0\n{kind}\n8\nCUT\n" + "\n".join(f"{c}\n{v:.4f}" if isinstance(v, float) else f"{c}\n{v}" for c, v in kv))

    def line(a, b):
        ent("LINE", (10, float(a[0])), (20, float(a[1])), (11, float(b[0])), (21, float(b[1])))
    o = p["outline"]
    if isinstance(o, (int, float)):
        ent("CIRCLE", (10, 0.0), (20, 0.0), (40, float(o)))
    else:
        for a, b in zip(o, o[1:] + o[:1]):
            line(a, b)
    for c in p["cuts"]:
        if c[0] == "hole":
            ent("CIRCLE", (10, float(c[1])), (20, float(c[2])), (40, c[3] / 2))
        else:
            _, x, y, w, ln, ang = c
            h, t = (ln - w) / 2, math.radians(ang)
            ux, uy = math.cos(t), math.sin(t)
            q = lambda a, b: (x + a * ux - b * uy, y + a * uy + b * ux)
            for sg in (-1, 1):
                line(q(-h, sg * w / 2), q(h, sg * w / 2))
                cx, cy = q(sg * h, 0)
                a0 = (ang - 90 if sg > 0 else ang + 90) % 360
                ent("ARC", (10, float(cx)), (20, float(cy)), (40, w / 2), (50, float(a0)), (51, float((a0 + 180) % 360)))
    open(os.path.join(HERE, "dxf", f"{no}_t{p['t']:g}_qty{p.get('qty_make', p['qty'])}.dxf"), "w").write("0\nSECTION\n2\nENTITIES\n" + "\n".join(e) + "\n0\nENDSEC\n0\nEOF\n")


for no, p in S.P.items():
    dxf(no, p)
print("DONE overall", [round(q) for q in (bb.XLength, bb.YLength, bb.ZLength)], "made kg", round(sum(m["kg_each"] * m["qty"] for m in meta), 1), "invalid", bad)
for c in clash:
    print("CLASH", c)
