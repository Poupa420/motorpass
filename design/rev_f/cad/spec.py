"""MotorPass Rev F: the one place where dimensions live. mm, kg. X = shaft axis (brake at x = 0 side), Y = depth, Z = up.

plates : flat parts, drawn once in 2D (outline, holes, slots) and used for the solid, the DXF and the drawing.
bars   : cut lengths of standard section.   bought : envelope solids of purchased parts (not made, not drawn).
Reference motors are envelopes from IEC 60072-1 frame dimensions as published by ABB (see ../../rev_e SOURCES)."""
import math

HA = 122.0                  # shaft axis above the rail top = crossbar 12 + one riser 10 + frame height 100
RAIL_L, RAIL_Y, RAIL_H, RAIL_W = 800.0, 125.0, 80.0, 40.0
ZS = 900.0                  # shaft axis above the floor
ZR = ZS - HA                # rail top
R_DISC, R_ROLL = 130.0, 16.0            # cradle disc radius; 6201 outer radius
A_ROLL = math.radians(35)
YR, ZRO = (R_DISC + R_ROLL) * math.sin(A_ROLL), -(R_DISC + R_ROLL) * math.cos(A_ROLL)     # roller centre from the axis
ARM, STOP_Y = 150.0, 172.0  # load-cell line and stop stud, distance from the axis
X_NDE, X_DE, T_DISC = 40.0, 383.0, 10.0
X_KEEP = (120.0, 340.0)     # keeper bolts: stop the cradle lifting off its rollers, 3 mm free
BR_SH = 375.0               # brake shaft shoulder; frame 100L: E 60, D 28, B 140, C 63, A 160, H 100
FRAMES = {"71": dict(H=71, A=112, B=90, C=45, D=14, E=30, K=7, L=215), "80": dict(H=80, A=125, B=100, C=50, D=19, E=40, K=10, L=235),
          "90L": dict(H=90, A=140, B=125, C=56, D=24, E=50, K=10, L=285), "100L": dict(H=100, A=160, B=140, C=63, D=28, E=60, K=12, L=315)}
HUB_L, SPIDER = 34.0, 20.0  # jaw coupling size 28: envelope; ASSUMED until the bought coupling is measured
X_HUB1 = 400.0
X_DUT_END = X_HUB1 + HUB_L + SPIDER      # shaft end of the motor under test
RISERS = {"100L": (10,), "90L": (10, 10), "80": (10, 10, 10), "71": (10, 10, 10, 8, 1)}
DUT = "90L"                 # frame shown in the model


def circle(cx, cy, d):
    return ("hole", cx, cy, d)


def slot(cx, cy, w, ln, ang=0):
    """w = width, ln = overall length, ang = direction of the long axis in degrees."""
    return ("slot", cx, cy, w, ln, ang)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


P = {}


def plate(no, name, t, outline, cuts, place, mat="S235 plate", dxf=True, note=""):
    """place = list of (plane, offset, dx, dy): 'yz' at x, 'xy' at z, 'xz' at y; 2D (u, v) goes to the plane's axes."""
    P[no] = dict(name=name, t=t, outline=outline, cuts=cuts, place=place, qty=len(place), mat=mat, dxf=dxf, note=note)


# ---- cradle: two discs that roll on four bearings, joined by a plate that carries the brake motor
cleat_u = 62.0
disc_holes = [circle(s * cleat_u, -92.0, 9) for s in (-1, 1)]
plate("F01", "Cradle disc, drive end", T_DISC, R_DISC, [circle(0, 0, 110)] + disc_holes, [("yz", X_DE, 0, ZS)],
      note="Skim F01 and F02 together to D260 h9; edge smooth, no flat spots")
arm_holes = [circle(114, 22, 9), circle(114, -22, 9)]
plate("F02", "Cradle ring, fan end", T_DISC, R_DISC, [circle(0, 0, 160)] + disc_holes + arm_holes + [circle(s * 105, 0, 9) for s in (-1, 1)], [("yz", X_NDE, 0, ZS)],
      note="Bore D160 lets cooling air reach the fan cowl")
xs = (BR_SH - 63 - 140, BR_SH - 63)
plate("F03", "Cradle plate", 8, rect(X_NDE + T_DISC, -100, X_DE, 100),
      [slot(x, y, 13, 21, 90) for x in xs for y in (-80, 80)] + [circle(x, s * cleat_u, 9) for x in (X_NDE + T_DISC + 25, X_DE - 25) for s in (-1, 1)] + [circle(x, 0, 9) for x in X_KEEP],
      [("xy", ZS - 108, 0, 0)], note="Countersink the two D9 centre holes on top for the keeper bolts. Brake motor feet: 4 x M10. Shim until the shaft is on the disc axis within 0.2 mm")
plate("F04", "Torque arm", 10, rect(98, -36, 186, 36), [circle(114, 22, 9), circle(114, -22, 9), circle(ARM, 0, 6.6), circle(STOP_Y, 0, 14)],
      [("yz", X_NDE - 10, 0, ZS)], note="D6.6 = load-cell link, 150 from the shaft axis. D14 = stop stud M8 with 3 mm clearance")
# ---- roller plates: hang between the rails
zt, zb = ZRO - 26, ZRO + 30        # local z from the axis
rp = [(-103, zt), (103, zt), (103, -HA), (140, -HA), (140, zb), (-140, zb), (-140, -HA), (-103, -HA)]
rcut = [circle(s * YR, ZRO, 12.5) for s in (-1, 1)] + [slot(s * 125, -HA + 18, 9, 15, 90) for s in (-1, 1)]
plate("F05", "Roller plate", 8, rp, rcut, [("yz", X_NDE - 8 - 11, 0, ZS), ("yz", X_DE + T_DISC + 1.5, 0, ZS)],
      note="Bearings 6201-2Z on M12 bolts. Slotted holes: set both plates level before tightening")
# ---- test-motor side
cb = [slot(-18, s * 68, 13, 45, 90) for s in (-1, 1)] + [circle(22, s * 95, 11) for s in (-1, 1)]
f = FRAMES[DUT]
xsh = X_DUT_END + f["E"]
xf = (xsh + f["C"], xsh + f["C"] + f["B"])
plate("F06", "Crossbar", 12, rect(-40, -145, 40, 145), cb, [("xy", ZR, xf[0] + 18, 0), ("xy_flip", ZR, xf[1] - 18, 0)],
      note="Slots take foot widths A from 104 to 168 mm (frames 71 to 100). Loose on the rails: slide to suit the motor. Short motors (71, 80): turn both the same way")
plate("F07", "Clamp bar", 10, rect(-20, -145, 20, 145), [circle(0, s * 95, 11) for s in (-1, 1)],
      [("xy", ZR - RAIL_H - 10, x, 0) for x in (xf[0] + 40, xf[1] - 40)], note="Under the rails; M10 x 130 bolts, two per crossbar")
nr = len(RISERS[DUT])
plate("F08", "Riser 10 mm", 10, rect(-20, -110, 20, 110), [slot(0, s * 68, 13, 45, 90) for s in (-1, 1)],
      [("xy", ZR + 12 + 10 * k, x, 0) for x in xf for k in range(nr)], note="Make 6. Frame 100: 1 per foot pair, 90: 2, 80: 3, 71: 3 + 8 mm + 1 mm")
P["F08"]["qty_make"] = 6
plate("F09", "Riser 8 mm and 1 mm shim", 8, rect(-20, -110, 20, 110), [slot(0, s * 68, 13, 45, 90) for s in (-1, 1)], [], note="2 of 8 mm and 2 of 1 mm, frame 71 only")
P["F09"]["qty_make"] = 2
# ---- load cell base and calibration arm
plate("F10", "Load-cell base", 8, rect(31, 106, 150, 190), [circle(92, 125, 9), circle(132, 125, 9), circle(115, ARM, 5.5), circle(100, ARM, 5.5)],
      [("xy", ZR, 0, 0)], note="Check the hole pattern of the cell you bought before drilling D5.5. Weld F12 on top at the slot-free edge")
plate("F12", "Stop plate", 8, rect(160, -HA + 8, 188, 14), [circle(STOP_Y, 0, 9)], [("yz", X_NDE + 24, 0, ZS)], note="Welded upright on F10. Bolt M8 x 60 goes through the D14 hole of F04 with 3 mm clearance all round")
plate("F11", "Calibration arm", 10, rect(-130, -20, 320, 20), [circle(105, 0, 9), circle(-105, 0, 9)] + [circle(d, 0, 6) for d in (200, 250, 300)], [], note="Flat 40 x 10. Used only for calibration: bolts on the inner face of F02, either way round. Measure the three hole distances to 0.1 mm and stamp them on the bar")
P["F11"]["qty_make"] = 1
# ---- guard hood over the coupling (perforated sheet, folded)
HX0, HX1, HW, HH = 404.0, 506.0, 116.0, 100.0        # half width, height above axis
HZ0 = ZR + 2                                          # hood sits on the rails

ANG = []        # angle cleats: (no, name, a, t, length, lo, hi, orientation)
BARS = []       # (no, name, section, w, h, t, p0, p1)


def bar(no, name, sec, w, h, t, a, b):
    BARS.append(dict(no=no, name=name, sec=sec, w=w, h=h, t=t, p0=a, p1=b))


zc = ZR - RAIL_H / 2
for s in (-1, 1):
    bar("B01", "Bed rail", "RHS 80x40x3", RAIL_W, RAIL_H, 3, (0, s * RAIL_Y, zc), (RAIL_L, s * RAIL_Y, zc))
yi = RAIL_Y - RAIL_W / 2
for x in (*X_KEEP, 520, 780):
    bar("B02", "Bed cross member", "SHS 40x40x2", 40, 40, 2, (x, -yi, ZR - RAIL_H + 20), (x, yi, ZR - RAIL_H + 20))
XL = (60.0, 740.0)
zf, zl = 30.0, ZR - RAIL_H          # floor clearance (levelling feet), top of legs
for x in XL:
    bar("S01", "Foot bar", "SHS 50x50x3", 50, 50, 3, (x, -250, zf + 25), (x, 250, zf + 25))
    for s in (-1, 1):
        bar("S02", "Leg", "SHS 40x40x2", 40, 40, 2, (x, s * RAIL_Y, zf + 50), (x, s * RAIL_Y, zl - 5))
    bar("S03", "Leg tie", "SHS 40x40x2", 40, 40, 2, (x, -yi, zl - 60), (x, yi, zl - 60))
for s in (-1, 1):
    bar("S04", "Shelf rail", "SHS 30x30x2", 30, 30, 2, (XL[0] + 20, s * RAIL_Y, 180), (XL[1] - 20, s * RAIL_Y, 180))
bar("S05", "Rear brace", "SHS 30x30x2", 30, 30, 2, (XL[0] + 28, -RAIL_Y, 222), (XL[1] - 28, -RAIL_Y, zl - 22))
for x in XL:
    bar("S07", "End diagonal", "SHS 30x30x2", 30, 30, 2, (x, -yi + 10, 215), (x, yi - 10, zl - 100))
for x in (90.0, 330.0):
    bar("S06", "Panel post", "SHS 30x30x2", 30, 30, 2, (x, -RAIL_Y - 35, zl), (x, -RAIL_Y - 35, 1290))
PANEL = ((60.0, -130.0, 1090.0), (360.0, -50.0, 1290.0))          # 300 x 200 x 80 operator panel
CAB = ((100.0, -55.0, 225.0), (700.0, 145.0, 625.0))              # 600 x 400 x 200 enclosure
CAGE = ((180.0, -245.0, 235.0), (620.0, -150.0, 455.0))           # resistor cage
