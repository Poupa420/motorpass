"""D-256: the operator's path, end to end, with a simulated machine (no hardware, no real motor)."""
import json
from collections import deque

import pytest

from app import loaded_test as L
from app.validator import TorqueSample

SLOPE, ZERO = 2.0e-6, 81234.0


class Rig:
    """time, load-cell rows and power rows of a made-up motor: P_in = 250 + 360 W per N·m."""
    def __init__(self):
        self.t, self.turns, self.on, self.torque = 100.0, 0.0, False, 0.0
        self.brake = False              # the drive turns the shaft
        self.tb, self.pb, self.shown = deque(maxlen=3000), deque(maxlen=3000), {}

    def run(self, seconds):
        for _ in range(int(seconds * 5)):
            self.t += 0.2
            if self.on:
                rpm = 2985 - 33 * self.torque
                self.turns += rpm / 300
                p = 250 + 360 * self.torque
                self.pb.append((self.t, dict(V=230.0, I=p / 230 / 0.95, P=p, PF=0.95, HZ=50.0)))
                back = (self.turns % 1) * 60 / rpm
            elif self.brake:
                self.turns += 2990 / 300
                back = (self.turns % 1) * 60 / 2990
            else:
                back = 1.0
            self.tb.append((self.t, TorqueSample(int(self.t * 1e6), ZERO + (self.torque if self.on else 0) / SLOPE, 16, 0, 0,
                                                 int(self.turns), int((self.t - back) * 1e6))))

    def energise(self): self.on = True
    def off(self): self.on = self.brake = False      # firmware D256: K3 drops both contactors


@pytest.fixture
def rig(qapp): return Rig()


@pytest.fixture(scope="module")
def qapp():
    from PyQt6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


def calibrate(rig, root):
    from app.ui.loaded_test_dialog import TorqueCalDialog
    d = TorqueCalDialog(root, rig.tb, lambda: rig.t)
    for m, a in ((0, 200), (2, 250), (5, 200), (5, 250)):
        d.mass.setValue(m); d.arm.setValue(a)
        rig.tb.clear()
        rig.on, rig.torque = True, L.dead_weight_nm(m, a)
        rig.run(4); d.take()
    rig.on = False
    d.save()
    assert d.saved, d.out.text()


def dialog(rig, root, tripped=lambda: False):
    from app.ui.loaded_test_dialog import LoadedTestDialog
    (root / "M1").mkdir(exist_ok=True)
    return LoadedTestDialog(root, root / "M1", 10.0, rig.tb, rig.pb, lambda: rig.t, rig.energise, rig.off, tripped,
                            lambda r, s: rig.shown.__setitem__(r, s))


def test_full_loaded_test_makes_a_result_and_a_report(rig, tmp_path):
    calibrate(rig, tmp_path)
    d = dialog(rig, tmp_path)
    rig.tb.clear(); rig.run(5)
    d.motor_on(); assert not rig.on                    # refused before the zero
    d.take_zero(); d.motor_on(); assert not rig.on     # refused: shaft not turning yet
    rig.brake = True; rig.run(4); d.motor_on(); assert rig.on
    for tq in (4.0, 3.0, 2.0, 1.0):
        rig.torque = tq; rig.run(45); d.record()
    d.tick(); assert "Nm" in rig.shown[1] and "rpm" in rig.shown[1]
    rig.torque = 0.05; rig.run(45); d.record_idle()
    d.finish(); assert d.saved is None                 # motor still on
    d.motor_off(); rig.run(5); d.has_nlu.setChecked(True); d.nlu.setValue(250); d.finish()   # 250 W = the made-up motor at zero torque
    r = json.loads(d.saved.read_text())
    eta = [p["efficiency"] for p in r["points"]]
    want = 4.0 * (2985 - 132) / 9.5493 / (250 + 1440)
    assert eta[0] == pytest.approx(want, rel=5e-3) and all(eta)
    assert d.saved.with_suffix(".pdf").stat().st_size > 5000
    d.reject()


def test_trip_and_closing_the_window_switch_off(rig, tmp_path):
    calibrate(rig, tmp_path)
    trip = [False]
    d = dialog(rig, tmp_path, lambda: trip[0])
    rig.tb.clear(); rig.run(5); d.take_zero(); rig.brake = True; rig.run(4); d.motor_on(); rig.torque = 3; rig.run(5)
    trip[0] = True; d.tick(); assert not d.running and "TRIP" in d.msg.text()
    trip[0] = False; d.motor_on(); assert rig.on
    d.reject(); assert not rig.on


def test_without_calibration_no_efficiency_is_shown(rig, tmp_path):
    d = dialog(rig, tmp_path)
    assert "No efficiency" in d.msg.text()
    rig.run(5); d.take_zero(); rig.brake = True; rig.run(4); d.motor_on(); rig.torque = 3; rig.run(45); d.record(); d.motor_off(); rig.run(5); d.finish()
    r = json.loads(d.saved.read_text())
    assert r["points"][0]["efficiency"] is None and "NO EFFICIENCY" in d.msg.text()
    d.reject()
