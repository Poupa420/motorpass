# Replay diff — 24102026#3

_Generated: 2026-10-24T19:34:17+03:00_

## TPQI: as-captured vs regenerated

| field | old | new |
|---|---:|---:|
| s_ra | 0.0 | 0.0 |
| s_ic | 100.0 | 100.0 |
| s_pf | 0.0 | 0.0 |
| tpqi | 30.0 | 30.0 |
| band | LOW | LOW |
| veto_triggered | False | False |

### Input keys that changed

| key | old | new |
|---|---|---|
| I_NL_A | 1.915685831397433 | 1.9196506474401807 |
| I_ratio | 0.416 | 0.417 |

## Uncertainty (Monte Carlo, current pipeline)

- point TPQI: **30.0**
- mean: 30.42   1σ: 3.32
- 95 % CI: **[30.0, 30.0]**
- band confidence: LOW (definitively; 95% CI within one band)

## Notes

- Raw-derived inputs use a NAIVE reproduction (PF near t=5 s; I_NL as median of last 60 rows > 0.5 A). These APPROXIMATE the app's capture-time filters but are NOT identical. IN CASE OF DISAGREEMENT THE APP'S CAPTURED VALUE IS AUTHORITATIVE — the capture code applies the D-31 5-second-post-current-onset PF anchor which the raw extractor cannot reproduce. For an exact recomputation matching the app's capture-time filters use the 'Recompute from raw' toolbar action inside the app itself. See D-99 for the motor #1 70 vs 40 resolution.
- Pre-2026-08-29 vibration data on this motor is aliased (D-84); any FFT / harmonic claim in the old summary is unrecoverable — use for relative amplitude only.
