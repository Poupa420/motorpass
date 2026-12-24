# NVIDIA independent audit: index and honest status (12 Dec 2026)

**Nemotron has NOT run yet.** There is no `NVIDIA_API_KEY` on this computer (checked). Every file below marked "Nemotron" is waiting for its first session.

Nothing in this folder is an NVIDIA conclusion unless it is listed in `NVIDIA_AUDIT_FINDINGS.md` with "logged by Nemotron".

## Verified facts behind the setup

| Fact | Status |
|---|---|
| Model ID `nvidia/nemotron-3.5-super-vl-120b-a12b` exists | Public `GET https://integrate.api.nvidia.com/v1/models` lists it |
| Endpoint, tool calling, image input, `reasoning_effort` (none/low/high), max output 131 072 tokens | NVIDIA API reference page for the model (read via web fetch) |
| Credits, rate limits, expiry | **Not published** on the pages read: the agent self-limits and stops on 401/402/403/429 |
| Sandbox | bubblewrap: no network, project + raw data read-only, home hidden. Verified by `selftest` (all 20 checks passed) |

## The 12 requested deliverables

| # | Deliverable | File | Status |
|---|---|---|---|
| 1 | Executive audit summary | `nemotron_outputs/01_executive_summary.md` | Waits for Nemotron (N12) |
| 2 | Software audit | `nemotron_outputs/` (N02, N03, N07, N08) | Waits for Nemotron |
| 3 | Independent equation audit | N04 | Waits for Nemotron |
| 4 | Academic source verification | N11 (phase 2) | Waits for Nemotron |
| 5 | Raw data and experimental audit | N05 | Waits for Nemotron |
| 6 | PDF report assessment | N06; Claude's position in `claude_positions/` | **Claude's position ready**; Nemotron waits |
| 7 | Final workshop safety and test review | N09; **`FINAL_DAY_2026-12-13/01_RUN_SHEET_v2.pdf`** | **Claude's review done and applied**; Nemotron waits |
| 8 | Corrected report recommendations | N06/N12 → N21 | Waits |
| 9 | Confirmed and disputed claims register | N10 (phase 2) | Waits |
| 10 | Continuation agent and instructions | `agent/nemotron_agent.py`, `10_CONTINUATION_AGENT.md`, `agent/SYSTEM_RULES.md` | **Done** (offline-verified) |
| 11 | Resumable task state | `state/state.json`, `NVIDIA_TASK_QUEUE.md`, `NVIDIA_HANDOFF.md`, `NVIDIA_TOOL_MANIFEST.md`, `NVIDIA_AUDIT_LOG.md` | **Done** |
| 12 | Final project recommendations | N12 | Waits |

## Where Claude already corrected itself tonight (evidence in `claude_positions/`)

1. **Variac.** Its current rating was never recorded; the only figure is "≥ 2 A", against 8.6–8.9 A motors. The variac is **NO-GO until its nameplate is read** (my v1 run sheet had assumed it).
2. **Insulation tester.** Its records conflict (fixed 1000 V vs 250/500/1000 V). The software never tells the operator to disconnect the motor from the rig. The 2000 MΩ readings are over-range and must be reported as ≥ 2000 MΩ.
3. **Kettle test.** It proves only part of the cut-off (software detection → SSR opens, resistive load).
4. **Report "±" values.** They are same-day run-to-run spread, not measurement uncertainty.
5. **Power at low PF.** Active power at PF 0.2–0.5 is not validated by the kettle calibration.
6. **Vibration share.** The "44–79 % magnetic" percentage ignores the accelerometer's 44 Hz filter. It is open for Nemotron.
