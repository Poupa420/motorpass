"""D-252: one physical switch-off bracketed by two session-log stamps must count once."""
from datetime import datetime, timedelta

import numpy as np

from app.config import KKTC_TZ
from scripts.coastdown_report import analyse_motor


def test_same_switch_off_counted_once(tmp_path):
    t0 = datetime(2026, 12, 13, 17, 18, 0, tzinfo=KKTC_TZ)
    raw = tmp_path / "raw"
    raw.mkdir()
    slow = ["kktc_time,I_pzem,I_age_ms"] + [
        f"{(t0 + timedelta(seconds=k * 0.2)).isoformat()},{2.0 if k * 0.2 < 40 else 0.0},50" for k in range(300)]
    (raw / "20261213.csv").write_text("\n".join(slow) + "\n")
    rng = np.random.default_rng(0)
    vib = ["kktc_time,ax2,ay2,az2"]
    for k in range(6000):
        t = k * 0.01
        amp = 0.3 if t < 40 else 0.3 * np.exp(-(t - 40) / 0.5)
        vib.append(f"{(t0 + timedelta(seconds=t)).isoformat()},{amp * np.sin(2 * np.pi * 47 * t) + 0.001 * rng.standard_normal()},0,1")
    (raw / "20261213_vib.csv").write_text("\n".join(vib) + "\n")
    m = tmp_path / "data" / "13122026#9"
    m.mkdir(parents=True)
    st = (t0 + timedelta(seconds=45)).isoformat(timespec="seconds")
    (m / "session_log.txt").write_text(f"[{st}] x (operational stopped)\n[{st}] x (cycling completed)\n")
    r = analyse_motor(tmp_path, m)
    assert len(r["events"]) == 2
    assert r["events"][1]["refused_reason"].startswith("same switch-off")
    assert r["n_valid"] <= 1
