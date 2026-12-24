"""MotorPass Rev E1.2 - FROZEN geometry (MP-B1, MP-E1). Pure Python, no bpy / FreeCAD. DESIGN, NOT BUILT.

Architecture (lead decision 2026-12-24): electrical tower LEFT, free-standing welded tube frame, floating inertia
base on 4 rubber buffers, rear-hinged polycarbonate hood, open lower shelf; MP-E1 adds a wheeled water module RIGHT.

Units mm. X = along the bed (left -> right), Y = front (small) -> rear, Z = up from the floor.

build(module=False, opened=()) -> (parts, info)
  opened: group names to draw open, any of "hood", "door".
  part keys: name, mat, kind, make ('made'|'bought'|'ref'), group, profile + geometry by kind:
    box   lo, hi, r (edge radius), shell (wall mm, mass estimate only)
    tube  p0, p1 (centre line), w, h, t, r   hollow rectangle section, any direction
    cyl   p0, p1, rad, r2, seg
    prism plane 'yz'|'xz'|'xy', pts, a, b (extrusion range on the third axis); area (mm2 of section, mitred tubes)
    pipe  pts, rad, wall (hollow tube wall, if steel)
    text  s, at, size, face, align
  info["groups"][g]: rotation of a group about a point for the open state.
  'ref' parts are not part of the station (motor under test, instruments, screen content).
Groups: frame, ibase, mounts, clamp, motor, sensors, hood, tower, elec, door, tools, water.
"""
import math

import spec as S
from spec import P, box, cyl, part, pipe, prism, text, tube

REV = "E1.2"
MODEL = "MP-B1"                # set by build(): MP-E1 when the water module is fitted
BED = 850                      # top of clamp rails = motor foot level
CX, CY = 990, 375              # centre of the inertia base
MOUNT_DX, MOUNT_DY = 270, 190  # buffers: 540 long. (0.56 x 960) x 380 transverse, under the base
HINGE = (703, 867)             # hood hinge (y, z)
HOOD_OPEN = 75                 # degrees
HOOD_X = (485, 1495)           # hood end hoops
PROFILE = [(65, 860), (65, 1060), (225, 1250), (575, 1250), (685, 1140), (685, 860)]   # hood tube centres (y, z)


def label(s, x, y, z, size=20, w=None, mat="label", ink="ink", group="tower"):
    """plate on a front face at depth y, centred on x, z. Plate width default generous so text never clips."""
    w = w or len(s) * size * 0.68 + 20
    box("label " + s, mat, (x - w / 2, y - 1.5, z - size * 0.85), (x + w / 2, y, z + size * 0.85), "label 1", "bought", group, r=0.5)
    text(s, (x, y - 2.2, z), size, ink, "front", group)


def foot(x, y, z_top, group):
    S.level_foot(x, y, z_top, group)


# ------------------------------------------------------------------------------------------------ frame
def brace(name, plane, lo, hi, a, b, rising=True, w=30):
    """square-cut-to-fit diagonal inside the rectangle lo..hi (2D in 'plane'), extruded a..b. SHS 30x30x2."""
    (u0, v0), (u1, v1) = lo, hi
    k = (v1 - v0) / (u1 - u0)
    hu = w / 2 * math.hypot(1, k) / k        # half width measured along u
    hv = w / 2 * math.hypot(1, k)            # half width measured along v
    pts = [(u0, v0), (u0 + hu, v0), (u1, v1 - hv), (u1, v1), (u1 - hu, v1), (u0, v0 + hv)]
    if not rising:
        pts = [(u0 + u1 - u, v) for u, v in pts][::-1]
    p = prism(name, "frame", plane, pts, a, b, "SHS 30x30x2 brace, ends cut to fit", group="frame", r=2)
    p["area"] = 30 * 30 - 26 * 26


def gusset(x, y, z, sx, sz):
    prism("knee gusset", "frame", "xz", [(x, z), (x + sx * 80, z), (x, z + sz * 80)], y - 1.5, y + 1.5,
          "sheet 3 triangle", group="frame", r=0.5)


def frame():
    xs, ys = (465, 990, 1515), (65, 685)
    for x in xs:
        for y in ys:
            top = 806 if x != 990 else 588
            tube("leg", "frame", (x, y, 60), (x, y, top), 50, 50, 3, "frame")
            foot(x, y, 62, "frame")
    # main rails (top of 668), butted between legs
    for y in ys:
        for a, b in ((490, 965), (1015, 1490)):
            tube("main rail", "frame", (a, y, 628), (b, y, 628), 40, 80, 3, "frame")
        tube("mid post", "frame", (990, y, 588), (990, y, 806), 50, 50, 3, "frame")
        tube("lower rail", "frame", (490, y, 180), (965, y, 180), 40, 40, 2, "frame")
        tube("lower rail", "frame", (1015, y, 180), (1490, y, 180), 40, 40, 2, "frame")
    for x in (465, 1515):
        tube("end cross", "frame", (x, 90, 628), (x, 660, 628), 40, 80, 3, "frame")
        tube("lower end rail", "frame", (x, 90, 180), (x, 660, 180), 40, 40, 2, "frame")
        brace("end brace", "yz", (90, 200), (660, 588), x - 15, x + 15, rising=x < 990)
    # buffer support rails and middle tie, between the end crosses
    for y in (CY - MOUNT_DY, CY + MOUNT_DY):
        tube("buffer rail", "frame", (485, y, 648), (1495, y, 648), 60, 40, 3, "frame")
    for y0, y1 in ((90, CY - MOUNT_DY - 30), (CY - MOUNT_DY + 30, CY + MOUNT_DY - 30), (CY + MOUNT_DY + 30, 660)):
        tube("middle tie", "frame", (990, y0, 648), (990, y1, 648), 50, 40, 3, "frame")
    for a, b, rising in ((490, 965, True), (1015, 1490, False)):       # rear face braced, both bays
        brace("rear brace", "xz", (a, 200), (b, 588), 670, 700, rising=rising)
    for x, sx in ((490, 1), (965, -1), (1015, 1), (1490, -1)):         # front face: open access, gussets
        gusset(x, 65, 588, sx, -1)
        gusset(x, 65, 200, sx, 1)
    # top surround (top 836) and labyrinth deck: overlaps the base edge by 20 mm, 16 mm above it, not touching
    for y in ys:
        for a, b in ((490, 965), (1015, 1490)):
            tube("surround rail", "frame", (a, y, 826), (b, y, 826), 30, 30, 2, "frame")
    for x in (465, 1515):
        tube("surround end", "frame", (x, 90, 826), (x, 660, 826), 30, 30, 2, "frame")
    for x in (465, 990, 1515):
        for y in ys:
            box("leg cap", "frame", (x - 25, y - 25, 806), (x + 25, y + 25, 841), "welded block SHS 50 offcut", group="frame", shell=3)
    box("deck front", "steel", (440, 40, 841), (1540, 145, 842.5), "sheet 1.5", group="frame", r=0.3)
    box("deck rear", "steel", (440, 605, 841), (1540, 710, 842.5), "sheet 1.5", group="frame", r=0.3)
    box("deck left", "steel", (440, 145, 841), (560, 605, 842.5), "sheet 1.5", group="frame", r=0.3)
    box("deck right", "steel", (1420, 145, 841), (1540, 605, 842.5), "sheet 1.5", group="frame", r=0.3)
    box("lower shelf", "steel", (490, 90, 200), (1490, 660, 201.5), "sheet 1.5 lipped", group="frame", r=0.3)
    for xa, xb in ((490, 965), (1015, 1490)):
        box("shelf front lip", "yellow", (xa, 43, 200), (xb, 45, 225), "bent lip", group="frame", r=0.3)
    cyl("cable grommet", "black", (505, 560, 842.5), (505, 560, 851), 16, group="frame", profile="grommet M25")
    for z in (300, 640):          # tower-to-frame tie: bent bracket, 2 x M10 each
        prism("tower tie bracket", "yellow", "xy", [(380, 92), (380, 100), (414, 100), (438, 40), (489, 40), (489, 32), (432, 32), (408, 92)],
              z - 30, z + 30, "flat 60x8 bent", group="frame", r=1)
        for bx, by in ((394, 92), (470, 32)):
            cyl("tie washer", "zinc", (bx, by - 3, z), (bx, by, z), 12, group="frame", r=0.5)
            cyl("tie bolt M10", "black", (bx, by - 11, z), (bx, by - 3, z), 9, group="frame", seg=6, profile="M10 hex bolt")
    text("MotorPass", (700, 44.5, 640), 46, "white", "front", "frame")
    text(MODEL, (870, 44.5, 640), 34, "yellow", "front", "frame")


# ------------------------------------------------------------------------------------------------ inertia base
def inertia_base():
    x0, x1, y0, y1, z0, z1 = CX - 480, CX + 480, CY - 270, CY + 270, BED - 130, BED - 30
    zm = z0 + 50
    for y in (y0 + 25, y1 - 25):
        tube("base tray side", "base_steel", (x0, y, zm), (x1, y, zm), 50, 100, 4, "ibase")
    for x in (x0 + 25, x1 - 25, CX - 150, CX + 150):
        tube("base tray cross", "base_steel", (x, y0 + 50, zm), (x, y1 - 50, zm), 50, 100, 4, "ibase")
    for a, b in ((x0 + 50, CX - 175), (CX - 125, CX + 125), (CX + 175, x1 - 50)):
        box("base tray bottom", "base_steel", (a, y0 + 50, z0), (b, y1 - 50, z0 + 3), "sheet 3", group="ibase", r=0.3)
        box("concrete fill", "concrete", (a, y0 + 50, z0 + 3), (b, y1 - 50, z1 - 0.5), "concrete, rebar studs welded to tray", group="ibase", r=0.5)
    for y in (CY - 120, CY + 120):
        box("seat rail", "steel_brush", (x0 + 6, y - 30, z1), (x1 - 6, y + 30, z1 + 6), "plate 6 welded on tray", group="ibase", r=1)
        box("seat slot", "black", (x0 + 30, y - 6, z1 + 6), (x1 - 30, y + 6, z1 + 6.6), "slot 11", "ref", "ibase", r=0)
    for x in (x0 + 60, x1 - 60):
        for y in (y0 + 45, y1 - 45):
            cyl("lifting eye M12", "zinc", (x, y, z1), (x, y, z1 + 12), 13, group="lifting", profile="M12 eye bolt, removed after installation")
    for dx in (-MOUNT_DX, MOUNT_DX):
        for dy in (-MOUNT_DY, MOUNT_DY):
            x, y = CX + dx, CY + dy
            cyl("buffer lower plate", "zinc", (x, y, 668), (x, y, 674), 30, group="mounts", r=1)
            cyl("rubber buffer", "rubber", (x, y, 674), (x, y, 714), 25, group="mounts", profile="buffer D50x40, static stiffness 80 N/mm, M10", r=5)
            cyl("buffer upper plate", "zinc", (x, y, 714), (x, y, z0), 30, group="mounts", r=1)
    # fail-safe stops: C-hooks on the buffer rails around a tab welded to the tray end, 4 mm clearance
    for x_end, s in ((x0, -1), (x1, 1)):
        for y in (CY - MOUNT_DY, CY + MOUNT_DY):
            box("stop tab", "base_steel", (min(x_end, x_end + s * 20), y - 20, 757), (max(x_end, x_end + s * 20), y + 20, 763), "plate 6 on tray end", group="ibase", r=0.5)
            prism("fail-safe stop", "yellow", "xz", [(x_end + s * 40, 668), (x_end + s * 24, 668), (x_end + s * 24, 747), (x_end + s * 8, 747),
                  (x_end + s * 8, 753), (x_end + s * 40, 753)], y - 20, y + 20, "flat 40x16 lower hook", group="mounts", r=1)
            prism("fail-safe stop", "yellow", "xz", [(x_end + s * 40, 747), (x_end + s * 40, 773), (x_end + s * 8, 773), (x_end + s * 8, 767),
                  (x_end + s * 24, 767), (x_end + s * 24, 747)], y - 20, y + 20, "flat 40x16 upper hook", group="mounts", r=1)
    pipe("earth braid", "cable_gy", [(565, 560, 720), (565, 560, 695), (520, 575, 690), (500, 575, 668)], 6, "bought", "mounts",
         "braid 16 mm2 base to frame")


# ------------------------------------------------------------------------------------------------ motor, clamps, sensors
def motor_and_sensors():
    z0, zc = BED, BED + 96
    S.motor(CX, CY, z0)
    for sx in (-1, 1):
        x = CX + sx * 62
        for ya, yb in ((CY - 170, CY - 10), (CY + 10, CY + 170)):
            box("cross clamp rail", "steel_brush", (x - 30, ya, BED - 24), (x + 30, yb, BED), "flat 60x24 with slot 11", group="clamp", r=2)
        box("rail bridge", "steel_brush", (x - 30, CY - 10, BED - 24), (x + 30, CY + 10, BED - 14), "flat", group="clamp", r=1)
        for sy in (-1, 1):
            y = lambda d: CY + sy * d  # noqa: E731
            box("clamp heel block", "steel", (x - 18, min(y(98), y(124)), z0), (x + 18, max(y(98), y(124)), z0 + 14), "flat 36x14", group="clamp")
            box("foot clamp bar", "yellow", (x - 20, min(y(68), y(124)), z0 + 14), (x + 20, max(y(68), y(124)), z0 + 30), "flat 40x16", group="clamp", r=3)
            cyl("clamp stud M10", "zinc", (x, y(96), BED - 24), (x, y(96), z0 + 56), 5, group="clamp")
            cyl("clamp washer", "zinc", (x, y(96), z0 + 30), (x, y(96), z0 + 34), 14, group="clamp", r=0.5)
            cyl("clamp nut M10", "zinc", (x, y(96), z0 + 34), (x, y(96), z0 + 46), 11, group="clamp", seg=6)
            cyl("rail hold-down knob", "black", (x, y(150), BED), (x, y(150), BED + 24), 18, group="clamp", profile="star knob M10", seg=10, r=4)
    box("accelerometer MPU6050", "pcb", (CX - 20, CY - 133, BED - 24), (CX + 20, CY - 107, BED - 8), "MPU6050 in box on magnet, on seat rail",
        "bought", "sensors", r=2)
    # junction box on the frame (rear deck), flexible leads to the motor on the base
    box("sensor junction box", "black", (760, 610, 842.5), (900, 648, 905), "ABS box IP65", "bought", "sensors", r=6)
    label("T1 T2 T3  ACC", 830, 610, 872, 14, 126, group="sensors")
    tips = {"T1 terminal": ((CX + 20, CY + 50, 1048), (CX + 20, CY + 130, 1110)),
            "T2 fan exit": ((CX - 150, CY + 66, zc + 66), (CX - 160, CY + 140, zc + 130)),
            "T3 end shield": ((CX + 128, CY + 65, zc + 65), (CX + 135, CY + 140, zc + 125))}
    for i, (name, (tip, via)) in enumerate(tips.items()):
        x = 790 + 40 * i
        pipe("thermocouple " + name, "cable_y", [(x, 628, 900), (x, 628, 960), via, tip], 3.5, "bought", "sensors", "K-type lead")
        d = (via[0] - tip[0], via[1] - tip[1], via[2] - tip[2])
        n = math.sqrt(sum(c * c for c in d))
        cyl("thermocouple tip " + name, "zinc", tip, tuple(t + c / n * 16 for t, c in zip(tip, d)), 6, group="sensors", r=1)
    pipe("accelerometer cable", "cable", [(860, 610, 868), (870, 580, 868), (CX - 20, CY + 40, 832), (CX - 8, CY - 120, 832)], 3.5,
         "bought", "sensors")
    pipe("motor lead with PE", "cable", [(340, 66, 900), (340, 40, 900), (424, 40, 895), (426, 50, 730), (505, 300, 720), (505, 560, 770), (505, 560, 880),
                                          (640, 540, 920), (860, CY + 20, 1045), (CX - 55, CY + 20, 1045)], 8, "bought", "sensors",
         "H07RN-F 3G1.5 to terminal box")
    cyl("plug on output socket", "black", (340, 50, 900), (340, 82, 900), 24, group="sensors", profile="mains plug with PE")


# ------------------------------------------------------------------------------------------------ hood
def rot(y, z, deg):
    """open rotation of a hood point about HINGE (front edge goes up)."""
    a = math.radians(deg)
    dy, dz = y - HINGE[0], z - HINGE[1]
    return HINGE[0] + dy * math.cos(a) + dz * math.sin(a), HINGE[1] - dy * math.sin(a) + dz * math.cos(a)


def offset_profile(pts, d):
    """offset an open polyline (y, z) outward (hood exterior) by d."""
    segs = []
    for (ay, az), (by, bz) in zip(pts, pts[1:]):
        L = math.hypot(by - ay, bz - az)
        ny, nz = -(bz - az) / L, (by - ay) / L
        segs.append(((ay + ny * d, az + nz * d), (by + ny * d, bz + nz * d)))
    out = [segs[0][0]]
    for (a, b), (c, e) in zip(segs, segs[1:]):
        den = (b[0] - a[0]) * (e[1] - c[1]) - (b[1] - a[1]) * (e[0] - c[0])
        t = ((c[0] - a[0]) * (e[1] - c[1]) - (c[1] - a[1]) * (e[0] - c[0])) / den
        out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    out.append(segs[-1][1])
    return out


def hood(opened):
    x0, x1 = HOOD_X
    for x in (x0, x1):
        p = pipe("hood end hoop", "yellow", [(x, y, z) for y, z in PROFILE], 14, "made", "hood", "tube D28x2 bent")
        p["wall"] = 2
    for y, z in PROFILE:
        p = pipe("hood rail", "yellow", [(x0, y, z), (x1, y, z)], 14, "made", "hood", "tube D28x2")
        p["wall"] = 2
    inner, outer = offset_profile(PROFILE, -18), offset_profile(PROFILE, -14)
    inner[0] = (inner[0][0], 846)
    outer[0] = (outer[0][0], 846)
    inner[-1] = (inner[-1][0], 846)
    outer[-1] = (outer[-1][0], 846)
    names = ("front", "front slope", "top", "rear slope (perforated)", "rear")
    for k, name in enumerate(names):
        perf = "perforated" in name
        prism(f"hood panel {name}", "mesh" if perf else "glazing", "yz", [inner[k], inner[k + 1], outer[k + 1], outer[k]],
              x0 + 18, x1 - 18, "perforated sheet 1.5, holes 6" if perf else "polycarbonate 4", "made" if perf else "bought", "hood", r=0)
    end = [(inner[0][0], 846)] + inner[1:-1] + [(inner[-1][0], 846)]
    for xa, xb in ((x0 + 14, x0 + 18), (x1 - 18, x1 - 14)):
        prism("hood end panel", "glazing", "yz", end, xa, xb, "polycarbonate 4", "bought", "hood", r=0)
    pipe("hood handle", "black", [(880, 79, 930), (880, 8, 930), (1100, 8, 930), (1100, 79, 930)], 12, "bought", "hood", "handle D24")
    label("ROTATING SHAFT - CLOSE HOOD BEFORE START", 990, 79, 1015, 24, 700, "yellow", "ink", "hood")
    box("interlock actuator", "red", (540, 34, 848), (566, 51, 890), "actuator key", "bought", "hood", r=2)
    box("interlock switch 2NC", "black", (530, 22, 760), (580, 45, 832), "safety switch, 2 NC contacts", "bought", "frame", r=4)
    for x in (600, 990, 1380):
        cyl("hinge knuckle", "zinc", (x - 40, HINGE[0] + 6, HINGE[1]), (x + 40, HINGE[0] + 6, HINGE[1]), 9, profile="weld-on hinge", group="frame")
        box("hinge leaf", "steel", (x - 40, 710, 841), (x + 40, 713, 867), "flat 3", group="frame", r=0.3)
    for x, side in ((x0 + 36, -1), (x1 - 36, 1)):      # gas struts inside the hood ends, clear of the 450 motor envelope
        hy, hz = rot(330, 980, HOOD_OPEN) if opened else (330, 980)
        fy, fz = 630, 857
        L = math.hypot(hy - fy, hz - fz)
        mid = (x, fy + (hy - fy) * 240 / L, fz + (hz - fz) * 240 / L)
        cyl("gas strut body", "black", (x, fy, fz), mid, 9, group="frame", profile="gas spring about 415/325, force to suit hood mass")
        cyl("gas strut rod", "zinc", mid, (x, hy, hz), 4, group="frame")
        cyl("strut ball stud hood", "zinc", (x, 330, 980), (x0 + 18 if side < 0 else x1 - 18, 330, 980), 6, group="hood")
        box("strut arm", "steel", (x0 - 3 if side < 0 else x1 - 3, 320, 970), (x0 + 3 if side < 0 else x1 + 3, 340, 990),
            "flat tab on hood hoop", group="hood", r=0.5)
        box("strut bracket", "steel", (x - 12, 618, 842.5), (x + 12, 645, 863), "bent flat 3 on rear deck", group="frame", r=0.5)


# ------------------------------------------------------------------------------------------------ tower
def tower():
    x0, x1, y0, y1 = 10, 410, 100, 460
    for y in (110, 610):
        tube("plinth long", "frame", (-10, y, 80), (430, y, 80), 60, 40, 3, "tower")
    for x in (20, 400):
        tube("plinth cross", "frame", (x, 140, 80), (x, 580, 80), 60, 40, 3, "tower")
    for x in (20, 400):
        for y in (110, 610):
            foot(min(x, 370), y, 62, "tower")
    sheet = "folded sheet 1.5"
    box("tower back", "paint_b", (x0, y1 - 1.5, 100), (x1, y1, 1600), sheet, group="tower", r=0.5)
    for xa, xb in ((x0, x0 + 1.5), (x1 - 1.5, x1)):
        box("tower side", "paint_b", (xa, y0, 100), (xb, y1 - 1.5, 1600), sheet, group="tower", r=0.5)
    box("tower roof", "paint_b", (x0, y0, 1600), (x1, y1, 1620), "folded sheet 1.5 cap", group="tower", shell=1.5, r=6)
    box("tower floor", "paint_b", (x0 + 1.5, y0, 100), (x1 - 1.5, y1 - 1.5, 101.5), sheet, group="tower", r=0.3)
    for x in (x0 + 1.5, x1 - 31.5):
        box("front post", "paint_b", (x, y0, 101.5), (x + 30, y0 + 1.5, 790), "folded return", group="tower", r=0.3)
    box("front sill", "paint_b", (x0 + 31.5, y0, 101.5), (x1 - 31.5, y0 + 1.5, 140), "folded return", group="tower", r=0.3)
    box("control fascia", "frame", (x0 + 1.5, y0 - 2, 790), (x1 - 1.5, y0, 1600), "sheet 2 removable panel", group="tower", r=0.5)
    # operator devices, top to bottom
    box("display", "screen", (55, 92, 1405), (365, 98, 1580), "7-13 inch HMI / monitor", "bought", "tower", r=2)
    t = lambda s, x, z, size, mat, al="LEFT": text(s, (x, 91, z), size, mat, "front", "tower", al)  # noqa: E731
    t("MotorPass", 72, 1556, 22, "ui")
    for i, (a, b) in enumerate((("Voltage", "-- V"), ("Current", "-- A"), ("Power", "-- W"), ("T1 / T2 / T3", "-- °C"))):
        t(a, 72, 1520 - 30 * i, 18, "ui_dim")
        t(b, 270, 1520 - 30 * i, 20, "ui")
    # control layout (>= 15 mm between every plate and label): lamps 1372, variac 1228, run row 1040, supply row 900
    S.lamp(52, 98, 1372, "lamp_green", "", "tower")
    S.lamp(368, 98, 1372, "lamp_amber", "", "tower")
    label("POWER", 62, 98, 1328, 13, 74)
    label("MOTOR LIVE", 350, 98, 1328, 13, 98)
    # variac dial (the shop variac sits on a shelf behind the fascia); caption printed on the dial face
    cyl("variac scale", "label", (210, 95, 1228), (210, 98, 1228), 108, "made", "tower", "printed dial D216", r=0.5)
    for i in range(11):
        a = math.radians(225 - 27 * i)
        text(str(i * 10), (210 + 88 * math.cos(a), 94, 1228 + 88 * math.sin(a)), 17, "ink", "front", "tower")
    text("VARIAC %", (210, 94, 1141), 19, "ink", "front", "tower")
    cyl("variac knob skirt", "black", (210, 82, 1228), (210, 95, 1228), 64, group="tower", profile="variac knob D128", r=4)
    cyl("variac knob", "black", (210, 46, 1228), (210, 82, 1228), 48, group="tower", r=10, seg=14)
    box("knob pointer", "label", (206, 44, 1236), (214, 46, 1274), "marker", "bought", "tower", r=0.5)
    S.button(70, 98, 1040, "green", "", "tower")
    S.button(170, 98, 1040, "red", "", "tower")
    label("START", 70, 98, 983, 18, 82)
    label("STOP", 170, 98, 983, 18, 82)
    S.estop(310, 98, 1040, "tower")
    # supply row: isolator, key, socket - labels under each
    box("isolator plate", "yellow", (30, 92, 850), (130, 98, 950), "lockable rotary isolator", "bought", "tower", r=4)
    cyl("isolator hub", "black", (80, 74, 900), (80, 92, 900), 30, group="tower")
    box("isolator handle", "red", (69, 50, 864), (91, 74, 936), "handle", "bought", "tower", r=7)
    cyl("key barrel", "zinc", (205, 84, 900), (205, 98, 900), 17, group="tower")
    box("key", "black", (202, 64, 886), (208, 84, 914), "key", "bought", "tower", r=2)
    box("output socket", "black", (295, 82, 855), (385, 98, 945), "socket with PE IP54", "bought", "tower", r=10)
    label("MAIN 0-I", 80, 98, 820, 17, 104)
    label("ENABLE", 205, 98, 820, 17, 90)
    label("MOTOR OUT", 338, 98, 820, 17, 118)
    box("variac shelf", "steel", (x0 + 1.5, 100, 1070), (x1 - 1.5, y1 - 1.5, 1072), "sheet 2", group="tower", r=0.3)
    box("variac (shop unit)", "steel", (110, 130, 1072), (310, 340, 1300), "existing variac, size TO MEASURE", "ref", "tower", r=40)
    cyl("beacon", "lamp_amber", (210, 280, 1620), (210, 280, 1682), 32, group="tower", profile="stack beacon D64", r=8)
    for z in (1450, 1480, 1510):
        box("vent louvre", "black", (x0 - 0.6, 180, z), (x0, 380, z + 10), "pressed louvre", "ref", "tower", r=0)


def electrics():
    """two compartments behind the lower door: mains above, SELV below, earthed steel partition between."""
    y_plate = 430
    box("mounting plate mains", "steel", (40, y_plate, 445), (380, y_plate + 2, 775), "sheet 2 galvanised", group="elec", r=0.3)
    box("earthed partition", "steel_brush", (11.5, 102, 425), (408.5, 458.5, 428), "sheet 3, bonded to PE", group="elec", r=0.3)
    box("mounting plate SELV", "steel", (40, y_plate, 145), (380, y_plate + 2, 405), "sheet 2", group="elec", r=0.3)

    def rail(z, xa=50):
        box("DIN rail", "zinc", (xa, y_plate - 8, z - 17), (370, y_plate, z + 17), "DIN 35", "bought", "elec", r=1)

    def dev(name, x, w, z, h, d, mat, txt, size=13):
        box(name, mat, (x, y_plate - 8 - d, z - h / 2), (x + w, y_plate - 8, z + h / 2), name, "bought", "elec", r=3)
        text(txt, (x + w / 2, y_plate - 9 - d, z - h / 2 + 10), size, "ink" if mat in ("label", "panel") else "white", "front", "elec")

    rail(700)
    dev("isolator 2P", 58, 36, 700, 85, 62, "panel", "ISO", 14)
    dev("RCD 30 mA type A", 104, 36, 700, 85, 62, "panel", "RCD", 14)
    dev("MCB", 150, 20, 700, 85, 62, "panel", "MCB", 9)
    dev("contactor", 182, 48, 700, 82, 80, "black", "K1", 16)
    dev("24 V relay E-stop/interlock", 244, 24, 700, 75, 60, "black", "K2", 10)
    for i in range(8):
        dev("terminal", 284 + 10.5 * i, 9.5, 700, 45, 40, "green" if i > 5 else "panel", "", 6)
    rail(540, 132)          # stops short of the SSR heat sink
    box("SSR heat sink", "zinc", (55, 375, 490), (125, 430, 600), "finned heat sink", "bought", "elec", r=1)
    for i in range(7):
        box("heat sink fin", "zinc", (56 + i * 11, 345, 490), (60 + i * 11, 375, 600), "fin", "bought", "elec", r=0.5)
    box("SSR", "black", (62, 318, 515), (118, 345, 575), "SSR with cover", "bought", "elec", r=3)
    text("SSR", (90, 316.5, 545), 16, "white", "front", "elec")
    dev("PZEM-004T v3", 170, 74, 540, 74, 30, "pcb", "PZEM-004T", 11)
    ring = [(300 + 26 * math.cos(a), 385, 540 + 26 * math.sin(a)) for a in (math.radians(i * 30) for i in range(13))]
    pipe("current transformer", "black", ring, 9, "bought", "elec", "PZEM split-core CT")
    pipe("CT primary loop", "red", [(240, 420, 663), (265, 400, 600), (300, 385, 540), (335, 370, 510), (330, 420, 480)], 3.5, "bought", "elec",
         "multi-turn loop")
    for k, (mat, dx) in enumerate((("red", 0), ("blue_pipe", 14), ("cable_gy", 28))):
        pipe("mains wiring", mat, [(76 + dx, 410, 657), (76 + dx, 415, 620), (140 + dx, 418, 610), (140 + dx, 420, 470), (150 + dx, 420, 440)], 3,
             "bought", "elec")
    label("MAINS 230 V", 210, 428, 750, 16, 130, "yellow", "ink", "elec")
    # SELV
    box("24 V supply", "zinc", (55, 370, 260), (165, 430, 385), "24 V DC PSU", "bought", "elec", r=4)
    text("24 V PSU", (110, 368.5, 320), 14, "ink", "front", "elec")
    box("Arduino Mega 2560", "pcb", (190, 410, 300), (292, 430, 354), "Arduino Mega 2560", "bought", "elec", r=2)
    text("MEGA 2560", (241, 408.5, 327), 12, "white", "front", "elec")
    for i in range(3):
        box("MAX6675", "red", (190 + 45 * i, 414, 240), (224 + 45 * i, 430, 280), "MAX6675 module", "bought", "elec", r=1.5)
        text(f"T{i + 1}", (207 + 45 * i, 412.5, 260), 13, "white", "front", "elec")
    box("USB isolator / hub", "black", (310, 400, 310), (375, 430, 350), "USB to PC", "bought", "elec", r=3)
    text("USB", (342, 398.5, 330), 14, "white", "front", "elec")
    pipe("USB cable", "cable", [(342, 415, 310), (342, 415, 200), (360, 440, 170), (360, 470, 170)], 4, "bought", "elec")
    for i in range(3):
        pipe("thermocouple tail", "cable_y", [(207 + 45 * i, 420, 240), (207 + 45 * i, 425, 175), (250, 455, 150), (250, 465, 150)], 2.5, "bought", "elec")
    label("SELV - SENSORS / LOGIC", 210, 428, 200, 14, 230, "label", "ink", "elec")
    for x in (80, 150, 220, 290):
        cyl("bottom gland", "black", (x, 420, 82), (x, 420, 100), 13, group="elec", profile="gland M20 IP68")
        cyl("gland locknut", "zinc", (x, 420, 101.5), (x, 420, 116), 15, group="elec", seg=6, profile="M20 locknut")
    for x, z in ((140, 160), (250, 150), (360, 170)):
        cyl("rear gland", "black", (x, 460, z), (x, 478, z), 13, group="elec", profile="gland M20 IP68")
    # door, hinged on the left edge
    box("electrics door", "panel", (41.5, 96, 142), (378.5, 100, 786), "door sheet 1.5 + 20 return, IP54 gasket", group="door", r=1)
    for z in (240, 680):
        cyl("door hinge", "zinc", (40, 97, z - 35), (40, 97, z + 35), 7, group="door")
    cyl("quarter turn lock", "zinc", (352, 84, 450), (352, 96, 450), 17, group="door")
    label("MotorPass", 210, 96, 660, 40, 260, "panel", "ink", "door")
    label(MODEL, 210, 96, 590, 28, 140, "panel", "ink", "door")
    label("BOLT TO FRAME BEFORE USE", 210, 96, 735, 15, 260, "yellow", "ink", "door")
    label("230 V INSIDE - ISOLATE AND LOCK OFF", 210, 96, 300, 15, 310, "yellow", "ink", "door")


def tools():
    S.insulation_tester(640, 200, 201.5)
    S.multimeter(960, 180, 201.5)
    S.clamp_meter(1200, 190, 201.5)
    for p in P[-20:]:
        if p["group"] == "tools":
            p["make"] = "ref"


# ------------------------------------------------------------------------------------------------ water module (MP-E1)
def water_module():
    """future provision on the RIGHT: no mains, no instruments fitted, loaded pump testing not done."""
    g = "water"
    x0, x1, y0, y1 = 1575, 2135, 60, 660
    for x in (x0 + 60, x1 - 60):
        for y in (y0 + 60, y1 - 60):
            cyl("castor wheel", "black", (x - 20, y, 55), (x + 20, y, 55), 55, group=g, profile="braked castor 110")
            box("castor bracket", "zinc", (x - 30, y - 25, 100), (x + 30, y + 25, 130), "castor top plate", "bought", g)
            for sx in (-1, 1):
                box("castor fork", "zinc", (x + sx * 22 - 3, y - 14, 45), (x + sx * 22 + 3, y + 14, 100), "fork", "bought", g, r=1)
    for y in (y0 + 20, y1 - 20):
        tube("module rail", "frame", (x0, y, 150), (x1, y, 150), 40, 40, 2, g)
        tube("module top rail", "frame", (x0 + 40, y, 740), (x1 - 40, y, 740), 40, 40, 2, g)
    for x in (x0 + 20, x1 - 20):
        tube("module cross", "frame", (x, y0 + 40, 150), (x, y1 - 40, 150), 40, 40, 2, g)
        tube("module top cross", "frame", (x, y0 + 40, 740), (x, y1 - 40, 740), 40, 40, 2, g)
        for y in (y0 + 20, y1 - 20):
            tube("module post", "frame", (x, y, 170), (x, y, 760), 40, 40, 2, g)
    box("bund tray", "steel_brush", (x0 + 40, y0 + 40, 170), (x1 - 40, y1 - 40, 172), "sheet 1.5, holds tank volume (check)", "made", g, r=0.3)
    for lo, hi in (((x0 + 40, y0 + 40, 172), (x1 - 40, y0 + 42, 252)), ((x0 + 40, y1 - 42, 172), (x1 - 40, y1 - 40, 252)),
                   ((x0 + 40, y0 + 42, 172), (x0 + 42, y1 - 42, 252)), ((x1 - 42, y0 + 42, 172), (x1 - 40, y1 - 42, 252))):
        box("bund wall", "steel_brush", lo, hi, "bent sheet 1.5", "made", g, r=0.3)
    box("tank", "water", (x0 + 80, y0 + 90, 172), (x1 - 80, y1 - 90, 540), "PE tank about 65 L with lid", "bought", g, r=40)
    cyl("tank lid", "black", (x0 + 190, y0 + 300, 540), (x0 + 190, y0 + 300, 562), 70, group=g)
    box("drip tray", "steel_brush", (x0, y0, 760), (x1, y1, 762), "sheet 1.5", "made", g, r=0.3)
    for lo, hi in (((x0, y0, 762), (x1, y0 + 2, 790)), ((x0, y1 - 2, 762), (x1, y1, 790)), ((x0, y0 + 2, 762), (x0 + 2, y1 - 2, 790)),
                   ((x1 - 2, y0 + 2, 762), (x1, y1 - 2, 790))):
        box("drip tray lip", "steel_brush", lo, hi, "bent lip", "made", g, r=0.3)
    box("pump mounting plate", "steel", (x0 + 110, y0 + 190, 800), (x1 - 170, y1 - 190, 810), "plate 10 slotted", "made", g, r=1)
    for x in (x0 + 140, x1 - 200):
        box("plate spacer", "steel", (x - 20, y0 + 220, 762), (x + 20, y1 - 220, 800), "RHS 40x40 offcut", "made", g, shell=3)
    for y in (y0 + 240, y1 - 240):
        box("mounting slot", "black", (x0 + 150, y - 7, 810), (x1 - 210, y + 7, 810.6), "slot 14", "ref", g, r=0)
    # suction: tank -> valve -> flexible hose to the pump inlet side of the plate
    pipe("suction riser", "blue_pipe", [(x0 + 100, y0 + 120, 540), (x0 + 100, y0 + 120, 870), (x0 + 100, y0 + 300, 870), (x0 + 130, y0 + 300, 870)],
         21, "bought", g, "suction hose DN32")
    cyl("suction union", "zinc", (x0 + 130, y0 + 300, 870), (x0 + 160, y0 + 300, 870), 30, group=g, profile="union, capped")
    cyl("ball valve body", "zinc", (x0 + 100, y0 + 120, 640), (x0 + 100, y0 + 120, 705), 32, group=g, profile="ball valve DN32")
    box("ball valve lever", "red", (x0 + 93, y0 + 40, 665), (x0 + 107, y0 + 120, 678), "lever", "bought", g)
    # delivery: union -> pressure tapping -> flow meter spool -> throttle valve -> return to tank
    yb = y1 - 110
    cyl("delivery union", "zinc", (x1 - 200, y0 + 300, 870), (x1 - 170, y0 + 300, 870), 28, group=g, profile="union, capped")
    pipe("delivery hose", "blue_pipe", [(x1 - 170, y0 + 300, 870), (x1 - 110, y0 + 300, 870), (x1 - 110, yb, 870), (x1 - 190, yb, 870)], 18, "bought", g,
         "delivery hose DN25")
    cyl("pressure tapping", "zinc", (x1 - 110, y0 + 390, 870), (x1 - 110, y0 + 390, 935), 11, group=g, profile="tee, capped: pressure sensor NOT FITTED")
    cyl("tapping cap", "red", (x1 - 110, y0 + 390, 935), (x1 - 110, y0 + 390, 952), 17, group=g)
    cyl("flow meter spool", "zinc", (x1 - 190, yb, 870), (x1 - 350, yb, 870), 20, group=g, profile="spool piece: flow meter NOT FITTED")
    for x in (x1 - 190, x1 - 350):
        cyl("spool flange", "zinc", (x - 6, yb, 870), (x + 6, yb, 870), 36, group=g)
    pipe("return hose", "blue_pipe", [(x1 - 356, yb, 870), (x0 + 150, yb, 870), (x0 + 150, yb, 650), (x0 + 150, y1 - 140, 540)], 18, "bought", g,
         "return hose DN25")
    cyl("throttle valve", "zinc", (x0 + 150, yb, 690), (x0 + 150, yb, 750), 27, group=g, profile="gate valve")
    cyl("throttle handwheel", "red", (x0 + 150, yb - 62, 720), (x0 + 150, yb - 50, 720), 34, group=g)
    cyl("throttle stem", "zinc", (x0 + 150, yb - 50, 720), (x0 + 150, yb - 27, 720), 6, group=g)
    # splash shields: station side and rear
    box("splash shield station side", "glazing", (x0 + 4, y0 + 40, 790), (x0 + 8, y1 - 40, 1150), "polycarbonate 4", "bought", g, r=0)
    box("splash shield rear", "glazing", (x0 + 40, y1 - 8, 790), (x1 - 40, y1 - 4, 1150), "polycarbonate 4", "bought", g, r=0)
    for x, y in ((x0 + 8, y0 + 44), (x0 + 8, y1 - 50), (x1 - 44, y1 - 20)):
        tube("shield post", "yellow", (x + 8, y, 762), (x + 8, y, 1150), 16, 16, 1.5, g)
    # docking latch to the station's right-hand legs
    for y in (65, 685):
        box("striker plate", "steel", (1540, y - 20, 700), (1548, y + 20, 740), "plate 8 on station leg", "made", "frame")
    for y in (y0 + 20, y1 - 20):
        box("docking latch", "yellow", (1548, y - 12, 708), (x0, y + 12, 732), "over-centre latch", "bought", g, r=3)
    box("module front panel", "panel", (x0 + 40, y0 - 1.5, 570), (x1 - 40, y0, 715), "sheet 1.5", "made", g, r=0.5)
    cx = (x0 + x1) / 2
    label("WATER MODULE (MP-E1)", cx, y0 - 1.5, 678, 27, 440, "panel", "ink", g)
    label("DESIGN PROVISION - LOADED PUMP TEST NOT DONE", cx, y0 - 1.5, 625, 15, 440, "yellow", "ink", g)
    label("NO MAINS ON THIS MODULE", cx, y0 - 1.5, 592, 13, 250, "label", "ink", g)


def build(module=False, opened=()):
    global MODEL
    MODEL = "MP-E1" if module else "MP-B1"
    P.clear()
    opened = set(opened)
    frame()
    inertia_base()
    motor_and_sensors()
    hood("hood" in opened)
    tower()
    electrics()
    tools()
    if module:
        water_module()
    groups = {}
    if "hood" in opened:
        groups["hood"] = dict(rot_axis="X", angle=-HOOD_OPEN, about=(0, HINGE[0], HINGE[1]))
    if "door" in opened:
        groups["door"] = dict(rot_axis="Z", angle=-115, about=(40, 97, 0))
    # the shared button/lamp helpers emit empty captions; captions here are set by label()
    return [dict(p) for p in P if p["name"] not in ("label plate ", "text ")], {"groups": groups, "bed": BED, "centre": (CX, CY)}


# ------------------------------------------------------------------------------------------------ checks
STEEL = {"paint_b", "frame", "panel", "steel", "steel_brush", "yellow", "mesh", "base_steel", "zinc"}


def mass_kg(parts, groups):
    """made steel parts in the given groups (+ concrete if 'ibase')."""
    sel = [p for p in parts if p["group"] in groups]
    steel = [dict(p, group="x") for p in sel if p["make"] == "made" and p["mat"] in STEEL]
    v = 0.0
    for p in steel:
        if p.get("area"):
            (u0, v0), (u1, v1) = (min(q[0] for q in p["pts"]), min(q[1] for q in p["pts"])), (max(q[0] for q in p["pts"]), max(q[1] for q in p["pts"]))
            v += p["area"] * math.hypot(u1 - u0, v1 - v0)
        elif p["kind"] == "pipe":
            w = p.get("wall") or p["rad"]
            v += math.pi * (p["rad"] ** 2 - (p["rad"] - w) ** 2) * sum(math.dist(a, b) for a, b in zip(p["pts"], p["pts"][1:]))
        elif p["kind"] == "cyl":
            v += math.pi * p["rad"] ** 2 * math.dist(p["p0"], p["p1"])
        else:
            v += S.steel_mass([p], {p["mat"]}) / 7850e-9
    conc = sum(math.prod(h - l for l, h in zip(p["lo"], p["hi"])) for p in sel if p["mat"] == "concrete")
    return v * 7850e-9 + conc * 2350e-9


def aabb(p):
    if p["kind"] == "box":
        return p["lo"], p["hi"]
    if p["kind"] == "tube":
        a, b = p["p0"], p["p1"]
        ax = [i for i in range(3) if abs(a[i] - b[i]) > 1e-6]
        if len(ax) != 1:
            return None
        # same frame as the Blender builder: u = up x axis, v = axis x u
        sizes = {0: (None, p["w"], p["h"]), 1: (p["w"], None, p["h"]), 2: (p["w"], p["h"], None)}[ax[0]]
        lo = [min(a[i], b[i]) - (sizes[i] or 0) / 2 for i in range(3)]
        hi = [max(a[i], b[i]) + (sizes[i] or 0) / 2 for i in range(3)]
        return lo, hi
    return None


def overlaps(parts, tol=0.6):
    """axis-aligned made box/tube pairs that share volume. Intended: caps/devices are excluded by construction."""
    boxes = [(p["name"], p["group"], aabb(p)) for p in parts if p["make"] == "made" and aabb(p)]
    out = []
    for i, (n, g, (lo, hi)) in enumerate(boxes):
        for m, h, (lo2, hi2) in boxes[i + 1:]:
            d = [min(hi[k], hi2[k]) - max(lo[k], lo2[k]) for k in range(3)]
            if min(d) > tol and not n.startswith("label") and not m.startswith("label"):
                out.append((n, m, [round(x, 1) for x in d]))
    return out


if __name__ == "__main__":
    for module in (False, True):
        parts, info = build(module)
        assert all(p["name"] and p["profile"] for p in parts)
        o = overlaps(parts)
        print("MP-E1" if module else "MP-B1", len(parts), "parts | frame+guard %.0f kg | tower steel %.0f kg | inertia base %.0f kg%s | overlaps %d"
              % (mass_kg(parts, {"frame", "hood", "clamp", "mounts"}), mass_kg(parts, {"tower", "door", "elec"}), mass_kg(parts, {"ibase"}),
                 " | water frame+trays %.0f kg" % mass_kg(parts, {"water"}) if module else "", len(o)))
        for row in o[:25]:
            print("   ", row)
        assert 120 <= mass_kg(parts, {"ibase"}) <= 160
        assert mass_kg(parts, {"frame", "hood", "clamp", "mounts"}) <= 130
