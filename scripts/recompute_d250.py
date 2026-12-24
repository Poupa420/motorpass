"""D-250: re-derive the 13 Dec 2026 motors after the operator's corrections.
  * heating_*.json from the raw CSVs with the probe swap applied (app/thermal_probes.py)
  * installation_test.json sound ratio from the phone AVERAGE dB (sound_phone_db.json)
  * tpqi / diagnostics / tpqi_v2 / summary through the app's own resume path (refresh_derived_d197)
Every overwritten file is first copied to <name>.pre_d250.json (R7); raw CSVs are never touched.

    QT_QPA_PLATFORM=offscreen "$PY" scripts/recompute_d250.py <motor_dir> [...]
"""
from __future__ import annotations

import json
import shutil
import sys
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from refresh_derived_d197 import refresh  # noqa: E402

from app.calibration import CalibrationStore  # noqa: E402
from app.corrections import CtCalibration  # noqa: E402
from app.installation_test import (  # noqa: E402
    InstallationRun,
    compute_installation,
    db_spl_to_pressure,
)
from app.main import _capture_rows  # noqa: E402
from app.storage import MotorFolder, MotorId, Nameplate  # noqa: E402
from app.ui.test_screen import TestScreen  # noqa: E402

TOUCHED = ("heating_noload.json", "heating_operational.json", "installation_test.json", "tpqi.json",
           "diagnostics.json", "summary.json", "tpqi_v2.json")


def recompute(motor_dir: Path) -> dict:
    for n in TOUCHED:
        p, b = motor_dir / n, motor_dir / n.replace(".json", ".pre_d250.json")
        if p.exists() and not b.exists():
            shutil.copy2(p, b)
    base = motor_dir.parents[1]
    mf = MotorFolder(base, MotorId.parse(motor_dir.name))
    np_ = Nameplate.from_dict(json.loads((motor_dir / "nameplate.json").read_text()))
    s = TestScreen(mf, np_, CalibrationStore(base).latest_ct() or CtCalibration(), resuming=True)
    for kind, csv_name in (("noload", "raw_noload.csv"), ("operational", "raw_operational.csv")):
        if (motor_dir / csv_name).exists():
            s._write_heating_report_from_rows(kind, _capture_rows(motor_dir / csv_name))
    snd, ins_p = motor_dir / "sound_phone_db.json", motor_dir / "installation_test.json"
    if snd.exists() and ins_p.exists():
        ph, ins = json.loads(snd.read_text()), json.loads(ins_p.read_text())
        a = replace(InstallationRun(**ins["anchored"]), mic_level_adc=db_spl_to_pressure(ph["bolted"]["avg_db"]))
        u = replace(InstallationRun(**ins["unanchored"]), mic_level_adc=db_spl_to_pressure(ph["unbolted"]["avg_db"]))
        res = compute_installation(a, u).as_dict()
        res["sound_source"] = (f"phone AVG dB {ph['bolted']['avg_db']} bolted / {ph['unbolted']['avg_db']} unbolted "
                               "(D-250; the app entry was the MAX — kept in installation_test.pre_d250.json)")
        mf.write_json("installation_test.json", res, allow_overwrite=True)
    out = refresh(motor_dir)
    mf.log("D-250: probe swap applied to heating reports; installation sound ratio from phone AVG dB; "
           "derived files refreshed (previous copies: *.pre_d250.json)")
    ins = json.loads(ins_p.read_text()) if ins_p.exists() else {}
    return {**out, "installation": (ins.get("sound_ratio"), ins.get("verdict"))}


if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication, QInputDialog, QMessageBox
    app = QApplication.instance() or QApplication(sys.argv)
    QMessageBox.information = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Ok)  # type: ignore[method-assign]
    QMessageBox.warning = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Ok)  # type: ignore[method-assign]
    QMessageBox.question = staticmethod(lambda *a, **k: QMessageBox.StandardButton.No)  # type: ignore[method-assign]
    QInputDialog.getText = staticmethod(lambda *a, **k: ("", False))  # type: ignore[method-assign]
    QInputDialog.getItem = staticmethod(lambda *a, **k: ("unknown", False))  # type: ignore[method-assign]
    for arg in sys.argv[1:]:
        print(Path(arg).name, json.dumps(recompute(Path(arg)), ensure_ascii=False))
