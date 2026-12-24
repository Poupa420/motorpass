"""BOM + cost summary. python3 cost.py <cad_dir> <SOURCES.csv> <out_dir> [--module]
Raw steel is taken from parts.json; bought, electrical and owned lines from the lists below. A line with no published
price stays unpriced; no delivered total is printed (freight, KKTC import and VAT treatment are not established)."""
import csv
import json
import math
import sys
from collections import defaultdict

# (category, description, qty, SOURCES item or None = no price found)
BOUGHT = [
    ("bought", "Rubber buffer D50x40 M10, 80 N/mm, band 75-85 (load test required)", 4, "Rubber buffer 50 mm M10 (inertia-base mount candidate)"),
    ("bought", "Levelling foot M16 (6 frame, 4 tower)", 10, "Levelling foot M16, base 80, rubber"),
    ("bought", "Polycarbonate 4 mm, 205x305 cm sheet", 1, "Polycarbonate solid 4 mm clear UV"),
    ("bought", "Hinges (3 hood, 2 door)", 5, None),
    ("bought", "Pull handle", 1, "Pull handle 224 mm"),
    ("bought", "Fasteners, clamp bolts M6/M8/M10, lifting eyes, rivet nuts (lot)", 1, None),
    ("bought", "Concrete C25 for inertia base + studs (lot)", 1, None),
    ("bought", "Paint system, welding consumables, EPDM seal (lot)", 1, None),
    ("electrical", "RCCB 2P 40 A 30 mA type A", 1, "RCCB Siemens 5SV5314-6 2P 40 A 30 mA type A"),
    ("electrical", "MCB (main and control)", 2, None),
    ("electrical", "Contactor 32 A, 230 V coil", 1, None),
    ("electrical", "Lockable isolator 2P 40 A", 1, None),
    ("electrical", "E-stop mushroom", 1, "E-stop 40 mm latching mushroom"),
    ("electrical", "Guard interlock switch 2NC", 1, None),
    ("electrical", "Push buttons, key switch, pilot lamps (set)", 1, None),
    ("electrical", "DIN rail 1 m", 2, "DIN rail 1 m perforated galvanised"),
    ("electrical", "Slotted duct 40x40, m", 3, "Slotted wiring duct 40x40"),
    ("electrical", "Cable gland M20", 7, "Cable gland M20 polyamide"),
    ("electrical", "Motor socket, lead, terminals, PE braid, wire (lot)", 1, None),
    ("bought", "Gas struts and ball studs (hood)", 2, None),
    ("electrical", "24 V DC supply", 1, None),
    ("electrical", "24 V relay, E-stop/interlock", 1, None),
    ("electrical", "Heat sink for SSR", 1, None),
    ("electrical", "USB isolator / hub", 1, None),
    ("electrical", "HMI / monitor 7-13 inch", 1, None),
    ("electrical", "Stack beacon D64", 1, None),
    ("owned", "Arduino Mega, PZEM-004T v3, 3x MAX6675 + probes, MPU6050, SSR-25DA", 1, "OWNED"),
    ("owned", "Multimeter, clamp meter, insulation tester, variac, laptop", 1, "OWNED"),
]


WATER = [
    ("bought", "Braked castor 110 mm", 4, None),
    ("bought", "PE tank about 65 L with lid", 1, None),
    ("bought", "Hoses DN32/DN25, unions, ball valve, gate valve, tee (lot)", 1, None),
    ("bought", "Over-centre docking latch", 2, None),
    # splash shields are cut from the hood sheet (area checked in __main__)
]


def prices(path):
    return {r["item"]: r for r in csv.DictReader(open(path))}


def section_key(profile):
    kind, size = profile.split()[:2]
    a, b, t = size.split("x")
    return f"{kind} {max(int(a), int(b))}x{min(int(a), int(b))}x{t}"


def bom(parts, P, module=False):
    rows, tubes, sheet, hood_tube = [], defaultdict(float), 0.0, 0.0
    for p in parts:
        if p["make"] != "made":
            continue
        if p["profile"].startswith("tube D28"):
            hood_tube += p["kg"] or 0
        elif p["profile"].startswith(("SHS", "RHS")) and p["length"]:
            tubes[section_key(p["profile"])] += p["length"] / 1000
        elif p["kg"] and not p["mat"].startswith(("concrete", "rubber", "glazing", "mesh")):
            sheet += p["kg"]

    def row(cat, desc, qty, unit, key):
        r = P.get(key) if key else None
        price = float(r["price"]) if r and r["price"] else None
        owned = key == "OWNED"
        rows.append(dict(category=cat, description=desc, qty=qty, unit=unit, unit_TRY=0 if owned else (price or ""),
                         line_TRY=0 if owned else (round(price * qty, 2) if price else ""),
                         status="OWNED" if owned else (f"{r['status']} ({r['vat']})" if price else "UNPRICED"),
                         source=r["url"] if price else ""))
    for k, m in sorted(tubes.items()):
        bars = math.ceil(m * 1.08 / 6)        # 8 % cutting allowance, whole 6 m bars
        row("raw steel", f"{k}, {m:.1f} m net -> {bars} x 6 m", bars * 6, "m", k)
    row("raw steel", "Sheet, plate and flat (net mass + 15 % offcut), priced at the DKP sheet rate", round(sheet * 1.15, 1), "kg", "DKP cold sheet 1.0-2.0 mm")
    row("raw steel", f"Round tube D28x2, hood ({hood_tube:.1f} kg)", 1, "lot", None)
    row("raw steel", "Perforated sheet 1.5, hood rear slope", 1, "sheet", "Perforated DKP sheet 1.5 mm 1000x2000, 8 mm holes")
    for cat, desc, qty, key in BOUGHT + (WATER if module else []):
        row(cat, desc, qty, "pc", key)
    return rows


def summary(rows):
    out = {}
    for c in ("raw steel", "bought", "electrical", "owned"):
        sel = [r for r in rows if r["category"] == c]
        priced = [r for r in sel if r["line_TRY"] != ""]
        out[c] = dict(lines=len(sel), priced_lines=len(priced), priced_subtotal_TRY=round(sum(r["line_TRY"] for r in priced), 2),
                      unconfirmed_lines=sum("UNCONFIRMED" in r["status"] for r in priced), unpriced_lines=len(sel) - len(priced))
    out["unpriced"] = [r["description"] for r in rows if r["status"] == "UNPRICED"]
    out["labour_hours"] = "not set"
    out["delivered_total"] = ("NOT STATED: unpriced lines, and freight, KKTC import charges and VAT treatment are not established"
                              if out["unpriced"] else "NOT STATED: freight, KKTC import charges and VAT treatment are not established")
    return out


if __name__ == "__main__":
    cad, src, out = sys.argv[1:4]
    pc = sum((q["kg"] or 0) / (1200 * 0.004) for q in json.load(open(f"{cad}/parts.json"))["parts"] if q["mat"].startswith("glazing"))
    assert pc * 1.25 < 2.05 * 3.05, f"one polycarbonate sheet is not enough: {pc:.2f} m2"
    print(f"polycarbonate {pc:.2f} m2 net of 6.25 m2 sheet")
    rows = bom(json.load(open(f"{cad}/parts.json"))["parts"], prices(src), "--module" in sys.argv)
    with open(f"{out}/BOM.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    s = summary(rows)
    json.dump(s, open(f"{out}/COST_SUMMARY.json", "w"), indent=1)
    missing = {k for _, _, _, k in BOUGHT + WATER if k and k != "OWNED"} - set(prices(src))
    assert not missing, f"BOM keys not in SOURCES.csv: {missing}"
    print(json.dumps(s, indent=1))
