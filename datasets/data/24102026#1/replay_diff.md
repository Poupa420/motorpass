# Replay diff — 24102026#1

_Generated: 2026-10-24T19:34:16+03:00_

## TPQI: as-captured vs regenerated

| field | old | new |
|---|---:|---:|
| s_ra | 100.0 | 100.0 |
| s_ic | 0.0 | 0.0 |
| s_pf | 100.0 | 100.0 |
| tpqi | 70.0 | 70.0 |
| band | MED | MED |
| veto_triggered | False | False |

### Input keys that changed

| key | old | new |
|---|---|---|
| I_NL_A | 8.930351654685424 | 8.8845611412289 |
| I_ratio | 0.893 | 0.888 |

## Uncertainty (Monte Carlo, current pipeline)

- point TPQI: **70.0**
- mean: 49.11   1σ: 16.9
- 95 % CI: **[30.0, 70.0]**
- band confidence: MED (95% CI spans LOW–MED; band assignment not defensible)

## Notes

- Raw-derived inputs use a NAIVE reproduction (PF near t=5 s; I_NL as median of last 60 rows > 0.5 A). These APPROXIMATE the app's capture-time filters but are NOT identical. IN CASE OF DISAGREEMENT THE APP'S CAPTURED VALUE IS AUTHORITATIVE — the capture code applies the D-31 5-second-post-current-onset PF anchor which the raw extractor cannot reproduce. For an exact recomputation matching the app's capture-time filters use the 'Recompute from raw' toolbar action inside the app itself. See D-99 for the motor #1 70 vs 40 resolution.
- Pre-2026-08-29 vibration data on this motor is aliased (D-84); any FFT / harmonic claim in the old summary is unrecoverable — use for relative amplitude only.
