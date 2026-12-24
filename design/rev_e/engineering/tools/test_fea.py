"""Pipeline self-test against closed forms. Run: python3 test_fea.py  (needs ccx + numpy)."""
import math
import tempfile

import fea

d = tempfile.mkdtemp()
L, b, h, t = 1000.0, 40.0, 60.0, 3.0


def f1(I, A, rho=fea.RHO, e=fea.E, c=1.875104 ** 2):
    return c / (2 * math.pi * L ** 2) * math.sqrt(e * I / (rho * A))


def chk(name, got, ref, tol):
    print(f"{name:38s} fea {got:9.3f}  closed {ref:9.3f}  err {100 * (got / ref - 1):+.1f} %")
    assert abs(got / ref - 1) < tol, name


for label, tt in (("solid RECT", 0.0), ("BOX 40x60x3", t)):
    A = b * h - ((b - 2 * tt) * (h - 2 * tt) if tt else 0)
    Iw = (b * h ** 3 - ((b - 2 * tt) * (h - 2 * tt) ** 3 if tt else 0)) / 12      # bending in the h direction
    Ih = (h * b ** 3 - ((h - 2 * tt) * (b - 2 * tt) ** 3 if tt else 0)) / 12
    mem = [((0, 0, 0), (L, 0, 0), b, h, tt, (0, 0, 1))]
    text_freqs = {}
    for n in (4, 8, 16):
        # clamp = very short stiff member beyond x=0 pinned at both ends
        clamp = [((0, 0, 0), (-20, 0, 0), 60, 60, 0, (0, 0, 1)), ((0, 0, 0), (0, 20, 0), 60, 60, 0, (0, 0, 1)),
                 ((0, 0, 0), (0, 0, -20), 60, 60, 0, (1, 0, 0))]
        text_freqs[n] = fea.beam_run(f"{d}/c{int(tt)}_{n}", mem + clamp, pins=[(-20, 0, 0), (0, 20, 0), (0, 0, -20)], nseg=n, tol=0)
    fr = text_freqs[16]
    print(label, "mesh 4/8/16:", [round(text_freqs[n][0], 2) for n in (4, 8, 16)])
    chk(label + " mode 1 (weak axis)", fr[0], f1(Ih, A), 0.08)
    chk(label + " mode 2 (strong axis)", fr[1], f1(Iw, A), 0.08)
    assert abs(text_freqs[8][0] / fr[0] - 1) < 0.02, "not mesh converged"

blk = [fea.block_modes(f"{d}/b{n}", (L, 100.0, 50.0), (n, 2, 2), e=fea.E, nu=0.3, rho=fea.RHO, fix_x0=True)[0] for n in (8, 16)]
chk("solid brick cantilever mode 1", blk[1], f1(100 * 50 ** 3 / 12, 5000), 0.03)
assert abs(blk[0] / blk[1] - 1) < 0.02

k, m = 90.0, 160.0
mounts = [((x, y, 0), k / 2, k / 2, k) for x in (-250, 250) for y in (-200, 200)]
fr = fea.rigid_modes(m, (5, 12, 15), (0, 0, 0), mounts)
want = math.sqrt(4 * k * 1000 / m) / (2 * math.pi)
chk("rigid body vertical on 4 mounts", min(fr, key=lambda f: abs(f - want)), want, 1e-3)
# spring elements in ccx: a stiff short bar with a lumped mass on one axial spring
bar = [((0, 0, 0), (100, 0, 0), 40, 40, 0, (0, 0, 1))]
fs = fea.beam_run(f"{d}/sp", bar, masses=[(100, [(0, 0, 0), (100, 0, 0)])], springs=[((0, 0, 0), k, k, k), ((100, 0, 0), k, k, k)])
chk("ccx springs: bounce of 100 kg on 2 x 90 N/mm", fs[2], math.sqrt(2 * k * 1000 / (100 + 7850 * 1.6e-4)) / (2 * math.pi), 0.02)
print("ALL PASS  (work dir", d, ")")
