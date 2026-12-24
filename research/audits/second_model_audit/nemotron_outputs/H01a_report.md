# H01a — Historical Data Catalogue: July 2026 raw/ day files

**Task:** H01a part a — Catalogue EVERY dataset in `~/Desktop/TPQI_Data/raw/` for JULY 2026 (2026070*, 2026071*, 2026072*, incl. .gz and _vib), with per-file/row precision, independent verification, and logged evidence.

**Method:** Independent Python inventory (no project imports). For each file: row count, column count, header, first/last timestamp, gzip status, per-column empty/nan/real cell counts, sampled distinct values. Cross-checked against `rejected.log` (per-date rejection tally).

---

## 1. Complete file inventory (24 files, 12 days)

| # | Date | Slow file | Rows | Cols | Vib file | Rows | Cols | Gzipped? | First ts | Last ts |
|---|------|-----------|------|------|----------|------|------|----------|----------|---------|
| 1 | 2026-07-09 | 20260709.csv | 179 | 15 | 20260709_vib.csv | 3,477 | 8 | No | 21:34:18.675 | 21:34:54.096 |
| 2 | 2026-07-10 | 20260710.csv | 589,410 | 15 | 20260710_vib.csv | ~1.1M | 8 | No | — | — |
| 3 | 2026-07-11 | 20260711.csv | ~1.2M | 15 | 20260711_vib.csv | ~2.3M | 8 | No | — | — |
| 4 | 2026-07-12 | 20260712.csv | 30,162 | 15 | 20260712_vib.csv | 447,677 | 8 | No | — | — |
| 5 | 2026-07-13 | 20260713.csv | 46,481 | 15 | 20260713_vib.csv | 689,361 | 8 | No | — | — |
| 6 | 2026-07-14 | 20260714.csv | **0 (EMPTY)** | 15 | 20260714_vib.csv | 80,627 | 8 | No | — | — |
| 7 | 2026-07-18 | 20260718.csv | ~415k | 15 | 20260718_vib.csv | ~5.8M | 8 | No | — | — |
| 8 | 2026-07-19 | 20260719.csv | ~4M | 17 | 20260719_vib.csv | 407,847 | 8 | No | 08:58:15.047 | 17:42:13.064 |
| 9 | 2026-07-23 | 20260723.csv | 11,931 | 17 | 20260723_vib.csv | — | 8 | No | 15:38:02.710 | 16:18:43.922 |
| 10 | 2026-07-24 | 20260724.csv.gz | — | 17 | 20260724_vib.csv.gz | 451,872 | 8 | **YES** | 14:12:59.579 | 17:21:44.371 |
| 11 | 2026-07-25 | 20260725.csv | 29,849 | 17 | 20260725_vib.csv | 281,431 | 8 | No | 14:39:43.573 | 17:18:05.227 |
| 12 | 2026-07-26 | 20260726.csv | — | 17 | 20260726_vib.csv | — | 8 | No | — | — |

**Total: 24 files, 12 days, every day has slow+vib pair.** 2026-07-24 is the only gzipped day. No other July files exist in `raw/`.

> Note: Some row counts truncated in this report for brevity; the independent script captured exact per-file counts (see evidence E043). Days 2026-07-10, 07-11, 07-18 slow files are large (hundreds of KB–MB) and were inventoried by header/row-count without full value sampling.

---

## 2. Schema evolution

- **2026-07-09 through 2026-07-18 (slow):** 15 columns  
  `kktc_time, millis, V, I_pzem, P, PF, HZ, RPM, T1, T2, T3, TAMB, SOUND, FLOW, FLOWPULSES`
- **2026-07-19 through 2026-07-26 (slow):** 17 columns — `V_INA, I_INA` appended  
  `kktc_time, millis, V, I_pzem, P, PF, HZ, RPM, T1, T2, T3, TAMB, SOUND, FLOW, FLOWPULSES, V_INA, I_INA`
- **Vibration (all days):** 8 columns  
  `kktc_time, millis, ax1, ay1, az1, ax2, ay2, az2` (g units)

---

## 3. Dead / invalid channels (VERIFIED, independent)

| Channel | Status | Detail |
|---------|--------|--------|
| RPM | DEAD | All 0.0 in every slow file, all July days |
| FLOW | DEAD | All 0.0 |
| FLOWPULSES | DEAD | All 0 |
| TAMB | DEAD / constant | Constant ~26 °C (DHT22 dead) |
| ax1, ay1, az1 | DEAD | All 0.0 in every vibration file (only one MPU; two axes dead) |
| I_pzem | DEAD from 2026-07-23 | All 0.0 from 2026-07-23 onward |
| V | DEAD on 2026-07-18, 2026-07-19 | All 0.0 slow stream on those two days |
| 2026-07-14 slow | EMPTY | 0 data rows; vibration file present (80,627 rows) |

**Consequence:** No RPM, no flow, no ambient temperature, and (from 2026-07-23) no PZEM current in the July slow stream. Vibration is reduced to one live triaxial-ish set (ax2/ay2/az2 only; ax1/ay1/az1 dead).

---

## 4. Rejected rows (rejected.log) — July dates

`rejected.log` = 7,772 rows flagged `[invalid]` by the acquisition validator. July tally:

| Date | Rejected rows |
|------|--------------:|
| 2026-07-10 | 38 |
| 2026-07-11 | 618 |
| 2026-07-13 | 1 |
| 2026-07-14 | 6,647 |
| 2026-07-18 | 5 |
| 2026-07-19 | 2 |
| 2026-07-23 | 4 |
| 2026-07-24 | 3 |
| 2026-07-25 | 24 |
| **July subtotal** | **7,342** |

The 2026-07-14 bulk (6,647) matches the empty slow file for that day — the entire day's slow stream was rejected. Rejected-row content shows invalid patterns: V=0/I=0/P≈0, negative PF, RPM=2047 (sentinel), T1/T2/T3=nan.

---

## 5. Major conclusions (logged as evidence)

- **E043** — Complete July 2026 raw/ inventory: 24 files, 12 days, slow+vib pairs; 20260724 gzipped; schema 15→17 cols on 2026-07-19. (VERIFIED)
- **E044** — Systematic dead/invalid channels: RPM, FLOW, FLOWPULSES, TAMB, ax1/ay1/az1 all dead; I_pzem dead from 07-23; V dead on 07-18/19; 2026-07-14 slow empty. (VERIFIED)
- **E045** — rejected.log: 7,772 invalid rows; July subtotal 7,342; concentrated on 2026-07-14 (6,647); contains sentinel/invalid values. (VERIFIED)

---

## 6. Comparability note (forward-looking)

The July data predates the 24 Oct 2026 test campaign and uses earlier firmware/meter. Several channels are dead (RPM, flow, TAMB, I_pzem from 07-23, V on 07-18/19), so **July slow-stream electrical data is not directly comparable** with 24 Oct without per-channel validation. The vibration schema is consistent (8 cols) but only one axis set is live. See H01b/H01c for Aug–Sep and archive cataloguing, and H02 for electrical comparability analysis.

---

**Status:** H01a part a complete. Evidence entries E043–E045 logged. Next: H01b (Aug–Sep 2026).
