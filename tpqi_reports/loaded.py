"""D-256: PDF of one loaded test.  python -m tpqi_reports.loaded <loaded_test_*.json> [earlier loaded_test_*.json]"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import Image, SimpleDocTemplate, Spacer

from app import loaded_test as L
from app.brand import PRODUCT

from .pdf import _commit, _decorate, _p, _status_box, _table


def _f(x, d=2):
    return "not measured" if x is None else f"{x:.{d}f}"


def build(js: Path, earlier: Path | None = None) -> Path:
    js = Path(js)
    r = json.loads(js.read_text(encoding="utf-8"))
    out = js.with_suffix(".pdf")
    npl = {}
    try:
        npl = json.loads((js.parent / "nameplate.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pass
    good = sorted((p for p in r["points"] if p["efficiency"] is not None), key=lambda p: p["torque_nm"])
    s = [_p("Loaded test: motor efficiency", "title"), Spacer(1, 3 * mm),
         _p(f"Motor {js.parent.name}. Test type: {r['test_type']}. Date: {r['dated'][:16].replace('T', ' ')}. "
            f"Nameplate: {npl.get('manufacturer') or 'maker not recorded'}, {npl.get('p_rated_kw') or 'not recorded'} kW, "
            f"{npl.get('i_rated_a') or 'not recorded'} A. Torque calibration: {(r['torque_calibration_dated'] or 'none')[:10]}."), Spacer(1, 3 * mm)]
    if good:
        b = good[-1]
        s.append(_status_box("MEASURED", f"Efficiency {100 * b['efficiency']:.1f} % ± {200 * b['u_efficiency']:.1f} points at {b['p_out_w']:.0f} W output, "
                             f"{b['torque_nm']:.2f} N·m, {b['rpm']:.0f} rpm (highest load tested, k = 2)."))
    else:
        s.append(_status_box("NOT ASSESSABLE", "No efficiency: " + (r["points"][0]["reason"] or "") if r["points"] else "No load point."))
    s += [Spacer(1, 4 * mm), _p("Measured points", "h2")]
    rows = [["Point", "V", "A", "Input W", "PF", "rpm", "Torque N·m", "Output W", "Efficiency %"]]
    for p in r["points"] + ([r["coupled_idle"]] if r["coupled_idle"] else []):
        e = p["efficiency"]
        rows.append([p["label"], _f(p["v"], 1), _f(p["i"]), _f(p["p_in_w"], 0), _f(p["pf"]), _f(p["rpm"], 0), _f(p["torque_nm"]), _f(p["p_out_w"], 0),
                     f"<b>{100 * e:.1f}</b> ± {200 * p['u_efficiency']:.1f}" if e is not None else "not available"])
    s += [_table(rows, [w * mm for w in (18, 15, 14, 18, 13, 16, 22, 20, 34)]), Spacer(1, 3 * mm)]
    s += [_p(f"{p['label']}: {p['reason']}.", "small") for p in r["points"] if p["reason"]]
    if len(good) > 1:
        fig, ax = plt.subplots(figsize=(6.4, 2.9))
        ax.errorbar([p["p_out_w"] for p in good], [100 * p["efficiency"] for p in good], [200 * p["u_efficiency"] for p in good], fmt="o-", color="#1f4e79", capsize=3)
        ax.set_xlabel("Shaft output power (W)"); ax.set_ylabel("Efficiency (%)"); ax.grid(alpha=0.3)
        ax.set_title("Measured points with expanded uncertainty (k = 2). Lines only join the points.", fontsize=8)
        png = js.with_suffix(".png"); fig.tight_layout(); fig.savefig(png, dpi=180); plt.close(fig)
        s += [Image(str(png), 150 * mm, 68 * mm), Spacer(1, 2 * mm)]
    if earlier and good:
        old = json.loads(Path(earlier).read_text(encoding="utf-8"))
        c = L.compare(old, r, good[-1]["torque_nm"])
        s += [_p("Compared with the earlier loaded test", "h2"), _status_box(c["verdict"], c["reason"])]
    s += [_p("How it was calculated", "h2"),
          _p("Output power = torque x 2π x speed / 60. Efficiency = output power / input power. Input power is real power from the meter, not V x I."),
          _p("Brake friction and windage: " + ("not determined." if r["dyn_correction_nm"] is None else f"{r['dyn_correction_nm']:+.3f} N·m added (IEEE Std 114-2010 §5.2.1.1.1).")),
          _p(f"Torque zero moved by {_f(r['zero_drift_nm'], 3)} N·m during the test (limit {L.ZERO_DRIFT_NM}).")]
    s += [_p("• " + n) for n in r["notes"]]
    s += [_p("• The meter class is 0.5 %, so this is a workshop measurement and not an IEEE 114 or IEC 60034-2-1 test."),
          _p("• The winding temperature was not measured under load. Losses are not corrected to a reference temperature."), Spacer(1, 3 * mm),
          _p(f"{PRODUCT} commit {_commit()}. Source file: {js.name}", "small")]
    d = _decorate("Loaded test", r["dated"][:16].replace("T", " "))
    SimpleDocTemplate(str(out), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=22 * mm, bottomMargin=16 * mm,
                      title="Loaded test: motor efficiency").build(s, onFirstPage=d, onLaterPages=d)
    return out


if __name__ == "__main__":
    print(build(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else None))
