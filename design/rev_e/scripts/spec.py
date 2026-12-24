"""MotorPass Rev E - single parametric spec (pure Python, no bpy / FreeCAD). PHASE 1: three concepts.

Units mm. X = along the bed (left -> right), Y = front (0) -> rear, Z = up from the workshop floor.
CONCEPT - NOT FOR MANUFACTURE. Nothing here is built or tested.

build(concept, module=False, opened=True) -> list of part dicts:
  name, mat, kind (tube|box|cyl|prism|pipe|text), geometry keys, profile (text), make ('made'|'bought'|'ref'),
  group, shell (mm wall used only for the mass estimate of closed folded-sheet shapes)
'ref' = reference object that is not part of the station (motor under test, instruments, laptop).
"""
import math

BED = 850          # work height, top of the clamp rails (REQUIREMENTS.md: 800-850)
P = []             # parts of the concept being built


def part(name, mat, kind, make="made", group="base", **kw):
    P.append(dict(name=name, mat=mat, kind=kind, make=make, group=group, **kw))
    return P[-1]


def box(name, mat, lo, hi, profile="sheet 2", make="made", group="base", r=2.0, shell=None):
    return part(name, mat, "box", make, group, lo=lo, hi=hi, profile=profile, r=r, shell=shell)


def tube(name, mat, p0, p1, w, h, t, group="base", r=None):
    return part(name, mat, "tube", "made", group, p0=p0, p1=p1, w=w, h=h, t=t,
                r=r if r is not None else 2 * t, profile=f"{'SHS' if w == h else 'RHS'} {w}x{h}x{t}")


def cyl(name, mat, p0, p1, rad, make="bought", group="base", profile="", r=1.5, seg=48, r2=None):
    return part(name, mat, "cyl", make, group, p0=p0, p1=p1, rad=rad, r=r, seg=seg, r2=r2,
                profile=profile or f"round D{2 * rad}")


def prism(name, mat, plane, pts, a, b, profile="folded sheet 2", make="made", group="base", r=3.0, shell=None):
    """polygon in plane 'yz' | 'xz' | 'xy', extruded from a to b along the third axis."""
    return part(name, mat, "prism", make, group, plane=plane, pts=pts, a=a, b=b, profile=profile, r=r, shell=shell)


def pipe(name, mat, pts, rad, make="bought", group="base", profile=""):
    return part(name, mat, "pipe", make, group, pts=pts, rad=rad, profile=profile or f"round D{2 * rad}")


def text(s, at, size, mat="ink", face="front", group="base", align="CENTER"):
    """flat lettering lying on a surface. face: front (-Y), top, left (-X), right (+X)."""
    return part("text " + s, mat, "text", "made", group, s=s, at=at, size=size, face=face, align=align,
                profile="printed label")


def plate_label(s, x, y, z, size=26, w=None, mat="label", ink="ink", group="base"):
    """label plate on a front face at depth y, centred on x,z."""
    w = w or len(s) * size * 0.66 + 24
    box("label plate " + s, mat, (x - w / 2, y - 1.5, z - size * 0.9), (x + w / 2, y, z + size * 0.9),
        "label 1", "bought", group, r=0.5)
    text(s, (x, y - 2.2, z), size, ink, "front", group)


# ------------------------------------------------------------------ bought hardware, shared by all concepts
def level_foot(x, y, z_top, group="base"):
    cyl("foot pad", "black", (x, y, 0), (x, y, 26), 48, group=group, profile="levelling foot M16, pad D96", r=6)
    cyl("foot stud", "zinc", (x, y, 26), (x, y, z_top), 10, group=group)
    cyl("foot nut", "zinc", (x, y, z_top - 22), (x, y, z_top - 6), 20, group=group, seg=6)


def estop(x, y, z, group="base"):
    """front-facing E-stop on yellow box; y = mounting face."""
    box("e-stop box", "yellow", (x - 55, y - 45, z - 55), (x + 55, y, z + 55), "enclosure 110x110", "bought", group, r=8)
    cyl("e-stop collar", "black", (x, y - 58, z), (x, y - 45, z), 30, group=group)
    cyl("e-stop head", "red", (x, y - 90, z), (x, y - 58, z), 38, group=group, profile="E-stop mushroom D76", r=10)
    text("EMERGENCY STOP", (x, y - 46, z + 45), 10.5, "ink", "front", group)


def button(x, y, z, mat, cap, group="base"):
    cyl("button bezel", "zinc", (x, y - 8, z), (x, y, z), 27, group=group)
    cyl("button " + cap, mat, (x, y - 22, z), (x, y - 8, z), 21, group=group, profile="push button 40", r=4)
    plate_label(cap, x, y, z - 52, 17, 96, group=group)


def lamp(x, y, z, mat, cap, group="base"):
    cyl("lamp bezel", "black", (x, y - 8, z), (x, y, z), 18, group=group)
    cyl("lamp " + cap, mat, (x, y - 18, z), (x, y - 8, z), 13, group=group, profile="pilot lamp 22", r=4)
    plate_label(cap, x, y, z - 36, 13, 74, group=group)


def variac_knob(x, y, z, group="base"):
    """the shop's variac sits behind the panel; big knob and 0-100 % scale on the panel face y."""
    cyl("variac scale", "label", (x, y - 3, z), (x, y, z), 105, "made", group, "printed dial D210", r=0.5)
    for i in range(11):
        a = math.radians(225 - 27 * i)
        px, pz = x + 86 * math.cos(a), z + 86 * math.sin(a)
        text(str(i * 10), (px, y - 4, pz), 15, "ink", "front", group)
    cyl("variac knob skirt", "black", (x, y - 16, z), (x, y - 3, z), 64, group=group, profile="variac knob D128", r=4)
    cyl("variac knob", "black", (x, y - 52, z), (x, y - 16, z), 50, group=group, r=10, seg=14)
    box("knob pointer", "label", (x - 4, y - 54, z + 8), (x + 4, y - 52, z + 48), "marker", "bought", group, r=0.5)
    plate_label("VARIAC  OUTPUT %", x, y, z - 130, 19, 210, group=group)


def socket(x, y, z, cap, group="base"):
    box("socket body", "black", (x - 45, y - 18, z - 45), (x + 45, y, z + 45), "surface socket", "bought", group, r=10)
    cyl("socket face", "label", (x, y - 20, z), (x, y - 18, z), 30, group=group)
    for dx in (-12, 12):
        cyl("socket pin", "black", (x + dx, y - 21, z), (x + dx, y - 20, z), 5, group=group, r=0.5)
    plate_label(cap, x, y, z - 62, 14, 130, group=group)


def isolator(x, y, z, group="base"):
    box("isolator plate", "yellow", (x - 50, y - 6, z - 50), (x + 50, y, z + 50), "rotary isolator", "bought", group, r=4)
    cyl("isolator hub", "black", (x, y - 24, z), (x, y - 6, z), 30, group=group)
    box("isolator handle", "red", (x - 11, y - 48, z - 36), (x + 11, y - 24, z + 36), "handle", "bought", group, r=7)
    plate_label("MAIN  0-I", x, y, z - 68, 16, 120, group=group)


def bar_handle(x0, x1, y, z, group="base", stand=45):
    pipe("handle", "zinc", [(x0, y, z), (x0, y - stand, z), (x1, y - stand, z), (x1, y, z)], 11, group=group,
         profile="handle tube D22")


def motor(cx, cy, z0):
    """reference motor under test, about IEC frame 90, B3 foot, shaft along +X."""
    H, R, L = 90, 92, 230
    zc = z0 + H + 6
    cyl("motor frame", "motor", (cx - L / 2, cy, zc), (cx + L / 2, cy, zc), R - 12, "ref", "motor", r=3)
    for i in range(22):
        a = 2 * math.pi * i / 22
        if math.sin(a) < -0.8:
            continue
        dy, dz = math.cos(a) * R, math.sin(a) * R
        pipe("motor fin", "motor", [(cx - L / 2 + 8, cy + dy * .93, zc + dz * .93), (cx + L / 2 - 8, cy + dy * .93, zc + dz * .93)],
             6, "ref", "motor")
    for x0 in (cx - L / 2 - 26, cx + L / 2):
        cyl("motor end shield", "motor", (x0, cy, zc), (x0 + 26, cy, zc), R, "ref", "motor", r=6)
    cyl("fan cowl", "cowl", (cx - L / 2 - 96, cy, zc), (cx - L / 2 - 26, cy, zc), R + 2, "ref", "motor", r=14)
    cyl("shaft", "zinc", (cx + L / 2 + 26, cy, zc), (cx + L / 2 + 92, cy, zc), 12, "ref", "motor")
    box("terminal box", "motor", (cx - 55, cy - 50, zc + R - 14), (cx + 55, cy + 50, zc + R + 36), "cast", "ref", "motor", r=10)
    for sx in (-1, 1):
        box("motor foot", "motor", (cx + sx * 62 - 22, cy - 90, z0), (cx + sx * 62 + 22, cy + 90, z0 + 14), "cast", "ref", "motor", r=3)
        box("foot web", "motor", (cx + sx * 62 - 8, cy - 52, z0 + 14), (cx + sx * 62 + 8, cy + 52, z0 + 40), "cast", "ref", "motor")


def inertia_base(cx, cy, support_top):
    """REQUIREMENTS.md s.2: 900 x 500 x 100 welded tray filled with concrete, floating on 4 rubber buffers.
    Nothing else may touch it (>= 15 mm all round). support_top = top of the frame member under each mount."""
    x0, x1, y0, y1, z0, z1 = cx - 450, cx + 450, cy - 250, cy + 250, BED - 130, BED - 30
    for y in (y0 + 25, y1 - 25):
        tube("base tray side", "base_steel", (x0, y, z0 + 50), (x1, y, z0 + 50), 50, 100, 4, "ibase")
    for x in (x0 + 25, x1 - 25, cx - 150, cx + 150):
        tube("base tray cross", "base_steel", (x, y0 + 40, z0 + 50), (x, y1 - 40, z0 + 50), 50, 100, 4, "ibase")
    box("base tray bottom", "base_steel", (x0 + 4, y0 + 4, z0), (x1 - 4, y1 - 4, z0 + 2), "sheet 2", group="ibase", r=0.3)
    box("concrete fill", "concrete", (x0 + 45, y0 + 45, z0 + 2), (x1 - 45, y1 - 45, z1 + 1), "concrete, studs welded in", group="ibase", r=1)
    for y in (cy - 120, cy + 120):
        box("longitudinal seat rail", "steel_brush", (x0 + 6, y - 30, z1 - 4), (x1 - 6, y + 30, z1 + 4), "plate 6 welded to tray", group="ibase", r=1)
        box("T-slot", "black", (x0 + 30, y - 6, z1 + 4), (x1 - 30, y + 6, z1 + 4.6), "slot 11", "ref", "ibase", r=0)
    for dx in (-250, 250):
        for side in (-1, 1):
            y = cy + side * 285
            box("mount bracket", "base_steel", (cx + dx - 45, min(cy + side * 250, y + side * 32), BED - 85),
                (cx + dx + 45, max(cy + side * 250, y + side * 32), BED - 75), "plate 10, welded to tray", group="ibase", r=1)
            cyl("rubber buffer", "rubber", (cx + dx, y, support_top + 6), (cx + dx, y, BED - 91), 30, group="mounts",
                profile="buffer D60x40, 70-110 N/mm", r=8)
            for za, zb in ((support_top, support_top + 6), (BED - 91, BED - 85)):
                cyl("buffer washer", "zinc", (cx + dx, y, za), (cx + dx, y, zb), 32, group="mounts", r=1)
            cyl("mount stud and fail-safe nut M12", "zinc", (cx + dx, y, BED - 75), (cx + dx, y, BED - 55), 11, group="mounts", seg=6)
    for x in (x0 + 60, x1 - 60):
        cyl("lifting eye M12", "zinc", (x, y1 - 30, z1), (x, y1 - 30, z1 + 14), 13, group="ibase")


def clamps_and_sensors(cx, cy, z0, tc_from):
    """two cross slot-rails slide on the base and take the foot bolts (M6-M10); 3 thermocouples + MPU6050."""
    for sx in (-1, 1):
        x = cx + sx * 62
        for y0, y1 in ((cy - 170, cy - 10), (cy + 10, cy + 170)):
            box("cross clamp rail", "steel_brush", (x - 30, y0, z0 - 26), (x + 30, y1, z0), "flat 60x26, open slot 11", group="clamp", r=2)
        box("rail bridge", "steel_brush", (x - 30, cy - 10, z0 - 26), (x + 30, cy + 10, z0 - 14), "flat", group="clamp", r=1)
        for sy in (-1, 1):
            y = cy + sy * 76
            cyl("foot bolt washer", "zinc", (x, y, z0 + 14), (x, y, z0 + 17), 14, group="clamp")
            cyl("foot bolt M8", "zinc", (x, y, z0 + 17), (x, y, z0 + 27), 9, group="clamp", seg=6)
            cyl("rail hold-down knob", "yellow", (x, cy + sy * 152, z0), (x, cy + sy * 152, z0 + 26), 18, group="clamp", profile="star knob M10", seg=10, r=4)
    box("accelerometer MPU6050", "pcb", (cx + 44, cy - 88, z0 + 14), (cx + 84, cy - 64, z0 + 28), "module on magnet base", "bought", "motor", r=3)
    tx, ty, tz = tc_from
    box("sensor junction box", "black", (tx - 80, ty - 30, tz), (tx + 80, ty + 20, tz + 60), "ABS box", "bought", r=6)
    plate_label("T1  T2  T3  ACC", tx, ty - 30, tz + 34, 14, 150)
    zc = z0 + 96
    for i, end in enumerate(((cx - 20, cy + 20, zc + 128), (cx + 80, cy + 70, zc + 55), (cx - 150, cy + 60, zc + 72))):
        sx = tx - 50 + 33 * i
        pipe(f"thermocouple T{i + 1}", "cable_y", [(sx, ty - 20, tz + 60), (sx, ty - 40, tz + 190 + 15 * i), end], 4)
    pipe("accelerometer cable", "cable", [(tx + 55, ty - 20, tz + 60), (cx + 120, cy + 30, z0 + 70), (cx + 70, cy - 70, z0 + 28)], 4)


def key_switch(x, y, z, group="base"):
    cyl("key barrel", "zinc", (x, y - 14, z), (x, y, z), 17, group=group)
    box("key", "black", (x - 3, y - 34, z - 14), (x + 3, y - 14, z + 14), "key", "bought", group, r=2)
    plate_label("ENABLE", x, y, z - 40, 14, 80, group=group)


def earth_braid(x, y, z):
    pipe("earth braid", "cable_gy", [(x, y, z), (x - 20, y, z - 80), (x - 70, y, z - 90), (x - 90, y, z - 40)], 7, profile="braid 16 mm2")


def clamp_meter(x, y, z):
    box("clamp meter", "red", (x, y, z), (x + 75, y + 150, z + 38), "UNI-T clamp meter", "ref", "tools", r=16)
    pipe("clamp jaw", "black", [(x + 12, y + 150, z + 19), (x + 4, y + 195, z + 19), (x + 38, y + 222, z + 19),
                                (x + 71, y + 195, z + 19), (x + 63, y + 150, z + 19)], 9, "ref", "tools")


def insulation_tester(x, y, z):
    box("insulation tester", "orange", (x, y, z), (x + 170, y + 130, z + 75), "TES-1600", "ref", "tools", r=14)
    box("tester screen", "screen", (x + 35, y + 30, z + 75), (x + 135, y + 85, z + 77), "lcd", "ref", "tools")


def multimeter(x, y, z):
    box("multimeter", "yellow", (x, y, z), (x + 95, y + 185, z + 45), "multimeter", "ref", "tools", r=18)
    box("meter screen", "screen", (x + 16, y + 110, z + 45), (x + 79, y + 160, z + 47), "lcd", "ref", "tools")
    cyl("meter dial", "black", (x + 48, y + 62, z + 45), (x + 48, y + 62, z + 58), 27, "ref", "tools")


def screen_ui(x0, x1, y, z0, z1, group="base"):
    box("display glass", "screen", (x0, y - 2, z0), (x1, y, z1), "screen", "ref", group, r=1)
    h, w = z1 - z0, x1 - x0
    text("MotorPass", (x0 + 18, y - 3, z1 - h * .13), h * .11, "ui", "front", group, "LEFT")
    for i, (a, b) in enumerate((("Voltage", "-- V"), ("Current", "-- A"), ("Power", "-- W"), ("T1 T2 T3", "-- °C"))):
        zz = z1 - h * (.33 + .17 * i)
        text(a, (x0 + 18, y - 3, zz), h * .08, "ui_dim", "front", group, "LEFT")
        text(b, (x0 + w * .68, y - 3, zz), h * .095, "ui", "front", group, "LEFT")


def water_module(x0, y0, side, dock_z=700):
    """FUTURE provision only: tank cart with a pump seat and pipe stubs. No flow or pressure instrument."""
    x1, y1 = x0 + 520, y0 + 640
    for x in (x0 + 55, x1 - 55):
        for y in (y0 + 60, y1 - 60):
            cyl("castor wheel", "black", (x - 18, y, 55), (x + 18, y, 55), 55, group="water", profile="castor 110")
            box("castor fork", "zinc", (x - 28, y - 22, 55), (x + 28, y + 22, 130), "castor bracket", "bought", "water")
    for y in (y0 + 25, y1 - 25):
        tube("module rail", "frame", (x0, y, 150), (x1, y, 150), 50, 40, 2, "water")
    for x in (x0 + 25, x1 - 25):
        tube("module cross", "frame", (x, y0 + 45, 150), (x, y1 - 45, 150), 40, 40, 2, "water")
        for y in (y0 + 25, y1 - 25):
            tube("module post", "frame", (x, y, 170), (x, y, 760), 40, 40, 2, "water")
    box("tank", "water", (x0 + 55, y0 + 55, 172), (x1 - 55, y1 - 55, 560), "PE tank about 65 L", "bought", "water", r=40, shell=None)
    box("drip tray", "steel_brush", (x0, y0, 760), (x1, y1, 778), "folded sheet 1.5", "made", "water", r=4)
    box("pump seat plate", "steel", (x0 + 90, y0 + 170, 778), (x1 - 90, y1 - 170, 794), "plate 10", "made", "water")
    pipe("suction pipe", "blue_pipe", [(x0 + 130, y0 + 120, 560), (x0 + 130, y0 + 120, 900), (x0 + 250, y0 + 200, 900)], 24, group="water")
    pipe("return pipe", "blue_pipe", [(x1 - 130, y1 - 140, 900), (x1 - 130, y1 - 90, 900), (x1 - 130, y1 - 90, 560)], 24, group="water")
    cyl("valve body", "zinc", (x0 + 130, y0 + 120, 640), (x0 + 130, y0 + 120, 710), 36, group="water")
    box("valve lever", "red", (x0 + 122, y0 + 40, 668), (x0 + 138, y0 + 120, 682), "lever", "bought", "water")
    box("module front panel", "panel", (x0 + 40, y0 + 2, 560), (x1 - 40, y0 + 5, 740), "sheet 1.5", "made", "water")
    plate_label("WATER MODULE", (x0 + x1) / 2, y0 + 2, 680, 34, 380, "label", "ink", "water")
    plate_label("FUTURE PROVISION - NOT FITTED", (x0 + x1) / 2, y0 + 2, 610, 20, 380, "yellow", "ink", "water")
    dx = x1 if side == "left" else x0
    for y in (y0 + 160, y1 - 160):
        box("dock tongue", "yellow", (dx - 40, y - 20, dock_z), (dx + 40, y + 20, dock_z + 25), "flat 40x10", "made", "water")


# ------------------------------------------------------------------ concept A: two pedestals, clamshell hood
def concept_A():
    """'CLAMSHELL' - folded-sheet end pedestal + control head, bed bridge between, rear-hinged hood."""
    # left pedestal, tapered side profile (no bracing: the rear shear panel does that job)
    side = [(20, 60), (720, 60), (690, BED - 40), (60, BED - 40)]
    prism("left pedestal", "paint_a", "yz", side, 0, 90, shell=1.5, r=14)
    for y in (90, 650):
        level_foot(45, y, 62)
        level_foot(1545, y, 62)
    # control head: ONE side profile from floor to console, so the console is not perched
    head = [(20, 60), (720, 60), (700, 1180), (300, 1180), (40, 930), (40, BED - 60)]
    prism("control head", "paint_a", "yz", head, 1110, 1590, shell=1.5, r=12)
    box("head plinth", "frame", (1125, 14, 75), (1575, 22, 190), "sheet 2", r=2)
    # separate frame carrying the floating inertia base
    for y in (75, 645):
        tube("frame rail under base", "frame", (90, y, 660), (1110, y, 660), 40, 80, 3)
    for x in (130, 1070):
        tube("frame cross", "frame", (x, 95, 640), (x, 625, 640), 40, 40, 2)
    inertia_base(600, 360, 700)
    earth_braid(190, 600, 740)
    box("rear shear panel", "paint_a", (90, 668, 180), (1110, 669.5, 640), "sheet 1.5 bent edges", r=0.5)
    tube("low stretcher rear", "frame", (90, 650, 180), (1110, 650, 180), 30, 50, 2)
    tube("low stretcher front", "frame", (90, 110, 180), (1110, 110, 180), 30, 50, 2)
    box("tool shelf", "steel", (90, 130, 205), (1110, 655, 206.5), "sheet 1.5 lipped", r=0.5)
    box("shelf lip", "frame", (90, 128, 205), (1110, 130, 245), "bent lip", r=0.5)
    insulation_tester(180, 210, 216)
    multimeter(440, 190, 216)
    clamp_meter(620, 200, 216)
    box("tool drawer", "panel", (760, 70, 440), (1090, 74, 570), "drawer front sheet 1.5", r=2)
    box("drawer body", "steel", (770, 74, 450), (1080, 520, 560), "sheet 1", shell=1.0)
    bar_handle(840, 1010, 70, 530)
    plate_label("LEADS + PROBES", 925, 70, 475, 18)
    box("drawer casing", "frame", (750, 80, 425), (1100, 540, 620), "sheet 1.5 hung from frame", shell=1.5, r=4)
    text("MotorPass", (-1.5, 370, 640), 92, "white", "left")
    text("MP-B1", (-1.5, 370, 540), 54, "yellow", "left")
    motor(600, 360, BED)
    clamps_and_sensors(600, 360, BED, (290, 650, BED - 40))
    # hood: rear hinged, profile in yz
    outer = [(45, BED + 8), (45, 1070), (215, 1310), (590, 1310), (690, 1180), (690, BED + 90)]
    for x in (105, 1075):
        pipe("hood end frame", "yellow", [(x, y, z) for y, z in outer], 17, "made", "hood", "tube D34x2")
        prism("hood end pane", "glazing", "yz", outer, x - 3, x + 3, "polycarbonate 6", "bought", "hood", r=0)
    for y, z in (outer[0], outer[1], outer[2], outer[3], outer[4]):
        pipe("hood rail", "yellow", [(105, y, z), (1075, y, z)], 17, "made", "hood", "tube D34x2")
    for k, (a, b) in enumerate(zip(outer[:-1], outer[1:])):
        d = (b[0] - a[0], b[1] - a[1])
        n = math.hypot(*d)
        o = (-d[1] / n * 3, d[0] / n * 3)
        prism(f"hood pane {k}", "mesh" if k >= 3 else "glazing", "yz",
              [a, b, (b[0] + o[0], b[1] + o[1]), (a[0] + o[0], a[1] + o[1])], 122, 1058,
              "perforated sheet 1.5" if k >= 3 else "polycarbonate 6", "made" if k >= 3 else "bought", "hood", r=0)
    pipe("hood handle", "black", [(330, 30, 905), (330, -20, 905), (850, -20, 905), (850, 30, 905)], 18, "bought", "hood")
    plate_label("ROTATING SHAFT - CLOSE HOOD BEFORE START", 590, 25, 1040, 24, 640, "yellow", "ink", "hood")
    for x in (140, 1040):
        cyl("hood hinge", "zinc", (x - 30, 693, BED + 80), (x + 30, 693, BED + 80), 16, profile="lift-off hinge")
    box("interlock switch", "black", (1076, 50, BED + 2), (1108, 110, BED + 70), "guard interlock", "bought", r=5)
    box("interlock tongue", "red", (1052, 30, BED + 20), (1100, 46, BED + 48), "actuator key", "bought", "hood", r=3)
    # control deck: vertical apron (y=40) + sloped deck with variac + screen housing
    isolator(1190, 40, 770)
    estop(1500, 40, 780)
    button(1305, 40, 800, "green", "START")
    button(1405, 40, 800, "red", "STOP")
    key_switch(1305, 40, 680)
    socket(1210, 20, 520, "MOTOR OUTPUT")
    socket(1360, 20, 520, "CURRENT LOOP")
    box("electrics door", "panel", (1130, 14, 230), (1570, 22, 410), "door sheet 1.5 + 2 hinges", r=3)
    for z in (260, 380):
        cyl("door hinge", "zinc", (1128, 16, z - 25), (1128, 16, z + 25), 9)
    cyl("door quarter turn", "zinc", (1540, 6, 320), (1540, 14, 320), 18)
    plate_label("ELECTRICS: RCD  MCB  SSR  MEGA  PZEM", 1350, 14, 320, 18, 340)
    text("MotorPass  MP-B1", (1350, 17, 135), 36, "white", "front")
    # sloped deck (about 44 deg) carries the variac dial: modelled as its own rotated group
    variac_knob(1280, 0, 0, "deck")
    lamp(1470, 0, 70, "lamp_green", "POWER ON", "deck")
    lamp(1470, 0, -40, "lamp_amber", "MOTOR LIVE", "deck")
    box("screen housing", "paint_a", (1115, 470, 1180), (1585, 560, 1520), "folded sheet 1.5", shell=1.2, r=16)
    screen_ui(1145, 1555, 470, 1210, 1490)
    cyl("beacon stem", "zinc", (1540, 520, 1520), (1540, 520, 1590), 12)
    cyl("beacon", "lamp_amber", (1540, 520, 1590), (1540, 520, 1660), 34, r=10)
    return {"groups": {"deck": dict(translate=(0, 170, 1055), rot_x=-46, about=(0, 0, 0)),
                       "hood": dict(open_rot_x=-58, about=(0, 693, BED + 80))},
            "width": 1590, "depth": 720, "module": (-540, 40, "left")}


# ------------------------------------------------------------------ concept B: tower console + lift sash
def concept_B():
    """'TOWER' - full-height control column, open cantilever bed with one end frame, vertical lift sash."""
    # column
    box("column base", "frame", (-20, 40, 40), (440, 660, 100), "sheet 3 + RHS skirt", shell=3, r=6)
    for x in (30, 390):
        for y in (90, 610):
            level_foot(x, y, 42)
    box("column body", "paint_b", (0, 100, 100), (420, 600, 1760), "SHS 40 frame + folded sheet 1.5", shell=1.5, r=28)
    box("column face", "frame", (25, 92, 640), (395, 100, 1700), "sheet 2 panel", r=3)
    screen_ui(55, 365, 92, 1430, 1660)
    box("screen visor", "frame", (40, 40, 1668), (380, 92, 1680), "bent sheet", r=3)
    variac_knob(210, 92, 1190)
    estop(330, 92, 930)
    button(95, 92, 960, "green", "START")
    button(195, 92, 960, "red", "STOP")
    key_switch(335, 92, 750)
    lamp(75, 92, 1360, "lamp_green", "POWER ON")
    lamp(345, 92, 1360, "lamp_amber", "MOTOR LIVE")
    isolator(105, 92, 750)
    socket(232, 92, 760, "MOTOR OUTPUT")
    box("electrics door", "panel", (30, 92, 180), (390, 100, 580), "door sheet 1.5", r=4)
    for z in (240, 520):
        cyl("door hinge", "zinc", (28, 94, z - 30), (28, 94, z + 30), 9)
    cyl("door lock", "zinc", (350, 84, 400), (350, 92, 400), 18)
    text("MotorPass", (210, 89, 500), 52, "ink", "front")
    text("MP-B1", (210, 89, 440), 34, "ink", "front")
    plate_label("ELECTRICS BEHIND - ISOLATE FIRST", 210, 92, 270, 16, 320, "yellow")
    cyl("beacon", "lamp_amber", (210, 350, 1760), (210, 350, 1840), 40, r=12)
    # separate frame off the column with one end frame; floating inertia base inside it
    for y in (75, 645):
        tube("frame rail under base", "frame", (420, y, 660), (1540, y, 660), 40, 80, 3)
        tube("end leg", "frame", (1515, y, 60), (1515, y, 620), 50, 50, 3)
        level_foot(1515, y, 62)
        tube("leg at column", "frame", (445, y, 60), (445, y, 620), 50, 50, 3)
        level_foot(445, y, 62)
    for x in (445, 1515):
        tube("frame cross", "frame", (x, 95, 640), (x, 625, 640), 40, 40, 2)
    tube("end tie", "frame", (1515, 100, 180), (1515, 620, 180), 50, 30, 2)
    tube("long tie", "frame", (470, 645, 180), (1490, 645, 180), 30, 50, 2)
    inertia_base(980, 360, 700)
    earth_braid(575, 600, 740)
    box("instrument shelf", "steel", (440, 130, 225), (1490, 620, 226.5), "sheet 1.5 lipped", r=0.5)
    for y in (100, 610):
        tube("shelf angle", "frame", (470, y, 210), (1490, y, 210), 30, 30, 2)
    insulation_tester(560, 230, 231)
    multimeter(850, 210, 231)
    clamp_meter(1080, 220, 231)
    motor(980, 360, BED)
    clamps_and_sensors(980, 360, BED, (640, 700, BED - 90))
    # guard: two rear posts (counterweights inside), fixed rear mesh + top, sliding front sash
    for x in (455, 1495):
        tube("guard post", "frame", (x, 690, 620), (x, 690, 1440), 50, 50, 2)
        tube("sash guide post", "frame", (x, 75, 660), (x, 75, 1880), 40, 40, 2)
        box("sash guide strip", "yellow", (x - 14, 50, BED), (x + 14, 55, 1440), "bent flat", r=1)
        cyl("counterweight pulley", "zinc", (x - 9, 75, 1910), (x + 9, 75, 1910), 30, profile="pulley D60")
    box("guard rear mesh", "mesh", (480, 680, BED - 10), (1470, 682, 1400), "perforated sheet 1.5", r=0)
    box("guard top mesh", "mesh", (475, 80, 1436), (1475, 660, 1438), "perforated sheet 1.5 (lift-out)", r=0)
    tube("gantry bar", "frame", (455, 75, 1885), (1495, 75, 1885), 40, 30, 2)
    for y in (75, 650):
        tube("top frame", "frame", (475, y, 1440), (1475, y, 1440), 30, 30, 2)
    for x in (465, 1485):
        box("guard side pane", "glazing", (x - 3, 90, BED + 20), (x + 3, 665, 1420), "polycarbonate 6", "bought", r=0)
    for z in (BED + 25, 1400):
        tube("sash rail", "yellow", (490, 45, z), (1460, 45, z), 36, 36, 2, "sash")
    for x in (502, 1448):
        tube("sash stile", "yellow", (x, 45, BED + 43), (x, 45, 1382), 30, 30, 2, "sash")
    box("sash pane", "glazing", (515, 43, BED + 43), (1435, 49, 1382), "polycarbonate 6", "bought", "sash", r=0)
    bar_handle(760, 1190, 27, BED + 25, "sash", 55)
    plate_label("ROTATING SHAFT - LOWER SCREEN BEFORE START", 975, 27, 1400, 22, 640, "yellow", "ink", "sash")
    box("interlock switch", "black", (1505, 30, BED + 10), (1545, 80, BED + 90), "guard interlock", "bought", r=5)
    return {"groups": {"sash": dict(open_translate=(0, 0, 390))},
            "width": 1550, "depth": 720, "module": (1575, 40, "right")}


# ------------------------------------------------------------------ concept C: lathe bed + sliding tunnel guard
def concept_C():
    """'LATHE' - two long frame rails on two plinths, inertia base nested between them, guard slides right."""
    for x0, x1 in ((60, 450), (1560, 1900)):
        prism("plinth", "paint_c", "xz", [(x0 - 30, 60), (x1 + 30, 60), (x1, BED - 90), (x0, BED - 90)], 40, 680,
              "folded sheet 1.5", shell=1.5, r=18)
        for x in (x0 + 20, x1 - 20):
            for y in (90, 630):
                level_foot(x, y, 62)
    for y in (55, 665):
        tube("bed rail", "paint_c", (0, y, BED - 50), (1960, y, BED - 50), 40, 80, 3, r=8)
    for y in (55, 665):
        box("way strip", "zinc", (460, y - 5, BED - 10), (1950, y + 5, BED), "round 10 welded", r=4)
    for x in (740, 1240):
        tube("mount cross member", "frame", (x, 75, 680), (x, 645, 680), 100, 40, 3)
        for y in (75, 645):
            tube("cross hanger", "frame", (x, y, 700), (x, y, BED - 90), 40, 40, 2)
    inertia_base(990, 360, 700)
    earth_braid(590, 600, 740)
    box("chip tray", "steel", (500, 100, 400), (1520, 620, 401.5), "sheet 1.5 lipped", r=0.5)
    box("tray lip", "paint_c", (500, 98, 400), (1520, 100, 445), "bent lip", r=0.5)
    tube("rear tie", "paint_c", (450, 650, 380), (1560, 650, 380), 30, 60, 2)
    insulation_tester(620, 200, 402)
    multimeter(900, 180, 402)
    clamp_meter(1130, 190, 402)
    # headstock: electrics + controls above the bed, sloped face
    head = [(40, BED - 10), (690, BED - 10), (690, 1400), (240, 1400), (40, 1180)]
    prism("headstock", "paint_c", "yz", head, 0, 470, "folded sheet 2", shell=2.0, r=22)
    box("headstock face", "panel", (20, 32, 870), (450, 40, 1170), "sheet 2 panel", r=3)
    variac_knob(170, 32, 1030)
    estop(385, 32, 1100)
    button(325, 32, 975, "green", "START")
    button(428, 32, 975, "red", "STOP")
    key_switch(345, 32, 890)
    lamp(70, 250, 1400, "lamp_green", "")
    cyl("beacon", "lamp_amber", (400, 500, 1400), (400, 500, 1475), 36, r=10)
    text("MotorPass  MP-B1", (255, 39.5, 700), 34, "white", "front")
    isolator(140, 40, 620)
    socket(360, 40, 620, "MOTOR OUTPUT")
    box("electrics door", "panel", (80, 34, 180), (440, 40, 500), "door sheet 1.5", r=4)
    plate_label("ELECTRICS - ISOLATE FIRST", 260, 34, 440, 17, 300, "yellow")
    # screen on swing arm at eye height
    pipe("screen arm", "frame", [(60, 560, 1400), (60, 560, 1530), (60, 300, 1530), (150, 190, 1530)], 22, "made", profile="tube D42 swing arm")
    box("screen housing", "frame", (-30, 170, 1410), (360, 215, 1670), "folded sheet 1.5", shell=1.5, r=14)
    screen_ui(-8, 338, 170, 1432, 1648)
    motor(930, 360, BED)
    clamps_and_sensors(930, 360, BED, (620, 705, BED - 60))
    # sliding tunnel guard, closed over x 480..1220
    sec = [(55, BED + 18), (55, 1130), (200, 1310), (530, 1310), (665, 1130), (665, BED + 18)]
    for x in (592, 960, 1328):
        pipe("guard hoop", "yellow", [(x, y, z) for y, z in sec], 18, "made", "slide", "tube D35x2")
    for y, z in sec:
        pipe("guard stringer", "yellow", [(592, y, z), (1328, y, z)], 15, "made", "slide", "tube D30x2")
    for k, (a, b) in enumerate(zip(sec[:-1], sec[1:])):
        d = (b[0] - a[0], b[1] - a[1])
        n = math.hypot(*d)
        o = (-d[1] / n * 3, d[0] / n * 3)
        prism(f"guard pane {k}", "mesh" if k >= 3 else "glazing", "yz",
              [a, b, (b[0] + o[0], b[1] + o[1]), (a[0] + o[0], a[1] + o[1])], 605, 1315,
              "perforated sheet" if k >= 3 else "polycarbonate 6", "made" if k >= 3 else "bought", "slide", r=0)
    for x, mat in ((592, "glazing"), (1328, "glazing")):
        prism("guard end pane", mat, "yz", [(58, BED + 30), (58, 1130), (200, 1308), (530, 1308), (662, 1130), (662, BED + 30),
                                             (520, BED + 30), (480, BED + 250), (240, BED + 250), (200, BED + 30)],
              x - 3, x + 3, "polycarbonate 6", "bought", "slide", r=0)
    for x in (630, 1290):
        for y in (55, 665):
            cyl("guard roller", "black", (x, y - 16, BED + 30), (x, y + 16, BED + 30), 20, group="slide", profile="V roller 40")
            box("roller bracket", "yellow", (x - 30, y - 22, BED + 30), (x + 30, y + 22, BED + 48), "bent flat", "made", "slide", r=3)
    pipe("handle rail", "yellow", [(592, 55, 1000), (1328, 55, 1000)], 15, "made", "slide", "tube D30x2")
    bar_handle(870, 1050, 45, 1000, "slide", 55)
    plate_label("ROTATING SHAFT - CLOSE GUARD", 960, 45, 1150, 24, 460, "yellow", "ink", "slide")
    box("interlock switch", "black", (560, 640, BED), (580, 690, BED + 80), "guard interlock", "bought", r=4)
    cyl("end stop", "black", (1945, 55, BED), (1945, 55, BED + 40), 22)
    box("end cap", "paint_c", (1960, 35, BED - 90), (1975, 685, BED - 10), "plate 8", "made", r=6)
    return {"groups": {"slide": dict(open_translate=(560, 0, 0))},
            "width": 1975, "depth": 690, "module": (2005, 40, "right", 772)}


CONCEPTS = {"A": concept_A, "B": concept_B, "C": concept_C}


def build(concept, module=False):
    P.clear()
    info = CONCEPTS[concept]()
    if module:
        water_module(*info["module"])
    return list(P), info


# ------------------------------------------------------------------ steel mass estimate (made parts only)
STEEL = {"paint_a", "paint_b", "paint_c", "frame", "panel", "steel", "steel_brush", "yellow", "mesh"}


def _area_perim(pts):
    n = len(pts)
    a = abs(sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))) / 2
    return a, sum(math.dist(pts[i], pts[(i + 1) % n]) for i in range(n))


def base_mass(parts):
    """inertia base: tray steel + concrete (2350 kg/m3), without motor."""
    c = sum(math.prod(abs(h - l) for l, h in zip(p["lo"], p["hi"])) for p in parts if p["mat"] == "concrete")
    return steel_mass([p for p in parts if p["group"] == "ibase"], {"base_steel", "steel_brush"}) + c * 2350e-9


def steel_mass(parts, mats=None):
    """kg, base station only. Mesh counted as 40 % open perforated sheet. Excludes bought hardware."""
    v = 0.0
    for p in parts:
        if p["make"] != "made" or p["mat"] not in (mats or STEEL) or p["group"] == "water" or (mats is None and p["group"] == "ibase"):
            continue
        k = p["kind"]
        if k == "tube":
            v += (p["w"] * p["h"] - (p["w"] - 2 * p["t"]) * (p["h"] - 2 * p["t"])) * math.dist(p["p0"], p["p1"])
        elif k == "pipe":
            rad = p["rad"]
            v += math.pi * (rad ** 2 - (rad - 2) ** 2) * sum(math.dist(a, b) for a, b in zip(p["pts"], p["pts"][1:]))
        elif k == "box":
            d = [abs(h - l) for l, h in zip(p["lo"], p["hi"])]
            vol = d[0] * d[1] * d[2]
            if p.get("shell"):
                vol = 2 * (d[0] * d[1] + d[1] * d[2] + d[0] * d[2]) * p["shell"]
            v += vol * (0.6 if p["mat"] == "mesh" else 1.0)
        elif k == "prism":
            a, per = _area_perim(p["pts"])
            th = abs(p["b"] - p["a"])
            v += (2 * a + per * th) * p["shell"] if p.get("shell") else a * th * (0.6 if p["mat"] == "mesh" else 1)
    return v * 7850e-9


if __name__ == "__main__":
    for c in CONCEPTS:
        parts, info = build(c)
        assert all(p["profile"] and p["name"] for p in parts)
        assert 120 <= base_mass(parts) <= 160, (c, base_mass(parts))
        print(c, len(parts), "parts; frame+guard+cabinet", round(steel_mass(parts)), "kg; inertia base", round(base_mass(parts)), "kg")
