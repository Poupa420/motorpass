"""A3 drawing PDF from fc_build.py output. python3 drawings.py <cad_dir> [out.pdf]
GA (2 sheets), one sheet per assembly, tube cut list, bill of materials (from <cad_dir>/BOM.csv). Visible edges only.
View coordinates are model coordinates: front = (X, Z), left = (-Y, Z), top = (X, Y). Text is >= 3 mm high at A3."""
import csv
import json
import sys
from collections import Counter
from datetime import date

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from matplotlib.collections import LineCollection  # noqa: E402

W, H, FS = 420, 297, 11.5
STATUS = "CONCEPT, NOT RELEASED FOR MANUFACTURE"
NAMES = {"frame": "Welded frame", "ibase": "Inertia base and lifting points", "mounts": "Buffers and fail-safe stops", "clamp": "Motor clamps",
         "hood": "Guard hood", "tower": "Control tower", "elec": "Electrics compartment", "door": "Electrics door", "water": "Water module (provision)"}
ITEMS = [("Control tower, folded sheet", (30, 1500)), ("HMI display", (210, 1492)), ("Variac dial", (210, 1228)), ("Emergency stop", (315, 1040)),
         ("Guard hood, polycarbonate 4 mm", (1300, 1150)), ("Inertia base, concrete filled", (1200, 770)), ("Rubber buffer (4)", (720, 694)),
         ("Welded tube frame", (1515, 400)), ("Levelling foot M16 (10)", (1515, 15)), ("Tower tie bracket (2)", (437, 640)),
         ("Electrics door", (210, 600)), ("Motor clamp bar (4)", (928, 865))]


def extent(views):
    pts = [p for v in views for line in v for p in line]
    xs, ys = zip(*pts)
    return min(xs), max(xs), min(ys), max(ys)


class Sheet:
    def __init__(self, title, n, total, scale):
        self.fig = plt.figure(figsize=(W / 25.4, H / 25.4))
        self.ax = ax = self.fig.add_axes((0, 0, 1, 1))
        ax.set(xlim=(0, W), ylim=(0, H))
        ax.axis("off")
        ax.add_patch(plt.Rectangle((8, 8), W - 16, H - 16, fill=False, lw=0.9))
        x, y, w, h = W - 188, 8, 180, 36
        ax.add_patch(plt.Rectangle((x, y), w, h, fc="white", ec="k", lw=0.9, zorder=3))
        for xa, ya, xb, yb in ((x, y + 12, x + w, y + 12), (x, y + 24, x + w, y + 24), (x + 95, y, x + 95, y + 24), (x + 140, y, x + 140, y + 24)):
            ax.plot((xa, xb), (ya, yb), "k", lw=0.5, zorder=4)
        self.text(x + 3, y + 30, f"MotorPass Rev E1.2: {title}", 13, va="center")
        for dx, dy, s in ((3, 18, "Units mm, A3, not checked"), (98, 18, f"Scale {scale}"), (143, 18, f"Sheet {n} / {total}"),
                          (3, 6, "Nothing built or tested"), (98, 6, f"MP-E-{n:02d}"), (143, 6, f"{date.today()}")):
            self.text(x + dx, y + dy, s, va="center")
        self.text(12, 13, STATUS, 13, color="#A72920", weight="bold")

    def text(self, x, y, s, size=FS, **kw):
        self.ax.text(x, y, s, fontsize=size, zorder=6, **kw)

    def place(self, lines, sc, left, bottom, label=None, **style):
        """draw model-coordinate lines with the lower left corner at (left, bottom); returns model -> sheet."""
        x0, x1, y0, y1 = extent([lines])

        def tr(a, b):
            return left + (a - x0) / sc, bottom + (b - y0) / sc
        self.ax.add_collection(LineCollection([[tr(*p) for p in line] for line in lines], linewidths=style.get("lw", 0.45), colors="k"))
        if label:
            self.text(left + (x1 - x0) / sc / 2, bottom + (y1 - y0) / sc + 3, label, ha="center", weight="bold")
        return tr

    def arrow(self, a, b):
        self.ax.annotate("", a, b, arrowprops=dict(arrowstyle="<->", lw=0.6, shrinkA=0, shrinkB=0), zorder=5)

    def dim_h(self, tr, a, b, z_from, y_sheet, label=None):
        """horizontal dimension between model abscissae a, b; extension lines from model ordinate z_from."""
        (xa, ya), (xb, _) = tr(a, z_from), tr(b, z_from)
        for x in (xa, xb):
            self.ax.plot((x, x), (ya, y_sheet + (-1.5 if y_sheet < ya else 1.5)), color="#1F4E9A", lw=0.4)
        self.arrow((xa, y_sheet), (xb, y_sheet))
        self.text((xa + xb) / 2, y_sheet + 1, label or f"{abs(b - a):.0f}", ha="center")

    def dim_v(self, tr, a, b, x_from, x_sheet, label=None):
        (xa, ya), (_, yb) = tr(x_from, a), tr(x_from, b)
        for y in (ya, yb):
            self.ax.plot((xa, x_sheet + (-1.5 if x_sheet < xa else 1.5)), (y, y), color="#1F4E9A", lw=0.4)
        self.arrow((x_sheet, ya), (x_sheet, yb))
        self.text(x_sheet - 1, (ya + yb) / 2, label or f"{abs(b - a):.0f}", rotation=90, ha="right", va="center")

    def balloon(self, n, target, at):
        self.ax.annotate(str(n), target, at, fontsize=FS, ha="center", va="center", zorder=7,
                         arrowprops=dict(arrowstyle="-", lw=0.5, shrinkB=0), bbox=dict(boxstyle="circle,pad=0.2", fc="white", ec="k", lw=0.6))

    def save(self, pdf):
        pdf.savefig(self.fig)
        plt.close(self.fig)


def table_pages(title, head, widths, rows, per=30):
    """pages of a ruled table; returns [(title, draw(sheet))]."""
    def page(chunk):
        def draw(s):
            y = H - 22
            s.text(14, y + 6, title, 14, weight="bold")
            for i, row in enumerate([head] + chunk):
                x = 14
                for cell, w in zip(row, widths):
                    s.text(x + 1.5, y - 5, str(cell), weight="bold" if i == 0 else "normal")
                    x += w
                s.ax.plot((14, 14 + sum(widths)), (y - 7, y - 7), color="0.6", lw=0.4)
                y -= 7
        return draw
    return [(title, page(rows[i:i + per])) for i in range(0, len(rows), per)]


def main():
    d = sys.argv[1]
    V = json.load(open(f"{d}/views.json"))
    P = json.load(open(f"{d}/parts.json"))["parts"]
    vis = {g: {k: v["vis"] for k, v in vs.items()} for g, vs in V.items()}
    if "lifting" in vis:        # the four eyes belong on the inertia base sheet
        for k in vis["ibase"]:
            vis["ibase"][k] = vis["ibase"][k] + vis["lifting"][k]
    T = json.load(open(f"{d}/../RESULTS_B1.json"))["tipping"]
    lim = lambda k: 10 * (T[k]["safe_force_N_at_SF_1p5"] // 10)  # noqa: E731

    def ga1(s):
        g = vis["GA"]
        f = s.place(g["front"], 10, 38, 78, "FRONT")
        x0, x1, y0, y1 = extent([g["front"]])
        s.dim_h(f, x0, x1, 0, 64)
        s.dim_v(f, 0, y1, x0, 20)
        s.dim_v(f, 0, 1620, 10, 29, "1620 cabinet")
        s.dim_v(f, 0, 850, 1540, f(1640, 0)[0], "850 bed")
        for n, (_, (mx, mz)) in enumerate(ITEMS, 1):
            px, py = f(mx, mz)
            at = {1: (38, 262), 2: (80, 262), 3: (88, 225), 4: (88, 200), 5: (190, 230), 6: (212, 172), 7: (105, 70), 8: (212, 130),
                  9: (212, 72), 10: (60, 70), 11: (37, 72), 12: (140, 250)}[n]
            s.balloon(n, (px, py), at)
        lv = s.place(g["left"], 10, 236, 78, "LEFT SIDE")
        x0, x1, *_ = extent([g["left"]])
        s.dim_h(lv, x0, x1, 0, 64, f"{x1 - x0:.0f} depth")
        s.text(322, 282, "ITEMS", 13, weight="bold")
        for n, (name, _) in enumerate(ITEMS, 1):
            s.text(318, 274 - 8 * n, f"{n}  {name}")
        for i, t in enumerate(("OPERATING LIMITS (calculated, not tested)",
                               "1. Tie the tower to the frame (2 brackets) before use. Never free-standing.",
                               f"2. Base removed, no tower, hood open: push at most {lim('frame_hood_only_base_removed_hood_open_300N_at_1250')} N at 1250 mm.",
                               f"3. Complete station, hood open: push at most {lim('station_tied_hood_open_300N_at_1600')} N at 1600 mm.",
                               "4. Buffers: load-test stiffness before acceptance (80 N/mm, 75 to 85).",
                               "5. Remove the four lifting eyes after installation.")):
            s.text(12, 52 - 6 * i, t, weight="bold" if i == 0 else "normal")

    def ga2(s):
        g = vis["GA"]
        t = s.place(g["top"], 10, 30, 135, "TOP")
        x0, x1, y0, y1 = extent([g["top"]])
        s.dim_h(t, 465, 990, 65, 122)
        s.dim_h(t, 990, 1515, 65, 122)
        s.dim_h(t, 20, 400, 110, 122, "380 tower feet")
        s.dim_h(t, x0, x1, y0, 108)
        s.dim_v(t, 65, 685, 1515, t(1640, 0)[0], "620 feet")
        s.dim_v(t, y0, y1, x0, 20)
        ix = extent([g["iso"]])
        sc = max((ix[1] - ix[0]) / 185, (ix[3] - ix[2]) / 215)
        s.place(g["iso"], sc, 222, 55, "ISOMETRIC (not to scale)")
        s.text(12, 70, "Frame foot centres 525 + 525 x 620. Tower foot centres 350 x 500.")
        s.text(12, 62, "Floating base to fixed structure: at least 15 mm (fail-safe stops: 4 mm by intent).")

    def assembly(name):
        def draw(s, sc, row):
            g = vis[name]
            ex = {k: extent([g[k]]) for k in ("front", "left", "top")}
            w = {k: (e[1] - e[0]) / sc for k, e in ex.items()}
            h = {k: (e[3] - e[2]) / sc for k, e in ex.items()}
            if row:       # tall parts: the three views side by side
                yb = 56 + max(0, (215 - max(h.values())) / 2)
                x, pos = 30, {}
                for k in ("front", "left", "top"):
                    pos[k] = (x, yb)
                    x += w[k] + 32
                iso_box = (x - 6, 52, 405, 278)
                yt = yb
            else:
                c1 = max(w["front"], w["top"])
                row1, row2 = max(h["front"], h["left"]), h["top"]
                yb = 60 + max(0, (170 - row1 - row2) / 2)
                yt = yb + row2 + 30
                pos = {"front": (32 + (c1 - w["front"]) / 2, yt), "left": (32 + c1 + 42, yt), "top": (32 + (c1 - w["top"]) / 2, yb)}
                iso_box = (32 + c1 + 34, 50, 405, yt - 18)
            tr = {k: s.place(g[k], sc, *pos[k], {"front": "FRONT", "left": "LEFT SIDE", "top": "TOP"}[k]) for k in ("front", "left", "top")}
            xl = pos["front"][0]
            if name not in ("frame", "ibase"):
                for k in ("front", "left", "top"):
                    s.dim_h(tr[k], ex[k][0], ex[k][1], ex[k][2], tr[k](ex[k][0], ex[k][2])[1] - 7)
                for k in ("front", "top"):
                    s.dim_v(tr[k], ex[k][2], ex[k][3], ex[k][0], tr[k](ex[k][0], ex[k][2])[0] - 7)
            ix = extent([g["iso"]])
            x0, y0, x1, y1 = iso_box
            if x1 - x0 > 60 and y1 - y0 > 45:
                s.place(g["iso"], max((ix[1] - ix[0]) / (x1 - x0 - 10), (ix[3] - ix[2]) / (y1 - y0 - 10)), x0 + 4, y0 + 2,
                        "ISOMETRIC (not to scale)")
            if name == "frame":
                f, lv = tr["front"], tr["left"]
                for a, b in ((465, 990), (990, 1515)):
                    s.dim_h(f, a, b, 0, yt - 7)
                for i, (z, label) in enumerate(((180, "180 lower rail"), (648, "648 buffer rail"), (842.5, "842 deck"))):
                    s.dim_v(f, 0, z, 465, xl - 6 - 6.5 * i, label)
                s.dim_h(lv, -685, -65, 0, yt - 7, "620 legs")
                s.dim_h(lv, -565, -185, 648, lv(0, 730)[1], "380 buffer rails")
                s.text(12, 36, "Legs SHS 50x50x3, main rails RHS 80x40x3, buffer rails RHS 60x40x3, braces SHS 30x30x2.")
                s.text(12, 28, "Tube sizes and lengths: cut list sheet. Joints welded, not designed or checked here.")
            if name == "ibase":
                t = tr["top"]
                for x in (720, 1260):
                    for y in (185, 565):
                        s.ax.add_patch(plt.Circle(t(x, y), 25 / sc, fill=False, ls="--", color="#A72920", lw=0.8))
                s.dim_h(t, 720, 1260, 185, t(0, 105)[1] - 7, "540 buffers")
                s.dim_h(t, 510, 1470, 105, t(0, 105)[1] - 15, "960 base")
                s.dim_h(t, 570, 1410, 600, t(0, 645)[1] + 9, "840 lifting eyes")
                s.dim_v(t, 185, 565, 720, t(510, 0)[0] - 7, "380 buffers")
                s.dim_v(t, 105, 645, 510, t(510, 0)[0] - 15, "540 base")
                s.dim_v(t, 255, 495, 1470, t(1470, 0)[0] + 9, "240 seat rails")
                s.text(12, 36, "Welded tray RHS 100x50x4 and 3 mm sheet, concrete C25 fill. Mass 122 kg without motor.")
                s.text(12, 28, "Dashed circles: buffers D50x40 under the tray, 80 N/mm. Lifting eyes M12, removed after installation.")
        return draw

    def scale_of(name):
        """largest standard scale at which one of the two layouts fits; returns (scale, side-by-side?)."""
        e = {k: extent([vis[name][k]]) for k in ("front", "left", "top")}
        for sc in (1, 2, 2.5, 5, 10, 15, 20):
            w = {k: (v[1] - v[0]) / sc for k, v in e.items()}
            h = {k: (v[3] - v[2]) / sc for k, v in e.items()}
            two = max(w["front"], w["top"]) + w["left"] <= 320 and max(h["front"], h["left"]) + h["top"] <= 175
            row = name not in ("frame", "ibase") and sum(w.values()) <= 300 and max(h.values()) <= 205
            if row and (not two or h["front"] > 110):
                return sc, True
            if two:
                return sc, False
        return 25, False

    cut = Counter((p["profile"].replace(" brace, ends cut to fit", " brace"), round(p["length"])) for p in P
                  if p["make"] == "made" and p["length"] and p["profile"].startswith(("SHS", "RHS")))
    bom = list(csv.DictReader(open(f"{d}/BOM.csv")))
    pages = [("General arrangement 1: front and side", ga1, "1:10"), ("General arrangement 2: top and isometric", ga2, "1:10")]
    for name in NAMES:
        if name in vis:
            sc, row = scale_of(name)
            pages.append((NAMES[name], lambda s, n=name, c=sc, r=row: assembly(n)(s, c, r), f"1:{sc:g}"))
    pages += [(t, f, "none") for t, f in table_pages("Tube cut list (centre-line lengths; allow for mitre and cope)", ["Section", "Length mm", "Qty"],
                                                      [110, 40, 20], [[a, b, c] for (a, b), c in sorted(cut.items())])]
    rows = [[i, r["category"], r["description"][:88], r["qty"], r["unit"], "UNPRICED" if r["status"] == "UNPRICED" else
             ("owned" if r["status"] == "OWNED" else "list price")] for i, r in enumerate(bom, 1)]
    pages += [(t, f, "none") for t, f in table_pages("Bill of materials (prices: BOM.csv and SOURCES.csv; no total is stated)",
                                                      ["No", "Group", "Description", "Qty", "Unit", "Price"], [12, 30, 280, 24, 16, 30], rows)]
    with PdfPages(sys.argv[2] if len(sys.argv) > 2 else f"{d}/drawings.pdf") as pdf:
        for n, (title, draw, scale) in enumerate(pages, 1):
            s = Sheet(title.split(" (")[0] if scale == "none" else title, n, len(pages), scale)
            draw(s)
            s.save(pdf)
    print(len(pages), "sheets")


main()
