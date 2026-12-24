"""D-84 (PART D1) — canonical thermal-probe semantic accessors.

D-88 (2026-08-30): full identifier rename. SlowSample.T1 / .T2 / .T3 have
been renamed to .T_fan / .T_shaft / .T_cable across every consumer file
(app/ + tests/). Historical CSVs on disk still have T1/T2/T3 column
headers; the column-position-tolerant parsers in `validator.parse_line`
and the historical-JSON readers in `diagnostics.build_primitives` accept
either name.

Physical wiring on the rig has three MAX6675 K-type probes on CS pins 7/8/9.
Physical placement is fixed by the rig build (operator-confirmed 2026-08-29)
and encoded in `config.TC_LOCATIONS`:

    T_fan   — fan-exit cowl (cooling air outlet)          (former T1)
    T_shaft — shaft end-cap (perpendicular to the kapak)  (former T2)
    T_cable — cable-exit housing (winding leads exit)     (former T3)

Downstream physics modules (thermal_attribution, thermal_dynamics, PART D
diagnostics) may call `fan_of(sample) / shaft_of(sample) / cable_of(sample)`
for a semantic-only accessor, or read `.T_fan / .T_shaft / .T_cable` directly.
Both paths are equivalent post-D-88.
"""
from __future__ import annotations


def fan_of(sample) -> float:
    """Fan-exit cowl temperature (°C). Historical wire: T_fan."""
    return sample.T_fan


def shaft_of(sample) -> float:
    """Shaft end-cap temperature (°C). Historical wire: T_shaft."""
    return sample.T_shaft


def cable_of(sample) -> float:
    """Cable-exit housing temperature (°C). Historical wire: T_cable."""
    return sample.T_cable






# ─────────────────────────────────────────────────────────────────────────────
# D-250: probe PLACEMENT by date. The columns T_fan/T_shaft/T_cable are WIRES
# (MAX6675 CS 7/8/9) and every CSV on disk keeps wire order (raw data is never
# rewritten, R7). On the 13 Dec 2026 shop day the operator moved two probes:
#     CS7 (T_fan column)   fan exit   → terminal / cable exit
#     CS8 (T_shaft column) shaft end  → shaft end (unchanged)
#     CS9 (T_cable column) cable exit → fan exit
# Every consumer that reads a LOCATION passes rows through to_location*(…, day).
# If the probes are ever moved back, add the date here — nowhere else.
# ─────────────────────────────────────────────────────────────────────────────
import re as _re
from datetime import date as _date
from pathlib import Path as _Path

SWAP_FAN_CABLE_FROM = _date(2026, 12, 13)   # operator statement 2026-12-18 (D-250)


def day_of(x) -> "_date | None":
    """Test day from a motor id / folder ('13122026#1', MotorId, Path), a daily
    raw stamp ('20261213'), or a date. None when it cannot be read."""
    if isinstance(x, _date):
        return x
    if hasattr(x, "year") and hasattr(x, "month") and hasattr(x, "day") and hasattr(x, "n"):
        return _date(x.year, x.month, x.day)                    # storage.MotorId
    s = _Path(str(x)).name
    m = _re.match(r"^(\d{2})(\d{2})(\d{4})#", s)
    if m:
        return _date(int(m[3]), int(m[2]), int(m[1]))
    m = _re.match(r"^(\d{4})(\d{2})(\d{2})", s)
    if m:
        return _date(int(m[1]), int(m[2]), int(m[3]))
    return None


_RUN_STAMP = _re.compile(r"^\[(\d{4})-(\d{2})-(\d{2})T[^\]]*\] .*\((?:no-load completed|no-load stopped"
                         r"[^)]*|operational stopped|cycling completed)\)")


def acquisition_day(motor_dir, fallback=None, live: bool = False) -> "_date | None":
    """D-252 (review): the probe placement belongs to the day the data was TAKEN, not the day in
    the motor id. Live session → today (KKTC). Otherwise the date of the latest run-completion
    stamp in session_log.txt (file CONTENT, so it survives copying/cloning — file mtimes do not);
    no such stamp → the fallback (motor-id day)."""
    if live:
        from datetime import datetime, timedelta, timezone
        return datetime.now(timezone(timedelta(hours=3))).date()
    log = _Path(str(motor_dir)) / "session_log.txt"
    days = []
    if log.exists():
        for ln in log.read_text(errors="replace").splitlines():
            m = _RUN_STAMP.match(ln)
            if m:
                days.append(_date(int(m[1]), int(m[2]), int(m[3])))
    if days:
        return max(days)
    return day_of(fallback) if fallback is not None else day_of(motor_dir)


def swapped(day) -> bool:
    d = day_of(day) if day is not None else None
    return d is not None and d >= SWAP_FAN_CABLE_FROM


def to_location_row(row: list, day, i_fan: int = 5, i_cable: int = 7) -> list:
    """Positional row (capture layout [t,V,I,P,PF,T_fan,T_shaft,T_cable,…]) →
    location order: index 5 = fan exit, 7 = cable / terminal exit."""
    if swapped(day) and len(row) > max(i_fan, i_cable):
        row = list(row)
        row[i_fan], row[i_cable] = row[i_cable], row[i_fan]
    return row


def to_location_dict(row: dict, day) -> dict:
    """Dict row (csv.DictReader) → keys T_fan / T_cable mean fan exit / cable exit."""
    if swapped(day) and "T_fan" in row and "T_cable" in row:
        row = dict(row)
        row["T_fan"], row["T_cable"] = row["T_cable"], row["T_fan"]
    return row


def to_location_df(df, day):
    """pandas frame with wire columns → location columns (copy when swapped)."""
    if swapped(day) and "T_fan" in df.columns and "T_cable" in df.columns:
        return df.rename(columns={"T_fan": "T_cable", "T_cable": "T_fan"})
    return df


def wire_location(col: str, day) -> str:
    """Where wire column `col` physically sat on `day` (labels for tiles/plots)."""
    base = {"T_fan": "fan exit", "T_shaft": "shaft end", "T_cable": "terminal / cable exit"}
    if swapped(day):
        base = {**base, "T_fan": "terminal / cable exit", "T_cable": "fan exit"}
    return base[col]


def placement_note(day) -> str:
    return ("D-250: probes on this day — CS7 (T_fan wire) at terminal/cable exit, CS9 (T_cable wire) at "
            "fan exit; columns swapped back to LOCATION before analysis" if swapped(day)
            else "probe placement as built (CS7 fan exit, CS8 shaft end, CS9 cable exit)")
