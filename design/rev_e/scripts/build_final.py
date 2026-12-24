"""Rev E final scenes: spec_final.py -> named objects in organised collections -> stills.

  blender -b --factory-startup -P build_final.py -- --views hero_b1,front --samples 144 --out DIR
  blender -b --factory-startup -P build_final.py -- --save            (writes ../blender/MotorPass_MP-*_revE.blend)
  ../tools/bmcp.py exec build_final.py --views hero_b1 --build-only    (build in the live MCP session)
Each still writes <view>.png and, when it has callouts, <view>.json (pixel positions) for annotate.py.
"""
import argparse
import json
import math
import os
import sys

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
for m in ("spec", "spec_final", "build"):
    sys.modules.pop(m, None)
import build as B  # noqa: E402
import spec_final as SF  # noqa: E402

MM = 0.001
GROUP_TITLE = {"frame": "01 frame and deck", "ibase": "02 inertia base", "mounts": "03 mounts and stops", "clamp": "04 motor clamping",
               "motor": "05 motor under test (reference)", "sensors": "06 sensors and leads", "hood": "07 guard hood", "tower": "08 control tower",
               "elec": "09 electrics", "door": "10 electrics door", "tools": "11 instruments (reference)", "water": "12 water module (future)",
               "lifting": "13 lifting eyes (removed after installation)"}


def glazing_material():
    """clear polycarbonate without stochastic reflections: transparent + faint constant sheen (no fireflies, no noise)."""
    m = bpy.data.materials.new("glazing")
    m.use_nodes = True
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    tr, em, mix, lw, mul, add = (nt.nodes.new(t) for t in ("ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeMixShader",
                                                           "ShaderNodeLayerWeight", "ShaderNodeMath", "ShaderNodeMath"))
    tr.inputs["Color"].default_value = (0.95, 0.985, 0.99, 1)
    em.inputs["Color"].default_value = (0.55, 0.68, 0.74, 1)
    lw.inputs["Blend"].default_value = 0.5
    mul.operation, add.operation = "MULTIPLY", "ADD"
    nt.links.new(lw.outputs["Facing"], mul.inputs[0])
    mul.inputs[1].default_value = 0.06
    nt.links.new(mul.outputs[0], add.inputs[0])
    add.inputs[1].default_value = 0.012
    nt.links.new(add.outputs[0], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.diffuse_color = (0.7, 0.85, 0.9, 0.2)
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
    return m


def clear():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for block in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.collections):
        for d in list(block):
            block.remove(d)


def build(module=False, opened=()):
    clear()
    scene = bpy.context.scene
    glazing_material()
    parts, info = SF.build(module, opened)
    root = bpy.data.collections.new("MP-E1" if module else "MP-B1")
    scene.collection.children.link(root)
    colls, empties, objs = {}, {}, []
    for p in parts:
        g = p["group"]
        if g not in colls:
            colls[g] = bpy.data.collections.new(GROUP_TITLE.get(g, g))
            root.children.link(colls[g])
        ob = B.make(p, colls[g])
        ob["group"], ob["make"], ob["profile"], ob["part"] = g, p["make"], p["profile"], p["name"]
        if p["kind"] == "text":
            ob.visible_shadow = False
        if g == "lifting":          # shown only in the maintenance view
            ob.hide_render = ob.hide_viewport = True
        objs.append((p, ob))
    bpy.context.view_layer.update()
    for g, cfg in info["groups"].items():
        about = Vector(cfg["about"]) * MM
        rot = Matrix.Translation(about) @ Matrix.Rotation(math.radians(cfg["angle"]), 4, cfg["rot_axis"]) @ Matrix.Translation(-about)
        for p, ob in objs:
            if p["group"] == g:
                ob.matrix_world = rot @ ob.matrix_world
    bpy.context.view_layer.update()
    return objs


def studio(white=False, target=(1.0, 0.35, 0.8)):
    scene = bpy.context.scene
    B.studio(target[0])
    bg = next(n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND")
    if white:       # light neutral background that prints well
        floor = bpy.data.materials["floor"]
        floor.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = B.lin("#E6E5E2")
        bg.inputs["Strength"].default_value = 0.75
        for light in bpy.data.lights:
            light.energy *= 0.8


def camera(direction, lens=70, res=(1920, 1080), margin=0.90, ortho=False, include=None, target_objs=None):
    """frame the selected objects (default: everything but the backdrop)."""
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = res
    bpy.context.view_layer.update()
    obs = target_objs or [o for o in scene.objects if o.type in ("MESH", "CURVE", "FONT") and o.name != "backdrop" and not o.hide_render
                          and not (o.type == "MESH" and not o.data.vertices)]
    pts = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    target = (lo + hi) / 2
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    d = Vector(direction).normalized()
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    dist = 6.0
    if ortho:
        cam.data.type, cam.data.ortho_scale = "ORTHO", 2.0
    for _ in range(80):
        cam.location = target + d * dist
        bpy.context.view_layer.update()
        uv = [world_to_camera_view(scene, cam, p) for p in pts]
        us, vs = [u.x for u in uv], [u.y for u in uv]
        span = max(max(us) - min(us), max(vs) - min(vs))
        cam.data.shift_x += ((max(us) + min(us)) / 2 - 0.5) * min(1, res[0] / res[1]) * 0.8
        cam.data.shift_y += ((max(vs) + min(vs)) / 2 - 0.5) * min(res[1] / res[0], 1) * 0.8
        if ortho:
            cam.data.ortho_scale *= 1 + (span / margin - 1) * 0.8
        else:
            dist *= 1 + (span / margin - 1) * 0.8
    cam.data.shift_y -= 0.018                          # room for the caption strip
    return cam


def project(cam, point_m):
    scene = bpy.context.scene
    u = world_to_camera_view(scene, cam, Vector(point_m))
    return [u.x * scene.render.resolution_x, (1 - u.y) * scene.render.resolution_y]


def centre(obs):
    pts = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]
    return [(min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in range(3)]


def scale_bar(x, y, z):
    """1 m scale bar with 0.25 m divisions, drawn below the floor line (flat front view only)."""
    for i in range(4):
        p = dict(kind="box", name="scale bar segment", mat="ink" if i % 2 == 0 else "label", lo=(x + 250 * i, y - 30, z),
                 hi=(x + 250 * (i + 1), y, z + 22), r=1)
        B.make(p, bpy.context.scene.collection)
    for t, xx in (("0", x), ("0.5 m", x + 500), ("1 m", x + 1000)):
        B.make(dict(kind="text", name="scale " + t, mat="ink", s=t, at=(xx, y - 31, z - 55), size=55, face="front", align="CENTER"),
               bpy.context.scene.collection)


def section(objs, y_cut):
    """cut the meshes of the base/mount assembly at y = y_cut (keep the rear half) and cap them; hide the rest."""
    keep = {"ibase", "mounts"}        # lifting eyes stay hidden
    for p, ob in objs:
        near_frame = p["group"] == "frame" and p["name"] in ("end cross", "buffer rail", "main rail", "leg", "deck left", "deck right",
                                                            "surround rail", "leg cap", "middle tie", "mid post")
        if not (p["group"] in keep or near_frame) or (near_frame and p["kind"] == "tube" and min(p["p0"][1], p["p1"][1]) > y_cut + 100):
            ob.hide_render = True
            ob.hide_viewport = True
            continue
        if ob.type != "MESH":
            continue
        ob.modifiers.clear()
        me = ob.data
        bm = bmesh.new()
        bm.from_mesh(me)
        mw = ob.matrix_world
        co = mw.inverted() @ Vector((0, y_cut * MM, 0))
        no = (mw.inverted().to_3x3() @ Vector((0, 1, 0))).normalized()
        res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_inner=True)
        edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and e.is_valid and e.is_boundary]
        if edges:
            fill = bmesh.ops.triangle_fill(bm, use_beauty=True, edges=edges)
            cut_slot = len(me.materials)
            cm = bpy.data.materials.get("cut_" + p["mat"])
            if not cm:
                cm = B.material(p["mat"]).copy()
                cm.name = "cut_" + p["mat"]
                bsdf = next((n for n in cm.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
                if bsdf and p["mat"] not in ("concrete", "rubber"):
                    bsdf.inputs["Base Color"].default_value = B.lin("#C9621F")      # section face colour
                    bsdf.inputs["Metallic"].default_value = 0.0
            me.materials.append(cm)
            for f in fill["geom"]:
                if isinstance(f, bmesh.types.BMFace):
                    f.material_index = cut_slot
                    f.smooth = False
        bm.to_mesh(me)
        bm.free()


def shift(objs, groups, vec, names=None):
    for p, ob in objs:
        if p["group"] in groups and (names is None or names(p)):
            ob.location += Vector(vec) * MM


# exploded view: (callout title, selector, offset mm)
EXPLODE = [
    ("Guard hood, PC 4 mm on tube D28", lambda p: p["group"] == "hood", (0, 0, 820)),
    ("Motor under test (reference)", lambda p: p["group"] == "motor", (0, -80, 520)),
    ("Clamp rails and foot clamps", lambda p: p["group"] == "clamp", (0, -80, 330)),
    ("Inertia base: welded tray + concrete", lambda p: p["group"] == "ibase", (0, 0, 190)),
    ("4 rubber buffers and fail-safe stops", lambda p: p["group"] == "mounts", (0, 0, 80)),
    ("Labyrinth deck", lambda p: p["group"] == "frame" and p["name"].startswith("deck"), (0, -620, 0)),
    ("Welded tube frame, 6 levelling feet", lambda p: p["group"] == "frame" and not p["name"].startswith(("deck", "lower shelf", "shelf")), (0, 0, 0)),
    ("Lower shelf", lambda p: p["group"] == "frame" and p["name"].startswith(("lower shelf", "shelf")), (0, -620, 0)),
    ("Control tower (separate, bolted tie)", lambda p: p["group"] == "tower", (-300, 0, 0)),
    ("Electrics: mains and SELV", lambda p: p["group"] == "elec", (-330, -430, 0)),
    ("Lower door", lambda p: p["group"] == "door", (-900, -520, 0)),
    ("Sensors: 3 thermocouples, MPU6050", lambda p: p["group"] == "sensors", (620, -250, 360)),
]


def view_setup(name):
    """returns (objs, camera, callouts[(n, title, point_m)], white_bg)."""
    module = name.endswith("e1") or name in ("docking",)
    opened = {"tower": ("door",), "install": ("hood",), "maintenance": ("hood", "door"), "sensors": ("hood",)}.get(name, ())
    objs = build(module, opened)
    white = name.startswith("report")
    callouts, res, ortho = [], (1920, 1080), False
    if name in ("exploded", "sensors", "tower", "section", "docking"):
        res = (1440, 1080)                             # + 480 px legend panel added by annotate.py
    if name == "report_exploded":
        res = (1200, 1000)
    if name == "report_hero":
        res = (1600, 960)
    target = None
    direction, lens, margin = (-0.55, -1.0, 0.42), 70, 0.84
    if name in ("front", "rear", "side", "top", "iso"):
        margin = 0.84
    if name == "front":
        direction, lens = (0, -1, 0.0), 90
        ortho = True
    elif name == "rear":
        direction, ortho = (0, 1, 0.0), True
    elif name == "side":
        direction, ortho = (1, 0, 0.0), True
    elif name == "top":
        direction, ortho = (0, -0.0001, 1), True
    elif name == "iso":
        direction, ortho = (-1, -1, 0.816), True
    elif name == "hero_e1":
        direction, margin = (0.50, -1.0, 0.40), 0.86
    elif name in ("report_hero",):
        direction, margin = (-0.55, -1.0, 0.42), 0.92
    elif name in ("exploded", "report_exploded"):
        for _, sel, off in EXPLODE:
            for p, ob in objs:
                if sel(p):
                    ob.location += Vector(off) * MM
        for p, ob in objs:
            if p["name"].startswith(("motor lead", "plug on")):
                ob.hide_render = True
        direction, lens, margin = (-0.50, -1.0, 0.38), 75, 0.90
    elif name == "sensors":
        for p, ob in objs:
            if p["group"] == "hood" or p["name"] in ("gas strut body", "gas strut rod"):
                ob.hide_render = True
        target = [o for p, o in objs if p["group"] in ("sensors", "motor") and p["name"] != "motor lead with PE" and p["name"] != "plug on output socket"]
        direction, lens, margin = (0.35, -0.55, 0.75), 70, 0.78
    elif name == "tower":
        for p, ob in objs:
            if p["name"].startswith(("motor lead", "plug on")):
                ob.hide_render = True
        target = [o for p, o in objs if p["group"] in ("elec", "door") and not p["name"].startswith("variac")]
        direction, lens, margin = (0.20, -1.0, 0.22), 70, 0.90
    elif name == "install":
        shift(objs, ("motor",), (0, -430, 170))
        direction, lens, margin = (-0.62, -1.0, 0.50), 70, 0.90
    elif name == "maintenance":
        for p, ob in objs:
            if p["group"] == "lifting":
                ob.hide_render = ob.hide_viewport = False
        direction, lens, margin = (0.60, -1.0, 0.62), 65, 0.90
    elif name == "section":
        y_cut = SF.CY - SF.MOUNT_DY
        section(objs, y_cut)
        direction, ortho, margin = (0, -1, 0), True, 0.92
    elif name == "docking":
        shift(objs, ("water",), (330, -60, 0))
        direction, lens, margin = (0.30, -1.0, 0.75), 70, 0.90
    studio(white, (1.3 if module else 0.9, 0.35, 0.8))
    flat = name in ("front", "rear", "side", "top", "iso", "section", "report_exploded")
    bpy.context.scene.render.film_transparent = flat        # annotate.py puts a plain light background behind
    if flat:
        bpy.data.objects["backdrop"].hide_render = True
        bg = next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == "BACKGROUND")
        bg.inputs["Strength"].default_value = 0.7
    if name == "tower":
        lamp = bpy.data.lights.new("cabinet fill", "AREA")
        lamp.size, lamp.energy = 0.5, 6
        lob = bpy.data.objects.new("cabinet fill", lamp)
        lob.location, lob.rotation_euler = (0.35, -0.55, 0.75), (math.radians(78), 0, math.radians(10))
        bpy.context.scene.collection.objects.link(lob)
    if name == "front":
        scale_bar(500, -20, -190)
    cam = camera(direction, lens, res, margin, ortho, target_objs=target)
    if name in ("exploded", "report_exploded"):
        for p, ob in objs:
            if p["name"].startswith(("motor lead", "plug on")):
                ob.hide_render = True
        for n, (title, sel, _) in enumerate(EXPLODE, 1):
            obs = [o for p, o in objs if sel(p)]
            anchor = {10: lambda p: p["name"] == "mounting plate mains", 3: lambda p: p["name"] == "foot clamp bar", 5: lambda p: p["name"] == "rubber buffer", 7: lambda p: p["name"] == "leg",
                      12: lambda p: p["name"].startswith("sensor junction")}.get(n)
            if anchor:
                obs = [o for p, o in objs if sel(p) and anchor(p)][:1] or obs
            callouts.append((n, title, centre(obs)))
        callouts.append((13, "Tower tie brackets, 2 x M10 each: bolt before use", centre([o for p, o in objs if p["name"] == "tower tie bracket"][:1])))
    if name == "sensors":
        for n, (title, key) in enumerate((("T1: terminal / winding region", "thermocouple tip T1"), ("T2: fan exit air", "thermocouple tip T2"),
                                          ("T3: drive end shield", "thermocouple tip T3"), ("MPU6050 on base seat rail", "accelerometer MPU"),
                                          ("Junction box on frame (flexible loops)", "sensor junction")), 1):
            callouts.append((n, title, centre([o for p, o in objs if p["name"].startswith(key)])))
    if name == "tower":
        for n, (title, key) in enumerate((("Isolator", "isolator 2P"), ("RCD 30 mA type A", "RCD 30"), ("MCB", "MCB"), ("Contactor K1", "contactor"),
                                          ("SSR on heat sink", "SSR"), ("PZEM-004T + split-core CT", "PZEM"), ("Terminals", "terminal"),
                                          ("Earthed partition", "earthed partition"), ("24 V supply", "24 V supply"), ("Arduino Mega", "Arduino"),
                                          ("3 x MAX6675", "MAX6675"), ("USB to PC", "USB isolator"), ("Cable glands (bottom, rear)", "gland locknut")), 1):
            obs = [o for p, o in objs if p["group"] == "elec" and p["name"] == key] or [o for p, o in objs if p["group"] == "elec" and p["name"].startswith(key)]
            callouts.append((n, title, centre(obs[:1])))
    if name == "section":
        for n, (title, key) in enumerate((("Concrete fill", "concrete fill"), ("Tray: RHS 100x50x4", "base tray side"), ("Seat rail 6 mm", "seat rail"),
                                          ("Rubber buffer D50x40", "rubber buffer"), ("Fail-safe stop, 4 mm gap", "fail-safe stop"),
                                          ("Buffer rail RHS 60x40", "buffer rail"), ("Deck overlap, 15 mm min. gap", "deck left")), 1):
            obs = [o for p, o in objs if p["name"].startswith(key) and not o.hide_render]
            pick = obs[0] if key != "base tray side" else obs[-1]
            c = centre([pick])
            c[1] = (SF.CY - SF.MOUNT_DY) * MM
            if key == "concrete fill":
                c[0] = 0.83
            callouts.append((n, title, c))
    if name == "docking":
        callouts = [(n, t, centre([o for p, o in objs if p["name"].startswith(k)][:1])) for n, (t, k) in enumerate(
            (("Striker plates on station legs", "striker"), ("Over-centre docking latch", "docking latch"), ("Tank with lid", "tank"),
             ("Pump mounting plate (no pump)", "pump mounting"), ("Pressure tapping, capped", "pressure tapping"),
             ("Flow meter spool, not fitted", "flow meter spool"), ("Ball valve", "ball valve body"), ("Splash shield", "splash shield station"),
             ("Bund tray", "bund wall")), 1)]
    return objs, cam, callouts, white


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--views", default="hero_b1")
    ap.add_argument("--samples", type=int, default=144)
    ap.add_argument("--out", default=os.path.join(HERE, "..", "renders"))
    ap.add_argument("--scale", type=int, default=100)
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--build-only", action="store_true")
    a = ap.parse_args(argv)
    if a.save:
        out = os.path.join(HERE, "..", "blender")
        os.makedirs(out, exist_ok=True)
        for module, tag, view in ((False, "MP-B1", "hero_b1"), (True, "MP-E1", "hero_e1")):
            view_setup(view)
            path = os.path.abspath(os.path.join(out, f"MotorPass_{tag}_revE.blend"))
            bpy.ops.wm.save_as_mainfile(filepath=path, copy=True, compress=True)
            print("saved", path, len(bpy.data.objects), "objects")
        return
    os.makedirs(a.out, exist_ok=True)
    for name in a.views.split(","):
        objs, cam, callouts, _ = view_setup(name)
        bpy.context.scene.render.resolution_percentage = a.scale
        if callouts:
            with open(os.path.join(a.out, name + ".json"), "w") as f:
                json.dump([{"n": n, "title": t, "xy": [c * a.scale / 100 for c in project(cam, pt)]} for n, t, pt in callouts], f, indent=1)
        if not a.build_only:
            noisy = name in ("exploded", "report_exploded", "hero_e1", "tower")
            B.render(os.path.abspath(os.path.join(a.out, name + ".png")), a.samples * (3 if noisy else 1), 0.006 if noisy else 0.01)
        print("view", name, len(objs), "parts")


if __name__ == "__main__":
    main()
