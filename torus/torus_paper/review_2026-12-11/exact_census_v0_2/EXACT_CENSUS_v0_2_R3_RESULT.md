# TORUS exact census v0.2, part R3 — result

11 December 2026. Acceptance check R3 of CA-1 v1.0, run under `EXACT_CENSUS_v0_2_R3_SPEC.md`
(SHA-256 `b7f11f0717d8f6ac3ec47b81da58d7495e7ae8e97571aeeb2a9229125f269347`). Nothing else of census v0.2 was run.
No engine, record, frozen text or manuscript file was changed. No commit.

## Verdict

**R3 PASSES.** For all 625 completed v4.5 records, the set of blocked reactions recomputed by the census equals
`blocked_reactions` in the record. 0 mismatches, 0 unevaluable models.

## Order of events (UTC)

| Time | Event |
|---|---|
| 18:41:02 | Specification saved to the repository (file time on the Mac); no census code existed |
| 18:42:54 | Script, toy check and extra code checks hashed into `FREEZE_R3_2026-12-11.txt`; no cohort result existed |
| 18:43:21 | Cohort run started with the frozen script (SHA-256 `b556a3df…`, printed by the run); it took 24.1 s |

The script was not changed after the freeze.

## Before the run

- **Toy check (specified):** `TOY_A` {R1}, `TOY_B` {R3}, `TOY_C` {R3}, `TOY_D` {}, `TOY_E` {}, all as recorded
  (`toy_check.json`).
- **Extra code checks (not in the specification, all as intended; `precheck_extra.json`):** `TOY_F` and `TOY_G` run;
  `TOY_F_IA` refused (U3, reference set by an initial assignment); four Level 3 inputs written for the purpose (blocked
  sets {}, {R1, R2}, {} with an exactly cancelling reaction excluded from the columns); refusals for an absent Level 3
  stoichiometry (U3), an absent Level 3 `constant` (U4), an undeclared species (U2) and a `NaN` stoichiometry (U3).
  The fixtures are all Level 2; these checks were added because 65 of the 625 models are Level 3.

## Cohort result

| Quantity | Value |
|---|---|
| completed v4.5 records evaluated | 625 (Level 2: 560, Level 3: 65) |
| SBML files whose SHA-256 equals the record's `sha256` | 625 of 625 (no U1) |
| match / mismatch / unevaluable | 625 / 0 / 0 |
| models with a non-empty blocked set | 225, holding 1392 reactions (the same totals as R2 found in the records) |
| of these, models with every column of N blocked (ker N = 0) | 47 |
| models with some but not all columns blocked | 178 |
| largest blocked set | 74 of 102 reactions, BIOMD 175 |
| largest N | 194 × 576, BIOMD 574 (6.5 s) |
| internal methods (rank deletion, integer nullspace) disagreeing | 0 |
| secondary: columns of N ≠ record `n_reactions` | 0 of 625 |

Environment: cloud machine, Python 3.13.18, python-flint 0.9.0, expat 2.9.0. The SBML files read there are the
cloud copies; each was checked against the hash the Mac engine recorded for the file it read.

## What this establishes

The blocked sets in the v4.5 records equal those computed by separate code from the written definition of CA-1
v1.0: attribute decimals read as exact decimals and summed exactly, rows and columns as in section 2 item 1, and the
rank-deletion form of section 1. The census read the species attributes from the XML (the engine uses libSBML),
parsed with `xml.dom.minidom` (the engine uses ElementTree), and decided blocking by FLINT integer ranks and an
integer nullspace (the engine uses SymPy row reduction).

## What it does not establish

- **Shared author and shared definition.** Claude wrote both implementations from the same text. A misreading of the
  definition common to both would not be detected. Both also rest on Python's expat parser.
- **BIOMD 579** has no blocked set in the v4.5 run (analysis timeout) and was not evaluated.
- **Completeness of B.** CA-1 section 2 item 5 records that B does not contain every flux that is zero at every steady
  state; this check does not touch that.
- **The rest of census v0.2** (reduced-pool steady rank and floor) was not run. BM3 Part A and patch 11 are pending.

## State of the acceptance checks

| Check | State |
|---|---|
| R1 | Failed on BIOMD 579's status (Addendum A1; Option 1 recorded) |
| R2 | Passed |
| R3 | **Passed** (this note) |
| R4 | Passed |

R1 remains failed, so the acceptance run is not a pass. Option 1 settles which records are used; it does not change
this.

## Rerun on the Mac (optional; needs python-flint in `.venv`)

```
cd /Users/nour/Desktop/Springer/Pathway_Identifiability/github.pathway
mkdir -p lie/runs/r3_census_mac
.venv/bin/python torus_paper/review_2026-12-11/exact_census_v0_2/exact_census_v0_2_r3.py run lie/runs/ebi_user_full_v45/torus_results.jsonl biomodels_cache_ebi_full lie/runs/r3_census_mac
```

## Files (`torus_paper/review_2026-12-11/exact_census_v0_2/`)

`EXACT_CENSUS_v0_2_R3_SPEC.md`, `exact_census_v0_2_r3.py`, `toy_check.json`, `precheck_extra.json`,
`FREEZE_R3_2026-12-11.txt`, `run/exact_census_v0_2_r3_results.jsonl`, `run/exact_census_v0_2_r3_summary.json`,
`run/census_run.log`, this note, `HASHES_R3.txt`.

**What changed:** the census specification, script, freeze record, results, this note and the hash list are new
files; no existing file was modified.
**What remains open:** BM3 Part A; patch 11; the rest of census v0.2; the owner's review of the nine implementation
readings; the cause of the float shifts in 211 files.
**The next check:** none started. BM3 Part A and patch 11 wait for the owner.
