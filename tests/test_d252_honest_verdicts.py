"""D-252 regression tests: no verdict stronger than its evidence.

- installation: channels in different bands → INCONCLUSIVE (13122026#2: vib 0.90, sound 3.16)
- diagnostics: every hypothesis carries an evidence label; exclusions → CONTRADICTED
- UNKNOWN-RATING mode: rank kept only if identical under every candidate kW
"""
from app.diagnostics import _FAULT_LIBRARY, DiagnosticPrimitives, score_hypothesis
from app.installation_test import InstallationRun, compute_installation
from app.loss_budget import rating_scenarios


def _run(cond, vib, mic):
    return InstallationRun(cond, vib, mic, 33.0, 2900, 30.0)


def test_disagreeing_channels_are_inconclusive():
    # 13122026#2 recorded values: vibration 15.36 → 13.81 mm/s, phone AVG 79.0 → 89.0 dB
    r = compute_installation(_run("anchored", 15.36, 10 ** (79.0 / 20)),
                             _run("unanchored", 13.81, 10 ** (89.0 / 20)))
    assert r.verdict == "INCONCLUSIVE"
    assert "disagree" in r.basis
    assert r.vib_ratio == 0.899 and r.sound_ratio == 3.162      # both ratios kept


def test_agreeing_channels_keep_the_band():
    r = compute_installation(_run("anchored", 2.0, 100.0), _run("unanchored", 2.2, 110.0))
    assert r.verdict == "STABLE" and r.basis == "vibration and sound agree"


def test_sound_only_is_labelled_indicative():
    r = compute_installation(_run("anchored", None, 10 ** (72.1 / 20)),
                             _run("unanchored", None, 10 ** (73.5 / 20)))
    assert r.verdict == "INDICATIVE STABLE" and r.basis.startswith("sound only (INDICATIVE")


def _sig(fid):
    return next(s for s in _FAULT_LIBRARY if s.fault_id == fid)


def test_exclusion_marks_hypothesis_contradicted():
    # 13122026#3 pattern: vib ratio up + notchy hand-spin, but bearing sound silent, no radial play
    p = DiagnosticPrimitives(vib_ratio=1.306, hand_spin="grinding",
                             bearing_sound="quiet", radial_play="no")
    h = score_hypothesis(_sig("worn_bearings"), p)
    assert h.exclusions_applied and h.evidence.startswith("CONTRADICTED")


def test_single_symptom_is_single_signal():
    # 13122026#4 pattern: only the cycling drift fires broken_rotor_bar
    h = score_hypothesis(_sig("broken_rotor_bar"), DiagnosticPrimitives(cycling_drift_max_pct=14.19))
    assert len(h.matched_symptoms) == 1 and h.evidence.startswith("SINGLE-SIGNAL")
    assert h.confidence <= 40.0


def test_rating_robust_when_rank_identical():
    rows = [("A", 1.5, 383.6), ("B", 0.74, 214.3), ("C", 1.1, 394.02), ("X", 1.1, 622.2)]
    allr = rating_scenarios(rows, {"X": [1.1, 1.5]})
    r = allr["X"]
    assert r["position_robust"] is True and r["excess_range_w"] == [228.2, 238.6]
    # review finding 3: the peers' rankings depend on X's rating too → reported, not silently kept
    assert set(allr) == {"X", "A", "C"} and not allr["A"]["uncertain_rating"]
    assert r["scenarios"]["1.1"]["excess_over_class_best_w"] == 228.2
    assert r["scenarios"]["1.5"]["excess_over_class_best_w"] == 238.6


def test_rating_withheld_when_rank_changes():
    rows = [("A", 1.5, 700.0), ("C", 1.1, 394.0), ("X", 1.1, 622.2)]
    r = rating_scenarios(rows, {"X": [1.1, 1.5]})["X"]
    assert r["position_robust"] is False        # last of 2 at 1.1, best of 2 at 1.5
    assert "withheld" in r["summary"]


def test_no_symptom_is_not_called_single_signal():
    h = score_hypothesis(_sig("broken_rotor_bar"), DiagnosticPrimitives())
    assert not h.matched_symptoms and h.evidence.startswith("NO SIGNAL")


def test_sweep_points_after_min_current_warning_are_not_fitted():
    from app.noload_sweep import SweepPoint, separate
    pts = [SweepPoint(v, i, p, 30.0) for v, i, p in ((230, 3.6, 394), (200, 3.0, 330), (160, 2.5, 290),
                                                       (130, 2.3, 265), (100, 2.2, 240))]
    flagged = pts[:3] + [SweepPoint(130, 2.3, 265, 30.0, True), SweepPoint(100, 2.2, 240, 30.0, True)]
    sep = separate(flagged, r_cold_ohm=2.0, r_cold_temp_c=20.0, v_rated=230.0, insulation_class="F")
    assert any("minimum-current warning excluded" in n for n in sep.notes)


def test_probe_day_is_acquisition_day_not_motor_id(tmp_path):
    """Review finding 6: a motor registered 12 Dec but tested on 13 Dec uses the 13 Dec placement;
    the day comes from the session-log run stamps (content), not from file dates."""
    from app.thermal_probes import acquisition_day, swapped
    d = tmp_path / "12122026#3"
    d.mkdir()
    (d / "session_log.txt").write_text(
        "[2026-12-12T18:00:00+03:00] Session opened\n"
        "[2026-12-13T17:18:55+03:00] Operational run stopped (operational stopped)\n"
        "[2026-12-20T06:14:31+03:00] D-252: recompute (not a run stamp)\n")
    day = acquisition_day(d, fallback=d.name)
    assert str(day) == "2026-12-13" and swapped(day)
    assert str(acquisition_day(tmp_path / "none", fallback="12122026#3")) == "2026-12-12"
