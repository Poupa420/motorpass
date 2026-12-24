"""Rev F brake options: can each one load the motors this workshop repairs? Run: python3 brake_sizing.py
Every machine parameter below is ASSUMED (typical textbook-size values), not measured. This sizes hardware; it is
never used to calculate the efficiency of a tested motor."""
import math


import numpy as np

W_SYNC2 = 2 * math.pi * 50            # rad/s, 2-pole at 50 Hz

# ---------------------------------------------------------------- duty points
FLEET = [(0.37, 2800), (0.55, 2800), (0.74, 2800), (1.1, 2800), (1.5, 2890), (2.2, 2850), (3.0, 2850), (1.1, 1400), (1.5, 1400), (2.2, 1420)]


def torque(p_kw, rpm):
    return p_kw * 1000 / (2 * math.pi * rpm / 60)


# ---------------------------------------------------------------- 3 kW, 2-pole, 400 V star load machine (per phase, ASSUMED)
M = dict(r1=1.9, r2=1.6, x1=2.4, x2=2.9, xm0=88.0, v_n=230.9, f_n=50.0, p_fw_core=230.0)


def xm_of(e_over_f, m=M):
    """Magnetising reactance (ohm at 50 Hz) against air-gap volts per hertz: flat, then saturating (ASSUMED curve)."""
    r = e_over_f / (m["v_n"] / m["f_n"])
    return m["xm0"] * float(np.interp(r, [0, 0.55, 0.8, 0.9, 1.0, 1.1, 1.2, 1.35], [1.25, 1.25, 1.17, 1.09, 1.0, 0.86, 0.68, 0.45]))


def machine(v, fs, rpm, m=M):
    """Fed (or loaded) at phase voltage v, stator frequency fs, shaft speed rpm. Generator torque is positive here."""
    a = fs / 50
    s = (60 * fs - rpm) / (60 * fs)
    xm = m["xm0"]
    for _ in range(60):
        z2 = m["r2"] / s + 1j * m["x2"] * a if abs(s) > 1e-9 else 1e12
        zm = 1j * xm * a
        zp = z2 * zm / (z2 + zm)
        i1 = v / (m["r1"] + 1j * m["x1"] * a + zp)
        e = abs(i1 * zp)
        new = xm_of(e / fs, m)
        if abs(new - xm) < 1e-6:
            break
        xm = 0.5 * xm + 0.5 * new
    i2 = i1 * zm / (z2 + zm) if abs(s) > 1e-9 else 0
    t_em = -3 * abs(i2) ** 2 * m["r2"] / s / (2 * math.pi * fs) if abs(s) > 1e-9 else 0.0
    t_shaft = t_em + m["p_fw_core"] / (2 * math.pi * rpm / 60)     # the brake also has to be turned
    p_el = -3 * (v * np.conj(i1)).real
    return dict(T=t_shaft, I=abs(i1), P_el=p_el, slip=s, P_shaft=t_shaft * 2 * math.pi * rpm / 60)


def vfd_brake(rpm, boost=0.0):
    """Drive holds V/f constant below shaft speed: torque and current against drive frequency."""
    out = []
    for fs in np.arange(rpm / 60, rpm / 60 - 5, -0.1):
        r = machine(M["v_n"] * fs / 50 + boost, fs, rpm)
        out.append((round(float(fs), 1), round(r["T"], 2), round(r["I"], 2), round(r["P_el"]), round(r["P_shaft"])))
    return out


def seig(rpm, c_uf, r_load):
    """Self-excited generator: find (fs, v) where machine + star capacitors c_uf + star load r_load balance."""
    best = None
    w = 2 * math.pi
    for fs in np.linspace(rpm / 60 * 0.90, rpm / 60 * 0.9995, 400):
        s = (60 * fs - rpm) / (60 * fs)
        a = fs / 50
        yl = 1 / r_load + 1j * w * fs * c_uf * 1e-6
        z1 = M["r1"] + 1j * M["x1"] * a
        z2 = M["r2"] / s + 1j * M["x2"] * a
        # loop at the air gap: 1/(z1 + 1/yl) + 1/z2 + 1/(j xm a) = 0
        y = 1 / (z1 + 1 / yl) + 1 / z2
        g = y.real
        if best is not None and best[0] * g < 0:
            f0 = best[1] + (fs - best[1]) * abs(best[0]) / (abs(best[0]) + abs(g))
            b = (best[2] + y.imag) / 2
            xm = 1 / b / (f0 / 50) if b > 0 else None
            if xm:
                rr = np.linspace(0.05, 1.35, 1301)
                xs = np.array([xm_of(q * M["v_n"] / 50) for q in rr])
                if xm < xs.max() and xm > xs.min():
                    q = rr[np.where(xs >= xm)[0][-1]]
                    e = q * M["v_n"] / 50 * f0
                    v = abs(e * (1 / yl) / (1 / yl + z1))
                    s0 = (60 * f0 - rpm) / (60 * f0)
                    i2 = e / abs(M["r2"] / s0 + 1j * M["x2"] * f0 / 50)
                    t = 3 * i2 ** 2 * M["r2"] / abs(s0) / (2 * math.pi * f0) + M["p_fw_core"] / (rpm / 60 * 2 * math.pi)
                    i1 = float(abs(v * yl))
                    return dict(f=round(f0, 2), V=round(v, 1), I=round(i1, 2), T=round(t, 2), P_shaft=round(t * rpm / 60 * 2 * math.pi), P_load=round(3 * v * v / r_load))
            return None
        best = (g, fs, y.imag)
    return None


def disc_brake():
    """Aluminium eddy-current disc, 250 x 8 mm: how fast does it heat?"""
    d, t = 0.25, 0.008
    area, mass = 2 * math.pi * d ** 2 / 4, math.pi * d ** 2 / 4 * t * 2700
    h = 60.0                                                  # W/m2K, ASSUMED for a bare disc near 2850 rpm
    return {p: dict(K_per_s=round(p / (mass * 900), 2), steady_rise_K=round(p / (h * area))) for p in (550, 1100, 1500, 3000)}


def dc_injection():
    """Same motor with DC in the stator: power it can absorb at 2850 rpm with 1.5 x rated current."""
    i = 1.5 * 6.4
    x = 2850 / 3000
    i2 = i * M["xm0"] * x / math.hypot(M["r2"], (M["xm0"] + M["x2"]) * x)
    return round(3 * i2 ** 2 * M["r2"])


if __name__ == "__main__":
    print("Duty points: P2 kW, rpm, Nm"); [print(f"  {p:4} {n:5} {torque(p, n):5.2f}") for p, n in FLEET]
    print("VFD brake, shaft 2850 rpm: f, Nm, A, W electrical, W shaft"); [print("  ", r) for r in vfd_brake(2850)[::4]]
    print("VFD brake, shaft 1400 rpm:"); [print("  ", r) for r in vfd_brake(1400)[::4]]
    print("SEIG at 2850 rpm (star C uF, star R ohm):")
    for c in (35, 45, 55, 70):
        for r in (1e6, 200, 100, 65, 50, 40):
            print("  ", c, r, seig(2850, c, r))
    print("SEIG at 1400 rpm:", [seig(1400, c, 100) for c in (70, 150, 250)])
    print("Eddy disc:", disc_brake()); print("DC injection absorbs W:", dc_injection())
