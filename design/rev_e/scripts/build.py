"""Rev E Blender backend: spec.py -> scene. Works through Blender-MCP (bmcp.py exec) and headless.

  blender -b --factory-startup -P build.py -- A --views hero,front,e1 --samples 160 --out DIR
  ../tools/bmcp.py exec build.py A                (build into the live MCP session, viewport only)
"""
import argparse
import math
import os
import sys

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.modules.pop("spec", None)   # re-import in a long-lived MCP session
import spec  # noqa: E402

MM = 0.001
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# name: (sRGB hex, metallic, roughness)
MATS = {
    "paint_a": ("#1F4E79", 0.0, 0.42), "paint_b": ("#D5D8D6", 0.0, 0.40), "paint_c": ("#3F6B52", 0.0, 0.42),
    "frame": ("#2B3036", 0.0, 0.45), "panel": ("#C9CECF", 0.0, 0.42), "yellow": ("#F2B705", 0.0, 0.38),
    "steel": ("#8D9297", 1.0, 0.45), "steel_brush": ("#B4B8BB", 1.0, 0.47), "zinc": ("#C2C5C8", 1.0, 0.28),
    "base_steel": ("#4A5058", 0.3, 0.5), "concrete": ("#9A968C", 0.0, 0.92), "rubber": ("#141414", 0.0, 0.75),
    "black": ("#17181A", 0.0, 0.38), "red": ("#C3140F", 0.0, 0.32), "green": ("#138A3D", 0.0, 0.34),
    "orange": ("#E2620E", 0.0, 0.45), "label": ("#EEEDE7", 0.0, 0.55), "ink": ("#111316", 0.0, 0.6),
    "white": ("#F4F4F2", 0.0, 0.55), "screen": ("#08141F", 0.0, 0.12), "motor": ("#476F95", 0.35, 0.42),
    "cowl": ("#2E3236", 0.5, 0.45), "pcb": ("#0E5AA8", 0.0, 0.4), "cable": ("#101010", 0.0, 0.55),
    "cable_y": ("#D9A400", 0.0, 0.5), "cable_gy": ("#5F8F1D", 0.6, 0.45), "water": ("#6E93AE", 0.0, 0.3),
    "blue_pipe": ("#1676C9", 0.0, 0.35), "mesh": ("#59616B", 0.5, 0.45),
}
EMIT = {"ui": ("#DDF3FF", 1.0), "ui_dim": ("#7FA9C4", 0.8), "lamp_green": ("#2BE35A", 1.6), "lamp_amber": ("#FFA016", 1.4)}


def lin(hexs):
    def f(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(f(int(hexs[i:i + 2], 16)) for i in (1, 3, 5)) + (1.0,)


def material(name):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    if name == "glazing":       # clear polycarbonate: transparent + thin reflection (noise-free without a denoiser)
        tr, gl, mix = (nt.nodes.new(t) for t in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeMixShader"))
        tr.inputs["Color"].default_value = (0.93, 0.97, 0.98, 1)
        gl.inputs["Roughness"].default_value = 0.04
        mix.inputs["Fac"].default_value = 0.007          # constant: layer-weight went opaque on back faces
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(gl.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
        m.diffuse_color = (0.7, 0.85, 0.9, 0.2)
        return m
    if name in EMIT:
        col, s = EMIT[name]
        bsdf.inputs["Base Color"].default_value = lin(col)
        bsdf.inputs["Emission Color"].default_value = lin(col)
        bsdf.inputs["Emission Strength"].default_value = s
        m.diffuse_color = lin(col)
        return m
    col, metal, rough = MATS[name]
    bsdf.inputs["Base Color"].default_value = lin(col)
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rough
    m.diffuse_color = lin(col)
    if name in ("mesh",):       # perforated sheet: square holes by object-space math, ~40 % solid
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Position"], sep.inputs[0])

        def math_(op, a, b=None):
            n = nt.nodes.new("ShaderNodeMath")
            n.operation = op
            for i, v in enumerate((a, b)):
                if v is None:
                    continue
                if isinstance(v, (int, float)):
                    n.inputs[i].default_value = v
                else:
                    nt.links.new(v, n.inputs[i])
            return n.outputs[0]
        axes = [math_("GREATER_THAN", math_("FRACT", math_("MULTIPLY", sep.outputs[k], 36.0)), 0.16) for k in "XYZ"]
        # solid where any two of the three grid lines are absent -> wire grid on every panel orientation
        hole = math_("GREATER_THAN", math_("ADD", math_("ADD", axes[0], axes[1]), axes[2]), 2.5)
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(hole, mix.inputs["Fac"])
        nt.links.new(bsdf.outputs[0], mix.inputs[1])
        nt.links.new(tr.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def mesh_object(name, bm, mat, bevel, coll, smooth_angle=35):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material(mat))
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(smooth_angle))
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    if bevel:
        mod = ob.modifiers.new("bevel", "BEVEL")
        mod.width, mod.segments, mod.limit_method = bevel * MM, 3, "ANGLE"
        mod.angle_limit = math.radians(40)
        mod.harden_normals = True
    return ob


def extrude_loop(bm, pts0, offset):
    v0 = [bm.verts.new(p) for p in pts0]
    face = bm.faces.new(v0)
    res = bmesh.ops.extrude_face_region(bm, geom=[face])
    bmesh.ops.translate(bm, verts=[e for e in res["geom"] if isinstance(e, bmesh.types.BMVert)], vec=offset)


def make(p, coll):
    k, name, mat = p["kind"], p["name"], p["mat"]
    bm = bmesh.new()
    if k == "box":
        lo, hi = Vector(p["lo"]) * MM, Vector(p["hi"]) * MM
        d = hi - lo
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((lo + hi) / 2) @ Matrix.Diagonal((abs(d.x), abs(d.y), abs(d.z), 1)))
        return mesh_object(name, bm, mat, min(p["r"], 0.45 * min(abs(c) for c in d) / MM), coll)
    if k == "tube":     # rounded rectangular section extruded along the member (axis aligned)
        a, b = Vector(p["p0"]) * MM, Vector(p["p1"]) * MM
        axis = (b - a).normalized()
        up = Vector((0, 0, 1)) if abs(axis.z) < 0.9 else Vector((0, 1, 0))
        u = up.cross(axis).normalized()
        v = axis.cross(u).normalized()
        w, h, r = p["w"] * MM / 2, p["h"] * MM / 2, min(p["r"], p["w"] / 3, p["h"] / 3) * MM
        ring = []
        for cx, cy, a0 in ((w - r, h - r, 0), (-w + r, h - r, 90), (-w + r, -h + r, 180), (w - r, -h + r, 270)):
            for i in range(4):
                t = math.radians(a0 + 30 * i)
                ring.append(a + u * (cx + r * math.cos(t)) + v * (cy + r * math.sin(t)))
        extrude_loop(bm, ring, b - a)
        return mesh_object(name, bm, mat, 0.6, coll)
    if k == "cyl":
        a, b = Vector(p["p0"]) * MM, Vector(p["p1"]) * MM
        d = b - a
        mtx = Matrix.Translation((a + b) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        r2 = p["r2"] if p["r2"] is not None else p["rad"]
        bmesh.ops.create_cone(bm, cap_ends=True, segments=p["seg"], radius1=p["rad"] * MM, radius2=r2 * MM, depth=d.length, matrix=mtx)
        return mesh_object(name, bm, mat, min(p["r"], 0.4 * d.length / MM, 0.3 * p["rad"]), coll)
    if k == "prism":
        i, j, w = {"yz": (1, 2, 0), "xz": (0, 2, 1), "xy": (0, 1, 2)}[p["plane"]]
        pts = []
        for q in p["pts"]:
            c = [0.0, 0.0, 0.0]
            c[i], c[j], c[w] = q[0] * MM, q[1] * MM, p["a"] * MM
            pts.append(c)
        off = [0.0, 0.0, 0.0]
        off[w] = (p["b"] - p["a"]) * MM
        extrude_loop(bm, pts, off)
        return mesh_object(name, bm, mat, p["r"], coll)
    if k == "pipe":     # swept circle with filleted corners
        bm.free()
        pts = [Vector(q) * MM for q in p["pts"]]
        rad = p["rad"] * MM
        path = [pts[0]]
        for i in range(1, len(pts) - 1):
            a, b, c = pts[i - 1], pts[i], pts[i + 1]
            f = min(3 * rad, 0.45 * (b - a).length, 0.45 * (c - b).length)
            s, e = b + (a - b).normalized() * f, b + (c - b).normalized() * f
            path += [s * (1 - t) ** 2 + b * 2 * t * (1 - t) + e * t ** 2 for t in (j / 8 for j in range(9))]
        path.append(pts[-1])
        cu = bpy.data.curves.new(name, "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", rad, 6, True
        sp = cu.splines.new("POLY")
        sp.points.add(len(path) - 1)
        for i, q in enumerate(path):
            sp.points[i].co = (*q, 1)
        cu.materials.append(material(mat))
        ob = bpy.data.objects.new(name, cu)
        coll.objects.link(ob)
        return ob
    if k == "text":
        bm.free()
        cu = bpy.data.curves.new(name[:40], "FONT")
        cu.body, cu.size = p["s"], p["size"] * MM
        cu.align_x, cu.align_y = p["align"], "CENTER"
        if os.path.exists(FONT):
            cu.font = bpy.data.fonts.load(FONT, check_existing=True)
        cu.materials.append(material(mat))
        ob = bpy.data.objects.new(name[:40], cu)
        ob.location = Vector(p["at"]) * MM
        ob.rotation_euler = {"front": (math.pi / 2, 0, 0), "top": (0, 0, 0), "left": (math.pi / 2, 0, -math.pi / 2),
                             "right": (math.pi / 2, 0, math.pi / 2)}[p["face"]]
        coll.objects.link(ob)
        return ob
    raise ValueError(k)


def build(concept, opened, module):
    scene = bpy.context.scene
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for block in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.lights, bpy.data.cameras):
        for d in list(block):
            block.remove(d)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    parts, info = spec.build(concept, module)
    colls, empties = {}, {}
    for p in parts:
        g = p["group"]
        if g not in colls:
            colls[g] = bpy.data.collections.new(f"{concept}_{g}")
            scene.collection.children.link(colls[g])
        ob = make(p, colls[g])
        ob["make"], ob["profile"] = p["make"], p["profile"]
        cfg = info["groups"].get(g)
        if not cfg:
            continue
        if g not in empties:
            e = bpy.data.objects.new(f"pivot_{g}", None)
            colls[g].objects.link(e)
            e.location = Vector(cfg.get("about", (0, 0, 0))) * MM
            empties[g] = e
        e = empties[g]
        ob.parent = e
        ob.matrix_parent_inverse = Matrix.Translation(-Vector(cfg.get("about", (0, 0, 0))) * MM)
    for g, e in empties.items():
        cfg = info["groups"][g]
        if "rot_x" in cfg:          # fixed inclination (control deck): part coordinates are local to the deck
            e.matrix_world = Matrix.Translation(Vector(cfg["translate"]) * MM) @ Matrix.Rotation(math.radians(cfg["rot_x"]), 4, "X")
            for ob in e.children:
                ob.matrix_parent_inverse = Matrix.Identity(4)
        if opened and "open_rot_x" in cfg:
            e.rotation_euler.x = math.radians(cfg["open_rot_x"])
        if opened and "open_translate" in cfg:
            e.location += Vector(cfg["open_translate"]) * MM
    return parts, info


def human(x, y):
    """1.75 m neutral mannequin, faces the viewer (-Y)."""
    coll = bpy.data.collections.new("human")
    bpy.context.scene.collection.children.link(coll)
    bm = bmesh.new()

    def limb(a, b, ra, rb):
        a, b = Vector(a), Vector(b)
        d = b - a
        bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=ra, radius2=rb, depth=d.length,
                              matrix=Matrix.Translation((a + b) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4())
        for c, r in ((a, ra), (b, rb)):
            bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r, matrix=Matrix.Translation(c))
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1, matrix=Matrix.Translation((0, 0, 1.63)) @ Matrix.Diagonal((.095, .105, .12, 1)))
    limb((0, 0, 1.47), (0, 0, 1.55), .05, .05)
    limb((0, 0, 1.33), (0, 0, 1.02), .15, .125)
    limb((0, 0, 1.00), (0, 0, .93), .13, .14)
    for s in (-1, 1):
        limb((s * .05, 0, 1.39), (s * .18, 0, 1.40), .085, .065)
        limb((s * .21, 0, 1.38), (s * .26, 0, 1.08), .055, .042)
        limb((s * .26, 0, 1.08), (s * .28, -.02, .80), .042, .03)
        limb((s * .09, 0, .93), (s * .11, 0, .50), .085, .058)
        limb((s * .11, 0, .50), (s * .12, 0, .08), .058, .042)
        limb((s * .12, .02, .045), (s * .13, -.14, .04), .045, .04)
    me = bpy.data.meshes.new("human 1.75 m")
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new("mannequin")
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = lin("#565C63")
    b.inputs["Roughness"].default_value = 0.8
    m.diffuse_color = lin("#565C63")
    me.materials.append(m)
    ob = bpy.data.objects.new("human 1.75 m", me)
    coll.objects.link(ob)
    ob.location = (x, y, 0)
    mod = ob.modifiers.new("fuse", "REMESH")
    mod.mode, mod.voxel_size, mod.use_smooth_shade = "VOXEL", 0.012, True
    return ob


def studio(cx):
    scene = bpy.context.scene
    bm = bmesh.new()
    prof = [(-12, 0), (1.9, 0)] + [(1.9 + 1.6 * math.sin(a), 1.6 - 1.6 * math.cos(a)) for a in (math.radians(i * 9) for i in range(1, 11))] + [(3.5, 9)]
    verts = [[bm.verts.new((sx, y, z - 0.001)) for y, z in prof] for sx in (-14, 14)]
    for i in range(len(prof) - 1):
        bm.faces.new((verts[0][i], verts[1][i], verts[1][i + 1], verts[0][i + 1]))
    MATS["floor"] = ("#8E8B86", 0.0, 0.62)
    mesh_object("backdrop", bm, "floor", 0, scene.collection)
    w = bpy.data.worlds.new("w")
    scene.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.75, 0.8, 0.88, 1)
    bg.inputs["Strength"].default_value = 0.22
    for name, loc, size, power, color in (("key", (-2.8, -2.4, 3.3), 1.3, 150, (1.0, 0.95, 0.88)),
                                          ("fill", (3.4, -2.6, 1.6), 2.5, 28, (0.85, 0.9, 1.0)),
                                          ("rim", (2.4, 1.3, 2.9), 0.8, 110, (0.9, 0.95, 1.0)),
                                          ("top", (0.0, -0.2, 3.2), 2.0, 40, (1.0, 1.0, 1.0))):
        light = bpy.data.lights.new(name, "AREA")
        light.size, light.energy, light.color = size, power, color
        ob = bpy.data.objects.new(name, light)
        ob.location = Vector(loc) + Vector((cx, 0, 0))
        ob.rotation_euler = (Vector((cx, 0.35, 0.8)) - ob.location).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(ob)


def camera(direction, lens, res, margin=0.90):
    """frame everything except backdrop: aim at bbox centre from 'direction', back off until it fits."""
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = res
    bpy.context.view_layer.update()
    pts = [ob.matrix_world @ Vector(c) for ob in scene.objects
           if ob.type in ("MESH", "CURVE", "FONT") and ob.name != "backdrop" for c in ob.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    target = (lo + hi) / 2
    cam = scene.camera
    if not cam:
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        scene.collection.objects.link(cam)
        scene.camera = cam
    cam.data.lens = lens
    d = Vector(direction).normalized()
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cam.data.shift_x = cam.data.shift_y = 0
    dist = 2.0
    for _ in range(60):
        cam.location = target + d * dist
        bpy.context.view_layer.update()
        uv = [world_to_camera_view(scene, cam, p) for p in pts]
        us, vs = [u.x for u in uv], [u.y for u in uv]
        span = max(max(us) - min(us), max(vs) - min(vs))
        # centre the projected bbox, then scale the distance
        cam.data.shift_x += ((max(us) + min(us)) / 2 - 0.5) * min(1, res[0] / res[1])
        cam.data.shift_y += ((max(vs) + min(vs)) / 2 - 0.5) * (res[1] / res[0])
        dist *= span / margin
    return cam


def render(path, samples, threshold=0.012):
    scene = bpy.context.scene
    r, c = scene.render, scene.cycles
    r.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "CUDA"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "CUDA"
    c.device = "GPU" if any(d.type == "CUDA" for d in prefs.devices) else "CPU"
    c.samples, c.use_adaptive_sampling, c.adaptive_threshold = samples, True, threshold
    c.sample_clamp_indirect, c.use_denoising = 4.0, False      # this Blender build ships no denoiser
    c.transparent_max_bounces = 24
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    r.image_settings.file_format = "PNG"
    r.filepath = path
    bpy.ops.render.render(write_still=True)


VIEWS = {  # name: (open guard, water module, human, camera direction, lens, resolution)
    "hero": (True, False, False, (-0.62, -1.0, 0.46), 70, (1600, 900)),
    "front": (False, False, True, (0.0, -1.0, 0.06), 90, (1600, 900)),
    "e1": (False, True, False, (0.55, -1.0, 0.50), 70, (1200, 750)),
}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("concept")
    ap.add_argument("--views", default="")
    ap.add_argument("--samples", type=int, default=160)
    ap.add_argument("--out", default=os.path.join(HERE, "..", "concepts"))
    ap.add_argument("--blend", default="")
    a = ap.parse_args(argv)
    views = [v for v in a.views.split(",") if v]
    for view in views or ["hero"]:
        opened, module, person, direction, lens, res = VIEWS[view]
        parts, info = build(a.concept, opened, module)
        if person:
            x = -0.45 if a.concept == "A" else (-0.5 if a.concept == "B" else -0.55)
            human(x, 0.1)
        cx = info["width"] / 2000
        studio(cx)
        camera(direction, lens, res)
        if view == "hero" and a.blend:
            bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend), copy=True)
        if views:
            render(os.path.abspath(os.path.join(a.out, f"{a.concept}_{view}.png")), a.samples)
    bad = [o.name for o in bpy.context.scene.objects if o.type == "MESH" and not o.data.polygons]
    print("built", a.concept, len(parts), "parts; empty meshes:", bad)


if __name__ == "__main__":
    main()
