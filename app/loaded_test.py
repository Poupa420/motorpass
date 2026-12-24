"""D-256: the ONE owner of shaft torque, shaft speed, shaft power and motor efficiency (Rev F machine).

An efficiency exists only if BOTH torque (calibrated load cell) and speed (shaft turns) were measured under
load together with input power. In every other case `efficiency` is None and `reason` says what is missing.
No-load, diagnostic and insulation tests can never carry an efficiency (TestType.efficiency_allowed).

  P_out = T · 2π n / 60          η = P_out / P_in
  T = slope · (raw − zero) + T_dyn
  T_dyn = k · (P_NLC − P_NLU) − T_NLC,   k = (T_low − T_NLC) / (P_low − P_NLC)
      brake friction and windage that the cradle does not see (IEEE Std 114-2010 §5.2.1.1.1: slope is its Eq 4;
      the offset is DERIVED from the clause text, its printed Eq 5 was not seen).
      NLC = coupled, brake idle; NLU = uncoupled; low = lowest loaded point. All at the same voltage.
This rig is NOT an IEEE 114 rig (instrument class 0.5 %, not 0.2 %) and no output may say so.
"""
from __future__ import annotations

import json
import math
import statistics as st
from dataclasses import asdict, dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Optional, Sequence

from .config import KKTC_TZ, PZEM_ACCURACY_FRAC
from .meter_check import phase_term_w
from .validator import TorqueSample

G_LOCAL = 9.7975          # m/s², GRS80 normal gravity formula at latitude 35.2° N, sea level (standard g is 0.09 % higher)
WINDOW_S = 20.0           # UNSOURCED: length of one reading
CLOCK_SPAN_S = 30.0       # UNSOURCED: shortest span used to compare the board clock with the PC clock
CLOCK_TOL = 0.005         # Arduino Mega ceramic resonator, ±0.5 % (used only while the span above is not reached)
STEADY_FRAC = 0.01        # UNSOURCED: first and second half of a reading may differ by 1 % …
STEADY_TORQUE_NM = 0.03   # … or by this much torque
MAX_SLIP = 0.20           # UNSOURCED: more slip than this means missed turns or a stalling motor
CAL_MIN_POINTS = 4        # UNSOURCED: zero plus three masses, the least that shows a bend
CAL_MAX_RESIDUAL = 0.005  # UNSOURCED: worst point, share of the largest applied torque
CAL_MAX_AGE_DAYS = 365    # IEEE 114-2010 §4.1: instruments calibrated within 12 months
ZERO_DRIFT_NM = 0.03      # UNSOURCED: zero before and after a test must agree within this


class TestType(str, Enum):
    __test__ = False      # not a pytest class
    NO_LOAD = "no-load"
    LOADED = "loaded efficiency"
    DIAGNOSTIC = "diagnostic"
    INSULATION = "insulation"

    @property
    def efficiency_allowed(self) -> bool:
        return self is TestType.LOADED


def _ok(*xs) -> bool:
    return all(x is not None and math.isfinite(x) for x in xs)


# ------------------------------------------------------------------ torque calibration
def dead_weight_nm(mass_kg: float, arm_mm: float) -> float:
    return mass_kg * G_LOCAL * arm_mm / 1000.0


@dataclass
class TorqueCal:
    points: list[dict]                 # {"torque_nm", "raw"}; one of them with 0 N·m
    slope_nm_per_count: float = math.nan
    zero_raw: float = math.nan
    residual_max_nm: float = math.nan
    dated: str = ""

    @classmethod
    def fit(cls, points: Sequence[dict]) -> "TorqueCal":
        x, y = [p["raw"] for p in points], [p["torque_nm"] for p in points]
        c = cls(points=list(points), dated=datetime.now(KKTC_TZ).isoformat(timespec="seconds"))
        if len(points) >= 2 and max(x) > min(x):
            c.slope_nm_per_count, b = st.linear_regression(x, y)
            if c.slope_nm_per_count:
                c.zero_raw = -b / c.slope_nm_per_count
                c.residual_max_nm = max(abs(c.slope_nm_per_count * (u - c.zero_raw) - v) for u, v in zip(x, y))
        return c

    def refusal_reason(self, now: Optional[datetime] = None) -> Optional[str]:
        distinct = {round(p["torque_nm"], 2) for p in self.points}
        if len(distinct) < CAL_MIN_POINTS or 0.0 not in distinct:
            return f"torque calibration needs zero and at least {CAL_MIN_POINTS - 1} different masses"
        if not _ok(self.slope_nm_per_count, self.zero_raw, self.residual_max_nm) or self.slope_nm_per_count == 0:
            return "torque calibration has no usable straight line"
        top = max(abs(p["torque_nm"]) for p in self.points)
        if self.residual_max_nm > CAL_MAX_RESIDUAL * top:
            return (f"torque calibration is not straight: worst point {self.residual_max_nm:.3f} N·m off, "
                    f"limit {CAL_MAX_RESIDUAL * top:.3f} N·m (cradle rubbing, or arm length wrong)")
        age = ((now or datetime.now(KKTC_TZ)) - datetime.fromisoformat(self.dated)).days
        if age > CAL_MAX_AGE_DAYS:
            return f"torque calibration is {age} days old (limit {CAL_MAX_AGE_DAYS})"
        return None

    def save(self, data_root: Path) -> Path:
        d = Path(data_root) / "calibration"
        d.mkdir(parents=True, exist_ok=True)
        p = d / f"torque_{datetime.now(KKTC_TZ):%Y%m%d_%H%M%S}.json"
        with p.open("x") as f:                       # never overwrite (R7)
            json.dump(asdict(self), f, indent=1)
        return p

    @classmethod
    def latest(cls, data_root: Path) -> Optional["TorqueCal"]:
        for p in sorted((Path(data_root) / "calibration").glob("torque_*.json"), reverse=True):
            try:
                return cls(**json.loads(p.read_text()))
            except (OSError, ValueError, TypeError):
                continue
        return None


# ------------------------------------------------------------------ speed
def _d32(b: int, a: int) -> int:
    return (b - a) % 2**32             # micros() and the turn counter wrap at 2^32


def clock_ratio(samples: Sequence[tuple[float, TorqueSample]]) -> Optional[float]:
    """true seconds per board second, from PC time against the board's own time; None if the span is too short."""
    if len(samples) < 2 or samples[-1][0] - samples[0][0] < CLOCK_SPAN_S:
        return None
    r = (samples[-1][0] - samples[0][0]) / (_d32(samples[-1][1].t_us, samples[0][1].t_us) / 1e6)
    return r if abs(r - 1) < 0.02 else None


def speed_rpm(a: TorqueSample, b: TorqueSample, ratio: float = 1.0) -> Optional[float]:
    n, dt = _d32(b.turns, a.turns), _d32(b.turn_us, a.turn_us) / 1e6 * ratio
    return 60.0 * n / dt if n and dt > 0 else None


def speed_problem(rpm: Optional[float], hz: float) -> Optional[str]:
    if not _ok(rpm, hz) or hz < 40:
        return "shaft speed not measured"
    for poles in (2, 4, 6):
        ns = 120.0 * hz / poles
        if (1 - MAX_SLIP) * ns <= rpm <= 1.002 * ns:      # type: ignore[operator]
            return None
    return f"{rpm:.0f} rpm does not fit a 2, 4 or 6 pole motor at {hz:.1f} Hz: turns were missed, or the motor is stalling"


# ------------------------------------------------------------------ one reading
@dataclass
class LoadPoint:
    label: str
    v: Optional[float] = None
    i: Optional[float] = None
    pf: Optional[float] = None
    hz: Optional[float] = None
    p_in_w: Optional[float] = None
    rpm: Optional[float] = None
    torque_nm: Optional[float] = None         # from the load cell
    torque_dyn_nm: Optional[float] = None     # correction, None = not determined
    p_out_w: Optional[float] = None
    efficiency: Optional[float] = None
    u_efficiency: Optional[float] = None      # standard uncertainty, k = 1
    u_torque_nm: Optional[float] = None
    u_rpm_frac: Optional[float] = None
    temps_c: list = field(default_factory=list)
    n_power: int = 0
    n_torque: int = 0
    reason: Optional[str] = None              # why there is no efficiency


def reading(label: str, torque: Sequence[tuple[float, TorqueSample]], power: Sequence[dict],
            cal: Optional[TorqueCal], zero_raw: Optional[float], history: Sequence[tuple[float, TorqueSample]] = ()) -> LoadPoint:
    """Reduce one window. torque = [(pc_seconds, TorqueSample)], power = [{"V","I","P","PF","HZ"}] calibrated values."""
    p = LoadPoint(label)
    pw = [q for q in power if _ok(q["V"], q["I"], q["P"], q["HZ"])]
    p.n_power, why = len(pw), []
    if len(pw) >= 10:
        p.v, p.i, p.p_in_w, p.hz = (st.fmean(q[k] for q in pw) for k in ("V", "I", "P", "HZ"))
        p.pf = p.p_in_w / (p.v * p.i) if p.v * p.i > 0 else None
        h = len(pw) // 2
        a, b = st.fmean(q["P"] for q in pw[:h]), st.fmean(q["P"] for q in pw[h:])
        if abs(a - b) > STEADY_FRAC * p.p_in_w:
            why.append("input power is still changing")
    else:
        why.append("input power not measured")
    tq = [s for _, s in torque if math.isfinite(s.raw)]
    p.n_torque = len(tq)
    bad = cal.refusal_reason() if cal else "no torque calibration"
    if bad:
        why.append(bad)
    elif zero_raw is None:
        why.append("torque zero not taken")
    elif len(tq) < 10:
        why.append("torque not measured")
    else:
        assert cal is not None
        t = [cal.slope_nm_per_count * (s.raw - zero_raw) for s in tq]
        p.torque_nm = st.fmean(t)
        h = len(t) // 2
        if abs(st.fmean(t[:h]) - st.fmean(t[h:])) > max(STEADY_FRAC * abs(p.torque_nm), STEADY_TORQUE_NM):
            why.append("torque is still changing")
        p.u_torque_nm = math.sqrt(cal.residual_max_nm ** 2 / 3 + ZERO_DRIFT_NM ** 2 / 3 + st.variance(t) / len(t))
    if len(torque) >= 2:
        r = clock_ratio(history or torque)
        n = speed_rpm(torque[0][1], torque[-1][1], r or 1.0)
        prob = speed_problem(n, p.hz or math.nan)
        if prob:
            why.append(prob)
        else:
            p.rpm, p.u_rpm_frac = n, (0.001 if r else CLOCK_TOL / math.sqrt(3))
    else:
        why.append("shaft speed not measured")
    p.reason = "; ".join(why) or None
    return p


# ------------------------------------------------------------------ the whole test
def dyn_correction(low: LoadPoint, nlc: LoadPoint, p_nlu_w: Optional[float]) -> Optional[float]:
    if not _ok(low.torque_nm, low.p_in_w, nlc.torque_nm, nlc.p_in_w, p_nlu_w):
        return None
    dp = low.p_in_w - nlc.p_in_w                               # type: ignore[operator]
    if dp <= 0 or low.torque_nm <= nlc.torque_nm:              # type: ignore[operator]
        return None
    return (low.torque_nm - nlc.torque_nm) / dp * (nlc.p_in_w - p_nlu_w) - nlc.torque_nm   # type: ignore[operator]


def finish(points: Sequence[LoadPoint], *, nlc: Optional[LoadPoint] = None, p_nlu_w: Optional[float] = None,
           dphi_rad: Optional[float] = None, zero_after_raw: Optional[float] = None, zero_raw: Optional[float] = None,
           cal: Optional[TorqueCal] = None, test_type: TestType = TestType.LOADED) -> dict:
    """Signs, correction, efficiency and uncertainty for all points. Input points are not changed."""
    pts = [LoadPoint(**{**asdict(p), "efficiency": None}) for p in points]
    notes: list[str] = []
    top = max((p for p in pts if _ok(p.torque_nm)), key=lambda p: abs(p.torque_nm or 0), default=None)
    sign = -1.0 if top is not None and (top.torque_nm or 0) < 0 else 1.0
    for p in pts:
        if p.torque_nm is not None:
            p.torque_nm *= sign
    n0 = LoadPoint(**asdict(nlc)) if nlc else None
    if n0 and n0.torque_nm is not None:
        n0.torque_nm *= sign
    drift = None
    if cal and _ok(zero_raw, zero_after_raw):
        drift = abs(cal.slope_nm_per_count * (zero_after_raw - zero_raw))     # type: ignore[operator]
    zero_bad = ("torque zero after the test was not taken" if drift is None else
                f"torque zero moved by {drift:.3f} N·m during the test (limit {ZERO_DRIFT_NM})" if drift > ZERO_DRIFT_NM else None)
    usable = [p for p in pts if p.reason is None]
    low = min(usable, key=lambda p: p.torque_nm or 0, default=None)
    corr = dyn_correction(low, n0, p_nlu_w) if low and n0 and n0.reason is None else None
    if corr is None:
        notes.append("Brake friction and windage were not measured (needs a coupled idle point and the uncoupled no-load "
                     "power at the same voltage). The efficiency shown is slightly LOW for that reason.")
    if dphi_rad is None:
        notes.append("No capacitor check of the power meter is on file: 0.010 rad phase error was assumed.")
    for p in pts:
        why = [p.reason] if p.reason else []
        if not test_type.efficiency_allowed:
            why.append(f"a {test_type.value} test has no efficiency")
        if zero_bad:
            why.append(zero_bad)
        if _ok(p.torque_nm, p.rpm):
            p.torque_dyn_nm = corr
            p.p_out_w = (p.torque_nm + (corr or 0.0)) * 2 * math.pi * p.rpm / 60       # type: ignore[operator]
        if not why and p.torque_nm <= 0:                                          # type: ignore[operator]
            why.append("the brake is not loading the motor")
        if not why:
            eta = p.p_out_w / p.p_in_w                                            # type: ignore[operator]
            if not 0 < eta < 1:
                why.append(f"output power is {100 * eta:.0f} % of input: impossible, check torque arm, calibration and meter")
            else:
                u_p = math.hypot(PZEM_ACCURACY_FRAC, phase_term_w(p.v, p.i, p.p_in_w,      # type: ignore[arg-type,operator]
                                                                  0.010 if dphi_rad is None else dphi_rad) / p.p_in_w) / math.sqrt(3)   # type: ignore[operator]
                p.efficiency = eta
                p.u_efficiency = eta * math.sqrt(u_p ** 2 + (p.u_torque_nm / p.torque_nm) ** 2 + (p.u_rpm_frac or 0) ** 2)   # type: ignore[operator]
        p.reason = "; ".join(why) or None
    return dict(test_type=test_type.value, dated=datetime.now(KKTC_TZ).isoformat(timespec="seconds"),
                points=[asdict(p) for p in pts], coupled_idle=asdict(n0) if n0 else None, p_uncoupled_noload_w=p_nlu_w,
                dyn_correction_nm=corr, zero_drift_nm=drift, notes=notes,
                torque_calibration_dated=cal.dated if cal else None)


def save(result: dict, motor_dir: Path) -> Path:
    p = Path(motor_dir) / f"loaded_test_{datetime.now(KKTC_TZ):%Y%m%d_%H%M%S}.json"
    with p.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=1, ensure_ascii=False)
    return p


def eta_at(result: dict, torque_nm: float) -> Optional[tuple[float, float]]:
    """(efficiency, u) at a torque inside the measured range, by straight line between points; None outside (R8)."""
    q = sorted((p["torque_nm"], p["efficiency"], p["u_efficiency"]) for p in result["points"] if p["efficiency"] is not None)
    for (t0, e0, u0), (t1, e1, u1) in zip(q, q[1:]):
        if t0 <= torque_nm <= t1 and t1 > t0:
            w = (torque_nm - t0) / (t1 - t0)
            return e0 + w * (e1 - e0), max(u0, u1)
    return None


def compare(old: dict, new: dict, torque_nm: float) -> dict:
    """Same motor, two loaded tests, same torque. A difference counts only beyond 2 standard uncertainties."""
    a, b = eta_at(old, torque_nm), eta_at(new, torque_nm)
    if a is None or b is None:
        return dict(verdict="INSUFFICIENT DATA", reason=f"{torque_nm:.2f} N·m is not inside both measured ranges")
    d, u = b[0] - a[0], math.hypot(a[1], b[1])
    return dict(verdict="CHANGED" if abs(d) > 2 * u else "NO CHANGE SEEN", delta_points=100 * d, U_points_k2=200 * u,
                reason=f"{100 * a[0]:.1f} % then {100 * b[0]:.1f} % at {torque_nm:.2f} N·m; smallest change this rig can see: {200 * u:.1f} points")
