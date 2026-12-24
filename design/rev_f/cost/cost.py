"""Bill of materials and cost, Rev F.  python3 cost.py -> SOURCES.csv, BOM.csv, summary.json
Every price is PUBLISHED (a shop page or search listing read on 24 Dec 2026), ESTIMATE (our own guess, needs a quote) or OWNED.
All amounts are TRY without KDV. Prices that a shop shows with KDV are divided by 1.20. Freight, KKTC import tax and customs are NOT included."""
import csv
import json
from pathlib import Path

HERE = Path(__file__).parent
CAD = json.loads((HERE.parent / "cad" / "parts.json").read_text())
V, X = "incl. KDV", "excl. KDV"
# key: (item, price, vat, supplier, url, evidence)
S = {
    "drive": ("INVT GD20-2R2G-S2-EU, 2.2 kW, 1-phase 220 V in, built-in brake chopper", 5969.53, V, "elektrik-market.com", "https://www.elektrik-market.com", "search listing; a second shop showed 6,324.00 but was out of stock"),
    "resistor": ("Brake resistor 40 ohm 1000 W, aluminium, IP65", 1091.28, V, "meonotomasyon.com", "https://meonotomasyon.com/urun/50-ohm-1000-watt-frenleme-direnci", "page opened (same price for 30 to 100 ohm)"),
    "brake": ("Motor 3 kW 2-pole 230/400 V, frame 100L, used as the brake", 11674.80, V, "empodepo", "https://www.empodepo.com", "search listing; the shop can use a rewound motor it owns instead"),
    "coupling": ("Jaw coupling size 28, machined, bores 14/19/24/28", 626.40, X, "hidrolikdunyasi.com", "https://hidrolikdunyasi.com/urun/dk-28-islenmis-takim-kaplin-1p1-24mm", "page opened; torque rating not given: ask"),
    "cell": ("Load cell 10 kg with HX711 amplifier", 221.86, V, "meonotomasyon.com", "https://meonotomasyon.com", "search listing"),
    "hall": ("Hall sensor module KY-003 plus magnet", 39.94, V, "Trendyol", "https://www.trendyol.com", "search listing"),
    "bearing": ("Bearing 6201-2Z", 67.20, V, "rulmanfiyati.com", "https://rulmanfiyati.com/i/skf-6201-2z-rulman-fiyatlari", "search listing"),
    "contactor": ("Contactor 18 A AC-3, 24 V DC coil (LC1D18BD)", 2397.96, V, "mutel.com.tr", "https://www.mutel.com.tr", "search listing"),
    "mpcb": ("Motor protection breaker, adjustable", 857.66, V, "Trendyol (Helios 9 to 14 A)", "https://www.trendyol.com", "search listing; other ranges assumed to cost the same"),
    "rcbo": ("RCBO 1P+N C20 30 mA (Siemens 5SU1353-1KK20 is type AC; ask for type A)", 2595.00, V, "hepsiburada", "https://www.hepsiburada.com/siemens-5su1353-1kk20-20a-30ma-tip-ac-2p-kacak-akim-korumali-otomatik-sigorta-pm-HBC0000HB3M0J", "search listing"),
    "isolator": ("Main isolator 32 A, red/yellow, lockable (3LD2203-0TK53)", 1340.15, X, "e-alkan.com", "https://www.e-alkan.com", "search listing"),
    "estop": ("Emergency stop 22 mm, latching, 1 NC", 230.00, V, "Trendyol", "https://www.trendyol.com", "search listing"),
    "interlock": ("Guard switch EMAS L51K25LUM321, 1 NO + 2 NC", 805.46, V, "atakmarket.com", "https://www.atakmarket.com", "search listing"),
    "psu": ("24 V DC supply 60 W (Mean Well MDR-60-24)", 1479.64, V, "Trendyol", "https://www.trendyol.com", "search listing"),
    "cab": ("Steel enclosure 600x400x200", 6850.00, X, "see Rev E SOURCES.csv", "", "Rev E list, read 24 Dec 2026"),
    "panel": ("Operator panel box 300x200x80 (price of the larger 300x400x200 box used)", 2760.00, X, "see Rev E SOURCES.csv", "", "Rev E list, read 24 Dec 2026"),
    "cee": ("CEE plug 32 A 2P+E", 605.36, V, "hepsiburada (Bemis)", "https://www.hepsiburada.com/bemis-35-092-duz-fis-3-32a-220v-cee-norm-yuksek-iletkenlik-ozelligi-ile-mavi-renkli-pm-HB00000C6S9O", "search listing"),
    "lcd": ("LCD 20x4 I2C", 496.03, V, "Trendyol", "https://www.trendyol.com", "search listing"),
    "mass5": ("Test mass 5 kg, M1, cast iron", 1710.00, X, "kimyanex.com.tr", "https://www.kimyanex.com.tr", "search listing; VAT basis not stated, taken as excl."),
    "hdmi": ("7 inch HDMI touch display", 2987.57, V, "tlsrobotik", "https://www.tlsrobotik.com", "search listing"),
    "pi": ("Raspberry Pi 4, 4 GB", 7108.56, V, "trotik", "https://www.trotik.com.tr", "search listing"),
    "analyser": ("Panel power analyser Entes MPR-24", 6312.96, V, "Trendyol", "https://www.trendyol.com", "search listing; accuracy class to be read from its data sheet before buying"),
}
STEEL = {"RHS 80x40x3": 281.55, "SHS 40x40x2": 127.0, "SHS 50x50x3": 230.65, "SHS 30x30x2": 96.85}       # TRY/m, Rev E SOURCES.csv
PLATE, WASTE = 40.77, 1.30          # TRY/kg hot-rolled sheet; 30 % cutting waste ASSUMED


def main():
    rows = []

    def add(group, item, qty, unit, price, status, cfg, src=""):
        rows.append(dict(config=cfg, group=group, item=item, qty=qty, unit=unit, unit_price_TRY=round(price, 2) if price is not None else "",
                         line_TRY=round(price * qty, 2) if price is not None else "", status=status, source=src))

    def buy(group, key, qty, cfg="A+B"):
        item, p, vat, sup, url, ev = S[key]
        add(group, item, qty, "pc", p / 1.2 if vat == V else p, "PUBLISHED", cfg, f"{sup}; {ev}")
    # made parts
    m = {}
    kgp = 0
    for p in CAD["parts"]:
        if p["length"] and p["section"] in STEEL:
            m[p["section"]] = m.get(p["section"], 0) + p["length"] * p["qty"] / 1000
        else:
            kgp += p["kg_each"] * p["qty"]
    for sec, ln in m.items():
        add("Steel", f"{sec} S235, net {ln:.2f} m + 15 % waste", round(ln * 1.15, 2), "m", STEEL[sec], "PUBLISHED", "A+B", "Rev E SOURCES.csv, Istanbul list price")
    add("Steel", f"Plate, angle and perforated sheet, net {kgp:.1f} kg + 30 % waste", round(kgp * WASTE, 1), "kg", PLATE, "PUBLISHED", "A+B", "Rev E SOURCES.csv; perforated sheet and 12 mm plate cost more")
    add("Workshop", "Laser or plasma cutting of 12 plate drawings (22 pieces)", 1, "job", 3000, "ESTIMATE", "A+B", "quote needed")
    add("Workshop", "Lathe: skim two discs together", 1, "job", 1000, "ESTIMATE", "A+B", "quote needed")
    add("Workshop", "Bolts, washers, 4 levelling feet, 2 rod ends, hinge", 1, "set", 2000, "ESTIMATE", "A+B", "quote needed")
    add("Workshop", "Primer and paint, 2 kg", 1, "set", 700, "ESTIMATE", "A+B", "quote needed")
    # load machine and measurement
    buy("Brake", "brake", 1); buy("Brake", "drive", 1); buy("Brake", "resistor", 4); buy("Brake", "coupling", 1); buy("Brake", "bearing", 4)
    add("Brake", "Extra coupling halves, 14, 19 and 24 mm bore", 2, "pc", 313.20, "ESTIMATE", "A+B", "half of the published set price; quote needed")
    buy("Measurement", "cell", 1); buy("Measurement", "hall", 1); buy("Measurement", "mass5", 1)
    add("Measurement", "Test mass 2 kg, M1", 1, "pc", 1000, "ESTIMATE", "A+B", "quote needed")
    for it in ("Arduino Mega 2560", "PZEM-004T v3 power meter", "3 x MAX6675 + thermocouple", "MPU6050 accelerometer", "Solid-state relay", "Megger, multimeter, clamp meter", "Laptop"):
        add("Measurement", it, 1, "pc", 0, "OWNED", "A+B", "from the existing rig")
    # electrical
    for k, q in (("cab", 1), ("panel", 1), ("isolator", 1), ("rcbo", 1), ("mpcb", 3), ("contactor", 2), ("estop", 1), ("interlock", 1), ("psu", 1), ("cee", 1)):
        buy("Electrical", k, q)
    add("Electrical", "RCD for the drive branch, 40 A, 100 to 300 mA, type F or B", 1, "pc", 2500, "ESTIMATE", "A+B", "quote needed; a 40 A 30 mA type A unit is published at 2,063.77 TRY")
    add("Electrical", "Cable, terminals, duct, DIN rail, glands, thermostat, buttons, 10 k knob, fuses, labels, 3 sockets", 1, "set", 5000, "ESTIMATE", "A+B", "quote needed")
    add("Electrical", "Relay module K3 (24 V contact), brake switch REV-0-FWD, 3 signal contacts for Q1 to Q3", 1, "set", 1500, "ESTIMATE", "A+B", "quote needed")
    add("Electrical", "Qualified electrician: wiring, earth test, inspection", 1, "job", 6000, "ESTIMATE", "A+B", "quote needed")
    buy("Display", "lcd", 1, "A")
    buy("Display", "hdmi", 1, "B"); buy("Display", "pi", 1, "B"); buy("Measurement", "analyser", 1, "B")
    add("Measurement", "RS-485 adapter, USB hub, sensor plugs, magnetic mounts for the vibration and temperature sensors", 1, "set", 1500, "ESTIMATE", "B", "quote needed")
    add("Measurement", "Low-resistance (4-wire) ohmmeter", 1, "pc", None, "NO PRICE", "B", "price unavailable; until bought, the shop multimeter is used")
    with open(HERE / "BOM.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0]); w.writeheader(); w.writerows(rows)
    with open(HERE / "SOURCES.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("key,item,price_TRY,vat,supplier,url,date_read,evidence".split(","))
        for k, (i, p, vat, sup, url, ev) in S.items():
            w.writerow([k, i, p, vat, sup, url, "2026-12-24", ev])
    out = {}
    for cfg in "AB":
        r = [q for q in rows if cfg in q["config"] and q["line_TRY"] != ""]
        g = {}
        for q in r:
            g[q["group"]] = round(g.get(q["group"], 0) + q["line_TRY"])
        pub = sum(q["line_TRY"] for q in r if q["status"] == "PUBLISHED")
        est = sum(q["line_TRY"] for q in r if q["status"] == "ESTIMATE")
        out[cfg] = dict(groups=g, published=round(pub), estimate=round(est), total=round(pub + est), with_20pct_KDV=round((pub + est) * 1.2),
                        without_new_brake_motor=round(pub + est - S["brake"][1] / 1.2))
    out["steel_kg"] = CAD["made_kg"]
    (HERE / "summary.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
