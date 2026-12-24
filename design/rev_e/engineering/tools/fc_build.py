"""FreeCAD build of a MotorPass Rev E spec (dimensional authority). CONCEPT - NOT FOR MANUFACTURE.

    MP_SPEC=../../scripts/spec.py MP_CONCEPT=A MP_OUT=../cad freecadcmd fc_build.py
Spec format : build(concept) -> (parts, info); part = dict(name, mat, kind tube|box|cyl|prism|pipe|text,
make made|bought|ref, group, ...). Writes FCStd, STEP (assembly + per group), STL per group, parts.json
(bbox, volume, mass of 'made' steel, overlaps between made solids) and views.json (hidden-line projections).
info['groups'][g] with translate / rot_x (deg) places a locally-modelled group.
"""
import json
import math
import os
import sys

import FreeCAD as App
import MeshPart
import Part
import TechDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import fea  # noqa: E402  (load_spec only; stdlib)

V = App.Vector
RHO = {"steel": 7.85e-6, "concrete": 2.35e-6, "pc": 1.2e-6, "alu": 2.7e-6, "rubber": 1.1e-6}
STEEL = ("paint", "base_steel", "frame", "panel", "steel", "yellow", "mesh", "zinc")


def material(mat):
    for k, keys in (("concrete", ("concrete",)), ("rubber", ("rubber",)), ("pc", ("glazing", "polycarb")), ("alu", ("alu",)), ("steel", STEEL)):
        if mat.startswith(keys):
            return k
    return None


def poly(pts):
    return Part.Face(Part.makePolygon([V(*p) for p in pts] + [V(*pts[0])]))


def rod(a, b, r, r2=None):
    a, b = V(*a), V(*b)
    d = b - a
    ln = d.Length
    d.normalize()
    return Part.makeCone(r, r2, ln, a, d) if r2 and r2 != r else Part.makeCylinder(r, ln, a, d)


def shape(p):
    k = p["kind"]
    if k == "box":
        lo, hi = p["lo"], p["hi"]
        s = Part.makeBox(*[max(abs(h - l), 0.1) for l, h in zip(lo, hi)], V(*[min(a, b) for a, b in zip(lo, hi)]))
        t = p.get("shell")
        d = [abs(h - l) for l, h in zip(lo, hi)]
        if t and min(d) > 2 * t:
            s = s.cut(Part.makeBox(*[x - 2 * t for x in d], V(*[min(a, b) + t for a, b in zip(lo, hi)])))
        return s
    if k == "tube":
        a, b = V(*p["p0"]), V(*p["p1"])
        d = b - a
        ln = d.Length
        d.normalize()
        up = V(0, 0, 1) if abs(d.z) < 0.9 else V(0, 1, 0)
        v = up - d * up.dot(d)
        v.normalize()
        u = v.cross(d)

        def sec(w, h):
            return poly([tuple(a + u * (x * w / 2) + v * (y * h / 2)) for x, y in ((1, -1), (1, 1), (-1, 1), (-1, -1))])
        f = sec(p["w"], p["h"])
        if p["t"]:
            f = f.cut(sec(p["w"] - 2 * p["t"], p["h"] - 2 * p["t"]))
        return f.extrude(d * ln)          # sharp corners: mass about 3 % above a real rounded RHS
    if k == "cyl":
        return rod(p["p0"], p["p1"], p["rad"], p.get("r2"))
    if k == "prism":
        i, j, w = {"yz": (1, 2, 0), "xz": (0, 2, 1), "xy": (0, 1, 2)}[p["plane"]]

        def p3(q):
            c = [0.0] * 3
            c[i], c[j], c[w] = q[0], q[1], min(p["a"], p["b"])
            return tuple(c)
        dv = [0.0] * 3
        dv[w] = abs(p["b"] - p["a"])
        s = poly([p3(q) for q in p["pts"]]).extrude(V(*dv))
        t = p.get("shell")
        if t:
            try:
                s = s.makeThickness([], -t, 1e-3)
            except Exception:  # OCC offset can fail on acute profiles
                print("WARN shell not applied:", p["name"])
        return s
    if k == "pipe":
        pts = p["pts"]
        sh = [rod(a, b, p["rad"]) for a, b in zip(pts, pts[1:]) if math.dist(a, b) > 0.5]
        if not p.get("wall"):
            sh += [Part.makeSphere(p["rad"], V(*q)) for q in pts[1:-1]]
        return Part.makeCompound(sh)
    raise ValueError(k)


def main():
    spec, out, concept = os.environ["MP_SPEC"], os.environ.get("MP_OUT", "cad"), os.environ.get("MP_CONCEPT")
    os.makedirs(out, exist_ok=True)
    parts, info = fea.load_spec(spec, concept)
    tag = "MotorPass_revE" + (f"_{concept}" if concept else "")
    doc = App.newDocument(tag)
    groups, items, meta = {}, [], []
    for n, p in enumerate(parts):
        if p["kind"] == "text":
            continue
        s = shape(p)
        g = info.get("groups", {}).get(p["group"], {})
        if "rot_x" in g:
            s.rotate(V(*g.get("about", (0, 0, 0))), V(1, 0, 0), g["rot_x"])
        if "translate" in g:
            s.translate(V(*g["translate"]))
        grp = groups.get(p["group"])
        if grp is None:
            grp = groups[p["group"]] = doc.addObject("App::Part", "G_" + p["group"])
        o = doc.addObject("Part::Feature", f"p{n:03d}")
        o.Label = p["name"]
        o.Shape = s
        grp.addObject(o)
        items.append((p, s))
        bb, m = s.BoundBox, material(p["mat"])
        vol = sum(x.Volume for x in s.Solids)
        if p["kind"] == "prism" and p.get("shell") and vol > 0.5 * s.Area * p["shell"] * 2:
            vol = s.Area * p["shell"]      # offset failed (solid kept): mass from surface x wall
        length = round(math.dist(p["p0"], p["p1"]), 1) if "p0" in p else None
        if p.get("area"):            # mitred brace: true section x diagonal of its rectangle
            du, dv = (max(q[i] for q in p["pts"]) - min(q[i] for q in p["pts"]) for i in (0, 1))
            length = round(math.hypot(du, dv), 1)
            vol = p["area"] * length
        k_wall = p.get("wall") if p["kind"] == "pipe" else None
        if k_wall:
            vol = math.pi * (p["rad"] ** 2 - (p["rad"] - k_wall) ** 2) * sum(math.dist(a, b) for a, b in zip(p["pts"], p["pts"][1:]))
        if p["mat"] == "mesh":
            vol *= 1.5 / 4 * 0.6     # drawn 4 mm solid; real 1.5 mm sheet, 40 % open
        solids = s.Solids
        if solids and not k_wall:
            tv = sum(x.Volume for x in solids)
            cg = [sum(x.Volume * x.CenterOfMass[i] for x in solids) / tv for i in range(3)]
            inertia = [sum(x.MatrixOfInertia.A[5 * i] + x.Volume * sum((x.CenterOfMass[j] - cg[j]) ** 2 for j in range(3) if j != i)
                           for x in solids) / tv for i in range(3)]        # mm2 per unit mass
        else:
            cg, inertia = list(bb.Center), [0, 0, 0]
        meta.append(dict(cg=[round(c, 1) for c in cg], i_per_kg=[round(x, 1) for x in inertia], name=p["name"], group=p["group"], make=p["make"], mat=p["mat"], profile=p.get("profile", ""),
                         bbox=[[round(bb.XMin, 1), round(bb.YMin, 1), round(bb.ZMin, 1)], [round(bb.XMax, 1), round(bb.YMax, 1), round(bb.ZMax, 1)]],
                         length=length, valid=s.isValid(),
                         volume_mm3=round(vol, 1), kg=round(vol * RHO[m], 3) if m and p["make"] != "ref" else None))
    doc.recompute()
    doc.saveAs(os.path.join(os.path.abspath(out), tag + ".FCStd"))
    station = [(p, s) for p, s in items if p["make"] != "ref"]
    Part.makeCompound([s for _, s in station]).exportStep(os.path.join(out, tag + "_assembly.step"))
    for g in groups:
        sel = [s for p, s in station if p["group"] == g]
        if not sel:
            continue
        c = Part.makeCompound(sel)
        if not c.Solids:
            continue
        c.exportStep(os.path.join(out, f"{tag}_{g}.step"))
        MeshPart.meshFromShape(Shape=c, LinearDeflection=0.5, AngularDeflection=0.4).write(os.path.join(out, f"{tag}_{g}.stl"))
    # overlaps between made solids (welded joints should touch, not interpenetrate)
    made = [(p, s) for p, s in items if p["make"] == "made" and p["kind"] in ("tube", "box", "prism")]
    clash = []
    for i, (p, s) in enumerate(made):
        for q, t in made[i + 1:]:
            if s.BoundBox.intersect(t.BoundBox):
                v = s.common(t).Volume
                if v > 1000:
                    clash.append([p["name"], q["name"], round(v / 1000, 1)])
    bb = Part.makeCompound([s for _, s in station]).BoundBox
    kg = {}
    for m in meta:
        kg[material(m["mat"]) or "other"] = kg.get(material(m["mat"]) or "other", 0) + (m["kg"] or 0) * (m["make"] == "made")
    json.dump(dict(tag=tag, freecad=App.Version()[:3], overall_mm=[round(bb.XLength, 1), round(bb.YLength, 1), round(bb.ZLength, 1)],
                   made_kg_by_material={k: round(v, 1) for k, v in kg.items()}, overlaps_cm3=sorted(clash, key=lambda c: -c[2]), parts=meta),
              open(os.path.join(out, "parts.json"), "w"), indent=0)

    def proj(sel, d):
        # rotate the model so the view direction is +Z (projectEx's own 2D axes are otherwise arbitrary)
        d = V(*d)
        d.normalize()
        u = (V(0, 1, 0) if abs(d.z) > 0.99 else V(0, 0, 1)).cross(d)
        u.normalize()
        w = d.cross(u)
        M = App.Matrix(u.x, u.y, u.z, 0, w.x, w.y, w.z, 0, d.x, d.y, d.z, 0, 0, 0, 0, 1)
        c = Part.makeCompound(sel).copy()
        c.transformShape(M, True)
        res = TechDraw.projectEx(c, V(0, 0, 1))
        view = {}
        for key, idx in (("vis", (0, 1, 3)), ("hid", (5, 6, 8))):
            view[key] = [[[round(q.x, 1), round(q.y, 1)] for q in e.discretize(Deflection=0.5)]
                         for i in idx if res[i] and not res[i].isNull() for e in res[i].Edges if e.Length > 1]
        return view
    dirs = {"front": (0, -1, 0), "top": (0, 0, 1), "left": (-1, 0, 0), "iso": (1, -1, 0.8)}
    sets = {"GA": [s for _, s in station]}
    sets.update({g: [s for p, s in station if p["group"] == g] for g in groups})
    json.dump({n: {v: proj(sel, d) for v, d in dirs.items()} for n, sel in sets.items() if sel},
              open(os.path.join(out, "views.json"), "w"))
    print("DONE", tag, len(meta), "parts; overall", [round(x) for x in (bb.XLength, bb.YLength, bb.ZLength)],
          "made kg", {k: round(v, 1) for k, v in kg.items()}, "overlaps", len(clash))


main()
