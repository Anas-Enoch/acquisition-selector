# TORUS enhancement record — addendum A1 (2026-11-29, 23:55 UTC)

## Finding: patch 2 was never applied on the Mac
These hashes were printed on the Mac at 23:44.

| File | Hash prefix | State |
|---|---|---|
| intro | `439b8c502b677083` | unchanged since October |
| methods | `e32ad5cec7eef781` | patch 1 only |
| bib | `0eeca406e13a6dca` | the October original |

The October patch 2 changes, listed below, existed only in the PDF of 15 Oct and in the claude.ai project copies:
- gate definitions;
- A7 (five gate-3 controls without a verdict);
- the integrator count per model;
- the `{de Boer}` and `{van der Walt}` names.

Patch 2 is re-delivered byte-identical (`apply_fixes_2.py`, sha256 `ab7b2e72254d9ca60464c3ce19da3875fea5aaf27d31a4fc54c3b0d1ec2aa914`).

## Units comparison result (E1)
- **Run:** `units_vs_g.py` (sha256 `7085b666…`) with `.venv/bin/python3 -I` against `lie/runs/ebi_user_full_v43/torus_results.jsonl` and `biomodels_cache_ebi_full/` (1059 files; 101 in `biomodels_cache_ebi/`).
- **Coverage:** 628 of 628 analysed models matched to an SBML file. BIOMD 27 is byte-identical in both cache folders.
- **Unit declarations:** 127 models complete, 500 partial, 1 none.
- **Species units** are defined in 627 models. They involve one free base dimension in 605 and none in 22.
- **Species test** (rigorous whatever the parameter units): g contains scalings no change of units produces in
  - 329 of 627 models (52.5%) in the dynamic regime;
  - 568 of 627 (90.6%) at steady state.
- **dim g > d_u test** (rigorous only for models with complete units): 94 of 127 dynamic, 124 of 127 steady state. This is not used in the text.
- **Status:** added after the census; descriptive.

## Patch 4 (`apply_fixes_4.py`, sha256 `0770c484af4d6cef481513e79ca6468cef349af14ff63b051482b27eed7d7e99`)
The patch requires the post-patch-3 files as its starting point, and writes nothing otherwise. It changes:
- Methods §2.4: the species-coordinate bound;
- Results §5.3: the counts above, stated as lower bounds and as added after the census;
- the Units limitation;
- Code availability: `units_vs_g.py` added.

**Full build** (TeX Live 2023):
- 23 pages;
- 0 errors and 0 undefined references or citations;
- 0 overfull boxes and 0 BibTeX warnings;
- pages 5, 6 and 14 were inspected.

## Expected hashes after patches 2 → 3 → 4

| File | Hash prefix |
|---|---|
| intro | `883225b0745544f6` |
| methods | `c04e824bd849702d` |
| results | `376a66e85c4d9d91` |
| discussion | `b5639526a7e8c38d` |
| main | `ee170040d3427de0` |
| bib | `9f5bc0c75857a0d4` |
