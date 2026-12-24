# PLAN: Motor identity cards + automated engineering reports (2 December 2026)

**Status: PLAN ONLY, awaiting approval.** Nothing has been installed, built or changed.

**Inputs:**
- the owner's mission file;
- the code on master `11129c0` and branch `audit-2026-12-02`;
- `~/Desktop/TPQI_Data`, read-only;
- the 2 Dec audit (`FINAL_VERIFICATION_AND_DESIGN/`).

**Scope decisions:**
- The Virtual Sensor Laboratory is cancelled: no simulated sensors.
- Withdrawn items stay withdrawn:
  - "strict lower bound on running waste";
  - energy and TL figures;
  - efficiency of any kind;
  - "mm/s" velocity;
  - the TPQI v1 score as a verdict;
  - coast-down ranking.
- No before/after rewind experiment is proposed.

---

## 1. Existing project and dataset inventory

### 1.1 Datasets

The catalogue is already built: `FINAL_VERIFICATION_AND_DESIGN/03_RAW_DATA_AND_SENSOR_RELATIONSHIPS/DATA_CATALOGUE.csv`, 59 rows.

| Generation | Files | Rows | Channels that work | Sampling | Problems | Comparable? |
|---|---|---|---|---|---|---|
| **Old, Jul–Sep 2026** (Mega-read PZEM) | 16 slow streams; 17 vibration streams; 10 motor-run CSVs in 5 archived motor folders (2 with usable runs: `24072026#1` GAMAK 1.5 kW, `23082026#2` 2.2 kW) | 343 k slow, 5.15 M vibration, 217 k run rows | V, PF, 3 thermocouples, vibration | 5 Hz rows, but **current refreshed only every ~3 s**; vibration ~100 Hz | RPM ≤ 0.8 % non-zero (dead sensor). SOUND, FLOW and INA unused. I and P used the **refused** calibration of a burned-out meter. Vibration before 29 Aug aliased. | **PF and temperature trends only.** I, P and vibration levels are not comparable with the new data. |
| **New, 24 Oct 2026** (PC-read PZEM, firmware D181) | Slow stream (5 Hz, 71 k rows); PZEM frames (5 Hz, 51 k); vibration (98.6–99.0 Hz in a run, 1.09 M rows); ambient JSON; 3 motor folders × 4 run CSVs + about 25 JSONs each | — | V, I, P, PF, Hz with **frame ages**; T_fan, T_shaft, T_cable; ax/ay/az | PZEM 5 frames/s; temperature 5 Hz; vibration ~99 Hz in **bursts of ~10 samples sharing one timestamp** | 1 garbage PZEM frame (range-rejected); a 2-frame 481 °C thermocouple glitch; the first ~2 s of each run carry stale frames; MPU dropouts outside the analysed windows; motor #1 used two calibrations on the same day | Reference set. All three streams share the PC clock, so they can be synchronised at ≥ 1 s resolution. |
| **New, unused before the audit** | Motor #1: variac steps 14:50–14:53 (178 / 196 / 220 / 229 V) and 5 runs at 235.6 V (14:40–14:48) | — | All | Same | Recorded during CT calibration | Same motor, same meter |
| **Workshop records** | `nameplate.json`, `inspection.json` (24 items), `expert_grade.json`, `raw_resistance.json`, `pi_test.json`, capacitor values | — | — | — | **Topology inconsistent** for #2 and #3; #2's capacitor label is 50 vs 40 µF | Usable as identity and context, with conflicts flagged |

### 1.2 Code that already exists and will be reused, not rebuilt

| Need | Existing code |
|---|---|
| Per-motor folders, no-overwrite writes | `app/storage.py` (`MotorFolder`, `MotorId`, `_refuse_overwrite`) |
| Session ID | `DDMMYYYY#N`: a **test-session** ID. It is **not unique across workshops** (every workshop would have `24102026#1`). |
| Linking sessions | `app/field_ops.py` (`link_motor`, `links`, `retest_of.json`, purposes retest / twin / …) |
| Data quality | `app/data_integrity.py` (gaps, stale runs, field freshness) |
| Calibration and correction | `app/corrections.py` (refuses foreign calibrations) |
| Physics (one owner each) | `power_analysis.r_hot`, `noload_sweep.fit_sweep` / `separate`, `vibration_metrics.compute_metrics`, `thermal_dynamics.fit_probe` |
| Independent analysis, figures S1–S6 | `FINAL_VERIFICATION_AND_DESIGN/tools/*.py` (`independent_verify`, `sensor_study`, `em_band_analysis`, `modulation_analysis`, `slip_crosscheck`) |
| Report rendering | `tools/md_render.py` (Markdown → HTML, standard library only) + headless Chromium → PDF; `scripts/final_figures.py`; `scripts/validation_bundle.py` |
| Integrity | SHA-256 manifests (`MANIFEST.json`, `SHA256SUMS`) |

---

## 2. Recommended identity-card architecture

**Principle:** separate **identity** (permanent, never recomputed) from **condition** (measured and time-stamped, may change). The physical motor carries only its identity. History travels in a file.

```
  QR sticker (identity only)  ──►  motor ID  ──►  local card store (folder of JSON cards = truth)
                                                       │                 ▲
                                    SQLite index (cache, rebuildable)     │ import / export (.tpqi.json or .tpqi.zip)
                                                       │                 │  via USB / any file copy
  Test session (existing app) ──► session record ──► fingerprint + comparison ──► append to card ──► report PDF
```

1. **Permanent motor ID.** Generated offline, globally unique, never encodes the workshop or the date.
   - Format: `TPQI-XXXXX-XXXXX-C`. Ten characters of **Crockford base-32** from 50 random bits (`secrets`), plus one check character (ISO 7064 mod 37,2).
   - Base-32 has no I/L/O/U, so it is safe to type by hand. The check character catches typing errors.
   - A random collision is negligible (2⁻⁵⁰ per pair).
   - Existing `DDMMYYYY#N` folders become **session IDs** under a motor ID.
2. **Source of truth = card files.** One `<MOTOR_ID>.tpqi.json` per motor in a `cards/` folder. **SQLite** (standard library) is only an index and cache, rebuildable by scanning `cards/`, so no single computer is essential.
3. **Append-only history.** Sessions are added, never edited. Corrections are new records that point at the one they correct.
4. **Integrity:**
   - each session record holds the SHA-256 of its own canonical JSON **and** of the previous record (a hash chain);
   - the card holds a SHA-256 of its body;
   - this is **tamper-evident**, not tamper-proof;
   - optional: an **Ed25519 workshop signature** per session, using `cryptography` 50.0.1, which is **already installed**. Each workshop keeps its own key and publishes its public key on the card.
5. **Offline:** no server, account or internet. Transfer by USB stick, a shared folder, e-mail or a messaging app; any file copy works.

---

## 3. Example JSON identity card

Illustrative values; motor #3's real nameplate values are used where they exist.

```json
{
  "schema": "tpqi-motor-card",
  "schema_version": "1.0.0",
  "card_revision": 3,
  "motor_id": "TPQI-7K3M9-QX2HD-8",
  "identity": {
    "registered": "2026-10-24T19:10:50+03:00",
    "registered_by_workshop": "PARTNER-WORKSHOP-KKTC",
    "manufacturer": "KAILSEN", "model": null, "serial": null,
    "nameplate": {"p_rated_kw": 0.74, "v_rated_v": 230, "i_rated_a": 4.6, "speed_rpm": 2800, "f_hz": 50,
                   "insulation_class": "F", "run_cap_uf": 20, "duty": "44"},
    "configuration": {"phases": 1, "poles": 2, "topology": null,
                       "topology_note": "recorded 'cap_start' but a run capacitor was measured: UNVERIFIED (D-230)"},
    "frame_feet": "three-legged (expert note)",
    "verified_fields": ["manufacturer", "nameplate.p_rated_kw", "nameplate.i_rated_a"],
    "missing": {"serial": "not on nameplate", "model": "not recorded"}
  },
  "baseline": {
    "status": "PROVISIONAL (1 session, within-session repeats only)",
    "session_ref": "S-24102026#3@PARTNER-WORKSHOP-KKTC",
    "conditions": {"coupling": "uncoupled", "mains_v_median": 226.1, "station": "bench-2026-10 (pre-station)",
                    "mounting": "bolted", "vib_position": "DE-V", "ambient_c": 29.5, "calibration": "ct_20261024_155437"},
    "features": {
      "p_in_w":            {"value": 223.0, "u": 4.2,  "unit": "W",   "method": "median of steady frames, uncoupled"},
      "i_over_in":         {"value": 0.42,  "u": 0.01, "unit": "1"},
      "pf":                {"value": 0.52,  "u": 0.01, "unit": "1",   "note": "meter PF accuracy ±1 %"},
      "r20_ohm":           {"value": 4.99,  "u": 0.10, "unit": "ohm", "method": "two-wire, corrected to 20 °C"},
      "ir_1min_mohm":      {"value": 363,   "unit": "MΩ", "test_v": 1000},
      "run_cap_uf":        {"value": 13.7,  "unit": "µF", "method": "multimeter, out of circuit"},
      "vib_rms_mg":        {"value": 53,    "u": 3,    "unit": "mg",  "note": "acceleration, NOT velocity"},
      "vib_em_share":      {"value": 0.43,  "unit": "1",  "note": "folded 100 Hz band / total"},
      "i_mod_period_s":    {"value": 2.65,  "unit": "s",  "status": "EXPLORATORY"},
      "sat_exponent":      {"value": null,  "reason": "no variac steps recorded for this motor"},
      "t_cable_rise_240s_k":{"value": 9.5,  "unit": "K",  "note": "housing, not winding; run ≪ τ"}
    },
    "sources": [{"file": "data/24102026#3/raw_operational.csv", "sha256": "…"}]
  },
  "sessions": [
    {"session_id": "S-24102026#3@PARTNER-WORKSHOP-KKTC", "uuid": "…", "date": "2026-10-24", "workshop": "PARTNER-WORKSHOP-KKTC",
     "purpose": "post-rewind acceptance", "quality": {"grade": "B", "issues": ["single cold-R reading"]},
     "features": {"…": "same keys as baseline"}, "comparison": null,
     "notes": [{"type": "maintenance", "text": "rewound here", "source": "inspection.json"}],
     "prev_hash": null, "hash": "sha256:…", "signature": null}
  ],
  "body_sha256": "…"
}
```

**Rules:**
- Every measured feature carries a value, its uncertainty, unit, method and source.
- A missing value is `null` with a reason, never 0 (R3).
- Unknown fields from a newer schema are **preserved on re-export**.

---

## 4. QR workflow and file-transfer workflow

**What goes in the QR code:** identity only, plus a tiny profile so a phone shows something useful.

- Content: `TPQI1:TPQI-7K3M9-QX2HD-8;KAILSEN;0.74kW;230V;2800rpm` (≈ 55 characters).
- At **error-correction level H** (30 % damage tolerance) this fits QR version 4.
- **History never goes in the QR code.** Capacity is the wrong place for it, and it changes.
- The ID is also printed in large text under the code, so it can be typed.

**Sticker (zero cost):**
- Print on paper with the existing printer and seal it with clear packing tape.
- Place it on the **terminal-box lid or a foot**, never on the stator or winding: burnout ovens and varnish bake destroy labels.
- Zero-cost permanent backup: **stamp the ID** into the foot or terminal box with a hand letter punch, if the workshop has one, or engrave it.

**Workshop workflow:**
1. **Identify.** Scan with the laptop webcam (`/dev/video0` exists) or with any phone camera app, which displays the text. If the sticker is unreadable, type the ID; the check character catches typing errors.
2. **Find.** Look up the ID in the local index.
   - **Found** → open the card.
   - **Not found** → import the owner's file (USB). If there is no file either, register the motor as **new** with a new ID.
   - **Never** guess an identity from measurements.
3. **Test.** Run the existing procedure. It creates the usual `DDMMYYYY#N` session folder, linked to the motor ID.
4. **Fingerprint.** Compute the feature set (§5) from the session, with quality flags.
5. **Compare.** Compare against the motor's own baseline (§5.4).
6. **Export.**
   - Write `<ID>.tpqi.json` (card_revision + 1) for the owner.
   - Optionally write `<ID>_<date>.tpqi.zip`: the card, per-session summary CSVs, selected raw run CSVs, `SHA256SUMS.txt`, and the PDF report.
   - Copy to the owner's USB stick.

**Edge cases:**

| Case | Rule |
|---|---|
| Duplicate ID on import (same ID, different card content) | Merge sessions by `uuid` (union). Different `identity` blocks (nameplate or serial disagree) → **CONFLICT**: both kept and the technician decides. Never auto-merge. |
| Same physical motor, two IDs (sticker lost and re-registered) | An `alias_of` record links the IDs. Neither card is deleted. |
| Older or newer schema | Same major version: read, keep unknown fields. Higher major: read-only, with a warning. Upgrades are explicit migration functions with tests. |
| Incomplete history | Allowed. The baseline is labelled PROVISIONAL until ≥ 3 sessions under comparable conditions. Gaps are shown, not interpolated. |
| Integrity | A hash mismatch on import → the card is shown as **MODIFIED OUTSIDE A TPQI STATION** (still importable). An unsigned session is marked unsigned. |
| Backups | Every import or export first copies the previous card to `cards/.history/<ID>/rev<N>.json`. The index rebuilds from `cards/`. A USB backup of `cards/` plus `TPQI_Data/` is the full recovery set. |

---

## 5. Fingerprint feature-selection plan

### 5.1 Two systems

| System | Purpose | Basis | With our data |
|---|---|---|---|
| **Identity recognition** | Which motor is this? | **QR/ID + nameplate + serial + physical marks.** Measured features only **check consistency**: "is this plausibly the same motor?" | Our 3 motors differ trivially (rating, poles, capacitor). **We cannot claim recognition from measurements**: n = 3, one session each. |
| **Condition tracking** | Has this motor changed relative to itself? | Measured features against the motor's **own** baseline, under comparable conditions | Provisional baselines are possible for #1–#3. True change detection needs ≥ 2 sessions per motor. |

### 5.2 Candidate features, checked against the existing data

| Feature | Sensor | Supported by our data? | Repeatability evidence | Condition sensitivity / confounder | Use |
|---|---|---|---|---|---|
| P_in (uncoupled) | PZEM | Yes | Within-session CV 0.7–3 % (6.3 W/kW pooled) | Mains voltage (∝ V^≈2–5), winding temperature, meter calibration | **Core** |
| I_NL / I_N | PZEM | Yes | CV < 1 % | Strongly voltage-dependent (#1: V^4.9) | **Core**, voltage-normalised |
| PF | PZEM | Yes (±1 %, 0.01 steps) | Stable within run | Voltage (saturation) | **Core** |
| Saturation exponent d ln I / d ln V | PZEM + variac | Only #1 (4 steps) | Confirmed by 5 independent runs (1.5 %) | Core and turns condition: a genuinely useful **condition** feature | **Core**, once variac steps are routine |
| R₂₀ (cold) | Multimeter | Yes (two-wire, 0.1 Ω) | One reading per motor | Lead and contact resistance | **Core** (identity consistency + condition) |
| IR 1 min | Megger | Yes (#1 and #2 over range) | One reading | Temperature and humidity | **Core** (pass/fail + trend) |
| Run-capacitor µF | Multimeter | Yes | One reading | Ageing (a real condition signal) | **Core** |
| Vibration RMS (mg), bolted | MPU | Yes | Within-run CV 6–11 % | **Mounting, station, position, orientation**; 43–79 % magnetic | Condition only when station, position and mounting are identical |
| Magnetic-band share | MPU | Yes | — (1 run each) | Mounting stiffness | Supporting |
| Folded 1× line / current-modulation period (slip) | MPU + PZEM | #1 and #3 only | 10 runs on #1 (5.7 s, stable) | Load, voltage, temperature | **EXPLORATORY**, report only |
| Crest factor, kurtosis | MPU | Computable | Not assessed | At ~99 Hz they cannot see bearing impacts | Reject as condition features (keep as data-quality checks for spikes) |
| Housing rise in 240 s | 3× K-type | Yes | — | Start temperature, ambient, probe contact, run length ≪ τ | Supporting, only with a standard run length and start temperature |
| Electrical–vibration coupling (within run) | Both | Weak, |ρ| ≤ 0.42 | — | No load change uncoupled | Reject |
| Speed from current alone | PZEM | Hypothesis | — | — | Exploratory |

### 5.3 Libraries for features

| Library | Role |
|---|---|
| **NumPy and SciPy** (installed) | Enough for every feature above: medians, robust spread, Welch spectra, log–log fits |
| **tsfresh** | Extracts hundreds of generic features. It needs 10 packages (numba, stumpy, scikit-learn …). With 3 motors it would **over-fit and produce meaningless "distinguishing" features**. **Reject now.** Revisit only with dozens of motors and labelled outcomes. |
| **scikit-learn** | Not needed for ≤ 10 hand-chosen features and per-motor comparisons. Becomes useful (scaling, novelty detection) with ≥ 20–30 motors × several sessions. **Requires future data.** |
| TSFEL, catch22 | Same reasoning; catch22 is also **GPL-3.0**. Reject. |

### 5.4 Avoiding false "deterioration" from normal condition changes

1. **Record the conditions with every session:**
   - mains V and the V range;
   - coupling;
   - station ID and mounting state;
   - vibration pad and orientation;
   - start and ambient temperature;
   - calibration ID;
   - run length.
2. **Comparability gate.** A feature is compared only if the conditions match within declared limits. Example: station, pad and mounting equal; |ΔV| ≤ 3 V, or the motor's own V-exponent is known for normalisation; same calibration lineage. Otherwise the result is **NOT COMPARABLE: reason**, never "changed".
3. **Normalise only with measured laws:**
   - I and P referred to a reference voltage using **the motor's own** exponent from its variac steps (no generic exponent);
   - R referred to 20 °C (IEEE 114 Eq 3).
4. **Significance:**
   - |Δ| > k·u_c, where u_c combines the baseline's and the new session's repeatability with instrument uncertainty;
   - report **CONSISTENT / CHANGED / NOT COMPARABLE / INSUFFICIENT DATA**;
   - k = 2 provisionally (UNSOURCED, logged);
   - with one baseline session, u comes from within-session repeats only, which **underestimates** day-to-day variation. The verdict stays "PROVISIONAL" until ≥ 3 comparable sessions exist.
5. **No diagnosis language.** "PF changed from 0.52 to 0.47 (beyond 2u)" is reported. "Capacitor failing" is not, unless the capacitor itself was measured.

### 5.5 What the existing data can establish now

- **A preliminary fingerprint per tested motor:** yes, for #1–#3 (core electrical, R, IR, capacitor, vibration at DE-V bolted, thermal context).
- **Repeatability across runs:** within-session only (CV 0.7–3 % electrical; 6–11 % vibration). No day-to-day data.
- **Features that distinguish our motors:** all of them do, trivially, because the motors are different designs. That proves nothing about recognition.
- **A provisional condition baseline:** yes, labelled PROVISIONAL.
- **Limits:** see §12 and §13.

---

## 6. Engineering graph selection matrix

Every graph must answer a question. Data support is checked against the real files.

| # | Graph | Engineering question | Data columns | Calculation, units | Supported by data? | Limitations | Class |
|---|---|---|---|---|---|---|---|
| Q | **Data-quality timeline** (new) | Which data is valid, stale, missing or glitched? | All streams: frame ages, NaN, frozen MPU | Per-second availability, % valid | Yes | — | **ESSENTIAL** |
| 1 | V vs I (log–log) | Is the no-load current linear or saturating, and is the motor near or over nameplate current? | PZEM V, I per plateau | Medians per step; exponent n with CI; I_N line | **#1 only** (4 steps + 5 runs); others one point | 4 points, saturated region only | **ESSENTIAL** (per motor with steps) |
| 2 | V vs P, and P − I²R vs V² | How does no-load loss scale; can friction and windage be separated? | V, I, P, R, T | W vs V²; intercept with CI | #1 only | Intercept unresolved (−49 W) and must be shown as such | **USEFUL** (panel of #1's figure) |
| 3 | I vs PF | Does PF fall with rising V (saturation)? | I, PF per plateau | — | #1 only. Within a run the range is too small. | PF resolution 0.01 | **USEFUL** (panel of #1's figure); within-run version **NOT JUSTIFIED** |
| 4 | Electrical behaviour across repeated runs | Are P, I and PF stable from run to run? | P, I, PF, V per run | Median ± robust spread per run, in W, A, 1 | Yes (3–15 runs per motor) | Same day only; #2's 8 s run | **ESSENTIAL** |
| 5 | Repeatability vs between-motor variation | Is measurement noise small compared with real differences? | P_in/kW per run | Pooled within-SD vs between-SD, W/kW | Yes | Between-motor spread ≠ quality | **ESSENTIAL** (table + dot plot) |
| 6 | Vibration time domain | Is the vibration steady, and are there start/stop transients or sensor faults? | ax, ay, az | 1 s RMS envelope, mg | Yes | Raw waveform at 99 Hz is aliased, so show the envelope only | **USEFUL** (envelope); raw waveform **NOT JUSTIFIED** |
| 7 | Vibration spectrum | How much is magnetic vs mechanical; where is the folded 1× line? | ax, ay, az, fs per run | Welch PSD, folding annotations | Yes, with folding arithmetic | fs uncertainty ±0.1 %; 44 Hz low-pass | **USEFUL** |
| 8 | Electrical–vibration relationship | Do current modulation and vibration agree on speed? | PZEM I (5 Hz), vibration | Current periodogram; vibration line near the prediction | #1 and #3 | **EXPLORATORY** label mandatory | **USEFUL** (exploratory annex). Vibration RMS vs P scatter: **NOT JUSTIFIED**. |
| 9 | Temperature trends | Is any probe heating abnormally fast? Did the run start warm? | T_fan, T_shaft, T_cable | °C vs time, rise in K | Yes | Housing probes; run ≪ τ; no steady state | **USEFUL** |
| 10 | Between-motor comparison | How do different motors compare? | Feature table | — | Motors differ in rating, poles and topology | Ranking misleading | Descriptive **table USEFUL**; ranking chart **NOT JUSTIFIED** |
| 11 | Condition comparison (card) | What changed since this motor's baseline? | Card features, 2+ sessions | Δ with ±2u bars and comparability flags | **No data yet** (one session each) | — | **ESSENTIAL** once a second session exists (template built now, filled later) |

**Rejected outright:**
- efficiency or η;
- energy and TL cost;
- "loss floor as running waste" bars;
- TPQI v1 score bars;
- coast-down ranking;
- phone-SPL installation bars;
- correlation heat maps across 3 motors;
- velocity (mm/s) plots;
- bearing-frequency plots at 99 Hz.

---

## 7. Automated report-generation architecture

```
tpqi_reports/            (new package inside tpqi_bench, imports app physics, one owner each, R6)
  inventory.py           catalogue every dataset (reuses the audit catalogue logic)
  load.py                readers for slow / PZEM / vibration / motor folders (timestamps, ages, glitch masks)
  quality.py             wraps app.data_integrity + stale-frame / frozen-MPU / NaN checks
  features.py            the §5 feature set with value, u, unit, method, source (also used by the cards)
  figures.py             Matplotlib, one style file; a function per ESSENTIAL/USEFUL graph; each returns a fig + caption + question
  tables.py              statistics, quality, comparison and calculation tables (pandas)
  pdf.py                 ReportLab platypus: cover, contents, sections, tables, figures, limitations, provenance appendix
  html.py (optional)     Jinja2 (installed) → HTML for screen; Plotly only for interactive spectra / time series
  cli.py                 `python -m tpqi_reports --motor ID | --all | --session S` ; also a "Reports ▾" app button
```

**Report contents (per motor, and per fleet):**
1. Identification.
2. Data quality.
3. Measured values with uncertainty.
4. The selected figures, each with its question and limitation.
5. Calculation tables (formulas and inputs shown).
6. Comparison with the motor's own baseline.
7. Interpretation **and limitations**.
8. Provenance: files and SHA-256, software commit, calibration ID.

**PDF engine — recommend ReportLab:**
- It installs with pip on Windows and Linux and needs no browser, so any workshop computer can make reports.
- Tables and long documents are mature.
- BSD licence.
- Cost: its wheel upgrades Pillow 12 → 13, which must be tested first.

**Fallback:** the existing Markdown → HTML → Chromium path, which needs zero new dependencies but needs Chromium installed. fpdf2 (LGPL, 1 package) is the lighter alternative if ReportLab causes problems.

**Plotly:** only for an optional interactive HTML annex (spectra zoom, long time series). It works offline: the HTML embeds plotly.js, about 4 MB. Static images come from Matplotlib, so **kaleido (needs Chrome) is not needed**.

---

## 8. GitHub repository comparison (verified 2 Dec 2026 via the GitHub API and pip dry-run on Python 3.14)

| Repository | What it is | Licence | Activity | Py 3.14 wheel / install | Offline? Paid? | Needed? |
|---|---|---|---|---|---|---|
| [scipy/scipy](https://github.com/scipy/scipy) | Signal processing, statistics | BSD-3 | Active (push 2026-12-02) | **Installed** 1.18.1 | Offline, free | **Yes** (Welch, fits) |
| [scikit-learn/scikit-learn](https://github.com/scikit-learn/scikit-learn) | Machine learning | BSD-3 | Active | 1.9.1, +3 deps | Offline, free | **Not now** (future data) |
| [blue-yonder/tsfresh](https://github.com/blue-yonder/tsfresh) | Automatic time-series features | MIT | Active (2026-11-30) | 0.21.2, **+9 deps incl. numba** | Offline, free | **Reject now** (over-fitting with n = 3) |
| [matplotlib/matplotlib](https://github.com/matplotlib/matplotlib) | Static plots | Matplotlib licence (PSF-style; the API shows "none") | Active | **Installed** 3.11.0 | Offline, free | **Yes** |
| [plotly/plotly.py](https://github.com/plotly/plotly.py) | Interactive plots | MIT | Active | 7.2.0, 1 package | Offline HTML, free | **Optional** |
| [plotly/Kaleido](https://github.com/plotly/Kaleido) | Plotly static export | MIT | Active | needs Chrome | Offline | **Not needed** |
| [MrBitBucket/reportlab-mirror](https://github.com/MrBitBucket/reportlab-mirror) | ReportLab PDF toolkit. The mission's `MrBitBucket/reportlab` URL returns **404**; this is the mirror of hg.reportlab.com. | BSD-3 | Mirror updated 2026-10-27 | 5.1.3 (+ Pillow 13) | Offline, free | **Yes** (PDF) |
| [py-pdf/fpdf2](https://github.com/py-pdf/fpdf2) | Simple PDF | LGPL-3.0 | Active | 2.9.0, 1 package | Offline | Fallback |
| [Kozea/WeasyPrint](https://github.com/Kozea/WeasyPrint) | HTML → PDF | BSD-3 | Active | Needs Pango system libraries | Offline | No (system dependency; Chromium already covers HTML → PDF) |
| [heuer/segno](https://github.com/heuer/segno) | QR **generation** (PNG/SVG/PDF, Micro QR) | BSD-3 | Maintained (2026-07) | 1.6.6, **pure Python, no deps** | Offline | **Yes** (QR create) |
| [lincolnloop/python-qrcode](https://github.com/lincolnloop/python-qrcode) | QR generation | BSD-style | Maintained (2026-03) | 8.2 | Offline | Alternative to segno |
| `qrencode` CLI | QR generation | — | — | **Already installed** (`/usr/bin/qrencode`) | Offline | Fallback on this PC only |
| [zxing-cpp/zxing-cpp](https://github.com/zxing-cpp/zxing-cpp) | QR **decoding** from images or frames | Apache-2.0 | Active (2026-12-02) | 3.2.0, **single wheel, no system libs** | Offline | **Yes** (QR scan) |
| [NaturalHistoryMuseum/pyzbar](https://github.com/NaturalHistoryMuseum/pyzbar) | zbar wrapper | MIT | **Stale** (last push 2023-10) | Needs system libzbar | Offline | Reject |
| [opencv/opencv-python](https://github.com/opencv/opencv-python) | Camera + QR detector | MIT (packaging) / Apache-2.0 | Active | 5.1 headless, large wheel | Offline | Not needed (PyQt6 QtMultimedia is **installed** and gives camera frames) |
| [python-jsonschema/jsonschema](https://github.com/python-jsonschema/jsonschema) | Card validation | MIT | Active | **Installed** 4.25.1 | Offline | **Yes** |
| [pydantic/pydantic](https://github.com/pydantic/pydantic) | Typed models | MIT | Active | **Installed** 2.13.5 | Offline | Optional (jsonschema keeps the format language-neutral for other workshops) |
| [fraunhoferportugal/tsfel](https://github.com/fraunhoferportugal/tsfel) | Time-series features | BSD-3 | Active | — | Offline | Reject (same as tsfresh) |
| [DynamicsAndNeuralSystems/pycatch22](https://github.com/DynamicsAndNeuralSystems/pycatch22) | 22 canonical features | **GPL-3.0** | Active | — | Offline | Reject (copyleft, not needed) |
| SQLite (`sqlite3`, standard library) | Local index | Public domain | — | Built in | Offline | **Yes** |
| `cryptography` | Ed25519 signatures | Apache-2.0/BSD | — | **Installed** 50.0.1 | Offline | Optional |

---

## 9. Installed vs missing dependencies (project venv, Python 3.14.8)

| Already installed (reuse) | Missing, recommended (zero cost) | Missing, not recommended |
|---|---|---|
| numpy 2.5.1, scipy 1.18.1, pandas 3.0.5, matplotlib 3.11.0, statsmodels 0.15, uncertainties 3.2.3, pint 0.25.3, sympy, jinja2 3.1.6, jsonschema 4.25.1, pydantic 2.13.5, pypdf 6.17, Pillow 12.3, PyQt6 (+ **QtMultimedia**), pyqtgraph, cryptography 50.0.1, sqlite3 (stdlib), hashlib/secrets/zipfile (stdlib); system: chromium, qrencode, webcam `/dev/video0` | **segno** (1 pure-Python package), **zxing-cpp** (1 wheel), **reportlab** (1 package; upgrades Pillow → 13.0); optional **plotly** (1 package) | tsfresh (+9), scikit-learn (+3, later), opencv (large), pyzbar (stale + system lib), weasyprint (system libs), kaleido (needs Chrome) |

**Total new packages for the recommended stack: 3**, plus Plotly if wanted. Each is pinned in `requirements.txt`. Each is added with a test, logged under R10, and checked by `pip install --dry-run` (done).

---

## 10. Zero-cost implementation plan (order = the owner's priority: reports first)

| Phase | Work | Reuses | New code | Output |
|---|---|---|---|---|
| **P1 · Inventory + quality** | `tpqi_reports.inventory`, `load`, `quality` for old and new data; comparability flags per dataset | Audit catalogue, `data_integrity`, `corrections` | ~400 lines + tests | Inventory CSV/MD; quality timeline figure |
| **P2 · Essential graphs + tables** | Graphs Q, 1, 4, 5 (essential) and 2, 3, 6, 7, 9 (useful), with question and limitation captions; statistics, comparison and calculation tables | `sensor_study` / `final_figures` logic moved into one owner; physics from `app/` | ~600 lines + tests (image smoke tests, numbers against independent values) | Figure set per motor and fleet |
| **P3 · PDF report** | ReportLab template (cover, contents, sections, provenance); CLI + app button | P1–P2 | ~500 lines + tests | Per-motor and fleet PDFs |
| **P4 · Card schema + files** | JSON Schema 1.0; card create, validate, export, import, merge; hash chain; ZIP package; `.history` backups; SQLite index (rebuildable) | `storage.MotorFolder` (no overwrite), `field_ops.links` | ~600 lines + tests (round trip, conflicts, tampering, schema upgrade) | `cards/` folder; cards for #1–#3 with PROVISIONAL baselines |
| **P5 · IDs + QR** | ID generator with check character; segno sticker sheet (PNG/PDF); scan via QtMultimedia frames + zxing-cpp; manual entry with check-character validation | `ui/motor_id.py` screen | ~350 lines + tests | Printable stickers; scan or type in the app |
| **P6 · Fingerprint + condition tracking** | `features.py` (§5) shared by reports and cards; comparability gate; per-motor normalisation; CONSISTENT / CHANGED / NOT COMPARABLE / INSUFFICIENT DATA; graph 11 | P2 features | ~450 lines + tests (synthetic sessions with known Δ; condition-change cases must give NOT COMPARABLE) | Comparison section in report and card |
| **P7 · App integration** | Motor registration, import/export dialogs, session ↔ motor link, "Reports ▾" | Existing dialogs | ~400 lines | Usable at the shop |

**Engineering rules carried over:**
- R1–R12;
- one owner per quantity;
- raw data is read-only;
- no fabricated values;
- every change goes to `DEVIATIONS_LOG`;
- pre-commit on every commit;
- work on a feature branch, merged only on approval.

---

## 11. Estimated development time and difficulty

Agent working time, plus the owner's review of each phase.

| Phase | Difficulty | Time |
|---|---|---|
| P1 Inventory + quality | Low | 0.5 day |
| P2 Essential graphs + tables | Medium | 1.5 days |
| P3 PDF reports | Medium | 1.5 days |
| P4 Card schema, import/export, integrity, SQLite | Medium | 2 days |
| P5 IDs + QR create/scan | Low–medium (camera handling) | 1 day |
| P6 Fingerprint + condition tracking | Medium–high (comparability logic) | 2 days |
| P7 App integration | Medium | 1.5–2 days |
| **Total** | | **≈ 10–11 working days**. P1–P3 (reports) alone take **≈ 3.5 days**. |

---

## 12. Technical risks and scientific limitations

- **n = 3 motors, one session each.** Baselines are provisional. No recognition claim. No population thresholds.
- **Within-session repeatability underestimates day-to-day variation.** Early "CHANGED" verdicts risk false alarms. This is mitigated by the PROVISIONAL label and the k·u gate.
- **Condition confounders:**
  - mains voltage, which saturated motors amplify (I ∝ V^4.9);
  - temperature;
  - mounting and station (the new base station will change vibration levels);
  - sensor position;
  - meter calibration lineage.
  These must be recorded, or the comparison is refused.
- **Meter phase accuracy at low PF is unverified**, which affects P and PF features.
- **Topology labels are wrong** for two motors (D-230). Identity fields are marked UNVERIFIED until confirmed.
- **Integrity is tamper-evident, not tamper-proof.** Anyone can edit a JSON file. Hash chains reveal it; signatures are optional.
- **Stickers wear out:** heat, oil, varnish bake. Mitigations: placement, the printed ID, and a stamped backup.
- **Owner privacy:** no customer personal data on the card by default (an optional owner-reference field only).
- **Schema evolution across workshops:** versioning and preserving unknown fields are required from v1.0.
- **Dependency drift on Python 3.14:** pin exact versions; ReportLab's Pillow upgrade needs a regression run.

---

## 13. Features that require future workshop measurements (existing equipment)

- Day-to-day and remount reproducibility: the same motor on 2–3 days, removed and remounted.
- Per-motor voltage normalisation: variac steps in every routine test.
- Real condition baselines: ≥ 3 comparable sessions per motor.
- Station-specific vibration baselines once the base station exists (pads, orientation).
- Confirmation of the exploratory speed method on more motors.
- The meter phase check (it decides the validity of the P and PF features at low PF).
- Topology confirmation for motors #2 and #3.

## 14. Features that would require money or new hardware

- Durable printed labels (polyester or metal tags, label printer). The zero-cost alternative is paper + tape and a stamped ID.
- A second PZEM on the capacitor branch: low cost, but money.
- A tachometer (measured speed and slip).
- Flow and pressure instruments (the enhanced station's wire-to-water figures).
- A phone app: **not needed** (any camera app reads QR); a custom app is rejected.
- Cloud sync or an online registry: **rejected** (paid or online by nature).
- Hardware security keys for signatures: not needed; software Ed25519 is installed.

---

## Decision table

| Feature | Feasible now? | Cost | Difficulty | Evidence quality | Priority |
|---|---|---|---|---|---|
| Data inventory | Yes (catalogue exists; automate it) | 0 | Low | High (raw files, checksums) | **IMPLEMENT FIRST** |
| Essential graphs | Yes (Q, 1, 4, 5; 1 only for #1) | 0 | Medium | Medium–high (n = 3; same day) | **IMPLEMENT FIRST** |
| Automated PDF reports | Yes | 0 (ReportLab, BSD) | Medium | Inherits the graphs and tables | **IMPLEMENT FIRST** |
| QR motor identification | Yes (segno + zxing-cpp + webcam / phone / manual) | 0 (paper sticker) | Low–medium | High for identity (ID-based, not measurement-based) | **IMPLEMENT SECOND** |
| Portable identity-card files | Yes (JSON + ZIP + SHA-256, stdlib + jsonschema) | 0 | Medium | High (format); content only as good as the sessions | **IMPLEMENT SECOND** |
| Motor fingerprint generation | Partly: provisional fingerprints for #1–#3 (core electrical, R, IR, capacitor, vibration at one position) | 0 | Medium | Low–medium (1 session each; within-session repeatability) | **IMPLEMENT SECOND** (labelled PROVISIONAL) |
| Historical condition tracking | Logic and template yes; **meaningful verdicts no** (no second session exists) | 0 | Medium–high | None yet | **REQUIRES FUTURE DATA** (build the comparison engine, validate on synthetic cases; no real verdicts until ≥ 2 sessions) |
| Measurement-based motor recognition | No (n = 3, dissimilar) | 0 | — | Insufficient | **REJECT** for now (identity comes from the ID) |
| tsfresh / ML features | Possible to install, scientifically unjustified | 0 | Medium | Would over-fit | **REJECT** (revisit with dozens of motors) |
| Plotly interactive annex | Yes | 0 | Low | — | **OPTIONAL** |
| Ed25519 session signatures | Yes (`cryptography` installed) | 0 | Low | — | **OPTIONAL** |
| Durable labels, tachometer, aux-branch PZEM, flow/pressure | — | Money | — | — | **REQUIRES MONEY OR HARDWARE** |
| Virtual Sensor Laboratory | — | — | — | — | **CANCELLED** (owner) |
