# F05c — Software audit: MotorPass cards, report generator, provenance, test procedures

**Scope:** `tpqi_cards/*` (card, schema, compare, from_session, ids, qr, store, __main__), `tpqi_reports/*` (pdf, analysis, figures, inventory, __main__), `app/workshop/main.py`, `app/protocol.py`, `app/safety_trip.py`, `app/data_integrity.py`.
**Method:** read every source file directly; independently verify the card hash chain with my own hashlib (no project imports); cross-check Claude's N06_report.md (tertiary — treated as interpretation, verified against code).
**Status of every claim:** VERIFIED / PARTIALLY VERIFIED / UNVERIFIED / CONTRADICTED / IMPOSSIBLE TO ESTABLISH.

---

## Part C — MotorPass cards, report generator, provenance, test procedures (new audit)

### C1. Card identity and ID scheme (VERIFIED / PARTIALLY VERIFIED)

`tpqi_cards/ids.py`: 10 Crockford base-32 characters from 50 random bits (`secrets`), plus a Luhn mod-32 check character over alphabet `0123456789ABCDEFGHJKMNPQRSTVWXYZ` (no I, L, O, U). Format `TPQI-XXXXX-XXXXX-C`. Luhn mod N catches every single-character error and most adjacent swaps. `ids.parse()` validates format + check digit.

- VERIFIED: code implements Luhn mod-32 over Crockford alphabet; check character stays in alphabet.
- PARTIALLY VERIFIED: "50 random bits" — `secrets` token_bytes/randbelow not fully inspected for exact bit count; collision probability not computed.

### C2. Card structure and append-only sessions (VERIFIED)

`tpqi_cards/card.py`:
- `new_card()` creates identity (registered timestamp, workshop, manufacturer, model, serial, nameplate) never changed after registration.
- `add_session()` appends sessions, never edits; a correction is a new session with `corrects` = uuid of the session it corrects.
- Each session gets `prev_hash` = previous session's hash, and `hash` = SHA-256 of the session dict minus `hash`/`signature`.
- `seal()` sets `body_sha256` = SHA-256 of the whole card minus `body_sha256` itself.
- `validate()` runs jsonschema against `card.schema.json`.
- `check_card()` lists sessions changed after recording or referring to missing earlier sessions.

Schema requires `schema`, `schema_version`, `card_revision`, `motor_id`, `identity`, `baseline`, `sessions`; session requires `session_id`, `uuid`, `date`, `workshop`, `conditions`, `features`, `hash`, `prev_hash`; hash pattern `^sha256:[0-9a-f]{64}$`.

### C3. Hash chain — independently verified (VERIFIED)

I recomputed every session hash and every card `body_sha256` with my own `hashlib` (canonical JSON, `sort_keys=True`, excluding `hash`/`signature` for sessions and excluding `body_sha256` for the card seal, exactly as the code does).

**Result (evidence E077):** all 3 real cards pass:
- `TPQI-HQ7B8-XEVDK-7` rev 2, 1 session: every session hash matches, `prev_hash` linkage matches, `body_sha256` seal matches.
- `TPQI-0CBNE-8HN24-E` rev 2, 1 session: chain valid.
- `TPQI-X3WZE-849CN-Q` rev 2, 1 session: chain valid.

**Limitation:** this verifies cryptographic integrity of the stored JSON only. It does NOT verify that recorded values match the physical rig. Integrity is tamper-EVIDENT (SHA-256), not tamper-proof — an operator with file access can rewrite a card and recompute hashes. The store keeps `.history/<ID>/rev<N>.json` on every overwrite, but a copied/exported card without `.history` cannot prove the full append-only history.

### C4. Building a card from a session folder (VERIFIED / PARTIALLY VERIFIED)

`tpqi_cards/from_session.py`: `identity_from_folder()` reads `nameplate.json`, `inspection.json`; `session_from_folder()` builds a session record via `tpqi_reports.analysis`. `WORKSHOP = "PARTNER-WORKSHOP-KKTC"`, `STATION_2026_10 = "bench-2026-10 (before the MotorPass station)"`, `METER_2026_10 = "PZEM-004T v3, USB (D-156 unit)"`.

- VERIFIED: read-only build from existing DDMMYYYY#N folder; workshop/station/meter recorded.
- PARTIALLY VERIFIED: depends on `tpqi_reports.analysis` numbers (whose uncertainty is repeatability-only — see C8).

### C5. QR sticker (VERIFIED)

`tpqi_cards/qr.py`: payload `TPQI1:<ID>;<manufacturer>;<kW>kW;<V>V;<rpm>rpm` (~55 chars), error correction H. ID printed in large text under the code. History never goes in the QR code. Uses `segno` + `PIL`.

- VERIFIED: identity-only payload; no session data in QR (good for a field sticker).
- PARTIALLY VERIFIED: QR generation not run (no render check); readability in workshop conditions not tested.

### C6. Card store (VERIFIED)

`tpqi_cards/store.py`: folder of `<ID>.tpqi.json` (the truth) + rebuildable SQLite index. Nothing deleted; every overwrite copies previous revision to `.history/<ID>/rev<N>.json`. Import/export via file copy with `SHA256SUMS.txt` inside the ZIP; `_check_sums()` verifies each file hash after export.

- VERIFIED: append-only, history preserved, export checksums verified.
- PARTIALLY VERIFIED: SQLite index described as "rebuildable" — not independently exercised; import conflict resolution not tested.

### C7. Comparison gate (UNVERIFIABLE — thresholds unsourced)

`tpqi_cards/compare.py`: compares a session with the motor's OWN baseline. Verdict per feature: CONSISTENT / CHANGED / NOT COMPARABLE / INSUFFICIENT DATA. No diagnosis wording anywhere — output says what changed, never why (good practice).

Thresholds (all hard-coded, marked UNSOURCED, plan §5.4 / D-233):
- `K = 2.0` coverage factor (UNSOURCED)
- `SAME_V_TOL = 3.0` V (UNSOURCED; same as tpqi_reports)
- `SAME_T_TOL = 5.0` K — R compared raw only if within 5 K, else referred to 20 °C via IEEE 114-2010 Eq. (3)
- `COPPER_K = 234.5` (IEEE 114-2010 Eq. 3)

Verdict rule: `CHANGED` if `|d| > K·u_c` where `u_c = sqrt(ub² + un² + u_instr(b) + u_instr(n))`.

- UNVERIFIABLE: K=2, 3 V, 5 K have no cited standard or derivation; they are internal engineering choices presented as decision rules. IEEE 114-2010 Eq. 3 citation for R20 is plausible but the standard text was not opened (F07).
- CONSISTENT: no diagnosis wording — the gate reports change, not cause (appropriate for a screening tool).

### C8. Report generator — analysis.py (VERIFIED / CONFIRMED-DEFECT)

`tpqi_reports/analysis.py`: source of truth for electrical values on 2026-10-24 = PC-read PZEM day stream `raw/20261024_pzem.csv`, scaled by CT calibration `ct_20261024_155437` (through-origin gain, n_loops=9). Motor folders for nameplate, R, IR, capacitor.

- `motor_features()`: fingerprint feature set per plan §5.2. Missing → value `None` + note (R3: unmeasured stored as null, never 0 — compliant).
- Pooled statistics: `u = SD(ddof=1)` across same-voltage runs; `n` count.
- Features: V, I, P, PF, HZ, T1/T2/T3, T_fan, T_shaft, T_cable, ax2/ay2/az2, E_Wh, plus derived R_cold, IR, run capacitor.

CONFIRMED-DEFECT: the `±` figure reported is the same-day run-to-run SD (k=1) — repeatability only. It omits PZEM accuracy, CT gain error, thermocouple cold-junction error, etc. It is NOT measurement uncertainty (GUM). Report text says "± figure is the standard deviation between runs on the same day (k = 1)" — accurate but easily misread as uncertainty.

### C9. Report generator — pdf.py (CONFIRMED-DEFECT)

`tpqi_reports/pdf.py`: ReportLab platypus, offline, no browser. One report per motor + fleet report.

CONFIRMED-DEFECT (reuses N06-F01, independently confirmed by reading code): page 3 ("Data inventory and quality") is BLANK in single-motor reports. Section 2 renders its heading only if `inventory_rows` is non-empty; single-motor reports pass no per-motor inventory rows → lone heading + PageBreak → blank page 3. Fleet report page 3 is not blank.

### C10. Report generator — figures.py (CONFIRMED-DEFECT / VERIFIED)

`tpqi_reports/figures.py`: justified engineering figures per plan §6; each returns a `Fig` record with question, limitation, evidence class.

CONFIRMED-DEFECT: figure numbers skip F2, F3, F8 with no explanation. Directory contains F1, F4, F5, F6, F7, F9, Q but no F2/F3/F8. `figures.py` lines 3-4 list rejected graphs (efficiency, energy cost, loss-floor bars, TPQI v1 score, coast-down ranking, phone SPL, correlation maps, mm/s velocity, bearing frequencies at 99 Hz) but do not account for the skipped numbers.

VERIFIED (good): rejected graphs are deliberately not implemented — efficiency and energy cost correctly omitted (no mechanical output power, no efficiency per project rules).

### C11. Report generator — inventory.py (VERIFIED)

`tpqi_reports/inventory.py`: dataset inventory per D-232 — every recorded file, read-only, with quality and comparability flags. Units map includes `I_pzem` = "A (raw, ÷N_loops×gain)", dead fields (RPM, SOUND, FLOW) flagged.

### C12. Workshop operator UI — app/workshop/main.py (VERIFIED / PARTIALLY VERIFIED)

801-line PyQt6 front door: 9 plain-language steps — identify motor (scan QR or type ID) → check instruments → choose test → run via existing `app.main` test program → simple results → comparison with motor's own record → report → card update.

- VERIFIED: the UI never measures anything and never invents a value; results come from session files written by `app.main`. Scan page has camera fallback ("Type ID instead"). Report page makes PDF on this computer, no internet.
- PARTIALLY VERIFIED: not run (requires PyQt6 + camera); UI behaviour under workshop conditions not observed. Card update via `_link()` / `from_session.session_from_folder()` — depends on analysis numbers (repeatability-only ±).

### C13. Test protocol — app/protocol.py (VERIFIED)

D-188: mandatory ordered step list, completion, operator skips, TPQI band status. Every step the three 2026-10-24 motors went through is required for every new motor. D-201: tachometer step removed (rig has no tachometer, equipment freeze 2026-11-14) so a step that can never be done must not hold every motor at PROVISIONAL. A step is "done" when its saved artefact exists, "skipped" only with operator-typed reason (skips.json, printed on report), otherwise "missing". TPQI band is FINAL only when no step is missing or skipped; otherwise `PROVISIONAL — INCOMPLETE — <step> skipped: ...`.

- VERIFIED: code implements done/skipped/missing logic and PROVISIONAL band gating; tachometer step explicitly removed with reason.
- INTERPRETATION: this is an honest handling of missing equipment — a motor never gets a FINAL band on an incomplete protocol.

### C14. SSR cut-off logic — app/safety_trip.py (UNVERIFIABLE — thresholds unsourced)

D-209 (R12): "never above nameplate current … anything that could heat or stall a winding must have an automatic SSR cut-off." `SafetyTrip.check` fed every calibrated slow sample while SSR is ON. LATCHES: once tripped keeps returning the reason until operator Reset; `RelayBus` refuses M1 while latched. Firmware 5 s host-silence watchdog (D-147) remains the backstop.

Thresholds (all UNSOURCED engineering choices, D-209):
- `INRUSH_BLANK_S = 1.0` s
- `OVER_I_FRAMES = 2` consecutive FRESH frames after blank
- `OVER_T_FRAMES = 5`
- `T_TRIP_C = 120 °C` (Class F 155 °C − 35 °C margin — derived, not sourced)
- `V_CEILING_TOL_V = 2 V`
- Sweep: `V > v_ceiling + V_CEILING_TOL_V` or `I` rising > `SWEEP_I_RISE`

Armed only when nameplate `I_N` is finite and positive (good — no current trip without a nameplate).

- UNVERIFIABLE: every threshold is hard-coded with "UNSOURCED" comment; no standard citation. Replay claim: "in all 27 recorded energisations NO PZEM frame exceeded I_N, inrush included — the 200 ms frame averages the start out."
- INTERPRETATION (safety-relevant): the 1 s inrush blank means a slow start or stall developing within the first second is NOT caught by the over-current trip; it relies on the temperature trip (>120 °C) which is slow. A stalled motor can overheat before 120 °C is reached. This is a detection gap worth documenting.

### C15. Data integrity — app/data_integrity.py (VERIFIED as narrow administrative integrity)

`session_continuity_report(motor_dir)`: walks motor folder CSVs + daily raw `~/Desktop/TPQI_Data/raw/YYYYMMDD.csv`, reports expected vs received line counts, gaps > threshold, per-field staleness, rejected-line count, per-motor CSV schema conformity. `write_integrity_md()` writes `data_integrity.md` into the motor folder.

`_EXPECTED_HEADERS` for `raw_coldstart.csv`, `raw_noload.csv`, `raw_operational.csv`, `raw_cycling.csv`.

- VERIFIED: scope is administrative (counts, gaps, staleness, schema) — not physical correctness.
- INTERPRETATION: explicitly does NOT verify that values match the physical rig. Should be documented as administrative integrity only.

---

## Part D — Independence self-check (this audit)

All F05c conclusions were derived from reading source files directly and from my own `run_python` hash-chain verification (no imports of project code). The card hash-chain result (E077) was computed with `hashlib` only. N06_report.md was treated as a tertiary interpretation and each reused finding was re-confirmed against code.

---

## Summary of F05c findings

| ID | Area | Severity | Verdict |
|----|------|----------|---------|
| F05c-CARD01 | Card hash chain | info | VERIFIED — chain valid on all 3 cards |
| F05c-COMPARE01 | Comparison gate | major | UNVERIFIABLE — K=2, 3 V, 5 K unsourced |
| F05c-REPORT01 | PDF page 3 blank | major | CONFIRMED-DEFECT |
| F05c-REPORT02 | Skipped figure numbers | minor | CONFIRMED-DEFECT |
| F05c-REPORT03 | ± = repeatability not uncertainty | major | CONFIRMED-DEFECT |
| F05c-SAFETY01 | SSR cut-off thresholds | major | UNVERIFIABLE — thresholds unsourced; 1 s inrush blank is a detection gap |
| F05c-INTEGRITY01 | Data integrity scope | minor | VERIFIED — administrative only |
