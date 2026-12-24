"""revE_fea.png: frame mode 1 and the 1500 N lean case, from the CalculiX .frd files. Drawn 150 mm wide, text >= 8 pt.
python3 plot_fea.py <out.png>   (needs ../fea/frame_stud_n4.frd, ../fea/LC3_*_n8.frd and ../RESULTS_B1.json)"""
import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Line3DCollection  # noqa: E402

plt.rcParams.update({"font.size": 8})
EDGES = ((0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7))


def frd(path):
    """nodes {id: xyz}, brick elements [8 corner ids], first DISP and STRESS blocks {id: values}."""
    nodes, els, res, mode, block = {}, [], {}, None, None
    for ln in open(path):
        key = (ln[:6].split() or [""])[0]
        if key == "2C":
            mode = "n"
        elif key == "3C":
            mode = "e"
        elif key == "-4":
            block = ln.split()[1]
            mode = "r" if block not in res else None
            res.setdefault(block, {})
        elif key == "-3":
            mode = None
        elif mode == "e" and key == "-1":
            els.append([])
        elif mode == "e" and key == "-2":
            els[-1] += [int(ln[i:i + 10]) for i in range(3, len(ln.rstrip()), 10)]
        elif mode == "n" and key == "-1":
            nodes[int(ln[3:13])] = [float(ln[13 + 12 * i:25 + 12 * i]) for i in range(3)]
        elif mode == "r" and key == "-1":
            res[block][int(ln[3:13])] = [float(ln[i:i + 12]) for i in range(13, len(ln.rstrip()), 12)]
    return nodes, [e[:8] for e in els], res


def draw(ax, nodes, els, value, disp, scale, label, fig, **norm):
    seg, col, ghost = [], [], []
    for e in els:
        for i, j in EDGES:
            a, b = e[i], e[j]
            seg.append([np.add(nodes[a], np.multiply(scale, disp[a])), np.add(nodes[b], np.multiply(scale, disp[b]))])
            col.append((value[a] + value[b]) / 2)
            ghost.append([nodes[a], nodes[b]])
    ax.add_collection3d(Line3DCollection(ghost, colors="0.82", linewidths=0.25))
    lc = Line3DCollection(seg, cmap="viridis", linewidths=0.8, **norm)
    lc.set_array(np.array(col))
    ax.add_collection3d(lc)
    ax.set(xlim=(400, 1600), ylim=(-30, 780), zlim=(0, 900))
    ax.set_xticks([500, 1000, 1500])
    ax.set_yticks([0, 350, 700])
    ax.set_zticks([0, 450, 900])
    ax.set_xlabel("X mm", labelpad=0)
    ax.set_ylabel("Y mm", labelpad=0)
    ax.set_zlabel("")
    ax.tick_params(pad=0)
    ax.set_box_aspect((1200, 810, 900), zoom=1.1)
    ax.view_init(22, -58)
    fig.colorbar(lc, ax=ax, shrink=0.6, pad=0.09, label=label)


R = json.load(open("../RESULTS_B1.json"))
fig = plt.figure(figsize=(5.9, 7.2))
zero = [0.0, 0.0, 0.0]
n, e, r = frd("../fea/frame_stud_n4.frd")
u = {k: r["DISP"].get(k, zero)[:3] for k in n}
mag = {k: float(np.linalg.norm(v)) for k, v in u.items()}
top = max(mag.values())
ax = fig.add_axes((0.0, 0.54, 0.98, 0.40), projection="3d")
draw(ax, n, e, {k: v / top for k, v in mag.items()}, u, 90 / top, "relative displacement", fig)
fig.text(0.5, 0.975, f"(a) Frame on its feet: first mode, {R['frame_modes_Hz_on_feet_studs']['8'][0]:.0f} Hz (shape only)", ha="center", fontsize=9)

n, e, r = frd("../fea/LC3_LC1_plus_lean_1500N_front_corner_n8.frd")
vm = {}
for k in n:
    s = r["STRESS"].get(k, [0] * 6)
    vm[k] = float(np.sqrt(0.5 * ((s[0] - s[1]) ** 2 + (s[1] - s[2]) ** 2 + (s[2] - s[0]) ** 2) + 3 * (s[3] ** 2 + s[4] ** 2 + s[5] ** 2)))
ax = fig.add_axes((0.0, 0.08, 0.98, 0.37), projection="3d")
# colour scale capped at the tube stress range; the pinned foot-stud node is a singularity and saturates
draw(ax, n, e, vm, {k: r["DISP"].get(k, zero)[:3] for k in n}, 2000, "node-averaged von Mises, MPa", fig, norm=matplotlib.colors.Normalize(0, 8))
ax.plot([465], [65], [0], marker="o", ms=9, mfc="none", mec="#C00000", mew=1.5, ls="")
fig.text(0.5, 0.505, "(b) 1500 N lean on front-left corner, loads x1.5, deflection x2000", ha="center", fontsize=9)
fig.text(0.5, 0.483, "Tubes: 7.6 MPa maximum, mesh converged (limit 141). Colour scale stops at 8 MPa.", ha="center")
fig.text(0.5, 0.461, "Red circle: pinned foot stud, point singularity (not converged); hand value 24 MPa.", ha="center")
fig.text(0.5, 0.025, "CalculiX beam simulation, not validated; nothing built or tested.\nGrey = unloaded shape. Joints rigid; sheet panels not modelled. Axes in mm.",
         ha="center", fontsize=8)
fig.savefig(sys.argv[1], dpi=300)
