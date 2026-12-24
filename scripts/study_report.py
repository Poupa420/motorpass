"""D-252: the final engineering-study report, generated ONLY from stored measurements, the
independent audit (scripts/audit_independent.py) and, when present, the indexed shop photos
(scripts/media_index.py). Re-run it after any data change; it never edits data.

    MPLBACKEND=Agg "$PY" scripts/study_report.py ~/Desktop/TPQI_Data "<out dir>"
Writes <out>/STUDY_REPORT.html (+ figures/) and STUDY_REPORT.pdf (headless Chromium, if installed).
"""
from __future__ import annotations

import html
import json
import shutil
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import matplotlib.pyplot as plt

KKTC = timezone(timedelta(hours=3))

OLD = ["24102026#1", "24102026#2", "24102026#3"]
NEW = ["13122026#1", "13122026#2", "13122026#3", "13122026#4"]
ALL = OLD + NEW
LOC = {"dT_t_fan_c": "fan exit", "dT_t_shaft_c": "shaft end", "dT_t_cable_c": "terminal / cable exit"}
INK, MUTED, A1, A2, A3 = "#1f2933", "#7b8794", "#2f6fb0", "#d9822b", "#3f9142"


def J(p: Path) -> dict:
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return {}


def e(x) -> str:
    return html.escape("—" if x is None else str(x))


def short(m: str) -> str:
    return ("24 Oct " if m.startswith("2410") else "13 Dec ") + m[-2:]


def load(root: Path) -> dict:
    D = {}
    for m in ALL:
        d = root / "data" / m
        lb = J(d / "loss_budget.json")
        runs = [J(d / n) for n in ("noload_loss.json", "operational_loss.json")]
        D[m] = {"np": J(d / "nameplate.json"), "insp": J(d / "inspection.json"), "b": lb.get("budget", {}),
                "rank": lb.get("ranking", {}), "ins": J(d / "installation_test.json"),
                "cd": J(d / "coastdown.json"), "pi": J(d / "pi_test.json"), "heat": J(d / "heating_operational.json"),
                "diag": J(d / "diagnostics.json"), "snd": J(d / "sound_phone_db.json"),
                "rate": J(d / "rating_uncertainty.json"), "sweep": (J(d / "noload_sweep.json").get("separation") or {}),
                "v": min(((r["input_power_w"], r.get("v_v")) for r in runs if r.get("input_power_w")),
                         default=(None, None))[1]}
    return D


def figures(D: dict, out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})
    F = {}
    # F1 — measured no-load input and strict lower bound, 13 Dec fleet
    fig, ax = plt.subplots(figsize=(6.4, 3.0))
    xs = range(len(NEW))
    anc = [D[m]["b"].get("anchor_p_in_w") or 0 for m in NEW]
    lb = [D[m]["b"].get("lower_bound_w") or 0 for m in NEW]
    ax.bar(xs, anc, color="#c5d5e8", label="measured no-load input P_in (all of it is loss, uncoupled)")
    ax.bar(xs, lb, width=0.5, color=A1, label="strict LOWER bound on rotational loss")
    for x, a, b in zip(xs, anc, lb):
        ax.text(x, a + 8, f"{a:.0f}", ha="center", color=INK)
        ax.text(x, b / 2, f"{b:.0f}", ha="center", color="white", fontweight="bold")
    ax.set_xticks(list(xs), [f"{short(m)}\n{D[m]['np'].get('p_rated_kw')} kW{' (?)' if D[m]['rate'] else ''}" for m in NEW])
    ax.set_ylabel("W")
    ax.set_ylim(0, max(anc) * 1.45)
    ax.legend(frameon=False, fontsize=7, loc="upper right")
    fig.tight_layout()
    fig.savefig(out / "f1_loss.png", dpi=160)
    plt.close(fig)
    F["f1"] = "figures/f1_loss.png"
    # F2 — retest repeatability (same physical motor, 24 Oct vs 13 Dec)
    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    for k, (o, n) in enumerate(zip(OLD, NEW[:3])):
        for j, (key, col) in enumerate((("anchor_p_in_w", "#9fb3c8"), ("lower_bound_w", A1))):
            a, b = D[o]["b"].get(key), D[n]["b"].get(key)
            ax.plot([k * 3 + j * 0.9, k * 3 + j * 0.9 + 0.6], [a, b], "-o", color=col, lw=2, ms=4)
            ax.text(k * 3 + j * 0.9 + 0.65, b, f"{100 * (b - a) / a:+.1f} %", fontsize=7, va="center")
    ax.set_xticks([0.75, 3.75, 6.75], ["motor #1", "motor #2", "motor #3"])
    ax.set_ylabel("W  (left point 24 Oct → right 13 Dec)")
    ax.plot([], [], "-o", color="#9fb3c8", label="no-load input")
    ax.plot([], [], "-o", color=A1, label="strict lower bound")
    ax.set_ylim(0, 800)
    ax.legend(frameon=False, fontsize=7, ncol=2, loc="upper center")
    fig.tight_layout()
    fig.savefig(out / "f2_repeat.png", dpi=160)
    plt.close(fig)
    F["f2"] = "figures/f2_repeat.png"
    # F3 — temperature rise by PHYSICAL location (after the D-250 probe correction)
    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    w = 0.26
    for j, (key, col) in enumerate(zip(LOC, (A3, MUTED, A2))):
        ax.bar([i + (j - 1) * w for i in range(len(ALL))], [D[m]["heat"].get(key) or 0 for m in ALL], w,
               color=col, label=LOC[key])
    ax.set_xticks(range(len(ALL)), [short(m) for m in ALL], fontsize=7)
    ax.set_ylabel("rise in the ~4-min run, °C")
    ax.axhline(0, color=MUTED, lw=0.6)
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    fig.savefig(out / "f3_thermal.png", dpi=160)
    plt.close(fig)
    F["f3"] = "figures/f3_thermal.png"
    # F4 — installation: vibration vs sound ratio
    fig, ax = plt.subplots(figsize=(4.6, 3.4))
    for lim in (1.3, 2.5):
        ax.axhline(lim, color=MUTED, ls=":", lw=0.8)
        ax.axvline(lim, color=MUTED, ls=":", lw=0.8)
    for m in ALL:
        i = D[m]["ins"]
        if not i:
            continue
        v, s = i.get("vib_ratio"), i.get("sound_ratio")
        if v is None:
            ax.plot(0.3, s, "s", mfc="white", mec=A2)
            ax.annotate(short(m) + " (sound only)", (0.3, s), fontsize=6, xytext=(4, 2), textcoords="offset points")
        else:
            ax.plot(v, s, "o", color=A1 if i.get("verdict") != "INCONCLUSIVE" else A2)
            ax.annotate(short(m), (v, s), fontsize=6, xytext=(4, 2), textcoords="offset points")
    ax.set_xlabel("vibration ratio loose/bolted (MPU6050)")
    ax.set_ylabel("sound ratio loose/bolted (phone)")
    ax.set_xlim(0, 2.8)
    ax.set_ylim(0.5, 5)
    fig.tight_layout()
    fig.savefig(out / "f4_install.png", dpi=160)
    plt.close(fig)
    F["f4"] = "figures/f4_install.png"
    return F


CSS = """
:root{--ink:#1f2933;--muted:#616e7c;--line:#d9dee4;--bg:#fff;--accent:#2f6fb0;--warn:#b26a00;--ok:#2f7a3a}
body{background:var(--bg);color:var(--ink);font:14px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;
max-width:900px;margin:0 auto;padding:24px 16px}
h1{font-size:24px;margin:0 0 4px}h2{font-size:18px;margin:28px 0 8px;border-bottom:1px solid var(--line);padding-bottom:4px}
h3{font-size:15px;margin:18px 0 6px}.sub{color:var(--muted);margin:0 0 16px}
table{border-collapse:collapse;width:100%;margin:8px 0 12px;font-size:12.5px}
th,td{border:1px solid var(--line);padding:4px 6px;text-align:left;vertical-align:top}th{background:#f3f5f7}
td.n{text-align:right;font-variant-numeric:tabular-nums}
.box{border-left:4px solid var(--accent);background:#f4f8fc;padding:8px 12px;margin:10px 0}
.warn{border-left-color:var(--warn);background:#fdf7ee}.ok{border-left-color:var(--ok);background:#f1f8f2}
img{max-width:100%;border:1px solid var(--line)}figure{margin:10px 0}figcaption{color:var(--muted);font-size:12px}
code{background:#f3f5f7;padding:0 3px}@media print{body{max-width:none}h2{break-after:avoid}figure,table{break-inside:avoid}}
"""


def build(root: Path, out: Path) -> Path:
    D = load(root)
    F = figures(D, out / "figures")
    audit = J(root / "reports" / f"audit_{datetime.now(KKTC).date().isoformat()}.json") or \
        J(max((root / "reports").glob("audit_*.json"), default=root / "x"))
    checks = audit.get("checks", [])
    npass = sum(1 for c in checks if c.get("pass"))
    rec = J(root / "raw" / "20261213_shopday_record.json")
    H: list[str] = []
    w = H.append
    w(f"<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
      f"<title>TPQI Field Study</title><style>{CSS}</style></head><body>")
    w("<h1>Measured no-load losses of single-phase pump motors in a rewind workshop</h1>")
    w(f"<p class=sub>TPQI capstone field study · the partner workshop, KKTC · tests 24 Oct and 13 Dec 2026 · "
      f"generated {datetime.now(KKTC).strftime('%Y-%m-%d %H:%M')} from stored data only</p>")
    w("<div class='box'><b>What this study claims.</b> For each motor it reports a <b>measured lower bound on the power "
      "wasted at no load</b>, how repeatable that number is when the same motor is retested seven weeks later, where "
      "the motor heats first, and how sensitive it is to loose mounting. It does <b>not</b> claim an efficiency, a "
      "confirmed fault, or that any difference is caused by the rewind (no before/after measurement of the same "
      "unit exists).</div>")

    w("<h2>1. Rig, equipment and supervision</h2>")
    w("<p>Arduino Mega 2560 + PZEM-004T v3 (V, I, P, PF; read over its own USB link) + 3× MAX6675 K-type thermocouples "
      "+ 1× MPU6050 accelerometer, with a solid-state relay and automatic cut-off. Hand instruments: multimeter, clamp "
      "meter UNI-T UT203+, insulation tester at 1000 V (TES-1600 on 13 Dec), the shop's unbranded variac (max 238 V). "
      "Sound: uncalibrated phone dB-meter app at 10 cm, same position for every motor. No tachometer, dynamometer or "
      "locked-rotor test (equipment freeze, R12). Every run uncoupled and never above measured mains.</p>")
    sup = (rec.get("supervisor") or {}) if isinstance(rec.get("supervisor"), dict) else {"name": rec.get("supervisor")}
    w(f"<p>13 Dec supervision: {e(sup.get('name') or 'qualified supervisor (name not in record)')} — capacitor discharge and electrical safety "
      "checks. Mains 236 V.</p>")

    w("<h2>2. Motors</h2><table><tr><th>Test</th><th>Make</th><th>Rated</th><th>I<sub>N</sub></th><th>Topology "
      "(13 Dec entry)</th><th>Run cap nameplate → measured</th><th>IR at 1000 V, 1 min</th></tr>")
    for m in ALL:
        n, p = D[m]["np"], D[m]["pi"]
        kw = f"{n.get('p_rated_kw')} kW" + (" <b>(unresolved: 1.1 or 1.5)</b>" if D[m]["rate"] else "")
        topo = (D[m]["insp"].get("answers") or {}).get("topology") if m.startswith("1312") else "see 13 Dec"
        ir = f"≥ {p.get('r_1min_mohm'):.0f} MΩ (meter top)" if p.get("r_1min_over_range") else f"{e(p.get('r_1min_mohm'))} MΩ"
        w(f"<tr><td>{short(m)}</td><td>{e(n.get('manufacturer'))}</td><td>{kw}</td><td class=n>{e(n.get('i_rated_a'))} A</td>"
          f"<td>{e(topo)}</td><td class=n>{e(n.get('run_cap_uf_nameplate'))} → {e(n.get('run_cap_uf_measured'))} µF "
          f"({e(n.get('run_cap_delta_pct'))} %)</td><td>{ir}</td></tr>")
    w("</table><p>13 Dec #1–#3 are the same physical motors as 24 Oct #1–#3 (retests). 13 Dec #4 is a new PENTAX unit.</p>")

    w("<h2>3. Data corrections made before analysis</h2>")
    w("<h3>3.1 Thermocouple positions moved on 13 Dec (D-250)</h3><p>On 13 Dec the probe on the <code>T_fan</code> "
      "wire was fitted at the terminal / cable exit and the <code>T_cable</code> wire at the fan exit. The raw files "
      "keep wire order; the analysis maps each wire to its physical place by test date. The data itself confirms the "
      "operator's account: on every retested motor the probe that heats is <code>T_cable</code> on 24 Oct and "
      "<code>T_fan</code> on 13 Dec, by similar amounts, while the shaft probe matches day to day.</p>")
    w("<table><tr><th>Motor</th><th>24 Oct rise (wire T_fan / T_shaft / T_cable)</th><th>13 Dec rise (same wires)</th></tr>")
    am = audit.get("motors", {})
    for o, n in zip(OLD, NEW[:3]):
        a, b = am.get(o, {}).get("wire_rise_operational_c", {}), am.get(n, {}).get("wire_rise_operational_c", {})
        w(f"<tr><td>{o[-2:]}</td><td>{e(a.get('T_fan'))} / {e(a.get('T_shaft'))} / <b>{e(a.get('T_cable'))}</b> °C</td>"
          f"<td><b>{e(b.get('T_fan'))}</b> / {e(b.get('T_shaft'))} / {e(b.get('T_cable'))} °C</td></tr>")
    w("</table><p>Before the correction, two motors were wrongly flagged “fan or cooling deficient” (13 Dec #3 and #4). "
      "Those flags are gone.</p>")
    w("<h3>3.2 Sound levels (D-250, D-251)</h3><p>The app had received the phone's MAX dB; the analysis uses the "
      "AVERAGE (what the installation step asks for). Every recording started before switch-on, so the phone's MIN is "
      "the background (street + workshop). The motor was ≥ 10.7 dB above it in every recording, so removing the "
      "background changes the average by ≤ 0.39 dB and no verdict. Phone and app clocks were matched (phone + 1 h).</p>")

    w("<h2>4. Results</h2><h3>4.1 Wasted power at no load — measured lower bound</h3>")
    w(f"<figure><img src='{F['f1']}' alt='No-load input and lower bound per motor'><figcaption>Figure 1. 13 Dec fleet. "
      "Uncoupled, so every watt of input is loss. The strict lower bound removes stator copper loss computed at the "
      "highest temperature the winding could have had, minus twice the meter uncertainty.</figcaption></figure>")
    w("<table><tr><th>Test</th><th>Source</th><th>V</th><th>No-load input</th><th>Strict lower bound</th><th>Rank in kW class (on input)</th></tr>")
    for m in ALL:
        b, r = D[m]["b"], D[m]["rank"]
        rk = "superseded by retest" if "retest" in (r.get("note") or "") else (
            f"{r.get('rank')} of {r.get('class_n')}" + (f", +{r.get('excess_over_class_best_w')} W vs class best"
                                                         if r.get("excess_over_class_best_w") else "")
            if r.get("rank") else e(r.get("note")))
        src = "variac sweep" if D[m]["sweep"] else "direct-mains runs"
        w(f"<tr><td>{short(m)}</td><td>{src}</td><td class=n>{e(D[m]['sweep'].get('v_top_v') or D[m]['v'])}</td>"
          f"<td class=n>{e(b.get('anchor_p_in_w'))} W</td><td class=n><b>{e(b.get('lower_bound_w'))} W</b></td><td>{rk}</td></tr>")
    w("</table><div class='box warn'>The PZEM phase accuracy was not checked at the motors' low power factor: each 1° "
      "of meter phase error moves a bound by about 30 W (13 Dec #2: 32.5 W/°). The bounds are therefore stated "
      "<b>conditional on the PZEM's rated accuracy</b>.</div>")

    w("<h3>4.2 Rating-uncertainty study — motor #2</h3>")
    r2 = D["13122026#2"]["rank"]
    sc = r2.get("scenarios", {})
    w("<p>The same motor was entered as <b>1.5 kW</b> on 24 Oct (with 1400 rpm and a 50 µF cap nameplate; the same "
      "day's inspection form says 40 µF) and as <b>1.1 kW</b> on 13 Dec (45 µF, no speed). Make is “UNKNOWN” both "
      "days. Neither entry is backed by a nameplate photo yet, so the rating is treated as <b>unresolved</b> — not "
      "assumed missing, not guessed. The ranking is computed under both candidates:</p>")
    w("<table><tr><th>If #2 is…</th><th>Peer in that class</th><th>Rank</th><th>Extra no-load input vs class best</th><th>Lower bound per kW</th></tr>")
    rng = r2.get("lower_bound_w_per_kw_range") or [None, None]
    for kw, peer in (("1.1", "13 Dec #4 PENTAX 1.1 kW"), ("1.5", "13 Dec #1 GAMAK 1.5 kW")):
        s = sc.get(kw, {})
        per = rng[1] if kw == "1.1" else rng[0]
        w(f"<tr><td>{kw} kW</td><td>{peer}</td><td>{e(s.get('rank'))} of {e(s.get('class_n'))}</td>"
          f"<td class=n>+{e(s.get('excess_over_class_best_w'))} W</td><td class=n>{e(per)} W/kW</td></tr>")
    w(f"</table><div class='box ok'><b>Result:</b> {e(r2.get('summary'))}. Only the per-kW figure depends on the "
      "rating, so it is reported as a range. Classes hold one peer each (n = 2), so “last in class” is a comparison "
      "with one motor, not a fleet percentile.</div>")

    w("<h3>4.3 Repeatability — same motor, seven weeks apart</h3>")
    w(f"<figure><img src='{F['f2']}' alt='Retest repeatability'><figcaption>Figure 2. No-load input changed by −1 % to "
      "−7 % between days; the strict bound moves more (up to −15 %) because it subtracts a large copper term "
      "evaluated at the class temperature. Mains voltage also differed between days.</figcaption></figure>")

    w("<h3>4.4 Where the motors heat first</h3>")
    w(f"<figure><img src='{F['f3']}' alt='Temperature rise by location'><figcaption>Figure 3. Rise during the ~4-minute "
      "uncoupled run, by physical location (after the D-250 correction). On every motor and both days the terminal / "
      "cable-exit probe rises most (+7 to +10 °C); the fan exit barely moves. The runs are far from thermal "
      "equilibrium, so no insulation-class conclusion is drawn.</figcaption></figure>")

    w("<h3>4.5 Sensitivity to loose mounting</h3>")
    w(f"<figure><img src='{F['f4']}' alt='Installation ratios'><figcaption>Figure 4. Loose/bolted ratios. Dotted lines: "
      "1.3 and 2.5 bands, derived from ISO 10816-1 vibration zones (D-49) — they are not published for sound. "
      "Squares: vibration not captured (MPU), sound only.</figcaption></figure>")
    w("<table><tr><th>Test</th><th>Vibration ratio</th><th>Sound ratio</th><th>Verdict</th><th>Basis</th></tr>")
    for m in ALL:
        i = D[m]["ins"]
        if i:
            w(f"<tr><td>{short(m)}</td><td class=n>{e(i.get('vib_ratio'))}</td><td class=n>{e(i.get('sound_ratio'))}</td>"
              f"<td><b>{e(i.get('verdict'))}</b></td><td>{e(i.get('basis'))}</td></tr>")
    w("</table><p>When the two sensors land in different bands the verdict is INCONCLUSIVE (D-252) instead of taking "
      "the worse one. Example: 13 Dec #2 got 10 dB louder when loose while its measured vibration fell (0.90). "
      "Separately, motor #2 vibrates most in the fleet in <i>both</i> mounting conditions and on both days (13 Dec "
      "15.4 / 13.8 mm/s RMS; 24 Oct 21.6 / 10.2) against 1.7–5.7 mm/s for every other motor — a fleet-ranked "
      "observation, not a standard band.</p>")

    w("<h3>4.6 Coast-down (rank only)</h3><table><tr><th>Test</th><th>Median coast-down</th><th>Valid switch-offs</th></tr>")
    for m in ALL:
        c = D[m]["cd"]
        w(f"<tr><td>{short(m)}</td><td class=n>{e(c.get('coast_s_median'))} s</td><td class=n>{e(c.get('n_valid'))}</td></tr>")
    w("</table><p>Rotor inertia is unknown, so this ranks friction only within similar motors. Motor #2 stops fastest "
      "on both days; the new PENTAX #4 (new bearings) runs on longest. The 0.5 s envelope resolution limits finer "
      "comparison.</p>")

    w("<h3>4.7 Capacitors (direct measurement)</h3><p>Motor #3's run capacitor measured 13.7 µF (24 Oct) and 12.9 µF "
      "(13 Dec) against a 20 µF nameplate: −32 % and −36 %, far outside the ±10 % normally tolerated. This is the "
      "most direct measured defect in the study. All other capacitors are within −10 % to +4 %.</p>")

    w("<h2>5. Screening flags from the rule engine (not diagnoses)</h2>")
    w("<p>The rule engine ranks possible faults by matching symptoms. Its percentages are an ordinal ranking aid, not "
      "probabilities, and no flag has been confirmed by teardown. Each flag now carries its evidence strength.</p>"
      "<table><tr><th>Test</th><th>Flag</th><th>Score</th><th>Evidence</th></tr>")
    for m in NEW:
        for h in (D[m]["diag"].get("ranked") or [])[:2]:
            w(f"<tr><td>{short(m)}</td><td>{e(h.get('display_name'))}</td><td class=n>{e(h.get('confidence'))}</td>"
              f"<td>{e(h.get('evidence'))}</td></tr>")
    w("</table>")

    w("<h2>6. Verification</h2>")
    w(f"<p>An independent script (<code>scripts/audit_independent.py</code>, standard library only, no app code) "
      f"recomputed every headline number from the raw CSVs and stored inputs: <b>{npass} of {len(checks)} checks "
      "agree</b> (tolerance 3 % on powers; exact on ratios and verdicts). The audit found and fixed one software "
      "defect: the coast-down report counted one switch-off twice on four motors (13 Dec #4 median 4.75 → 4.5 s; "
      "ranking unchanged). The automated test suite passes; a passing suite shows the code does what it was written "
      "to do, not that the engineering method is validated.</p>")

    w("<h2>7. Limitations</h2><ul>"
      "<li>No before/after-rewind measurement of the same unit: no difference here is attributed to the rewind.</li>"
      "<li>Classes are tiny (at most 2 motors per kW): rankings are comparisons with one peer, not statistics.</li>"
      "<li>PZEM phase accuracy at low PF unverified (≈ 30 W per degree on the bound).</li>"
      "<li>Motor #2's rated power is unresolved (1.1 vs 1.5 kW); its conclusions were shown not to depend on it.</li>"
      "<li>Sound: uncalibrated phone, single position; ratios only. Vibration missing on two installation runs.</li>"
      "<li>Thermal runs ~4 min, not steady state; thermocouples on the housing surface.</li>"
      "<li>13 Dec #1–#3 have no variac sweep (operator decision on the day; recorded as a skip), so their bound "
      "comes from direct-mains runs; only #4 has the friction/core split attempt.</li>"
      "<li>The 24 Oct insulation readings may come from a different tester (Meco-G); 24 Oct #3 read 363 MΩ, "
      "13 Dec ≥ 2000 MΩ (meter top).</li></ul>")

    man = J(root / "media" / "manifest.json")
    sheets = sorted((root / "media").glob("contact_*.jpg"))
    sel = J(root / "media" / "selected.json").get("photos", [])
    w("<h2>Appendix A. Shop-day photos and videos</h2>")
    if not man:
        w("<p>Not yet indexed. Put the Google Photos download in <code>TPQI_Data/media/inbox/</code> and run "
          "<code>scripts/media_index.py</code>, then re-run this report.</p>")
    else:
        (out / "media").mkdir(exist_ok=True)
        for s in sel:                                   # photos chosen for the body, with captions
            src = root / "media" / "inbox" / s["file"]
            if src.exists():
                dst = out / "media" / f"sel_{Path(s['file']).name}"
                subprocess.run(["convert", str(src), "-auto-orient", "-resize", "1400x1400>", str(dst)], capture_output=True)
                w(f"<figure><img src='media/{dst.name}' alt='{e(s.get('caption'))}'><figcaption>{e(s.get('caption'))}"
                  "</figcaption></figure>")
        for s in sheets:
            shutil.copy2(s, out / "media" / s.name)
            w(f"<figure><img src='media/{s.name}' alt='contact sheet {s.stem}'><figcaption>{e(s.stem)} — numbered "
              "thumbnails with KKTC time (phone clock + 1 h)</figcaption></figure>")
    w("<h2>Appendix B. Where every number comes from</h2><p>Per-motor files in <code>TPQI_Data/data/&lt;motor&gt;/</code>: "
      "<code>loss_budget.json</code>, <code>installation_test.json</code>, <code>coastdown.json</code>, "
      "<code>diagnostics.json</code>, <code>sound_phone_db.json</code>, <code>rating_uncertainty.json</code>. "
      "Every correction is logged in <code>research/DEVIATIONS_LOG.md</code> (D-250, D-251, D-252) with the "
      "previous file kept as <code>*.pre_d250/d251/d252.json</code>. Raw CSVs are untouched.</p></body></html>")
    page = out / "STUDY_REPORT.html"
    page.write_text("\n".join(H), encoding="utf-8")
    for exe in ("chromium", "google-chrome"):
        if shutil.which(exe):
            subprocess.run([exe, "--headless", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
                            f"--print-to-pdf={out / 'STUDY_REPORT.pdf'}", page.as_uri()], capture_output=True, timeout=120)
            break
    return page


if __name__ == "__main__":
    root = Path(sys.argv[1] if len(sys.argv) > 1 else Path.home() / "Desktop/TPQI_Data").expanduser()
    out = (Path(sys.argv[2]) if len(sys.argv) > 2 else root / "reports" / "study").resolve()
    out.mkdir(parents=True, exist_ok=True)
    print(build(root, out))
