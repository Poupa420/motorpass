"""D-252: re-derive installation verdicts (channel-disagreement → INCONCLUSIVE) and diagnostics
(evidence labels) from the STORED measured ratios. Nothing is re-measured; raw CSVs are not read.
Every overwritten file is first copied to <name>.pre_d252.json (R7).

    QT_QPA_PLATFORM=offscreen "$PY" scripts/recompute_d252.py <motor_dir> [...]
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from refresh_derived_d197 import refresh  # noqa: E402

from app.installation_test import InstallationRun, compute_installation  # noqa: E402
from app.storage import MotorFolder, MotorId  # noqa: E402

TOUCHED = ("installation_test.json", "tpqi.json", "diagnostics.json", "summary.json", "tpqi_v2.json")


def recompute(motor_dir: Path) -> dict:
    from datetime import datetime, timedelta, timezone
    stamp = datetime.now(timezone(timedelta(hours=3))).strftime("%Y%m%d_%H%M%S")
    for n in TOUCHED:
        p, b = motor_dir / n, motor_dir / n.replace(".json", ".pre_d252.json")
        if p.exists():   # first run keeps .pre_d252; later runs keep a stamped copy (R7)
            shutil.copy2(p, b if not b.exists() else motor_dir / n.replace(".json", f".pre_d252_{stamp}.json"))
    mf = MotorFolder(motor_dir.parents[1], MotorId.parse(motor_dir.name))
    ins_p = motor_dir / "installation_test.json"
    before = None
    if ins_p.exists():
        ins = json.loads(ins_p.read_text())
        before = ins.get("verdict")
        res = compute_installation(InstallationRun(**ins["anchored"]), InstallationRun(**ins["unanchored"]))
        keep = {k: v for k, v in ins.items() if k not in res.as_dict()}   # e.g. sound_source (D-250)
        mf.write_json("installation_test.json", {**res.as_dict(), **keep, "dated": ins.get("dated", res.dated)},
                      allow_overwrite=True)
    out = refresh(motor_dir)
    mf.log("D-252: installation verdict re-derived (disagreeing channels → INCONCLUSIVE); diagnostics carry "
           "evidence labels; previous copies *.pre_d252.json")
    ins = json.loads(ins_p.read_text()) if ins_p.exists() else {}
    return {**out, "installation": f"{before} → {ins.get('verdict')} ({ins.get('basis')})"}


if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication(sys.argv)
    for arg in sys.argv[1:]:
        print(Path(arg).name, json.dumps(recompute(Path(arg)), ensure_ascii=False))
