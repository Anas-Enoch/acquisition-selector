# Cohort driver v1 — erratum E1 to the specification and the qualification expectations

12 December 2026. Append-only. Recorded and hashed **before any driver code exists**. Found while I prepared the case-table
builder, by reading the frozen dry-run maps (`SYMBOL_MAPS_DRYRUN_v0.2.json`). No driver output existed or was observed.
`COHORT_DRIVER_SPECIFICATION_v1.md` and `QUAL_EXPECTATIONS_DRIVER_v1.json` are not edited.

## 1. Defects

1. **Q11 count.** The frozen dry run holds 492 entries (450 BM3, 42 BM2-B), not 494. The two BIOMD 863 local copies have
   no entry. The expectation `q11.dry_run_entries` is corrected from 494 to **492**.
2. **Case table, local copies.** Specification §4 builds every map from the dry run, and stops the build on a missing
   entry. As written it would stop on the two local copies.

## 2. Rule added for the local copies [reading]

The populations record of the freeze (`COHORT_POPULATIONS_v0.2.json`, `julia.bm2b.local863_model_block_identical_to_frozen`)
states that the model block of each local copy is identical to that of its frozen original. Binding uses only the
names in that block. So the map of `bm2b_sijl/local863/BIOMD0000000863_S_<x>_local.jl` is the dry-run map of
`bm2b_sijl/BIOMD0000000863_S_<x>.jl`. The builder:
- checks the recorded `true` before it applies this rule;
- writes the source of each local map into the case table.

Everything else about the local copies stays as specified: their own hash, their own extraction record, side T v4.3.

## 3. Model and scenario source

The case table takes the model from the dry-run entry's `sbml` field (for example `BIOMD0000000012.xml`), not from the
file name, and the scenario from the file name (`_S_abs`, `_S_rel`, `_S_panel`, before `.jl` or `_local.jl`).

## 4. Corrected expectation (machine-readable: `QUAL_EXPECTATIONS_DRIVER_v1_ERRATUM_E1.json`)

`q11.dry_run_entries = 492`, plus `q11.local_copies_mapped_from_originals = 2`. The decision applies the corrected
value. The report states that the value as first typed (494) would fail.
