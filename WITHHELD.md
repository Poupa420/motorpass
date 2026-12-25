# What is not in this repository, and why

Originals are preserved privately.

## Never published

| Withheld | Reason |
|---|---|
| University forms, assessment sheets, biweekly reports, the submission copy of the report (a public edition without names is in `docs/report/`) | academic administration with student identities |
| Planning report, lab journal, letters, endorsements, capstone brief | contain other people's names and signatures |
| Shop-day photos and videos | may show people |
| Issued motor ID cards | carry the workshop's identity and a hash chain that redaction would break; the card code and tests are public |
| Raw daily streams other than 24 October and 13 December, bench logs, pre-24 October test motors | bench development data, not part of the study (D-172) |
| CalculiX result files and STL meshes | regenerable from the published sources; too large |
| Private git history | commit metadata carries personal contact data |
| AI agent instructions, session transcripts and prompts | working material, not engineering evidence |

Names, e-mail addresses, supplier telephone numbers and the partner workshop's name are replaced by placeholders such as `[student]`, `[on-site supervisor]` or removed.

## Removed from this release (2026-12-24)

| Removed | Reason |
|---|---|
| Lint, type-check and coverage logs (`audit_overnight/`) | tool output with no reader |
| Simulated-jury transcripts, second-model agent code, task queue, handoff and session files | prompts and transcripts; the findings reports are kept in `research/audits/` |
| AI session notes and build instructions, project rules file, start-here page | working instructions, partly obsolete |
| Jury preparation sheets, endorsement letter draft, old status page | not engineering evidence |
| Superseded 2 December deliverables and duplicate CAD, renders and presentation of that date | superseded; the corrected report and audits are kept in `archive/` |
| Station revisions A to D (CAD, drawings) | superseded; one picture and the reason for each are in `design/README.md` |
| Export and image-masking scripts | release tooling, only meaningful with private inputs |

References to removed files may remain inside audit reports and the deviation log, which are left as written.
