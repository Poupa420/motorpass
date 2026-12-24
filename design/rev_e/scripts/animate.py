"""Rev E design animations (EEVEE). Frames are posed directly from a time function, so they are reproducible.

  blender -b --factory-startup -P animate.py -- VIDEO --out FRAMES_DIR [--step 30]
  VIDEO: b1_reveal e1_reveal exploded install water compare      (encode with make_videos.sh)
"""
import argparse
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_final as BF  # noqa: E402
import spec_final as SF  # noqa: E402

MM = 0.001
FPS = 24
LENGTH = {"b1_reveal": 10, "e1_reveal": 10, "exploded": 12, "install": 13, "water": 13, "compare": 11}
STRUT_F = (630, 857)          # frame end of the gas struts (spec_final.hood)


def ease(t, a, b):
    """0 before a, 1 after b, smooth in between (seconds)."""
    x = min(1.0, max(0.0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def lerp(a, b, x):
    return a + (b - a) * x


def T(x, y, z):
    return Matrix.Translation(Vector((x, y, z)) * MM)


class Scene:
    def __init__(self, module):
        self.objs = BF.build(module, ())
        self.base = {ob: (ob.matrix_world.copy(), ob.hide_render) for _, ob in self.objs}
        BF.studio(False, (1.3 if module else 0.9, 0.35, 0.8))
        sc = bpy.context.scene
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        sc.collection.objects.link(cam)
        sc.camera = self.cam = cam
        cam.data.lens, cam.data.shift_y = 44, -0.035   # room for the whole station above the 44 px caption bar

    def view(self, azimuth, elevation, dist, target):
        """azimuth 0 = straight front, positive = towards +X."""
        az, el = math.radians(azimuth), math.radians(elevation)
        t = Vector(target)
        d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        self.cam.location = t + d * dist
        self.cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()

    def move(self, select, matrix):
        for p, ob in self.objs:
            if select(p):
                ob.matrix_world = matrix @ self.base[ob][0]

    def hide(self, select):
        for p, ob in self.objs:
            if select(p):
                ob.hide_render = True

    def reset(self):
        for _, ob in self.objs:
            ob.matrix_world, ob.hide_render = self.base[ob]

    def hood(self, deg):
        about = Vector((0, SF.HINGE[0], SF.HINGE[1])) * MM
        self.move(lambda p: p["group"] == "hood", Matrix.Translation(about) @ Matrix.Rotation(math.radians(-deg), 4, "X") @ Matrix.Translation(-about))
        # gas struts follow: body turns about its frame end, rod turns and slides out
        hy, hz = SF.rot(330, 980, deg)
        f = Vector((0, *STRUT_F))
        old, new = Vector((0, 330, 980)) - f, Vector((0, hy, hz)) - f
        q = old.rotation_difference(new)
        for p, ob in self.objs:
            if p["name"] in ("gas strut body", "gas strut rod"):
                pivot = Vector((p["p0"][0], f.y, f.z)) * MM
                m = Matrix.Translation(pivot) @ q.to_matrix().to_4x4() @ Matrix.Translation(-pivot)
                if p["name"] == "gas strut rod":
                    m = Matrix.Translation(new.normalized() * (new.length - old.length) * MM) @ m
                ob.matrix_world = m @ self.base[ob][0]


def flow_markers():
    """small spheres that travel the hose path of the water module (diagram aid, not a measurement)."""
    path = [(1675, 180, 540), (1675, 180, 870), (1675, 360, 870), (1735, 360, 870), (1965, 360, 870), (2025, 360, 870), (2025, 550, 870),
            (1945, 550, 870), (1725, 550, 870), (1725, 550, 650), (1725, 520, 540)]
    pts = [Vector(p) * MM for p in path]
    seg = [(a, b, (b - a).length) for a, b in zip(pts, pts[1:])]
    total = sum(s[2] for s in seg)
    m = bpy.data.materials.new("flow")
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Emission Color"].default_value = (0.25, 0.9, 1.0, 1)
    b.inputs["Emission Strength"].default_value = 2.5
    balls = []
    for _ in range(26):
        me = bpy.data.meshes.new("flow marker")
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.014)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(m)
        ob = bpy.data.objects.new("flow marker", me)
        bpy.context.scene.collection.objects.link(ob)
        balls.append(ob)

    def place(t, on):
        for i, ob in enumerate(balls):
            d = ((i / len(balls) + t * 0.09) % 1.0) * total
            for a, b_, length in seg:
                if d <= length:
                    ob.location = a.lerp(b_, d / length)
                    break
                d -= length
            ob.hide_render = not on
    return place


# exploded-view assembly order (index into BF.EXPLODE): frame first, hood last
ORDER = {6: 0, 7: 1, 5: 2, 4: 3, 3: 4, 2: 5, 1: 6, 11: 7, 0: 8, 8: 9, 9: 10, 10: 11}


def pose(video, s, t, extra):
    s.reset()
    if video == "b1_reveal":
        s.view(lerp(-55, 28, ease(t, 0, 10)), lerp(24, 16, ease(t, 0, 10)), lerp(5.2, 4.7, ease(t, 0, 6)), (0.82, 0.36, 0.86))
        s.hood(SF.HOOD_OPEN * (ease(t, 4.5, 6.5) - ease(t, 8.0, 9.6)))
    elif video == "e1_reveal":
        s.view(lerp(-40, 35, ease(t, 0, 10)), lerp(28, 20, ease(t, 0, 10)), lerp(6.4, 5.9, ease(t, 0, 8)), (1.12, 0.36, 0.75))
        s.move(lambda p: p["group"] == "water", T(900 * (1 - ease(t, 2.0, 5.5)), 0, 0))
    elif video == "exploded":
        s.view(lerp(-38, -18, ease(t, 0, 12)), 20, lerp(6.4, 5.5, ease(t, 6, 11.5)), (0.82, 0.2, lerp(1.1, 0.83, ease(t, 6, 11.5))))
        for i, (_, sel, off) in enumerate(BF.EXPLODE):
            start = 1.2 + ORDER[i] * 0.72
            k = 1 - ease(t, start, start + 1.3)
            s.move(sel, T(off[0] * k, off[1] * k, off[2] * k))
        if t < 10.4:
            s.hide(lambda p: p["name"].startswith(("motor lead", "plug on")))
    elif video == "install":
        s.view(lerp(-32, -14, ease(t, 0, 13)), lerp(30, 24, ease(t, 0, 13)), 5.6, (0.82, 0.2, 0.86))
        s.hood(SF.HOOD_OPEN * (ease(t, 0.5, 2.5) - ease(t, 10.0, 12.0)))
        over, down = ease(t, 2.8, 5.2), ease(t, 5.2, 6.8)
        s.move(lambda p: p["group"] == "motor", T(0, -620 * (1 - over), 230 * (1 - down)))
        clamp = 1 - ease(t, 7.0, 8.6)
        s.move(lambda p: p["name"].startswith(("foot clamp", "clamp stud", "clamp washer", "clamp nut", "clamp heel")), T(0, 0, 130 * clamp))
        if t < 9.0:          # sensors and motor lead are connected after clamping
            s.hide(lambda p: p["group"] == "sensors")
    elif video == "water":
        s.view(lerp(22, 6, ease(t, 4, 9)), lerp(30, 40, ease(t, 4, 9)), lerp(5.6, 4.1, ease(t, 4.5, 8)),
               Vector((1.2, 0.36, 0.75)).lerp(Vector((1.62, 0.36, 0.68)), ease(t, 4.5, 8)))
        s.move(lambda p: p["group"] == "water", T(800 * (1 - ease(t, 0.8, 4.0)), -60 * (1 - ease(t, 3.4, 4.0)), 0))
        extra(t, t > 7.5)
    elif video == "compare":
        s.view(-12, 22, 6.2, (1.1, 0.36, 0.75))
        x = ease(t, 4.0, 7.0)
        s.move(lambda p: p["group"] == "water", T(1500 * (1 - x), 0, 0))
        if x <= 0:
            s.hide(lambda p: p["group"] == "water")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("video", choices=list(LENGTH))
    ap.add_argument("--out", required=True)
    ap.add_argument("--step", type=int, default=1)
    ap.add_argument("--samples", type=int, default=24)
    a = ap.parse_args(argv)
    s = Scene(a.video in ("e1_reveal", "water", "compare"))
    extra = flow_markers() if a.video == "water" else None
    sc = bpy.context.scene
    r = sc.render
    r.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = a.samples
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1280, 720, 100
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    r.image_settings.file_format = "PNG"
    os.makedirs(a.out, exist_ok=True)
    n = LENGTH[a.video] * FPS
    frames = sorted(set(list(range(0, n, a.step)) + [n - 1]))
    for i in frames:
        pose(a.video, s, i / FPS, extra)
        r.filepath = os.path.join(a.out, f"f{i:04d}.png")
        bpy.ops.render.render(write_still=True)
    print("done", a.video, len(frames), "frames")


if __name__ == "__main__":
    main()
