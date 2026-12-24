"""D-252 independent audit — re-derives every headline number from the raw files WITHOUT importing
the app (stdlib only), then compares with what the app stored. Writes reports/audit_<date>.{json,md}.

    "$PY" scripts/audit_independent.py ~/Desktop/TPQI_Data
"""
from __future__ import annotations

import csv
import json
import math
import statistics as st
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

CU_K = 234.5                      # copper inferred-zero-resistance temperature, IEEE 118-1978 §4 / IEC 60034-1
CLASS_T = {"A": 105.0, "E": 120.0, "B": 130.0, "F": 155.0, "H": 180.0}
PZEM_FRAC = 0.005                 # PZEM-004T v3 datasheet ±0.5 % (P, I)
STABLE, SENSITIVE = 1.3, 2.5      # installation bands, DERIVED (D-49) — not a published table


def J(p: Path) -> dict:
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return {}


def tail_medians(p: Path, n: int = 25):
    """Median V, I, P of the last n rows with the motor running (I > 0.5 A)."""
    if not p.exists():
        return None
    rows = [r for r in csv.DictReader(p.open()) if r["I"] not in ("", "nan") and float(r["I"]) > 0.5]
    if len(rows) < 5:
        return None
    t = rows[-n:]
    return tuple(st.median(float(r[k]) for r in t) for k in ("V", "I", "P"))


def strict_bound(p, i, r_cold, t_cold, t_up):
    r_up = r_cold * (CU_K + t_up) / (CU_K + t_cold)
    u = math.hypot(PZEM_FRAC * p, 2 * PZEM_FRAC * i * i * r_up) / math.sqrt(3)   # JCGM 100 §4.3.7
    return p - i * i * r_up - 2 * u


def band(r):
    return "STABLE" if r <= STABLE else "SENSITIVE" if r <= SENSITIVE else "UNSTABLE"


def rise(p: Path, col: str):
    rows = [r for r in csv.DictReader(p.open())] if p.exists() else []
    v = [float(r[col]) for r in rows if r[col] not in ("", "nan") and 0 < float(r[col]) < 200]
    return None if len(v) < 50 else round(st.median(v[-25:]) - st.median(v[:25]), 2)


def audit(root: Path) -> dict:
    data = root / "data"
    motors = sorted(d.name for d in data.glob("*#*") if (d / "nameplate.json").exists()
                    and d.name[4:8] == "2026" and d.name[:8] in ("24102026", "13122026"))
    out: dict = {"motors": {}, "checks": []}

    def check(name, ours, app, tol):
        ok = None if (ours is None or app is None) else abs(ours - app) <= tol
        out["checks"].append({"check": name, "independent": ours, "app": app, "tol": tol, "pass": ok})

    anchors = {}
    for m in motors:
        d = data / m
        npl, lb = J(d / "nameplate.json"), J(d / "loss_budget.json").get("budget", {})
        r_cold = J(d / "raw_resistance.json").get("R_meas_ohm")
        rec: dict = {}
        sw = J(d / "noload_sweep.json").get("separation") or {}
        if sw.get("p_in_top_w"):
            p, i, r_up = sw["p_in_top_w"], sw["i_top_a"], sw["r_upper_ohm"]
            u = math.hypot(PZEM_FRAC * p, 2 * PZEM_FRAC * i * i * r_up) / math.sqrt(3)
            rec["source"] = f"variac sweep top {sw['v_top_v']} V, hot R {r_up} Ω measured"
            rec["anchor_w"], rec["strict_w"] = p, round(p - i * i * r_up - 2 * u, 2)
        else:
            t_up = CLASS_T.get((npl.get("insulation_class") or "").upper(), 180.0)
            runs = []
            for csvn, js in (("raw_noload.csv", "noload_loss.json"), ("raw_operational.csv", "operational_loss.json")):
                tm, meta = tail_medians(d / csvn), J(d / js)
                if tm and r_cold and meta.get("r_cold_temp_c") is not None:
                    _v, i, p = tm
                    runs.append((p, strict_bound(p, i, r_cold, meta["r_cold_temp_c"], t_up), csvn))
                    check(f"{m} {js} input power (raw tail median vs app)", round(p, 1), meta.get("input_power_w"), 0.03 * p)
            if runs:
                rec["source"] = f"direct-mains runs, R at class {t_up:.0f} °C"
                rec["anchor_w"] = round(min(r[0] for r in runs), 1)
                rec["strict_w"] = round(min(r[1] for r in runs), 2)
        check(f"{m} anchor P_in", rec.get("anchor_w"), lb.get("anchor_p_in_w"), 0.03 * (rec.get("anchor_w") or 0))
        check(f"{m} strict lower bound", rec.get("strict_w"), lb.get("rotational_strict_w"),
              0.03 * (rec.get("anchor_w") or 0))
        anchors[m] = (npl.get("p_rated_kw"), rec.get("anchor_w"))

        snd, ins = J(d / "sound_phone_db.json"), J(d / "installation_test.json")
        if snd:
            b, u = snd["bolted"], snd["unbolted"]
            sr = 10 ** ((u["avg_db"] - b["avg_db"]) / 20)
            check(f"{m} sound ratio from phone AVG dB", round(sr, 3), ins.get("sound_ratio"), 0.002)
            def corr(L, B):
                return 10 * math.log10(10 ** (L / 10) - 10 ** (B / 10))
            rec["sound_ratio_bg_corrected"] = round(10 ** ((corr(u["avg_db"], u["min_db"]) - corr(b["avg_db"], b["min_db"])) / 20), 3)
        if ins:
            vr, sr = ins.get("vib_ratio"), ins.get("sound_ratio")
            exp = f"INDICATIVE {band(sr)}" if vr is None else (band(vr) if band(vr) == band(sr) else "INCONCLUSIVE")
            rec["installation"] = {"independent": exp, "app": ins.get("verdict"), "vib": vr, "sound": sr}
            out["checks"].append({"check": f"{m} installation verdict", "independent": exp,
                                  "app": ins.get("verdict"), "pass": exp == ins.get("verdict")})
        cd = J(d / "coastdown.json")
        ev = [e for e in cd.get("events", []) if e.get("coast_s") is not None and not e.get("refused_reason")]
        uniq = {e["t_off"]: e["coast_s"] for e in ev}            # one switch-off counted once
        if ev:
            rec["coast_all_median_s"] = st.median(e["coast_s"] for e in ev)
            rec["coast_unique_median_s"] = st.median(uniq.values())
            rec["coast_duplicate_events"] = len(ev) - len(uniq)
            check(f"{m} coast-down median", rec["coast_all_median_s"], cd.get("coast_s_median"), 0.01)
        rec["wire_rise_operational_c"] = {c: rise(d / "raw_operational.csv", c) for c in ("T_fan", "T_shaft", "T_cable")}
        out["motors"][m] = rec

    # ranking on the anchor, one entry per physical motor (13 Dec supersedes 24 Oct #1–#3)
    live = {m: v for m, v in anchors.items() if m.startswith("13122026")}
    for m, (kw, a) in live.items():
        peers = [x for kk, x in live.values() if kk == kw and x is not None]
        if a is not None and len(peers) > 1:
            lb = J(data / m / "loss_budget.json").get("ranking", {})
            check(f"{m} excess over class best", round(a - min(peers), 1), lb.get("excess_over_class_best_w"), 0.5)
    return out


def to_md(res: dict) -> str:
    L = ["# Independent audit (stdlib only, no app code)", "",
         "| Check | Independent | App | Pass |", "|---|---|---|---|"]
    for c in res["checks"]:
        L.append(f"| {c['check']} | {c['independent']} | {c['app']} | "
                 f"{'✅' if c['pass'] else '❌' if c['pass'] is False else 'n/a'} |")
    L += ["", "## Per motor", ""]
    for m, r in res["motors"].items():
        L.append(f"- **{m}**: {json.dumps(r, ensure_ascii=False)}")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    root = Path(sys.argv[1] if len(sys.argv) > 1 else Path.home() / "Desktop/TPQI_Data").expanduser()
    res = audit(root)
    rep = root / "reports"
    stem = rep / f"audit_{datetime.now(timezone(timedelta(hours=3))).date().isoformat()}"   # KKTC
    stem.with_suffix(".json").write_text(json.dumps(res, indent=2, ensure_ascii=False))
    stem.with_suffix(".md").write_text(to_md(res))
    bad = [c for c in res["checks"] if c["pass"] is False]
    print(to_md(res))
    print(f"{len(res['checks'])} checks, {len(bad)} failed")
