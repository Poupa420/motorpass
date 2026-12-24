"""Rev F load, strength, stability, vibration, heat and uncertainty calculations. python3 calc.py -> results.json
CALCULATED from the dimensions in ../cad/spec.py; inputs marked ASSUMED are not measured. Nothing here is a test result."""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE), str(HERE.parent / "cad")]
sys.dont_write_bytecode = True
import brake_sizing as B  # noqa: E402
import spec as S  # noqa: E402

G, E, RHO = 9.81, 210e9, 7850.0
R = {}


def rect_tube(w, h, t):
    """A, Iy (bending in the h direction), Iz, J of a sharp-cornered box section, m."""
    w, h, t = w / 1e3, h / 1e3, t / 1e3
    a = w * h - (w - 2 * t) * (h - 2 * t)
    iy = (w * h ** 3 - (w - 2 * t) * (h - 2 * t) ** 3) / 12
    iz = (h * w ** 3 - (h - 2 * t) * (w - 2 * t) ** 3) / 12
    am = (w - t) * (h - t)
    return a, iy, iz, 4 * am ** 2 * t / (2 * (w + h - 2 * t))


def frame(nodes, elems, fixed, masses, loads=None):
    """3D Euler-Bernoulli frame. elems = (i, j, w, h, t). Returns (first natural frequencies, displacement)."""
    n = len(nodes) * 6
    K, M = np.zeros((n, n)), np.zeros((n, n))
    for i, j, w, h, t in elems:
        a, b = np.array(nodes[i]) / 1e3, np.array(nodes[j]) / 1e3
        L = np.linalg.norm(b - a)
        ex = (b - a) / L
        up = np.array([0, 0, 1.0]) if abs(ex[2]) < 0.9 else np.array([1.0, 0, 0])
        ey = np.cross(up, ex); ey /= np.linalg.norm(ey)
        ez = np.cross(ex, ey)
        A, Iy, Iz, J = rect_tube(w, h, t)
        gj = E / 2.6 * J
        k = np.zeros((12, 12))
        for p, q, v in ((0, 0, E * A / L), (0, 6, -E * A / L), (6, 6, E * A / L), (3, 3, gj / L), (3, 9, -gj / L), (9, 9, gj / L)):
            k[p, q] = k[q, p] = v
        for (d, r, sg, I) in ((1, 5, 1, Iz), (2, 4, -1, Iy)):
            c = E * I / L ** 3
            idx = [d, r, d + 6, r + 6]
            s = np.array([[12, 6 * L * sg, -12, 6 * L * sg], [0, 4 * L * L, -6 * L * sg, 2 * L * L], [0, 0, 12, -6 * L * sg], [0, 0, 0, 4 * L * L]]) * c
            s = np.triu(s) + np.triu(s, 1).T
            k[np.ix_(idx, idx)] += s
        T = np.kron(np.eye(4), np.array([ex, ey, ez]))
        dof = [6 * i + q for q in range(6)] + [6 * j + q for q in range(6)]
        K[np.ix_(dof, dof)] += T.T @ k @ T
        m = RHO * A * L / 2
        for nd in (i, j):
            for q in range(3):
                M[6 * nd + q, 6 * nd + q] += m
                M[6 * nd + 3 + q, 6 * nd + 3 + q] += m * L * L / 100 + 1e-6
    for nd, m in masses.items():
        for q in range(3):
            M[6 * nd + q, 6 * nd + q] += m
    free = [d for d in range(n) if d not in {6 * nd + q for nd in fixed for q in range(3)}]
    Kf, Mf = K[np.ix_(free, free)], M[np.ix_(free, free)]
    ms = 1 / np.sqrt(np.diag(Mf))
    w2 = np.linalg.eigvalsh(ms[:, None] * Kf * ms[None, :])
    fr = np.sqrt(np.clip(w2, 0, None)) / 2 / math.pi
    u = None
    if loads is not None:
        F = np.zeros(n)
        for (nd, q), v in loads.items():
            F[6 * nd + q] += v
        u = np.zeros(n)
        u[free] = np.linalg.solve(Kf, F[free])
        u = u.reshape(-1, 6)
    return fr, u


def selftest():
    """cantilever: tip deflection PL^3/3EI and first bending frequency."""
    N, L = 20, 1.0
    nodes = [(1000 * L * i / N, 0, 0) for i in range(N + 1)]
    el = [(i, i + 1, 40, 80, 3) for i in range(N)]
    # clamp = pin two adjacent nodes far apart is not a clamp, so use a very stiff stub
    nodes = [(-1000, 0, 0), (-500, 0, 0)] + nodes
    el = [(0, 1, 400, 400, 100), (1, 2, 400, 400, 100)] + [(i + 2, j + 2, *r) for i, j, *r in el]
    fr, u = frame(nodes, el, [0, 1, 2], {}, {(N + 2, 2): -100.0})
    A, Iy, _, _ = rect_tube(40, 80, 3)
    ref = 100 * L ** 3 / 3 / E / Iy
    assert abs(-u[N + 2, 2] / ref - 1) < 0.02, (u[N + 2, 2], ref)
    _, _, Iz, _ = rect_tube(40, 80, 3)
    f1 = 3.516 / 2 / math.pi * math.sqrt(E * Iz / (RHO * A * L ** 4))
    f = fr[fr > 1][0]                        # skip the free rotation about the pinned line
    assert abs(f / f1 - 1) < 0.03, (f, f1)


def station(mass_dut, x_dut, panel=6.0):
    """bed + stand; brake and motor lumped on nodes at shaft height through stiff links."""
    N, el, ma = [], [], {}

    def nd(*p):
        for k, q in enumerate(N):
            if math.dist(p, q) < 1:
                return k
        N.append(p)
        return len(N) - 1

    zc, y = S.ZR - 40, S.RAIL_Y
    x1, x2 = S.XL
    xs = sorted({0, x1, 120, 230, 520, x2, S.RAIL_L, round(x_dut)})
    for s in (-1, 1):
        for a, b in zip(xs, xs[1:]):
            el.append((nd(a, s * y, zc), nd(b, s * y, zc), 40, 80, 3))
        for x in S.XL:
            zz = [50, 180, S.ZR - 140, zc]
            for a, b in zip(zz, zz[1:]):
                el.append((nd(x, s * y, a), nd(x, s * y, b), 40, 40, 2))
            el.append((nd(x, s * y, 50), nd(x, s * 250, 50), 50, 50, 3))
        el.append((nd(x1, s * y, 180), nd(x2, s * y, 180), 30, 30, 2))
    for x in S.XL:
        el += [(nd(x, -y, 50), nd(x, y, 50), 50, 50, 3), (nd(x, -y, S.ZR - 140), nd(x, y, S.ZR - 140), 40, 40, 2)]
    for x in S.XL:            # end diagonals: without them a 24 kg motor gives a 50 Hz mode, on top of 2850 rpm
        el.append((nd(x, -y, 180), nd(x, y, S.ZR - 140), 30, 30, 2))
    for x in (120, 520):
        el.append((nd(x, -y, zc), nd(x, y, zc), 40, 40, 2))
    el.append((nd(x1, -y, 180), nd(x2, -y, S.ZR - 140), 30, 30, 2))
    for x, m in ((230, 22 + 11), (round(x_dut), mass_dut)):
        c = nd(x, 0, S.ZS)
        el += [(c, nd(x, s * y, zc), 80, 80, 10) for s in (-1, 1)]
        ma[c] = m
    for x in S.XL:
        ma[nd(x, -y, 180)] = 6.0        # half of cabinet + resistor cage at each end, ASSUMED 24 kg
        ma[nd(x, y, 180)] = 6.0
    fixed = [nd(x, s * 250, 50) for x in S.XL for s in (-1, 1)]
    top = nd(round(x_dut), 0, S.ZS)
    fr, u = frame(N, el, fixed, ma, {(top, 1): 100.0})
    return fr, abs(u[top, 1]) * 1e3


def main():
    selftest()
    # 1 duty
    R["duty"] = [dict(kW=p, rpm=n, Nm=round(B.torque(p, n), 2)) for p, n in B.FLEET]
    tmax = max(d["Nm"] for d in R["duty"] if d["kW"] * 1000 <= 3000 and not (d["kW"] == 2.2 and d["rpm"] < 2000))
    # 2 brake
    def point(p, rpm):
        lo, hi = 0.0, 5.0
        for _ in range(50):
            mid = (lo + hi) / 2
            fs = rpm / 60 - mid
            t = B.machine(B.M["v_n"] * fs / 50, fs, rpm)["T"]
            lo, hi = (mid, hi) if t < B.torque(p, rpm) else (lo, mid)
        fs = rpm / 60 - lo
        r = B.machine(B.M["v_n"] * fs / 50, fs, rpm)
        return dict(kW=p, rpm=rpm, Nm=round(r["T"], 2), drive_Hz=round(fs, 2), line_A_delta=round(r["I"] * math.sqrt(3), 1),
                    resistor_W=round(r["P_el"]), ok=bool(r["I"] * math.sqrt(3) <= 10 and r["P_el"] <= 2640 and abs(r["T"] - B.torque(p, rpm)) < 0.05))
    R["brake"] = [point(p, n) for p, n in B.FLEET]
    R["resistor"] = dict(bank="4 x 40 ohm 1000 W, two strings of two", ohm=40, min_ohm=21, max_W_at_380V=round(380 ** 2 / 40), chopper_peak_A=round(380 / 40, 1),
                         limit_W=2640, each_W=660, each_use=0.66)
    # 3 load cell
    F = 10 * G
    R["load_cell"] = dict(range_kg=10, arm_mm=S.ARM, full_scale_Nm=round(F * S.ARM / 1e3, 2), rated_10Nm_share=round(tmax / (F * S.ARM / 1e3), 2),
                          stop_free_mm=1.0, cradle_rotation_at_stop_deg=round(math.degrees(math.atan(1 / S.STOP_Y)), 2))
    # 4 cradle rollers
    m_cr = 22 + 11                                         # brake 22 kg (ABB 100L class, ASSUMED) + cradle parts
    fr = m_cr * G / 4 / math.cos(S.A_ROLL)
    mu = 0.0015                                            # deep-groove ball bearing, SKF simple model
    t_fr = 4 * 0.5 * mu * fr * 0.012 / (S.R_ROLL / 1e3) * S.R_DISC / 1e3
    R["rollers"] = dict(load_each_N=round(fr), static_capacity_6201_N=3100, friction_Nm=round(t_fr, 3))
    # 5 starting transient on the arm: breakdown torque 2.5 x rated is taken by the stop stud, not by the cell
    t_pk = 2.5 * tmax
    f_pk = t_pk / (S.STOP_Y / 1e3)
    w = f_pk * 0.058                                       # arm root moment at the bolts, stop stud at 172, bolts at 114
    R["stop"] = dict(torque_Nm=round(t_pk, 1), stud_N=round(f_pk), arm_bending_MPa=round(w / (0.010 * 0.072 ** 2 / 6) / 1e6, 1),
                     bolt_pair_N=round(w / 0.044), key_shaft_shear_MPa=round(16 * t_pk / math.pi / 0.014 ** 3 / 1e6))
    # 6 crossbar + clamp
    R["clamp"] = dict(M10_preload_N=15000, friction_mu=0.15, holding_moment_Nm=round(4 * 15000 * 0.15 * 2 * 0.125), needed_Nm=round(t_pk, 1))
    # 7 stand: stiffness, resonance
    R["frame"] = {}
    for tag, m, x in (("7 kg motor", 7, 575), ("24 kg motor", 24, 625), ("45 kg design mass", 45, 650)):
        f, d = station(m, x)
        R["frame"][tag] = dict(f_Hz=[round(float(v), 1) for v in f[:5]], side_push_100N_mm=round(d, 2))
    # 8 tipping about the foot line, y = 250
    parts = json.loads((HERE.parent / "cad" / "parts.json").read_text()) if (HERE.parent / "cad" / "parts.json").exists() else None
    steel = parts["made_kg"] if parts else 45.0
    stat = steel + 22 + 24 + 6                             # brake, cabinet + cage + contents ASSUMED 24, panel 6
    for tag, md in (("empty", 0), ("24 kg motor", 24)):
        tip = (stat + md) * G * 0.25 / 0.9
        R.setdefault("tipping", {})[tag] = dict(total_kg=round(stat + md), push_at_900mm_to_tip_N=round(tip), safe_at_1p5_N=round(tip / 1.5))
    # 9 room heat, supply
    R["supply"] = dict(dut_max_A=16, note="motor under test on C16; drive needs only its losses while braking", room_heat_kW_at_2p2=round(2.2 / 0.75, 1))
    # 10 uncertainty of efficiency, k = 1 components (type B unless stated)
    out = []
    for p, n, eff, pf in ((0.37, 2800, 0.62, 0.92), (0.74, 2800, 0.68, 0.92), (1.1, 2800, 0.72, 0.93), (1.5, 2890, 0.75, 0.94), (2.2, 2850, 0.78, 0.95)):
        T, pin = B.torque(p, n), p * 1000 / eff            # efficiency and PF here are ASSUMED, only to size the error terms
        q = pin * math.tan(math.acos(pf))
        r3 = math.sqrt(3)
        for meter, a_p, dphi in (("PZEM as owned", 0.005, 0.010), ("PZEM after kettle + capacitor check", 0.003, 0.002), ("0.2 % analyser", 0.002, 0.0)):
            u_p = math.hypot(a_p / r3, q * dphi / r3 / pin)
            u_t = math.sqrt((0.001 * F * S.ARM / 1e3 / r3) ** 2 + (0.001 * T / r3) ** 2 + (t_fr / r3) ** 2 + (0.02 / r3) ** 2) / T
            u_n = 0.5 / n
            u = math.sqrt(u_p ** 2 + u_t ** 2 + u_n ** 2)
            out.append(dict(kW=p, meter=meter, u_power_pct=round(100 * u_p, 2), u_torque_pct=round(100 * u_t, 2), u_speed_pct=round(100 * u_n, 3),
                            u_eff_points_k1=round(100 * eff * u, 2), U_eff_points_k2=round(200 * eff * u, 2)))
    R["uncertainty"] = out
    (HERE / "results.json").write_text(json.dumps(R, indent=1))
    print(json.dumps(R, indent=1))


if __name__ == "__main__":
    main()
