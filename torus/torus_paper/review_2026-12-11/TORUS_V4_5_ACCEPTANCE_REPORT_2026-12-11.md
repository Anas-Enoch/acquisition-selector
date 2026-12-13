# TORUS engine v4.5 — acceptance report for the full run (CA-1 v1.0, section 3)

11 December 2026. Evaluates the records of the full v4.5 run made on the owner's Mac. Nothing here changes the engine,
the frozen amendment, the manuscript or the reproduction package. No commit.

**Outcome: R1 FAILS on one file (BIOMD 579). R2 passes. R3 is not evaluated. R4 passes.**
The run is therefore not accepted as it stands. How the R1 exception is handled is the owner's decision (section 6).

## 1. Inputs

| File | SHA-256 |
|---|---|
| `biomodels_torus_v4_5.py` (engine; equals `code_sha256` in the run summary) | `7cf19f2ba50176bb09c607c7789d6442ae082936eaa29b1ce7cb468249950f52` |
| `lie/runs/ebi_user_full_v45/torus_results.jsonl` (1058 records) | `502374c295f14b15f7b67dc5aa863d618fe3a2c6a0f99c3e7f7ae35e6ceb96be` |
| `lie/runs/ebi_user_full_v45/torus_guard.jsonl` (1056 lines) | `b83bc221d3438e70e5196d77afbfdd0edb6b1791085b10745e5b1385652c988d` |
| `lie/runs/ebi_user_full_v45/torus_summary.json` | `80e0df088096c1bdbe1e4b19b2268c27c546ecf52b3bc358b90c236a26e8cfc4` |
| `lie/runs/ebi_user_full_v44_derived/torus_results.jsonl` (reference, 1058 records) | `7a3cfdfc9ad429751a0eac4af4ab6edba2fb45d67eff5733f962a9be6745cb29` |
| `TORUS_CORRECTIVE_AMENDMENT_CA1_v1.0.md` (unchanged) | `4620fff1e70fc4115becec4a0c54694d8ce35c931660f4a6643a91d441c7ea9b` |

Run settings read from the summary: seed 20261011, engine version 4.5, `test_hook: null`. No record carries a test hook.
The `--jobs` value of the run is not recorded in the output files.
The records were evaluated on a cloud machine from copies whose hashes equal the Mac files. The evaluation reads
records only (`acceptance_R1_R4.py`, standard library).

## 2. Unit tests on the Mac

`tests_v4_5/test_report_mac.json`: 13 of 13 PASS, the three persistence tests and the v4.4-field comparison
(718 values over 8 fixtures) included. The outcomes and notes equal the cloud report.

## 3. R1 — status and v4.4-defined fields against the v4.4-derived records

| | v4.4-derived | v4.5 run |
|---|---|---|
| analysed (`ok`) | 626 | 625 |
| skipped | 423 | 423 |
| timeout | 7 | 8 |
| crash | 2 | 2 |

- **Status changed in one file: BIOMD 579**, `ok` (189.2 s) under v4.4, `timeout 240s` under v4.5, phase `analysis`,
  guard completed. No other status or reason changed.
- In the other 1057 files, every key of the v4.4-derived record outside the three groups below has an equal value in
  the v4.5 record: **0 substantive differences**. Values are compared with `==`, with no tolerance.
- Gate outputs (`numeric_check`, `trajectory_check`, `parse_check`, `gap`): 792 values differ, in 212 files. All 792
  are floating-point numbers in six keys: the two singular values around the numerical rank gap (789 values) and three
  trajectory errors (BIOMD 175, 334, 588). The largest relative difference in a kept singular value is 8.3e-11.
  **No gate verdict, dimension, count or status inside a gate differs in any file.**
- Run time differs, as expected. The bookkeeping key `derived_from_v43_status` (BIOMD 225, 236, 633) exists only in
  the derived records.
- BIOMD 225, 236 and 633 are the three files whose v4.4 records were derived rather than run. Their v4.5 records, from
  an actual run, equal the derived ones in every substantive field.

Reading used, for the owner to confirm: the rounding-level floats inside the gates are not "substantive fields" in the
manuscript's sense (dimensions, floors, panels, selection and synergy counts), and no gate outcome changed. The R1
failure is the status of BIOMD 579 and nothing else. The manuscript lists 579 as platform-dependent only as a timeout
on Linux; a timeout on macOS is not covered by that sentence.

## 4. R2, R3, R4

**R2 passes.** 625 analysed models; 400 have no blocked reaction. In all 400 the reduced-pool rank, floor, synergy
pairs and parameter selection equal the formal ones; no reduced-pool field is missing. 225 models have at least one
blocked reaction (1392 reactions).

**R3 is not evaluated.** It needs the exact census v0.2 (attribute decimals summed exactly, FLINT), which is step 4
of the order of work and does not exist yet. Exploratory only: the 11 December probe gives the same blocked set and
the same reduced-pool floor in 625 of 625 analysed models, but that probe builds N from the float sums, so it is not
the R3 comparison.

**R4 passes.**

| Check | Result |
|---|---|
| every record carries `guard_status` | 1058 of 1058: completed 1054, incomplete 2, not_completed 2 |
| (a) no entry in either guard list, records and guard file | none, in 162 799 compared pairs |
| (b) analysed files: completed, both lists empty, not flagged unsupported | 625 of 625 |
| (c) `incomplete` only on skipped files | BIOMD 40 (skipped, variable stoichiometry; 1 pair, `stoichiometryMath`, 15 compared) and BIOMD 437 (skipped, events; 24 pairs, `stoichiometryMath`, 83 compared) |
| (d) `not_completed` only on BIOMD 429 and 499, status `crash` | yes, both `worker died (exit code -11)` in the preflight |
| (d) the seven v4.4 timeouts that time out again carry a completed guard | all seven (BIOMD 205, 469, 470, 471, 472, 473, 907); BIOMD 579 also carries a completed guard |
| stored guard result for every completed or incomplete record; clock order | 1056 of 1056; launch ≤ comparison start ≤ acknowledgement in all |

## 5. Diagnostic on BIOMD 579 (EXPLORATORY, not an acceptance run)

BIOMD 579 alone, one job, limit 1800 s, both engines one after the other on the same cloud machine, seed 20261011.

| | v4.4 | v4.5 |
|---|---|---|
| status | ok | ok |
| run time | 432.3 s | 589.5 s (ratio 1.364) |

- Between the two engines on the same machine: 0 substantive differences and 0 gate-output differences.
- Against the Mac's v4.4 record: 0 substantive differences; 12 rounding-level gate floats differ, under both engines alike.
- New fields for 579 in this diagnostic: guard completed (554 pairs), 97 of 167 reactions blocked, reduced-pool rank
  182 and floor 0 (equal to the formal ones), reduced-pool greedy panel of 172 (same size as the formal one, stalled).
- 189.2 s × 1.364 = 258 s. This is an extrapolation from another machine, not a measurement on the Mac. It says the
  added reduced-pool selection alone is enough to cross 240 s, without contention between jobs.

What this does and does not show. It shows that v4.5 does not alter any v4.4 quantity of BIOMD 579 when the limit is
not binding. It does not turn the R1 failure into a pass: the acceptance run is the 240 s run on the Mac.

## 6. Decision for the owner

Under the v4.5 run, 579 is not analysed. If the v4.5 records replaced the v4.4-derived ones as the census of record,
these census numbers would move: analysed 626 → 625 ("626" stands on 16 lines of the manuscript sources); steady-state
median dimension 8.5 → 8; steady-state maximum dimension 182 → 113 (the maximum is BIOMD 579); parameter-acting steady
symmetry 622 of 626 → 621 of 625; dynamic symmetry 599 of 626 → 598 of 625; the summary's steady stall share
0.198 → 0.197; every other denominator by one. No other three-decimal share in the run summary changes.

Three ways to handle it, none taken here:

1. **Census of record stays the v4.4-derived records (626); v4.5 supplies the new fields on 625 models.** BIOMD 579 is
   reported as the one model whose reduced-pool quantities were not obtained within the limit, and R1 as failed on its
   status. No rule changes after the result.
2. **The v4.5 run becomes the census of record (625).** Literal, but it rewrites the census numbers above for a
   time-budget reason and leaves the benchmark cohorts on a different basis from the census.
3. **Amend the time rule and rerun (CA-1 amendment, engine v4.6):** the v4.4-defined analysis keeps the 240 s limit and
   its record is stored before the reduced-pool computation starts, which gets its own limit. One run then carries
   both. This is a change to a frozen rule made after seeing the result and has to be labelled as such.

## 7. Files

`tests_v4_5/acceptance/`: `acceptance_R1_R4.py`, `acceptance_R1_R4.json`, `diag_579_compare.py`,
`diag_579_compare.json`, `diag_579/` (README, the two records), `HASHES_ACCEPTANCE.txt`.

**What changed:** this report and the acceptance files are new; no existing file was modified.
**What remains open:** the owner's decision on BIOMD 579; R3 (needs the exact census v0.2); BM3 Part A; patch 11; the
owner's review of the nine implementation readings.
**The next check:** v4.5 on BIOMD 579 alone on the Mac with one job and the 240 s limit, to measure the run time there.
