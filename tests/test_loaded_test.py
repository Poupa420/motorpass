"""D-256: efficiency exists only when torque, speed and input power were all measured under load."""
import json
import math
from datetime import datetime, timedelta

import pytest

from app import loaded_test as L
from app.config import KKTC_TZ
from app.raw_logger import RawLogger
from app.validator import TorqueSample, parse_line

SLOPE, ZERO = 2.0e-6, 81234.0


def cal(points=((0, 0), (5, 200), (5, 250), (2, 250))):
    return L.TorqueCal.fit([dict(torque_nm=L.dead_weight_nm(m, a), raw=ZERO + L.dead_weight_nm(m, a) / SLOPE) for m, a in points])


def window(torque, rpm, *, seconds=40, clock=1.004, t0_us=2**32 - 5_000_000):
    """board clock runs fast by `clock`; micros wraps inside the window."""
    def us(s):
        return int(t0_us + s * clock * 1e6) % 2**32
    out = []
    for k in range(int(seconds * 5) + 1):
        t = k * 0.2
        turns = int(t * rpm / 60)
        out.append((100 + t, TorqueSample(us(t), ZERO + torque / SLOPE, 16, 0, 0, turns, us(turns * 60 / rpm))))
    return out


def power(p, v=230.0, pf=0.95):
    return [dict(V=v, I=p / v / pf, P=p, PF=pf, HZ=50.0)] * 100


def pt(torque, rpm, p, label="x", **k):
    return L.reading(label, window(torque, rpm), power(p), k.get("cal", cal()), k.get("zero", ZERO))


def done(points, **k):
    k = dict(cal=cal(), zero_raw=ZERO, zero_after_raw=ZERO) | k
    return L.finish(points, **k)


def test_known_shaft_power_and_board_clock_error_removed():
    r = done([pt(4.0, 2850, 1600)])["points"][0]
    assert r["rpm"] == pytest.approx(2850, rel=2e-4)          # the 0.4 % clock error is gone
    assert r["p_out_w"] == pytest.approx(4.0 * 2850 / 9.5493, rel=1e-3)      # IEEE 114 form: T·n / 9.549
    assert r["efficiency"] == pytest.approx(r["p_out_w"] / 1600)
    assert 0 < r["u_efficiency"] < 0.02


@pytest.mark.parametrize("change, word", [
    (dict(torque=[]), "speed not measured"), (dict(cal=None), "calibration"), (dict(zero_raw=None), "zero"), (dict(power=[]), "input power")])
def test_missing_measurement_never_gives_efficiency(change, word):
    a = dict(torque=window(4, 2850), power=power(1600), cal=cal(), zero_raw=ZERO) | change
    r = done([L.reading("x", **a)])["points"][0]
    assert r["efficiency"] is None and word in r["reason"]


def test_no_load_cell_and_missed_turns_and_impossible_result():
    nan = [(t, TorqueSample(s.t_us, math.nan, 0, math.nan, math.nan, s.turns, s.turn_us)) for t, s in window(4, 2850)]
    assert done([L.reading("x", nan, power(1600), cal(), ZERO)])["points"][0]["efficiency"] is None
    assert "missed" in done([pt(4, 2100, 1600)])["points"][0]["reason"]
    r = done([pt(4, 2850, 1000)])["points"][0]
    assert r["efficiency"] is None and "impossible" in r["reason"]


@pytest.mark.parametrize("t", [L.TestType.NO_LOAD, L.TestType.DIAGNOSTIC, L.TestType.INSULATION])
def test_other_test_types_have_no_efficiency(t):
    assert done([pt(4, 2850, 1600)], test_type=t)["points"][0]["efficiency"] is None


def test_zero_must_be_checked_after_the_test():
    assert "zero" in done([pt(4, 2850, 1600)], zero_after_raw=None)["points"][0]["reason"]
    assert "moved" in done([pt(4, 2850, 1600)], zero_after_raw=ZERO + 0.1 / SLOPE)["points"][0]["reason"]


def test_direction_of_rotation_does_not_matter():
    a = done([pt(4, 2850, 1600)])["points"][0]["efficiency"]
    assert done([pt(-4, 2850, 1600)])["points"][0]["efficiency"] == pytest.approx(a)


def test_brake_correction_recovers_hidden_friction():
    """true torque = seen + 0.12; input = 250 + 360 W per N·m of true torque."""
    def pin(t):
        return 250 + 360 * t
    pts = [pt(t - 0.12, 2850, pin(t)) for t in (4.0, 2.0, 1.0)]
    r = done(pts, nlc=pt(0.05, 2980, pin(0.17)), p_nlu_w=250)
    assert r["dyn_correction_nm"] == pytest.approx(0.12, abs=2e-3)
    assert r["points"][0]["p_out_w"] == pytest.approx(4.0 * 2 * math.pi * 2850 / 60, rel=2e-3)
    assert done(pts)["dyn_correction_nm"] is None and "LOW" in done(pts)["notes"][0]


def test_calibration_rules(tmp_path):
    assert cal().refusal_reason() is None
    assert "masses" in cal(((0, 0), (5, 200))).refusal_reason()
    bent = cal(); bent = L.TorqueCal.fit([dict(q, raw=q["raw"] + (100000 if k == 2 else 0)) for k, q in enumerate(bent.points)])
    assert "not straight" in bent.refusal_reason()
    c = cal(); c.dated = (datetime.now(KKTC_TZ) - timedelta(days=400)).isoformat()
    assert "days old" in c.refusal_reason()
    cal().save(tmp_path)
    assert L.TorqueCal.latest(tmp_path).slope_nm_per_count == pytest.approx(SLOPE)


def test_compare_needs_a_real_difference():
    a = done([pt(t, 2850, p) for t, p in ((4, 1600), (2, 900))])
    b = done([pt(t, 2850, p) for t, p in ((4, 1606), (2, 903))])
    c = done([pt(t, 2850, p) for t, p in ((4, 1800), (2, 1010))])
    assert L.compare(a, b, 3)["verdict"] == "NO CHANGE SEEN"
    assert L.compare(a, c, 3)["verdict"] == "CHANGED"
    assert L.compare(a, c, 6)["verdict"] == "INSUFFICIENT DATA"


def test_wire_line_and_raw_file(tmp_path):
    s = parse_line("T,1000,81234,16,81200,81260,42,990")
    assert isinstance(s, TorqueSample) and s.turns == 42
    assert math.isnan(parse_line("T,1000,nan,0,nan,nan,42,990").raw)
    for bad in ("T,1000,81234,0,81200,81260,42,990", "T,1000,nan,3,nan,nan,42,990", "T,1000,9e9,16,81200,81260,42,990",
                "T,-1,81234,16,81200,81260,42,990", "T,1000,81234,16,81200,81260,42", "T,1,x,1,1,1,1,1"):
        assert parse_line(bad) is None, bad
    with RawLogger(tmp_path) as log:
        log.write_torque(s, 5)
    f = next((tmp_path / "raw").glob("*_torque.csv")).read_text().splitlines()
    assert len(f) == 2 and f[1].endswith(",5,1000,81234.0,16,81200.0,81260.0,42,990")


def test_saved_result_is_plain_json(tmp_path):
    r = done([pt(4, 2850, 1600)])
    assert json.loads(L.save(r, tmp_path).read_text())["test_type"] == "loaded efficiency"
