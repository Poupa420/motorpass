"""Workshop drawings and circuit diagrams, A3.  python3 draw.py -> MotorPass_revF_drawings.pdf"""
import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle

HERE = Path(__file__).parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "cad"))
import spec as S  # noqa: E402

VIEWS = json.loads((HERE.parent / "cad" / "views.json").read_text())
PARTS = json.loads((HERE.parent / "cad" / "parts.json").read_text())
W, H = 420, 297
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7})
TITLES = []


class Sheet:
    def __init__(self, pdf, title, scale=""):
        TITLES.append(title)
        self.pdf, self.no = pdf, len(TITLES)
        self.f = plt.figure(figsize=(W / 25.4, H / 25.4))
        a = self.a = self.f.add_axes([0, 0, 1, 1])
        a.set_xlim(0, W); a.set_ylim(0, H); a.axis("off")
        a.add_patch(Rectangle((8, 8), W - 16, H - 16, fill=False, lw=1))
        a.add_patch(Rectangle((W - 158, 8), 150, 24, fill=False, lw=1))
        self.t(W - 155, 25, "MotorPass Rev F   compact motor efficiency test machine", 7.5, weight="bold")
        self.t(W - 155, 18.5, f"F-{self.no:02d}   {title}", 8.5, weight="bold")
        self.t(W - 155, 12.5, f"{scale}   mm   first issue 24 Dec 2026   design only: not built, not yet checked by a second engineer", 5)

    def t(self, x, y, s, size=7, **k):
        k.setdefault("va", "center")
        self.a.text(x, y, s, fontsize=size, **k)

    def line(self, *p, lw=0.7, c="k", ls="-"):
        self.a.plot([q[0] for q in p], [q[1] for q in p], color=c, lw=lw, ls=ls, solid_capstyle="round")

    def view(self, key, v, x, y, sc, title=""):
        """bottom-left corner of the view at (x, y). Returns a mapping (u, v) -> sheet."""
        ls = VIEWS[key][v]
        u0, v0 = min(q[0] for l in ls for q in l), min(q[1] for l in ls for q in l)
        u1, v1 = max(q[0] for l in ls for q in l), max(q[1] for l in ls for q in l)
        m = lambda u, w: (x + (u - u0) * sc, y + (w - v0) * sc)
        for l in ls:
            self.line(*[m(*q) for q in l], lw=0.45)
        if title:
            self.t((m(u0, 0)[0] + m(u1, 0)[0]) / 2, y - 14, title, 7, ha="center", style="italic")
        self.box = (u0, v0, u1, v1)
        return m

    def dim(self, a, b, off, text, vert=False):
        if vert:
            x = a[0] + off
            self.line(a, (x, a[1]), lw=0.25); self.line(b, (x, b[1]), lw=0.25)
            self.a.annotate("", (x, a[1]), (x, b[1]), arrowprops=dict(arrowstyle="<|-|>", lw=0.4, mutation_scale=5, shrinkA=0, shrinkB=0))
            self.t(x - 1.6, (a[1] + b[1]) / 2, text, 6.5, rotation=90, ha="right")
        else:
            y = a[1] + off
            self.line(a, (a[0], y), lw=0.25); self.line(b, (b[0], y), lw=0.25)
            self.a.annotate("", (a[0], y), (b[0], y), arrowprops=dict(arrowstyle="<|-|>", lw=0.4, mutation_scale=5, shrinkA=0, shrinkB=0))
            self.t((a[0] + b[0]) / 2, y + 2, text, 6.5, ha="center")

    def table(self, x, y, widths, rows, h=4.6, size=6):
        for r, row in enumerate(rows):
            cx = x
            for w, c in zip(widths, row):
                self.a.add_patch(Rectangle((cx, y - h * (r + 1)), w, h, fill=r == 0, fc="#e4e8ee", ec="k", lw=0.3))
                self.t(cx + 1, y - h * (r + 0.5), str(c), size, weight="bold" if r == 0 else "normal")
                cx += w
        return y - h * len(rows)

    def notes(self, x, y, lines, size=6.8, dy=4.6):
        for i, s in enumerate(lines):
            self.t(x, y - i * dy, s, size)

    def done(self):
        self.pdf.savefig(self.f); plt.close(self.f)


def ga(pdf):
    s = Sheet(pdf, "General arrangement", "1:8")
    k = 1 / 8
    m = s.view("GA", "front", 30, 95, k, "FRONT (operator side)")
    u0, v0, u1, v1 = s.box
    s.dim(m(u0, v0), m(u1, v0), -8, f"{PARTS['overall_mm'][0]}")
    s.dim(m(u0, v0), m(u0, v1), -10, f"{PARTS['overall_mm'][2]}", True)
    s.dim(m(u1, v0), m(u1, S.ZS), 8, f"{S.ZS:.0f} shaft height", True)
    m = s.view("GA", "left", 165, 95, k, "LEFT END")
    u0, v0, u1, v1 = s.box
    s.dim(m(u0, v0), m(u1, v0), -8, f"{PARTS['overall_mm'][1]}")
    m = s.view("GA", "top", 40, 33, k * 0.55, "")
    s.t(88, 28, "TOP (1:14.5)", 7, ha="center", style="italic")
    s.view("GA", "iso", 280, 112, k * 0.92, "PICTORIAL (not to scale)")
    s.table(262, 88, (12, 62, 14, 46), [("No", "Item", "Qty", "Source")] + [(a, b, c, d) for a, b, c, d in (
        ("M01", "Brake machine 3 kW 2-pole, 100L", 1, "bought or from the shop"), ("E07", "Jaw coupling size 28", 1, "bought"), ("E03", "Load cell 10 kg", 1, "bought"),
        ("E09", "Main cabinet 600x400x200", 1, "bought"), ("E11", "Operator panel 300x200x80", 1, "bought"), ("E10", "Brake resistor 40 ohm 1 kW", 4, "bought"),
        ("H01", "Coupling hood with key switch", 1, "sheet F-06"), ("B, S", "Welded bed and stand", 1, "sheet F-03"), ("F", "Cut plates", "", "sheets F-04, F-05"))], h=5)
    s.notes(120, 78, ["Made parts: " + f"{PARTS['made_kg']:.0f} kg of steel.", "Motors: single-phase, 0.37 to 2.2 kW,", "IEC frames 71, 80, 90, 100 (foot mounted).", "Pump motors without feet or with a long pump",
                      "shaft need an adapter: measure them first."])
    s.done()


def head(pdf):
    s = Sheet(pdf, "Measuring head: brake on rollers, load cell, coupling", "1:4")
    m = s.view("measure", "left", 25, 150, 1 / 3, "FAN END, seen from the left (1:3)")
    c = m(0, S.ZS)
    p = m(-S.ARM, S.ZS)
    s.dim(p, c, 58, f"{S.ARM:.0f} arm (measure it to 0.2)")
    s.line((c[0] - 5, c[1]), (c[0] + 5, c[1]), lw=0.3); s.line((c[0], c[1] - 5), (c[0], c[1] + 5), lw=0.3)
    m = s.view("measure", "top", 165, 190, 1 / 4, "TOP (1:4)")
    for x0, x1, tx in ((S.X_NDE, S.X_DE, "343"), (S.X_HUB1, S.X_DUT_END, "54")):
        s.dim(m(x0, 190), m(x1, 190), 8, tx)
    s.view("measure", "iso", 230, 45, 0.2, "")
    s.notes(25, 122, ["HOW IT MEASURES", "1  The brake motor sits in a cradle: two discs that roll on four bearings.", "2  The motor under test turns the brake. The brake body wants to turn too.",
                      "3  Only the load cell stops it. Force x 0.150 m = torque on the shaft.", "4  The hall sensor times every turn. Torque x speed = mechanical power.", "",
                      "SET-UP", "a  Roll the cradle by hand: it must move freely between the stops (1 mm each way at the cell).", "b  Stop bolt M8 in a D14 hole: 3 mm free all round. It takes overloads, not the cell.",
                      "c  Keeper bolts: 3 mm free. They must not touch in normal running.", "d  M12 penny washers (OD 37) on the drive-end rollers keep the cradle from walking along the shaft.",
                      "e  Brake motor cable: a loose loop with at least 300 mm of free length, tied at both ends.", "f  Coupling: align within 0.2 mm and leave 1 to 2 mm end play. Shim the motor under test, not the cradle.",
                      "g  Hall sensor on the bearing plate side, 2 to 3 mm from one magnet glued on the brake-side hub."])
    s.done()


def frame(pdf):
    s = Sheet(pdf, "Bed and stand: welding and cut list", "1:8")
    k = 1 / 8
    m = s.view("frame", "front", 30, 95, k, "FRONT")
    u0, v0, u1, v1 = s.box
    s.dim(m(u0, v0), m(u1, v0), -8, f"{S.RAIL_L:.0f} rails")
    s.dim(m(u1, v0), m(u1, S.ZR), 8, f"{S.ZR:.0f} rail top", True)
    m = s.view("frame", "left", 165, 95, k, "END")
    u0, v0, u1, v1 = s.box
    s.dim(m(-S.RAIL_Y - 20, S.ZR), m(S.RAIL_Y + 20, S.ZR), 74, "290 over rails, 210 between")
    s.dim(m(u0, v0), m(u1, v0), -8, "500")
    s.view("frame", "iso", 285, 132, k * 0.72)
    rows = [("No", "Part", "Section", "Length", "Qty", "kg each")]
    rows += [(p["no"], p["name"], p["section"], f"{p['length']:.0f}", p["qty"], p["kg_each"]) for p in PARTS["parts"] if p["no"][0] in "BSA"]
    s.table(250, 118, (12, 52, 28, 16, 10, 18), rows, h=4.8)
    s.notes(30, 72, ["Material S235. MAG or stick weld, 3 mm fillet all round, grind only where parts sit.", "1  Weld the two rails and four cross members flat on a table. Rail tops level within 0.5 mm.",
                     "2  Weld the two end frames (foot bar, two legs, tie, diagonal).", "3  Join the end frames with the shelf rails and the rear brace. Diagonal ends: cut to suit.",
                     "4  Bolt the bed on the stand: 4 x M10, or bolt the bed on a strong bench and skip the stand.", "5  B02 at 120 and 340 mm from the fan end: drill D14 through, on the centre line, for the keeper bolts.",
                     "6  Weld one M8 earth stud on the bed and one on the stand. No paint under them.", "7  Close the open tube ends. Primer and two coats of paint."])
    s.done()


def plate(s, no, x, y, sc):
    """draw one plate with its centre at (x, y)"""
    p = S.P[no]
    o = p["outline"]
    if isinstance(o, (int, float)):
        th = [i * math.pi / 60 for i in range(121)]
        o2 = [(o * math.cos(a), o * math.sin(a)) for a in th]
    else:
        o2 = list(o) + [o[0]]
    xs, ys = [q[0] for q in o2], [q[1] for q in o2]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    m = lambda u, v: (x + (u - cx) * sc, y + (v - cy) * sc)
    s.line(*[m(*q) for q in o2], lw=0.9)
    rows = [("", "u", "v", "size")]
    names = {}
    for c in p["cuts"]:
        if c[0] == "hole":
            key, r = f"D{c[3]:g}", c[3] / 2
            s.line(*[m(c[1] + r * math.cos(i * math.pi / 24), c[2] + r * math.sin(i * math.pi / 24)) for i in range(49)], lw=0.7)
        else:
            key = f"slot {c[3]:g}x{c[4]:g}"
            h, a = (c[4] - c[3]) / 2, math.radians(c[5])
            pts = []
            for sg in (1, -1):
                for i in range(13):
                    b = a + (-math.pi / 2 + math.pi * i / 12) + (0 if sg > 0 else math.pi)
                    pts.append(m(c[1] + sg * h * math.cos(a) + c[3] / 2 * math.cos(b), c[2] + sg * h * math.sin(a) + c[3] / 2 * math.sin(b)))
            s.line(*pts, pts[0], lw=0.7)
        n = names.setdefault(key, "abcdefgh"[len(names)])
        q = m(c[1], c[2])
        s.line((q[0] - 1.5, q[1]), (q[0] + 1.5, q[1]), lw=0.25); s.line((q[0], q[1] - 1.5), (q[0], q[1] + 1.5), lw=0.25)
        s.t(q[0] + (c[3] / 2) * sc * 0.75 + 0.6, q[1] + (c[3] / 2) * sc * 0.75 + 1.4, n, 6, color="#0a4fa0")
        rows.append((n, f"{c[1]:.1f}", f"{c[2]:.1f}", key))
    q = m(0, 0) if no != "F03" and no != "F10" and no != "F12" else m(o2[0][0], 0)
    top, bot, lt = m(0, max(ys))[1], m(0, min(ys))[1], m(min(xs), 0)[0]
    if isinstance(o, (int, float)):
        s.t(x, top + 4, f"D{2 * o:g} h9", 7, ha="center")
    else:
        s.dim((m(min(xs), 0)[0], bot), (m(max(xs), 0)[0], bot), -7, f"{max(xs) - min(xs):g}")
        s.dim((lt, bot), (lt, top), -6, f"{max(ys) - min(ys):g}", True)
    s.t(x, bot - 13, f"{no}  {p['name']}   t = {p['t']:g}   qty {p.get('qty_make', p['qty'])}", 8, ha="center", weight="bold")
    return rows


def plates(pdf):
    layout = [
        ("Cut plates 1: cradle", "1:4", [("F01", 55, 215, .25, 30, 160), ("F02", 145, 215, .25, 120, 160), ("F03", 262, 215, .25, 325, 240), ("F04", 45, 85, .55, 78, 105), ("F05", 225, 92, .4, 300, 105)]),
        ("Cut plates 2: motor mount, load cell, calibration", "1:4", [("F06", 50, 192, .27, 68, 228), ("F07", 150, 192, .27, 163, 228), ("F08", 245, 192, .27, 258, 228), ("F09", 340, 192, .27, 353, 228),
                                                             ("F10", 55, 88, .5, 92, 112), ("F12", 180, 88, .45, 195, 112), ("F11", 335, 92, .3, 275, 66)]),
    ]
    for title, sc, items in layout:
        s = Sheet(pdf, title, "scale as drawn")
        for no, x, y, k, tx, ty in items:
            rows = plate(s, no, x, y, k)
            s.table(tx, ty, (6, 13, 13, 20), rows, h=3.9, size=5.5)
        s.notes(15, 30, ["S235 plate. u, v = hole position from the shaft axis (F01, F02, F04, F05, F12), from the plate centre (F06 to F09, F11), or u from the fan end of the rails and v from the shaft axis (F03: left edge u = 50; F10: left edge u = 31, lower edge v = 106).",
                         "The DXF files in cad/dxf are the same shapes 1:1. Holes +/-0.2, outline +/-0.5. Break sharp edges. Tolerance classes other than these are not needed."], 5.4, 4)
        for i, (no, *_r) in enumerate(items):
            if S.P[no]["note"]:
                s.t(15, 281 - 4 * i, f"{no}: {S.P[no]['note']}", 5.6)
        s.done()


def sheetmetal(pdf):
    s = Sheet(pdf, "Coupling hood and resistor cage", "1:4")
    L, hw, h = S.HX1 - S.HX0, S.HW, S.ZS + S.HH - S.HZ0
    s.view("guard", "iso", 40, 185, 0.25, "HOOD H01 with its key switch")
    m0 = 160, 180
    k = 0.12
    y = m0[1]
    for i, (dy, lab) in enumerate(((h, "side"), (2 * hw, "top"), (h, "side"))):
        s.a.add_patch(Rectangle((m0[0], y), L * k * 1.0, dy * k, fill=False, lw=0.8))
        s.t(m0[0] + L * k / 2, y + dy * k / 2, f"{lab} {dy:.0f}", 6, ha="center")
        y += dy * k
    s.dim(m0, (m0[0] + L * k, m0[1]), -7, f"{L:.0f}")
    s.t(m0[0] + 10, m0[1] - 14, "flat pattern, before folding", 6.5, ha="center", style="italic")
    s.notes(200, 262, ["H01  perforated sheet 1.5 mm, holes no larger than 6 mm, two folds of 90 degrees.", f"End plate towards the motor: {2 * hw:.0f} x {h:.0f} with a D164 opening, open at the bottom.",
                       "Two hinges on the rear rail. Two M6 nuts on the front rail are NOT enough: the key switch must be fitted.", "Key of the EMAS switch on the hood, switch body on the front rail: opening the hood removes the key",
                       "and stops both contactors by wire, not by software.", "Gap between the hood and any rail or motor: 6 mm or less. Close larger gaps with a strip of sheet.",
                       "The open side faces the cradle disc F01, which closes it. Never run with the hood off.", "",
                       "H02  resistor cage, perforated sheet 1.5 mm, 440 x 95 x 220, open bottom, bolted to the rear shelf rail with 4 x M6.",
                       "Four resistors inside, 40 mm apart, terminals inside, thermostat 90 C (normally closed) bolted on the top resistor.", "Surface gets hot: label it. Keep 100 mm clear of walls. Never put cloth, oil or varnish near it.",
                       "Earth both parts with a green-yellow wire to the stand stud."])
    s.view("electrical", "iso", 60, 40, 0.095, "CABINET, PANEL AND CAGE (positions as on sheet F-01)")
    s.done()


# ---------------------------------------------------------------- circuits
def blk(s, x, y, w, h, txt, fc="#f3f6fa", size=6.2):
    s.a.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc=fc, ec="k", lw=0.8, zorder=5))
    s.t(x, y, txt, size, ha="center", linespacing=1.35, zorder=6)


def power(pdf):
    s = Sheet(pdf, "Electrical 1: power circuit 230 V 50 Hz single phase", "no scale")
    y = 255
    s.t(18, y, "L N PE\n32 A CEE plug", 7)
    s.line((48, y), (360, y), lw=1.6)
    blk(s, 75, y, 34, 16, "Q0 main isolator\n32 A red/yellow\nlockable")
    s.t(110, y + 5, "wall supply: 32 A breaker in the shop board, socket earth tested by an electrician", 6)
    # DUT branch
    x = 120
    chain = [("F1 RCBO C20\n30 mA type A", 232), ("K1 contactor 18 A\n24 V DC coil\n2 poles", 206), ("SSR (existing)\nsoftware cut-off only\non heat sink", 180), ("Power meter PZEM (or panel\nanalyser): voltage taps on the\nmotor side of the SSR", 152)]
    s.line((x, y), (x, 135), lw=1.4)
    for t, yy in chain:
        blk(s, x, yy, 50, 17, t)
    s.line((60, 135), (180, 135), lw=1.4)
    for i, (r, n) in enumerate((("4 to 6.3 A", "X1"), ("6 to 10 A", "X2"), ("9 to 14 A", "X3"))):
        xx = 60 + 60 * i
        s.line((xx, 135), (xx, 92), lw=1.1)
        blk(s, xx, 118, 40, 14, f"Q{i + 1} motor breaker\n{r}")
        blk(s, xx, 92, 34, 14, f"{n} motor socket\nL N PE", "#fff7e0")
    s.t(60, 76, "Use the ONE socket whose range holds the nameplate current. Set the dial to the nameplate current. Interlocked plugs: one motor lead only exists.", 6)
    # drive
    x = 265
    s.line((x, y), (x, 118), lw=1.4)
    for t, yy in (("F2 RCD 40 A, 100 to 300 mA,\ntype F or B, + breaker C25", 232), ("K2 contactor 18 A\n24 V DC coil, 2 poles", 206), ("A1 drive INVT GD20-2R2G-S2\n230 V in, 3 x 230 V out, 2.2 kW\nbuilt-in brake chopper", 176)):
        blk(s, x, yy, 56, 18, t)
    blk(s, x, 118, 56, 18, "M2 brake motor 3 kW 2-pole\nconnected in DELTA (230 V)\n4-core screened cable", "#e9f5ea")
    s.line((293, 176), (330, 176)); blk(s, 355, 176, 52, 26, "R1 to R4: 4 x 40 ohm 1 kW\ntwo strings of two = 40 ohm\nterminals PB and (+) only\nin the cage H02", "#fdebe6")
    # psu
    x = 345
    s.line((x, y), (x, 225), lw=1.1); blk(s, x, 227, 48, 15, "F3 C6, then T1\n24 V DC 60 W supply")
    s.notes(15, 66, ["RULES", "1  Every metal part (bed, stand, cabinet, door, panel, cage, hood, both motors) has its own green-yellow wire to one earth bar. 6 mm2 bar to plug, 2.5 mm2 to parts.",
                     "2  L wires: 6 mm2 before F1/F2, 2.5 mm2 after. Drive to brake motor: 4 x 2.5 mm2 screened, screen earthed at both ends, kept 100 mm away from the load-cell cable.",
                     "3  While braking, the energy of the motor under test ends as heat in R1 to R4. If the resistors are open or hot, the drive trips and the shaft runs free: no danger, no result.",
                     "4  The 30 mA RCBO protects people on the motor under test. The drive needs a higher trip value (its manual asks for more than 30 mA), so its circuit is fixed wiring with a tested earth.",
                     "5  Wires, breakers and the earth system must be checked, tested and signed by a qualified electrician before the first power-on. This drawing is a design, not an approval."], 6.2, 4.6)
    s.done()


def control(pdf):
    s = Sheet(pdf, "Electrical 2: hardware safety chain 24 V DC", "no scale")
    y = 235
    s.t(18, y + 20, "+24 V (fuse F4 2 A)", 7)
    s.line((18, y), (375, y), lw=1.2)
    xs = [(36, "S0\nemergency stop\nnormally closed"), (78, "S1\nhood key switch\nnormally closed"), (120, "S2\nresistor thermostat\n90 C, normally closed"), (162, "Q1 Q2 Q3\nsignal contacts in series\n(all three stay ON)"), (204, "K3\ncomputer OK relay\n(Mega pin 6)"), (246, "S3 STOP\nnormally closed"), (288, "S4 START push\nin parallel with\nK1 + K2 contacts\nin series (hold-in)")]
    for x, t in xs:
        blk(s, x, y, 37, 24, t, "#fdebe6" if x < 280 else "#e9f5ea", 5.6)
    s.line((325, y), (325, 170), lw=1.1); s.line((361, y), (361, 170), lw=1.1)
    blk(s, 325, 190, 32, 16, "K1 coil\nmotor under test"); blk(s, 361, 190, 32, 16, "K2 coil\ndrive supply")
    s.line((18, 170), (375, 170), lw=1.2); s.t(18, 164, "0 V (bonded to earth at the supply)", 7)
    s.table(18, 150, (62, 74, 80, 78), [("What happens", "What stops", "Acts by", "Needs the computer?"), ("Emergency stop pressed", "motor and drive, coast down", "wire", "no"), ("Hood opened", "motor and drive, coast down", "wire", "no"),
                                          ("Brake resistor over 90 C", "motor and drive", "wire", "no"), ("Mains comes back after a cut", "nothing starts by itself", "hold-in contact", "no"), ("Motor overload or short circuit", "motor and drive", "Q1 to Q3 and their signal contacts", "no"),
                                          ("Earth fault", "that branch", "F1, F2", "no"), ("Drive fault or drive off", "the brake lets go: motor runs light", "drive", "no"), ("Computer or cable lost for 5 s", "motor and drive", "SSR and K3, firmware", "firmware only"),
                                          ("Current or 120 C limit in the app", "motor and drive", "SSR and K3, software", "yes")], h=6)
    s.notes(18, 82, ["WHY BOTH CONTACTORS DROP TOGETHER: after the motor under test loses its supply, the drive could keep turning the shaft. So every stop, also a stop by the program (K3), must cut the drive as well.",
                     "ORDER: START, then BRAKE switch S5 (REV - 0 - FWD, drive terminals S1, S2) brings the shaft to speed, then the program switches the motor on. This drive cannot catch a spinning motor (its manual: 4 kW and up).",
                     "Drive settings: P00.01 = 1 (terminals), P00.03 = P00.04 = 50 Hz (25 Hz for 4-pole motors), P00.06 = 2 (knob), P05.38 = 100 %, P05.40 = 86 %, P01.08 = 1 (coast), P01.18 = 0, P08.37 = 1 (chopper), current limit 10 A.",
                     "Load knob: 10 k potentiometer on drive input AI2. Fully left = 50 Hz = no load. Turning right lowers the drive frequency to 43 Hz: the brake then holds the motor back. The knob never starts anything.",
                     "K1 and K2 are 24 V DC types with fly-back diodes. One welded contact on K1 is still covered by the SSR and by Q1 to Q3; test it every month (see the check list).",
                     "This is a single-channel chain. It is a sensible minimum for a trained operator in a workshop. A formal risk assessment may ask for a safety relay with two channels;",
                     "leave 45 mm of free DIN rail for it. No standard is claimed to be met until such an assessment and the tests are done."], 6.4, 4.8)
    s.done()


def signal(pdf):
    s = Sheet(pdf, "Electrical 3: measurement and signal wiring", "no scale")
    blk(s, 210, 185, 60, 110, "Arduino Mega 2560\n(existing)\n\n250000 baud USB", "#e8eef8", 8)
    left = [("Load cell 10 kg + HX711\nDT -> pin 4, SCK -> pin 5\n5 V, GND, 80 samples/s (RATE pin high)", 232), ("Hall sensor + magnet\nsignal -> pin 2 (interrupt)\n5 V, GND, 1 pulse per turn", 205), ("3 x MAX6675 thermocouple\nCS 7, 8, 9   SCK 52   SO 50", 178), ("MPU6050 vibration\nSDA 20, SCL 21 (I2C 0x68)", 151)]
    for t, y in left:
        blk(s, 85, y, 92, 19, t); s.line((131, y), (180, y))
    right = [("LCD 20 x 4, I2C address 0x27\nSDA 20, SCL 21 (basic version)", 232), ("SSR control pin 22\nRelay K3 (stop chain) pin 6, 10 k to GND", 205), ("Computer (laptop, or Raspberry Pi 4\nwith 7 inch screen): MotorPass app", 178)]
    for t, y in right:
        blk(s, 335, y, 92, 19, t); s.line((240, y), (289, y))
    blk(s, 335, 151, 92, 19, "Power meter PZEM-004T on its own USB cable\n(expanded version: panel analyser on RS-485)"); s.line((335, 160.5), (335, 168.5))
    s.table(20, 128, (30, 60, 40, 60, 60), [("Wire", "From", "To", "Cable", "Note"), ("W1", "load cell", "HX711", "4-core screened, under 0.5 m", "HX711 in a small box on the bed"), ("W2", "HX711 box", "Mega 4, 5", "4 x 0.25 screened", "screen earthed at the cabinet only"),
                                              ("W3", "hall sensor", "Mega 2", "3 x 0.25 screened", "10 k pull-up at the Mega"), ("W4", "thermocouples", "MAX6675", "type K extension", "never cut and join with copper"), ("W5", "MPU6050", "Mega 20, 21", "4 x 0.25, under 1 m", "same plug on the panel side"),
                                              ("W6", "cabinet", "operator panel", "7 x 0.75 (24 V)", "stop chain only, no mains in it"), ("W7", "drive AI2, 10 V, GND, S1, S2, COM", "load knob, brake switch", "6 x 0.5 screened", "")], h=5.6)
    s.notes(20, 72, ["Cable order: mains and drive cables enter the cabinet on the right, signal cables on the left. Cross at 90 degrees. Keep 100 mm between them.",
                     "All sensor cables end in plugs on the cabinet side so that a sensor can be changed without opening the cabinet.", "The PZEM measures between the SSR and the motor sockets, so that the losses of the SSR and contactor are not counted as motor losses."], 6.6, 5)
    s.done()


if __name__ == "__main__":
    out = HERE / "MotorPass_revF_drawings.pdf"
    with PdfPages(out) as pdf:
        for fn in (ga, head, frame, plates, sheetmetal, power, control, signal):
            fn(pdf)
        pdf.infodict().update(Title="MotorPass Rev F drawings", Author="MotorPass project")
    print(out, TITLES)
