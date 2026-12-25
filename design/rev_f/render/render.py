"""Blender renders of revision F.

Geometry of all made parts comes from the FreeCAD model (export_stl.py). Motors, guards, panel and
cables are drawn here in more detail inside the same envelopes; that detail is visual only.
  SRC=cad/MotorPass_revF.FCStd OUT=/tmp/stl freecadcmd render/export_stl.py
  STL=/tmp/stl OUT=/tmp/out [Q=draft] [SHOTS=hero,line,rear] blender -b -P render/render.py
"""
import json, math, os
import bpy
from mathutils import Vector

STL, OUT, DRAFT = os.environ["STL"], os.environ["OUT"], os.environ.get("Q") == "draft"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
mm = .001


def mat(n, c, metal=0., rough=.45, coat=0., _=0., emit=0.):
    x = bpy.data.materials.new(n); x.use_nodes = True; t = x.node_tree; b = t.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat
    if emit: b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = emit
    return x


def perforated(n, c, pitch, hole):
    """Sheet with round holes, projected along the face normal."""
    x = mat(n, c, 0, .4, .2); t = x.node_tree; N, L = t.nodes, t.links; b = N["Principled BSDF"]
    geo = N.new("ShaderNodeNewGeometry"); p = N.new("ShaderNodeSeparateXYZ"); nn = N.new("ShaderNodeSeparateXYZ")
    L.new(geo.outputs["Position"], p.inputs[0]); L.new(geo.outputs["True Normal"], nn.inputs[0])
    def m(op, a, b_=None, c_=None):
        q = N.new("ShaderNodeMath"); q.operation = op
        for i, v in enumerate((a, b_, c_)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: L.new(v, q.inputs[i])
        return q.outputs[0]
    ax = m("GREATER_THAN", m("ABSOLUTE", nn.outputs[0]), .7); az = m("GREATER_THAN", m("ABSOLUTE", nn.outputs[2]), .7)
    mix = lambda f, a, b_: m("ADD", m("MULTIPLY", f, b_), m("MULTIPLY", m("SUBTRACT", 1, f), a))
    u = mix(ax, p.outputs[0], p.outputs[1]); v = mix(az, p.outputs[2], p.outputs[1])
    row = m("FLOOR", m("DIVIDE", v, pitch * .866)); u = m("ADD", u, m("MULTIPLY", m("FLOORED_MODULO", row, 2), pitch / 2))
    fu = m("SUBTRACT", m("FLOORED_MODULO", u, pitch), pitch / 2); fv = m("SUBTRACT", m("FLOORED_MODULO", v, pitch * .866), pitch * .433)
    d = m("SQRT", m("ADD", m("MULTIPLY", fu, fu), m("MULTIPLY", fv, fv)))
    L.new(m("GREATER_THAN", d, hole / 2), b.inputs["Alpha"]); return x


M = dict(
    frame=mat("frame", (.018, .023, .029), 0, .42, .25, .25), plate=mat("plate", (.50, .52, .55), .95, .34, 0, .08), steel=mat("steel", (.62, .63, .65), 1, .22),
    blue=mat("blue", (.012, .075, .22), 0, .33, .5), alu=mat("alu", (.50, .53, .56), .55, .40, .1, .1), red=mat("red", (.62, .008, .008), 0, .28, .5), green=mat("green", (.01, .30, .05), 0, .3, .4),
    blk=mat("blk", (.012, .012, .013), 0, .5), rub=mat("rub", (.008, .008, .009), 0, .75), cab=mat("cab", (.66, .67, .67), 0, .42, .15, .25), dark=mat("dark", (.05, .055, .06), 0, .5),
    yel=mat("yel", (.80, .42, .004), 0, .35, .4), hood=perforated("hood", (.85, .44, .004), .009, .0056), cage=perforated("cage", (.45, .46, .48), .011, .0075),
    cell=mat("cell", (.72, .73, .74), .9, .3), res=mat("res", (.55, .42, .16), .9, .35), scr=mat("scr", (.004, .012, .022), 0, .12, .6), white=mat("white", (.8, .8, .8), 0, .5),
    ui=mat("ui", (.75, .88, 1), 0, .5, emit=1.6), uig=mat("uig", (.1, .9, .35), 0, .5, emit=1.4), uio=mat("uio", (1, .5, .05), 0, .5, emit=1.4), lab=mat("lab", (.02, .022, .025), 0, .5))


def fin(o, m, bev=0., seg=2, smooth=True):
    o.data.materials.clear(); o.data.materials.append(M[m])
    if bev: b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = seg; b.limit_method = "ANGLE"; b.angle_limit = math.radians(40)
    if smooth:
        bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35)); o.select_set(False)
    return o


def box(m, x0, y0, z0, x1, y1, z1, bev=.0015, rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2 * mm, (y0 + y1) / 2 * mm, (z0 + z1) / 2 * mm)); o = bpy.context.object
    o.scale = ((x1 - x0) * mm, (y1 - y0) * mm, (z1 - z0) * mm); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if rot: o.rotation_euler = rot
    return fin(o, m, bev)


def cyl(m, c, r, h, ax="x", bev=.0015, n=64, seg=3):
    rot = dict(x=(0, math.pi / 2, 0), y=(math.pi / 2, 0, 0), z=(0, 0, 0))[ax]
    bpy.ops.mesh.primitive_cylinder_add(radius=r * mm, depth=h * mm, vertices=n, location=[v * mm for v in c], rotation=rot); return fin(bpy.context.object, m, bev, seg)


def ring(m, c, r, t, ax="x"):
    bpy.ops.mesh.primitive_torus_add(major_radius=r * mm, minor_radius=t * mm, major_segments=72, minor_segments=8, location=[v * mm for v in c], rotation=(0, math.pi / 2, 0) if ax == "x" else (math.pi / 2, 0, 0)); return fin(bpy.context.object, m)


def text(s, m, x, y, z, size, align="LEFT", face="y"):
    c = bpy.data.curves.new("t", "FONT"); c.body = s; c.size = size * mm; c.align_x = align; c.extrude = .0002; o = bpy.data.objects.new("t", c); sc.collection.objects.link(o)
    c.font = FONT; o.location = (x * mm, y * mm, z * mm); o.rotation_euler = (math.pi / 2, 0, math.pi) if face == "y" else (math.pi / 2, 0, 0); o.data.materials.append(M[m]); return o


def cable(pts, r, m="rub"):
    c = bpy.data.curves.new("c", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r * mm; c.bevel_resolution = 4; s = c.splines.new("BEZIER"); s.bezier_points.add(len(pts) - 1)
    for b, p in zip(s.bezier_points, pts): b.co = [v * mm for v in p]; b.handle_left_type = b.handle_right_type = "AUTO"
    o = bpy.data.objects.new("c", c); sc.collection.objects.link(o); o.data.materials.append(M[m])


fp = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT = bpy.data.fonts.load(fp) if os.path.exists(fp) else None


def motor(m, xs, xf, zc, R, H, shaft, foot_w, feet, tbx, cap=False):
    """TEFC motor. xs: drive-end face, xf: fan-end face, d: direction drive end -> fan end."""
    d = 1 if xf > xs else -1; L = abs(xf - xs); X = lambda t: xs + d * t; mid = lambda a, b: (X((a + b) / 2), 0, zc)
    cowl = L * .20; rb = R * .84
    cyl(m, mid(8, L - cowl), rb, L - cowl - 8, bev=.001)
    a0, a1 = 26, L - cowl - 8
    for i in range(44):                                        # cooling fins
        a = 2 * math.pi * i / 44; s, c = math.sin(a), math.cos(a)
        if c > .80 or c < -.88: continue
        r = (rb + R * .985) / 2; o = box(m, -(a1 - a0) / 2, -1.6, -(R * .985 - rb + 4) / 2, (a1 - a0) / 2, 1.6, (R * .985 - rb + 4) / 2, .0008)
        o.location = (X((a0 + a1) / 2) * mm, r * s * mm, (zc + r * c) * mm); o.rotation_euler = (-a, 0, 0)
    for a, b in ((4, 26), (a1, a1 + 14)): cyl(m, mid(a, b), R * .95, b - a, bev=.003)   # end shields
    cyl(m, mid(-2, 10), R * .52, 12, bev=.003); cyl("steel", mid(-shaft, 6), 12, shaft + 6, bev=.001)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2; cyl("steel", (X(2), R * .80 * math.sin(a), zc + R * .80 * math.cos(a)), 4.6, 6, n=6, bev=.0005)
    cyl(m, mid(L - cowl, L), R, cowl, bev=.012, seg=5)            # fan cowl with grille
    cyl("blk", (X(L + .3), 0, zc), R * .74, 1.0, bev=0)
    for k in range(1, 9): ring(m, (X(L + .8), 0, zc), R * .74 * k / 8.0, 1.5)
    for i in range(4): box(m, X(L) - .8, -R * .74, zc - 1.6, X(L) + 2, R * .74, zc + 1.6, 0, rot=(i * math.pi / 4, 0, 0))
    for f in feet:                                                # feet
        for s in (-1, 1): box(m, f - 19, s * foot_w - 27, zc - H, f + 19, s * foot_w + 27, zc - H + 11, .003); cyl("steel", (f, s * foot_w + s * 8, zc - H + 15), 8, 8, "z", .0006, 6); box(m, f - 5, min(s * 30, s * foot_w), zc - H + 9, f + 5, max(s * 30, s * foot_w), zc - rb * .70, .002)
    tw, tz = 52, zc + R * .82                                     # terminal box
    box(m, tbx - tw, -44, tz, tbx + tw, 44, tz + 34, .004); box(m, tbx - tw - 2, -46, tz + 35, tbx + tw + 2, 46, tz + 48, .005)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl("steel", (tbx + sx * (tw - 7), sy * 37, tz + 49), 3.4, 3, "z", .0005, 24)
    cyl("blk", (tbx - 20, 52, tz + 17), 10, 18, "y", .001, 6)
    if cap: cyl("blk", (tbx + d * 6, 0, 0), 1, 1); cyl("dark", (X(L * .42), R * .80, zc + R * .62), 21, 92, bev=.005); box(m, X(L * .42) - 14, R * .52, zc + R * .40, X(L * .42) + 14, R * .74, zc + R * .60, .002)
    np = box("steel", X(L * .45) - 27, R * .955, zc - 20, X(L * .45) + 27, R * 1.0, zc + 14, .0006)
    for k in range(4): box("lab", X(L * .45) - 22, R * 1.0, zc + 6 - k * 7, X(L * .45) + 22 - 9 * (k % 3), R * 1.003, zc + 8 - k * 7, 0)


def pick(l):
    k = l[:3]
    if k in ("M01", "REF", "E11", "E12", "E13", "E14", "E09", "E15"): return None
    if k[0] in "BS": return "frame"
    if k[0] in "FA": return "plate"
    return dict(H01="hood", H02="cage", E03="cell", E07="red", E08="yel", E10="res").get(k, "steel")


for p in json.load(open(STL + "/parts.json")):
    m = pick(p["label"])
    if not m: continue
    bpy.ops.wm.stl_import(filepath=p["f"], global_scale=mm); o = bpy.context.object; o.name = p["label"]
    fin(o, m, .0014 if len(o.data.polygons) < 3000 and m not in ("hood", "cage") else 0)

motor("blue", 375, 66, 900, 99, 100, 58, 80, (120, 285), 235)
motor("alu", 505, 783, 900, 90, 90, 48, 70, (560, 685), 625, cap=True)
for x in (0, 800):
    for y in (-125, 125): box("rub", x - 3, y - 20, 698, x + 3, y + 20, 778, .001)      # tube caps
for x in (60, 740):
    for y in (-250, 250): box("rub", x - 25, y - 3, 30, x + 25, y + 3, 80, .001)
    for y in (-230, 230): cyl("rub", (x, y, 9), 25, 18, "z", .004); cyl("steel", (x, y, 24), 6, 14, "z", 0)
for x in (90, 330): box("rub", x - 15, -175, 1289, x + 15, -145, 1293, .001)
# cabinet
box("cab", 100, -55, 225, 700, 128, 625, .004); box("cab", 103, 131, 228, 697, 147, 622, .005); box("rub", 108, 127, 233, 692, 132, 617, 0)
for z in (290, 560): box("steel", 694, 134, z - 24, 703, 150, z + 24, .002)
for z in (300, 550): cyl("steel", (130, 149, z), 12, 6, "y", .001); box("blk", 127, 151, z - 8, 133, 153, z + 8, 0)
text("MotorPass", "lab", 672, 147.6, 566, 40); text("motor efficiency test machine", "lab", 670, 147.6, 545, 14)
box("yel", 668, 147, 532, 440, 148.2, 535, 0) if False else box("yel", 440, 147, 531, 668, 148.2, 534, 0)
bpy.ops.mesh.primitive_cylinder_add(vertices=3, radius=.034, depth=.0012, location=(.200, .1478, .420), rotation=(math.pi / 2, 0, 0)); tri = fin(bpy.context.object, "yel", .002)
bpy.ops.mesh.primitive_cylinder_add(vertices=3, radius=.034, depth=.0012, location=(.200, .1474, .420), rotation=(math.pi / 2, 0, 0)); bpy.context.object.scale = (1.13, 1.13, 1); fin(bpy.context.object, "lab", .002)
text("!", "lab", 200, 148.8, 407, 36, "CENTER"); text("400 V DC inside. Wait after switch-off.", "lab", 200, 147.6, 382, 7.5, "CENTER")
# main isolator
cyl("yel", (570, 149, 330), 34, 5, "y", .001); cyl("red", (570, 156, 330), 23, 12, "y", .002); box("red", 563, 158, 306, 577, 174, 354, .003); text("I", "lab", 570, 152, 368, 10, "CENTER"); text("O", "lab", 616, 152, 326, 10, "CENTER")
# panel
box("cab", 60, -130, 1090, 360, -56, 1290, .005); box("cab", 63, -57, 1093, 357, -50, 1287, .004)
box("blk", 76, -51, 1162, 250, -46, 1276, .003); box("scr", 82, -47, 1168, 244, -45.4, 1270, .0008); Y = -45
text("MotorPass", "ui", 238, Y, 1256, 10); text("READY", "uig", 88, Y, 1256, 9, "RIGHT"); box("ui", 88, -45.4, 1251, 238, -45, 1251.7, 0)
for i, (a, b) in enumerate((("Input power", "0 W"), ("Speed", "0 rpm"), ("Torque", "0.00 Nm"), ("Efficiency", "no test yet"))):
    text(a, "ui", 238, Y, 1234 - i * 17, 9); text(b, "uio" if i == 3 else "ui", 88, Y, 1234 - i * 17, 9, "RIGHT")
cyl("yel", (310, -48, 1220), 29, 5, "y", .001); cyl("blk", (310, -40, 1220), 14, 20, "y"); cyl("red", (310, -25, 1220), 20, 16, "y", .005, seg=5)
for x, m, l in ((110, "green", "START"), (160, "red", "STOP"), (210, "blk", "LOAD")):
    cyl("steel", (x, -48, 1130), 15, 5, "y", .001); cyl(m, (x, -41, 1130), 11.5, 12, "y", .002); text(l, "lab", x, -49.6, 1106, 8, "CENTER")
box("white", 208.6, -35, 1131, 211.4, -34.4, 1141, 0)
cyl("steel", (285, -48, 1130), 15, 5, "y", .001); cyl("blk", (285, -42, 1130), 11, 10, "y"); box("blk", 281, -38, 1118, 289, -26, 1142, .002); text("BRAKE", "lab", 285, -49.6, 1106, 8, "CENTER"); text("EMERGENCY STOP", "lab", 310, -49.6, 1256, 6.5, "CENTER")
# cables
cable([(215, 62, 998), (212, 120, 985), (150, 190, 900), (120, 186, 760), (170, 160, 660), (190, 90, 622)], 6)
cable([(605, 62, 991), (610, 118, 975), (735, 165, 880), (750, 172, 720), (690, 158, 655), (640, 90, 622)], 5)
cable([(210, -100, 1092), (212, -110, 1000), (250, -160, 850), (300, -160, 700), (320, -70, 610)], 6)
cable([(454, 134, 790), (452, 158, 740), (440, 160, 690), (430, 90, 620)], 3.5)
cable([(125, 150, 798), (150, 172, 770), (230, 160, 700), (260, 90, 620)], 2.5)
for x in (190, 260, 320, 430, 640): cyl("blk", (x, 88 if x != 320 else -20, 632), 9, 16, "z", .001, 6)

# studio: curved backdrop
v = [(-9, 7), (-9, -2.6)] and [(y, z) for y, z in [(9, 0), (-1.8, 0)] + [(-1.8 - 1.6 * math.sin(a), 1.6 - 1.6 * math.cos(a)) for a in [i * math.pi / 24 for i in range(1, 13)]] + [(-3.4, 9)]]
me = bpy.data.meshes.new("bg"); me.from_pydata([(x, y, z) for y, z in v for x in (-14, 14)], [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(v) - 1)]); bg = bpy.data.objects.new("bg", me); sc.collection.objects.link(bg)
M["bg"] = mat("bg", (.30, .325, .35), 0, .55); fin(bg, "bg")
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.75, .82, .92, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .22
T = Vector((.40, 0, .75))


def light(loc, e, sx, sy, col=(1, 1, 1), t=T):
    l = bpy.data.lights.new("l", "AREA"); l.shape = "RECTANGLE"; l.size = sx; l.size_y = sy; l.energy = e; l.color = col; o = bpy.data.objects.new("l", l); o.location = loc
    sc.collection.objects.link(o); o.rotation_euler = (t - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o


light((2.6, 1.9, 2.5), 95, 1.2, 1.8, (1, .97, .92)); light((-2.3, 2.0, 1.6), 38, .8, 2.2, (.88, .94, 1)); light((.4, .4, 3.0), 55, 2.2, .7)
light((-1.3, -1.5, 2.2), 50, .5, 2.0, (.9, .95, 1)); light((2.2, -1.4, 2.0), 45, .5, 2.0); light((.4, 1.0, 4.2), 60, 5, 1.2, (.9, .94, 1), Vector((.4, -3.2, 1.6)))
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = "CYCLES"; cy = sc.cycles; cy.samples = 40 if DRAFT else 320; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .05 if DRAFT else .012; cy.use_denoising = True
cy.transparent_max_bounces = 24; cy.sample_clamp_indirect = 6
try:
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "CUDA"; pr.get_devices(); [setattr(x, "use", x.type == "CUDA") for x in pr.devices]; cy.device = "GPU"
except Exception as e: print("CPU", e)
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = float(os.environ.get("EV", .25))
sc.render.resolution_percentage = 50 if DRAFT else 100
SH = dict(hero=((2.95, 3.55, 1.72), (.40, 0, .650), 57, 1920, 1080), line=((1.55, 2.05, 1.62), (.29, .02, 1.01), 58, 1920, 1080), tile=((2.95, 3.55, 1.72), (.40, 0, .65), 74, 1440, 1080),
          rear=((-1.9, -3.9, 1.75), (.40, 0, .665), 75, 1920, 1080), cell=((-.62, 1.35, 1.30), (.12, .06, .87), 80, 1920, 1080))
if not DRAFT: bpy.ops.wm.save_as_mainfile(filepath=OUT + "/MotorPass_revF.blend", compress=True)
for n in os.environ.get("SHOTS", "hero,line,tile").split(","):
    loc, t, lens, rx, ry = SH[n]; co.location = loc; co.rotation_euler = (Vector(t) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.lens = lens
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    if n == "rear": bg.rotation_euler = (0, 0, math.pi); bg.location = (.8, 0, 0)
    sc.render.filepath = f"{OUT}/F_{n}.png"; bpy.ops.render.render(write_still=True)
