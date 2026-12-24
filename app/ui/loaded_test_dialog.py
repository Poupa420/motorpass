"""D-256: guided loaded test and torque calibration for the Rev F machine. Physics: app.loaded_test only (R6)."""
from __future__ import annotations

import statistics as st
from pathlib import Path
from typing import Callable, Optional

from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import (
    QCheckBox,
    QDialog,
    QDoubleSpinBox,
    QGridLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from .. import loaded_test as L
from ..meter_check import latest_check


def _spin(hi: float, dec: int, val: float, suffix: str) -> QDoubleSpinBox:
    s = QDoubleSpinBox()
    s.setRange(0, hi); s.setDecimals(dec); s.setValue(val); s.setSuffix(suffix)
    return s


def mean_raw(buf, now: float, seconds: float = 3.0) -> Optional[float]:
    r = [s.raw for t, s in buf if now - seconds <= t and s.raw == s.raw]
    return st.fmean(r) if len(r) >= 5 else None


class TorqueCalDialog(QDialog):
    """Motor off, calibration arm on, known masses in the holes."""

    def __init__(self, root: Path, torque_buf, clock: Callable[[], float], parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Torque calibration with masses")
        self.root, self.buf, self.clock = Path(root), torque_buf, clock
        self.points: list[dict] = []
        self.saved: Optional[Path] = None
        v = QVBoxLayout(self)
        v.addWidget(QLabel("<b>1.</b> Main isolator OFF. Bolt the calibration arm on the cradle ring, level it.<br>"
                           "<b>2.</b> Nothing hanging: press <b>Take reading</b> with mass 0.<br>"
                           "<b>3.</b> Hang a mass, wait 5 s, type mass and hole distance, press <b>Take reading</b>. "
                           "Repeat with at least 3 different loads, up and down.<br><b>4.</b> Press <b>Check and save</b>. Remove the arm."))
        self.mass, self.arm = _spin(20, 3, 0, " kg"), _spin(400, 1, 200, " mm")
        g = QGridLayout(); v.addLayout(g)
        g.addWidget(QLabel("Mass (as weighed or on its certificate)"), 0, 0); g.addWidget(self.mass, 0, 1)
        g.addWidget(QLabel("Hole distance from the shaft centre (measured)"), 1, 0); g.addWidget(self.arm, 1, 1)
        b = QPushButton("Take reading"); b.clicked.connect(self.take); v.addWidget(b)
        self.out = QLabel("No reading yet."); self.out.setWordWrap(True); v.addWidget(self.out)
        s = QPushButton("Check and save"); s.clicked.connect(self.save); v.addWidget(s)

    def take(self) -> None:
        r = mean_raw(self.buf, self.clock())
        if r is None:
            self.out.setText("No load-cell signal in the last 3 s. Check the HX711 plug and that the board runs firmware D256.")
            return
        self.points.append(dict(torque_nm=L.dead_weight_nm(self.mass.value(), self.arm.value()), raw=r,
                                mass_kg=self.mass.value(), arm_mm=self.arm.value()))
        self.out.setText("\n".join(f"{p['mass_kg']:.3f} kg at {p['arm_mm']:.1f} mm = {p['torque_nm']:.3f} N·m   →   {p['raw']:.0f}" for p in self.points))

    def save(self) -> None:
        c = L.TorqueCal.fit(self.points)
        why = c.refusal_reason()
        if why:
            self.out.setText(self.out.text() + f"\n\nNOT saved: {why}.")
            return
        self.saved = c.save(self.root)
        self.out.setText(self.out.text() + f"\n\nSaved. Worst point {c.residual_max_nm:.3f} N·m from the line.")


class LoadedTestDialog(QDialog):
    """The operator turns the load knob; the program records, checks and calculates."""

    def __init__(self, root: Path, motor_dir: Path, i_rated_a: float, torque_buf, power_buf, clock: Callable[[], float],
                 energise, de_energise, tripped: Callable[[], bool], show: Callable[[int, str], None] = lambda r, s: None, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Loaded test: motor efficiency")
        self.root, self.dir, self.i_n = Path(root), Path(motor_dir), i_rated_a
        self.tb, self.pb, self.clock, self._on, self._off, self._tripped, self._show = torque_buf, power_buf, clock, energise, de_energise, tripped, show
        self.cal = L.TorqueCal.latest(root)
        self.zero: Optional[float] = None
        self.points: list[L.LoadPoint] = []
        self.idle: Optional[L.LoadPoint] = None
        self.running, self.t_on = False, 0.0
        self.saved: Optional[Path] = None
        v = QVBoxLayout(self)
        bad = self.cal.refusal_reason() if self.cal else "no torque calibration yet: Calibration ▾ → Torque calibration"
        v.addWidget(QLabel("<b>1.</b> Motor bolted down, coupling aligned, hood closed, load knob fully left, BRAKE switch at 0. "
                           "Press <b>Zero</b> with everything standing still.<br>"
                           "<b>2.</b> On the machine: green START, then the BRAKE switch in the direction this motor turns. The brake brings the shaft up to speed.<br>"
                           "<b>3.</b> <b>Motor ON</b>. If the current jumps up, the direction is wrong: press STOP.<br>"
                           f"<b>4.</b> Turn the knob until the current is just under the nameplate ({i_rated_a:.2f} A). Wait until the motor "
                           "is warm (housing changes less than 1 °C in 30 min).<br>"
                           "<b>5.</b> <b>Record load point</b> (20 s). Then lower the load: about 100, 75, 50, 25 %.<br>"
                           "<b>6.</b> BRAKE switch at 0 (the motor now turns the brake alone): <b>Record idle point</b>. "
                           "Do not switch the brake on again while the shaft turns.<br><b>7.</b> <b>Motor OFF</b> (the brake drive drops out too), wait for standstill, <b>Zero again and finish</b>."))
        self.live = QLabel(); self.live.setStyleSheet("font-size: 20px; font-weight: bold;"); v.addWidget(self.live)
        self.b_zero, self.b_on, self.b_off = QPushButton("Zero"), QPushButton("Motor ON"), QPushButton("Motor OFF")
        self.b_rec, self.b_idle, self.b_end = QPushButton("Record load point"), QPushButton("Record idle point"), QPushButton("Zero again and finish")
        g = QGridLayout(); v.addLayout(g)
        for k, (b, fn) in enumerate(((self.b_zero, self.take_zero), (self.b_on, self.motor_on), (self.b_off, self.motor_off),
                                     (self.b_rec, self.record), (self.b_idle, self.record_idle), (self.b_end, self.finish))):
            b.setMinimumHeight(44); b.clicked.connect(fn); g.addWidget(b, k // 3, k % 3)
        self.has_nlu = QCheckBox("Uncoupled no-load power at this voltage (from the standard test):")
        self.nlu = _spin(2000, 1, 0, " W")
        g.addWidget(self.has_nlu, 2, 0, 1, 2); g.addWidget(self.nlu, 2, 2)
        self.table = QTableWidget(0, 7); self.table.setHorizontalHeaderLabels(["Point", "Input W", "A", "rpm", "Torque N·m", "Output W", "Efficiency"])
        v.addWidget(self.table)
        self.msg = QLabel(f"STOP: {bad}. No efficiency can be calculated." if bad else "Ready. Press Zero."); self.msg.setWordWrap(True); v.addWidget(self.msg)
        self.timer = QTimer(self); self.timer.timeout.connect(self.tick); self.timer.start(500)

    # ---- helpers
    def _win(self, buf, s: float) -> list:
        now = self.clock()
        return [q for q in buf if q[0] >= now - s]

    def _reading(self, label: str) -> L.LoadPoint:
        since = min(L.WINDOW_S, self.clock() - self.t_on)
        return L.reading(label, self._win(self.tb, since), [d for _, d in self._win(self.pb, since)], self.cal, self.zero,
                         [q for q in self.tb if q[0] >= self.t_on])

    def tick(self) -> None:
        if self.running and self._tripped():
            self.running = False
            self.msg.setText("SAFETY TRIP: the motor was switched off. Turn the load knob fully left. Points already recorded are kept.")
        r = mean_raw(self.tb, self.clock(), 1.0)
        t = abs(self.cal.slope_nm_per_count * (r - self.zero)) if self.cal and r is not None and self.zero is not None else None
        w = self._win(self.tb, 3.0)
        n = L.speed_rpm(w[0][1], w[-1][1]) if len(w) > 1 else None
        p = self._win(self.pb, 1.0)
        q = p[-1][1] if p else None
        def f(x, u, d=0):
            return f"{x:.{d}f} {u}" if x is not None and x == x else f"-- {u}"
        self.live.setText("     ".join((f(q and q["P"], "W in"), f(q and q["I"], "A", 2), f(t, "N·m", 2), f(n, "rpm"))))
        self._show(0, f"{f(q and q['P'], 'W')}  {f(q and q['I'], 'A', 2)}")
        self._show(1, f"{f(t, 'Nm', 2)}  {f(n, 'rpm')}")

    # ---- buttons
    def take_zero(self) -> None:
        if self.running:
            self.msg.setText("Switch the motor off first."); return
        w = self._win(self.tb, 3.0)
        if len(w) > 1 and w[-1][1].turns != w[0][1].turns:
            self.msg.setText("The shaft is still turning. Wait for standstill."); return
        self.zero = mean_raw(self.tb, self.clock())
        self.msg.setText("Zero taken. Now START and the BRAKE switch on the machine." if self.zero is not None else "No load-cell signal: check the HX711 plug.")

    def motor_on(self) -> None:
        if self.zero is None:
            self.msg.setText("Press Zero first."); return
        w = self._win(self.tb, 3.0)
        n = L.speed_rpm(w[0][1], w[-1][1]) if len(w) > 1 else None
        if n is None or n < 1000:
            self.msg.setText("The brake is not turning the shaft yet. START and BRAKE switch first: this drive cannot catch a motor that is already running."); return
        if self._on() is False:
            self.msg.setText("The motor was not switched on: the interlock refused. Look at the main window."); return
        self.running, self.t_on = True, self.clock()
        self.msg.setText("Motor running. Load it with the knob. Watch the current.")

    def motor_off(self) -> None:
        self._off(); self.running = False
        self.msg.setText("Motor off. Wait for standstill, then press 'Zero again and finish'.")

    def _take(self, label: str) -> Optional[L.LoadPoint]:
        if not self.running:
            self.msg.setText("The motor is not running."); return None
        if self.clock() - self.t_on < L.WINDOW_S + 5:
            self.msg.setText(f"Wait: the motor must run at least {L.WINDOW_S + 5:.0f} s first."); return None
        p = self._reading(label)
        self.msg.setText(f"{label}: recorded." if not p.reason else f"{label}: recorded, but {p.reason}. Repeat it if this can be put right.")
        return p

    def record(self) -> None:
        p = self._take(f"load {len(self.points) + 1}")
        if p:
            self.points.append(p); self._fill([vars(q) for q in self.points])

    def record_idle(self) -> None:
        self.idle = self._take("idle") or self.idle

    def _fill(self, rows: list[dict]) -> None:
        self.table.setRowCount(len(rows))
        for r, p in enumerate(rows):
            e = p["efficiency"]
            cells = [p["label"], p["p_in_w"], p["i"], p["rpm"], p["torque_nm"], p["p_out_w"], None]
            txt = [str(c) if isinstance(c, str) else "not measured" if c is None else f"{c:.2f}" if abs(c) < 100 else f"{c:.0f}" for c in cells]
            txt[6] = f"{100 * e:.1f} ± {200 * p['u_efficiency']:.1f} %" if e is not None else "after the end zero" if not self.saved and not p["reason"] else "NOT AVAILABLE"
            for c, s in enumerate(txt):
                it = QTableWidgetItem(s); it.setToolTip(p["reason"] or ""); self.table.setItem(r, c, it)

    def finish(self) -> None:
        if self.running:
            self.msg.setText("Switch the motor off first."); return
        if not self.points:
            self.msg.setText("No load point was recorded."); return
        w = self._win(self.tb, 3.0)
        if len(w) > 1 and w[-1][1].turns != w[0][1].turns:
            self.msg.setText("The shaft is still turning. Wait for standstill."); return
        chk = latest_check(self.root)
        res = L.finish(self.points, nlc=self.idle, p_nlu_w=self.nlu.value() if self.has_nlu.isChecked() else None,
                       dphi_rad=(chk or {}).get("dphi_max_rad"), zero_raw=self.zero, zero_after_raw=mean_raw(self.tb, self.clock()), cal=self.cal)
        self.saved = L.save(res, self.dir)
        self._fill(res["points"])
        best = max((p for p in res["points"] if p["efficiency"] is not None), key=lambda p: p["torque_nm"], default=None)
        pdf = ""
        try:
            from tpqi_reports.loaded import build
            pdf = f"\nReport: {build(self.saved)}"
        except Exception as e:  # noqa: BLE001 — the measurement is already saved; say so instead of losing the dialog
            pdf = f"\nThe result is saved, but the PDF could not be made ({e})."
        self.msg.setText((f"Efficiency at the highest load: {100 * best['efficiency']:.1f} % ± {200 * best['u_efficiency']:.1f} points." if best else
                          f"NO EFFICIENCY: {res['points'][0]['reason']}.") + pdf)

    def reject(self) -> None:           # window closed or Esc: never leave a motor on
        if self.running:
            self.motor_off()
        self.timer.stop()
        super().reject()
