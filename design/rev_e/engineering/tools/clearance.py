"""Clearance between the floating base and everything fixed, and hard overlaps across all station solids.
    MP_FCSTD=<file> MP_JSON=<parts.json> MP_OUT=<file.json> freecadcmd clearance.py"""
import json
import os

import FreeCAD as App

doc = App.openDocument(os.environ["MP_FCSTD"])
meta = json.load(open(os.environ["MP_JSON"]))["parts"]
objs = [o for o in doc.Objects if o.TypeId == "Part::Feature"]          # same order as meta
assert [o.Label.rstrip("0123456789") for o in objs][:3] == [m["name"].rstrip("0123456789") for m in meta][:3] and len(objs) == len(meta)
MOVING = {"ibase", "clamp"}
move = [(m, o.Shape) for m, o in zip(meta, objs) if m["group"] in MOVING and m["make"] != "ref"]
fix = [(m, o.Shape) for m, o in zip(meta, objs) if m["group"] not in MOVING | {"mounts", "sensors", "motor", "tools", "lifting"} and m["make"] != "ref"]
near = []
for m, s in move:
    for q, t in fix:
        a, b = s.BoundBox, t.BoundBox
        if a.XMin - b.XMax > 30 or b.XMin - a.XMax > 30 or a.YMin - b.YMax > 30 or b.YMin - a.YMax > 30 or a.ZMin - b.ZMax > 30 or b.ZMin - a.ZMax > 30:
            continue
        d = s.distToShape(t)[0]
        if d < 15:
            near.append([m["name"], q["name"], round(d, 1)])
station = [(m, o.Shape) for m, o in zip(meta, objs) if m["make"] != "ref"]
hard = []
for i, (m, s) in enumerate(station):
    for q, t in station[i + 1:]:
        if s.BoundBox.intersect(t.BoundBox) and s.Solids and t.Solids:
            v = s.common(t).Volume / 1000
            if v > 5:
                hard.append([m["name"], q["name"], m["make"], q["make"], round(v, 1)])
json.dump(dict(base_to_fixed_under_15mm=sorted(near, key=lambda r: r[2]), solid_overlaps_over_5cm3=sorted(hard, key=lambda r: -r[4])),
          open(os.environ["MP_OUT"], "w"), indent=0)
print("near", len(near), "hard", len(hard))
