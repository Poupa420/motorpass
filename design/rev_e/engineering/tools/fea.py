"""CalculiX pipeline for MotorPass Rev E. SIMULATION, NOT VALIDATION. Units N, mm, t, s (f in Hz).

    python3 fea.py <spec.py> [--concept X] [--out DIR] [--pin-z Z]   frame beam modal + static + mesh convergence
Functions: beam_run() welded-frame beams, block_modes() solid brick (inertia base), rigid_modes() 6-DOF body on mounts.
Beam model ignores sheet panels (no shear help: conservative for sway). Joints are fully rigid welds (optimistic).
Self-test: test_fea.py.
"""
import json
import math
import subprocess
import sys
from pathlib import Path

E, NU, RHO, G = 210000.0, 0.3, 7.85e-9, 9810.0


def ccx(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.with_suffix(".inp").write_text(text)
    r = subprocess.run(["ccx", "-i", path.stem], cwd=path.parent, capture_output=True, text=True, timeout=900)
    dat = path.with_suffix(".dat")
    if r.returncode or "*ERROR" in r.stdout or not dat.exists():
        raise RuntimeError(r.stdout[-2000:])
    return dat.read_text()


def freqs(dat):
    out, on = [], False
    for line in dat.splitlines():
        if "E I G E N V A L U E   O U T P U T" in line:
            on = True
            continue
        if on:
            f = line.split()
            if len(f) >= 5 and f[0].isdigit():
                out.append(float(f[3]))
            elif out:
                break
    return out


def table(dat, head):
    """rows of floats that follow a *NODE/EL PRINT header."""
    rows, on = [], False
    for line in dat.splitlines():
        if head in line:
            on = True
            continue
        if on:
            f = line.split()
            if not f:
                if rows:
                    break
                continue
            try:
                rows.append([float(x) for x in f[:8]])
            except ValueError:
                break
    return rows


# ------------------------------------------------------------------ beams
def _near_on(p, a, b):
    d = [y - x for x, y in zip(a, b)]
    t = max(0.0, min(1.0, sum((q - x) * v for q, x, v in zip(p, a, d)) / sum(v * v for v in d)))
    q = tuple(x + t * v for x, v in zip(a, d))
    return math.dist(p, q), q


def supported(members, supports, tol=10.0):
    """indices of members joined (by the weld rule of beam_run) to a support point; the rest would float."""
    root = list(range(len(members)))

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i
    for i, m in enumerate(members):
        for p in m[:2]:
            for j, o in enumerate(members):
                if i != j and _near_on(p, o[0], o[1])[0] <= max(o[2], o[3]) / 2 + tol:
                    root[find(i)] = find(j)
    ok = {find(i) for i, m in enumerate(members) for s in supports if _near_on(s, m[0], m[1])[0] < 1.0}
    return [i for i in range(len(members)) if find(i) in ok]


def beam_run(job, members, masses=(), pins=(), springs=(), loads=(), nseg=4, nmodes=12, tol=10.0):
    """members: (p0, p1, w, h, t, up). t=0 = solid bar, h is along `up`. A member end lying within
    half the other member's section + tol of its centre line is welded to it (stiff link).
    masses: (kg, [points]); pins: points with UX UY UZ fixed; springs: (point, kx, ky, kz) N/mm;
    loads: (point, dof, N). Returns modes if loads is empty, else max von Mises and displacement (gravity included)."""
    members = [tuple(m) for m in members]
    held = supported(members, list(pins) + [p for p, *_ in springs], tol)
    if len(held) < len(members):
        raise ValueError(f"{len(members) - len(held)} of {len(members)} members are not joined to any support")
    splits = [[] for _ in members]
    links = []
    for i, m in enumerate(members):
        for p in m[:2]:
            for j, o in enumerate(members):
                if i == j:
                    continue
                d, q = _near_on(p, o[0], o[1])
                if d <= max(o[2], o[3]) / 2 + tol:
                    splits[j].append(q)
                    if d > 0.6:
                        links.append((tuple(p), q))
    nodes, idx, els = [], {}, []

    def node(p, shared=True):
        k = tuple(round(c) for c in p)
        if shared and k in idx:
            return idx[k]
        nodes.append(tuple(p))
        if shared:
            idx[k] = len(nodes)
        return len(nodes)

    def beam(a, b, sec, up, n):
        if math.dist(a, b) < 1.0:
            return
        d = [(y - x) / math.dist(a, b) for x, y in zip(a, b)]
        u = up if abs(sum(x * y for x, y in zip(up, d))) / math.hypot(*up) < 0.99 else ((1, 0, 0) if abs(d[0]) < 0.9 else (0, 1, 0))
        k = sum(x * y for x, y in zip(u, d))
        u = [x - k * y for x, y in zip(u, d)]
        u = tuple(round(x / math.hypot(*u), 4) for x in u)
        ids = [node(a)] + [node([x + (y - x) * s / (2 * n) for x, y in zip(a, b)], False) for s in range(1, 2 * n)] + [node(b)]
        for s in range(n):
            els.append(((sec, u), (ids[2 * s], ids[2 * s + 1], ids[2 * s + 2])))

    for (p0, p1, w, h, t, up), sp in zip(members, splits):
        ln = math.dist(p0, p1)
        chain = [tuple(p0)]
        for q in sorted(sp + [tuple(p1)], key=lambda q: math.dist(p0, q)):
            if math.dist(chain[-1], q) > 1.0 and math.dist(p0, q) <= ln + 0.1:
                chain.append(q)
        for a, b in zip(chain, chain[1:]):
            beam(a, b, (w, h, t), up, nseg)
    for a, b in links:
        beam(a, b, "LINK", (0, 0, 1), 1)

    def near(p):
        return min(idx.items(), key=lambda kv: math.dist(kv[0], p))[1]

    L = ["*NODE, NSET=NALL"] + [f"{i}, {x:.3f}, {y:.3f}, {z:.3f}" for i, (x, y, z) in enumerate(nodes, 1)]
    groups = {}
    for k, (g, n) in enumerate(els, 1):
        groups.setdefault(g, []).append(f"{k}, {n[0]}, {n[1]}, {n[2]}")
    for gi, ((sec, u), lst) in enumerate(groups.items()):
        L += [f"*ELEMENT, TYPE=B32R, ELSET=G{gi}"] + lst
        if sec == "LINK":
            L.append(f"*BEAM SECTION, ELSET=G{gi}, MATERIAL=LINK, SECTION=RECT\n60, 60")
        else:
            w, h, t = sec
            shape = f"BOX\n{h:g}, {w:g}, {t:g}, {t:g}, {t:g}, {t:g}" if t else f"RECT\n{h:g}, {w:g}"
            L.append(f"*BEAM SECTION, ELSET=G{gi}, MATERIAL=S, SECTION={shape}")
        L.append(", ".join(map(str, u)))
    L.append(f"*MATERIAL, NAME=S\n*ELASTIC\n{E}, {NU}\n*DENSITY\n{RHO}\n*MATERIAL, NAME=LINK\n*ELASTIC\n{E}, {NU}\n*DENSITY\n1e-12")
    eid, ms = len(els), []
    for kg, pts in masses:
        for p in pts:
            eid += 1
            L.append(f"*ELEMENT, TYPE=MASS, ELSET=M{eid}\n{eid}, {near(p)}\n*MASS, ELSET=M{eid}\n{kg / 1000 / len(pts):.6e}")
            ms.append(f"M{eid}")
    bc = []
    if pins:
        bc += [f"{near(p)}, 1, 3" for p in pins]
    gid = len(nodes)
    for p, *k in springs:
        n = near(p)
        x, y, z = nodes[n - 1]
        for dof in range(3):
            gid += 1
            q = [x, y, z]
            q[dof] += -100 if dof == 2 else 100
            eid += 1
            L.append(f"*NODE\n{gid}, {q[0]:.3f}, {q[1]:.3f}, {q[2]:.3f}\n*ELEMENT, TYPE=SPRINGA, ELSET=K{eid}\n{eid}, {n}, {gid}\n*SPRING, ELSET=K{eid}\n\n{k[dof]:.4f}")
            bc.append(f"{gid}, 1, 3")
    assert bc, "no support"
    L += ["*BOUNDARY"] + bc
    if loads:
        L.append("*ELSET, ELSET=EB, GENERATE\n1, %d" % len(els))
        L.append("*STEP\n*STATIC\n*DLOAD\n" + "\n".join(f"G{gi}, GRAV, {G * 1.5}, 0., 0., -1." for gi in range(len(groups))))
        L += [f"{m}, GRAV, {G * 1.5}, 0., 0., -1." for m in ms]
        L.append("*CLOAD")
        L += [f"{near(p)}, {dof}, {f * 1.5:g}" for p, dof, f in loads]
        L.append("*NODE PRINT, NSET=NALL\nU\n*EL PRINT, ELSET=EB\nS\n*NODE FILE\nU\n*EL FILE\nS\n*END STEP")
    else:
        L.append(f"*STEP\n*FREQUENCY\n{nmodes}\n*NODE FILE\nU\n*END STEP")
    dat = ccx(job, "\n".join(L) + "\n")
    if not loads:
        return freqs(dat)
    s = table(dat, "stresses (elem")
    u = table(dat, "displacements (v")
    vm = max(math.sqrt(0.5 * ((a - b) ** 2 + (b - c) ** 2 + (c - a) ** 2) + 3 * (d * d + e * e + f * f)) for *_, a, b, c, d, e, f in s)
    return dict(vm_MPa=round(vm, 1), umax_mm=round(max(math.hypot(*r[1:4]) for r in u if r[0] <= len(nodes)), 3))


# ------------------------------------------------------------------ solid brick (inertia base / calibration case)
def block_modes(job, size, n, e=30000.0, nu=0.2, rho=2.4e-9, fix_x0=False, nmodes=12):
    """C3D20R block size=(Lx,Ly,Lz), n=(nx,ny,nz). Free-free unless fix_x0; rigid-body zeros are dropped."""
    nx, ny, nz = n
    ids, L = {}, ["*NODE"]
    for k in range(2 * nz + 1):
        for j in range(2 * ny + 1):
            for i in range(2 * nx + 1):
                if i % 2 + j % 2 + k % 2 <= 1:
                    ids[i, j, k] = len(ids) + 1
                    L.append(f"{ids[i, j, k]}, {size[0] * i / 2 / nx:.3f}, {size[1] * j / 2 / ny:.3f}, {size[2] * k / 2 / nz:.3f}")
    off = [(0, 0, 0), (2, 0, 0), (2, 2, 0), (0, 2, 0), (0, 0, 2), (2, 0, 2), (2, 2, 2), (0, 2, 2), (1, 0, 0), (2, 1, 0), (1, 2, 0),
           (0, 1, 0), (1, 0, 2), (2, 1, 2), (1, 2, 2), (0, 1, 2), (0, 0, 1), (2, 0, 1), (2, 2, 1), (0, 2, 1)]
    L.append("*ELEMENT, TYPE=C3D20R, ELSET=EALL")
    el = 0
    for k in range(nz):
        for j in range(ny):
            for i in range(nx):
                el += 1
                c = [str(ids[2 * i + a, 2 * j + b, 2 * k + d]) for a, b, d in off]
                L.append(f"{el}, " + ", ".join(c[:15]) + ",\n" + ", ".join(c[15:]))
    L.append(f"*SOLID SECTION, ELSET=EALL, MATERIAL=C\n*MATERIAL, NAME=C\n*ELASTIC\n{e}, {nu}\n*DENSITY\n{rho:.6e}")
    if fix_x0:
        L.append("*BOUNDARY\n" + "\n".join(f"{v}, 1, 3" for (i, _, _), v in ids.items() if i == 0))
    L.append(f"*STEP\n*FREQUENCY\n{nmodes + (0 if fix_x0 else 6)}\n*END STEP")
    return [f for f in freqs(ccx(job, "\n".join(L) + "\n")) if f > 2.0]


# ------------------------------------------------------------------ rigid body on mounts
def rigid_modes(mass_kg, inertia_kgm2, cg_mm, mounts):
    """6 natural frequencies. inertia (Ix, Iy, Iz) about the CG; mounts: ((x,y,z) mm, kx, ky, kz N/mm)."""
    import numpy as np
    K = np.zeros((6, 6))
    for p, *k in mounts:
        x, y, z = (np.array(p) - cg_mm) / 1000
        B = np.array([[1, 0, 0, 0, z, -y], [0, 1, 0, -z, 0, x], [0, 0, 1, y, -x, 0]])
        K += B.T @ np.diag(np.array(k) * 1000) @ B
    Mi = np.diag(1 / np.sqrt([mass_kg] * 3 + list(inertia_kgm2)))
    return [round(float(f), 2) for f in np.sqrt(np.clip(np.linalg.eigvalsh(Mi @ K @ Mi), 0, None)) / (2 * math.pi)]


# ------------------------------------------------------------------ spec adapter
def load_spec(path, concept=None):
    import importlib.util
    s = importlib.util.spec_from_file_location("mp_rev_e_spec", path)
    m = importlib.util.module_from_spec(s)
    sys.path.insert(0, str(Path(path).resolve().parent))
    sys.dont_write_bytecode = True
    s.loader.exec_module(m)
    out = m.build(concept or next(iter(m.CONCEPTS))) if hasattr(m, "CONCEPTS") else m.build(module=concept == "E1")
    return out if isinstance(out, tuple) else (out, {})


def frame_members(parts, skip_groups=("water",)):
    out = []
    for p in parts:
        if p["kind"] == "tube" and p["group"] not in skip_groups:
            d = [b - a for a, b in zip(p["p0"], p["p1"])]
            up = (0, 0, 1) if abs(d[2]) < 0.9 * math.hypot(*d) else (0, 1, 0)
            # ponytail: spec tube (w,h) orientation assumed h = vertical (horizontal members) / h = Y (posts)
            out.append((tuple(p["p0"]), tuple(p["p1"]), p["w"], p["h"], p["t"], up))
    return out


if __name__ == "__main__":
    import argparse
    a = argparse.ArgumentParser()
    a.add_argument("spec")
    a.add_argument("--concept")
    a.add_argument("--out", default="fea_out")
    a.add_argument("--pin-z", type=float, help="pin all member ends below this Z (default lowest end + 5)")
    o = a.parse_args()
    mem = frame_members(load_spec(o.spec, o.concept)[0])
    ends = [p for m in mem for p in m[:2]]
    z = o.pin_z if o.pin_z is not None else min(p[2] for p in ends) + 5
    pins = [p for p in ends if p[2] <= z]
    held = supported(mem, pins)
    res = {"note": "frame tubes only; no sheet panels, no equipment masses", "members": len(mem), "pins": len(pins),
           "floating_members_dropped": [f"{m[0]} -> {m[1]}" for i, m in enumerate(mem) if i not in held]}
    mem = [mem[i] for i in held]
    ends = [p for m in mem for p in m[:2]]
    res["convergence"] = {n: beam_run(f"{o.out}/frame_n{n}", mem, pins=pins, nseg=n)[:6] for n in (1, 2, 4)}
    res["static_selfweight_x1.5"] = beam_run(f"{o.out}/frame_static", mem, pins=pins, loads=[(ends[0], 3, 0.0)])
    assert res["convergence"][4][0] > 1.0, "zero-frequency mode: the tube frame is a mechanism without its sheet parts"
    print(json.dumps(res, indent=1))
