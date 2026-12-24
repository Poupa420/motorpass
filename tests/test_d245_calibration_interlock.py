"""D-245: the CT-calibration dialog must be able to energise its resistive load when the calibration is refused;
motor runs stay refused."""
import logging

from app.relay_control import RelayBus


class _Ser:
    is_open = True

    def __init__(self):
        self.out = []

    def write(self, b):
        self.out.append(b)

    def flush(self):
        pass


def _bus(latched=False):
    def interlock(calibrating=False):
        if latched:
            return "SAFETY TRIP latched"
        return None if calibrating else "CT calibration refused (50 days old)"
    b = RelayBus.__new__(RelayBus)
    b.__dict__.update(interlock=interlock, refused_reason=None, motor_on=False, energised_at=None,
                      off_pending=False, on_off_pending_change=None, _log=logging.getLogger("t"))
    ser = _Ser()
    b.backend = type('B', (), {'_ser': ser})()
    return b, ser


def test_motor_run_refused_but_calibration_allowed():
    b, ser = _bus()
    assert b.motor_energise() is False and not ser.out
    assert b.motor_energise(calibrating=True) is True


def test_latched_trip_refuses_even_calibration():
    b, _ = _bus(latched=True)
    assert b.motor_energise(calibrating=True) is False
