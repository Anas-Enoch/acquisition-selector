# TORUS engine v4.5 — acceptance report, Addendum A1

11 December 2026. Adds to `TORUS_V4_5_ACCEPTANCE_REPORT_2026-12-11.md`
(SHA-256 `f09bc8c0adc4ea334351ce6d896393b27e3bcbee0c67b8cf85b742a88556c3c4`), which is not modified.
Records the owner's decision on BIOMD 579 and three diagnostics run on the owner's Mac. No engine, frozen text,
manuscript or package file is changed. No commit.

## A1.1 Owner's decision (11 December 2026, 18:33): Option 1

- The census of record stays the v4.4-derived records: **626 analysed models**.
- The reduced-pool results of v4.5 are used for the **625 models that completed** in the full v4.5 run.
- **BIOMD 579 is explicitly marked as an analysis timeout** under v4.5.
- **R1 remains failed** on the status of BIOMD 579.
- The frozen 240 s rule of CA-1 v1.0 is left intact. The diagnostics below explain the exception; they do not remove it.
- Option 1 settles which records are used. **It does not turn the acceptance run into a pass.**

## A1.2 State of the acceptance checks

| Check | State |
|---|---|
| R1 | **Failed** on one file: BIOMD 579, `ok` under v4.4, `timeout 240s` (analysis phase) under v4.5. 0 substantive differences in the other 1057 files. |
| R2 | Passed (400 analysed models without a blocked reaction). |
| R3 | **Open.** Needs the exact census v0.2. |
| R4 | Passed, (a) to (d). |

## A1.3 Diagnostics on the Mac (EXPLORATORY; none is an acceptance run)

All three: the owner's Mac, `.venv`, one file, `--jobs 1`, seed 20261011, limit 240 s.

| | Engine | File | Result | Record (`torus_results.jsonl`), SHA-256 |
|---|---|---|---|---|
| D1 | v4.5 (`7cf19f2b…`) | BIOMD 579 | timeout, 240.2 s, phase `analysis`; guard completed, 554 pairs, both lists empty, guard interval 0.135 s; `test_hook: null` | `092fb2196dc5d5eb385f7ee4478fd0b7f39090e0a25ca6f7ce98ae3b6f1c0030` |
| D2 | v4.4 (`21131e7b…`) | BIOMD 579 | ok, 180.2 s (October record: 189.2 s) | `afa236027cf547ff6ce050bd904f12c46be0ce7e5345e0edaef7438239218b7e` |
| D3 | v4.5 (`7cf19f2b…`) | BIOMD 3 | ok, 1.1 s; guard completed | `e723882ba20fd7f68fbec60a6d68b99e8313fe640582f2c4ad4c3854c845c138` |

Output folders: `lie/runs/diag_579_v45_alone`, `lie/runs/diag_579_v44_alone`, `lie/runs/diag_003_v45_alone`.
Comparisons by `tests_v4_5/acceptance/diag_mac_compare.py` (values compared with `==`, run time excluded):

- **D2 against the October v4.4 record of BIOMD 579:** 91 of 91 values equal in both directions, the gate floats
  included.
- **D3 against the October v4.4 record of BIOMD 3:** 91 of 91 values equal, the four rank-gap floats included.
- **BIOMD 3 in the full v4.5 run against the same October record:** the four rank-gap floats differ in the last
  digits; nothing else differs.
- **D3 against BIOMD 3 in the full v4.5 run:** the same four floats and the three guard clock readings differ;
  nothing else.

## A1.4 What the diagnostics establish, and what they do not

Established:

1. BIOMD 579 times out under v4.5 within 240 s when run alone with one job. The number of parallel jobs in the full
   run is not the cause of the R1 failure.
2. BIOMD 579 completes under v4.4 on the same machine on the same day, in 180.2 s, with a record equal to the October
   one in every value. The v4.4 record used by the census of record is reproducible on the Mac.
3. From 1 and 2: on this machine the status change of BIOMD 579 is a difference between the two engines under the same
   limit. v4.5 computes the reduced-pool quantities inside that limit; v4.4 does not compute them.
4. For BIOMD 3, v4.5 reproduces every v4.4 value exactly when run alone, and the four rank-gap floats differ when the
   same model is part of the full run. For this model the shift depends on how the run was executed, not on the engine
   version.

Not established:

- **The cause of the float shifts in the other 211 files is unverified.** BIOMD 3 is one model of 212. No mechanism is
  claimed for the shifts.
- No run time of v4.5 on BIOMD 579 has been measured on the Mac beyond "more than 240 s".
- None of this bears on R3.

## A1.5 Notes for patch 11 (not decisions; for the owner's review)

- The formal quantities have 626 models and the reduced-pool quantities 625. A statement that sets a reduced-pool
  quantity beside its formal counterpart is like for like only on the 625 models that carry both.
- The cloud diagnostic of the main report (section 5: BIOMD 579 under a 1800 s limit) stays exploratory. Under
  Option 1 as recorded here, its reduced-pool values for BIOMD 579 are not used for any reported quantity.
- BIOMD 579 holds the largest steady-state algebra of the census (dimension 182) and 97 of its 167 reactions are
  blocked (11 December probe; cloud diagnostic). The largest count among the 625 completed models is 74 (BIOMD 175).
  The reduced-pool statements therefore leave out the model with the most blocked reactions.

## A1.6 Files

`tests_v4_5/acceptance/diag_mac_compare.py`, `diag_mac_compare.json`, `HASHES_ADDENDUM_A1.txt`.

**What changed:** this addendum and its three files are new; no existing file was modified.
**What remains open:** R3 (exact census v0.2); BM3 Part A; patch 11; the owner's review of the nine implementation
readings; the cause of the float shifts in 211 files.
**The next check:** the exact census v0.2 against `blocked_reactions` of the 625 analysed models.
