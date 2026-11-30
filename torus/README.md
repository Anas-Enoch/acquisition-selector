# Reproduction package: TORUS — reaction-wise scaling symmetries and measurement selection in SBML models

Author: Anas Enoch, Mohammed VI University of Sciences and Health (UM6SS), Casablanca, Morocco.
Package version 1.0.0, prepared 30 November 2026 for the TORUS manuscript (state after revision patch 5). The
manuscript itself is not part of this package.

This folder is self-contained. The rest of this repository is the reproduction package of a different paper and is
not needed here. The folder holds every script, specification, frozen record and per-model result that the
manuscript's figures rest on, and the 1058 curated SBML files of the census.

Every file sits at the path it has in the research repository, relative to this folder, except this README,
`requirements.txt`, `MANIFEST.csv`, `SHA256SUMS.txt` and the SBML archive. Several scripts hard-code
these paths or check inputs by SHA-256. **Do not move or rename files.** All commands below are run from this folder.
`MANIFEST.csv` gives each file's role, size, SHA-256 and licence, and `SHA256SUMS.txt` verifies the whole folder:

```
sha256sum -c SHA256SUMS.txt
```

---

## Contents

1. [Layout](#1-layout)
2. [Setup](#2-setup)
3. [The census engine: v4.3 and v4.4](#3-the-census-engine-v43-and-v44)
4. [Reproducing the manuscript, item by item](#4-reproducing-the-manuscript-item-by-item)
5. [Checks run when this package was built](#5-checks-run-when-this-package-was-built)
6. [Known gaps](#6-known-gaps)
7. [Licences](#7-licences)

---

## 1. Layout

| Path | What it is |
|---|---|
| `biomodels_cache_ebi_full.tar.xz` | The 1058 curated SBML files (BIOMD0000000001–BIOMD0000001099) retrieved from EBI in October 2026, with the downloader's `provenance.json` |
| `lie/biomodels_torus.py` | Engine **v4.3** (SHA-256 `f50f5049…`), with which the census was run |
| `biomodels_torus.py` | Engine **v4.4** (SHA-256 `21131e7b…`): v4.3 plus one guard (Section 3) |
| `lie/TORUS_SPEC.md` | Specification and amendment log, v1 to v4.4 |
| `lie/TORUS_FREEZE*.sha256` | Code and specification hashes frozen at each engine version |
| `lie/runs/ebi_user_full_v43/` | Census results, EBI cohort, v4.3: per-model `torus_results.jsonl`, `torus_summary.json`, `counts.json`, `source_audit.json` |
| `lie/runs/ebi_user_full_v44_derived/` | The same results with the v4.4 exclusion applied. **Every census figure in the manuscript comes from this file.** |
| `lie/runs/v41_all/`, `lie/runs/v42_subst/` | Earlier runs on the public mirror cohort (v4.1, and v4.2 recomputation), used for the cross-source comparison |
| `lie/TORUS_BM1_RESULTS.md` | Report of the mirror-cohort census |
| `lie/ebi_source_audit.py` | Semantic comparison of the EBI files with the mirror files |
| `lie/bm2a_exceptions.py`, `lie/bm2/BM2A_REPORT.md`, `lie/bm2/EXCEPTION_REGISTER.json`, `lie/bm2/SYMMETRY_CERTIFICATES.json`, `lie/bm2/light385.py`, `lie/bm2/light426.py` | Exception audit (BM2-A) |
| `lie/bm2/BM2B_SPEC.md`, `lie/bm2/BM2B_FREEZE*.sha256`, `lie/bm2/BM2B_STATUS.md`, `lie/bm2/bm2b_sijl.py`, `lie/bm2/bm2b_strikepy.py` | Independent identifiability comparison (BM2-B): frozen specification, amendments, scripts |
| `bm2b_sijl/` | BM2-B with StructuralIdentifiability.jl: one Julia file per model and scenario, `manifest.txt`, `predictions.json`, runners, raw results (`sijl_results.tsv`), logs, comparison (`bm2b_comparison.json`) |
| `lie/bm2/sijl_user_run1/`, `lie/bm2/sijl_user_run2/`, `lie/bm2/bm2b_strikepy_runs/` | Raw outputs of the BM2-B runs |
| `torus_paper/analysis/census_numbers.py` | Recomputes every census figure of the Results section from a results file |
| `torus_paper/review_2026-11-29/units_vs_g.py` | Comparison with dimensional analysis |
| `torus_paper/review_2026-11-30/` | Exact rational recomputation (`EXACT_CENSUS_SPEC_v0.1.md`, `exact_census.py`, `FREEZE_2026-11-30.txt`, results, summary, post-hoc diagnostics, `EXACT_CENSUS_RESULT_v0.1.md`); the v4.4 correction (`apply_engine_v44.py`, `v44_guard_scan.py` and its output, `derive_v44_results.py`); the units comparison on the 626 models (`units_v44/`) |

## 2. Setup

Python 3.11 or later (NumPy 2.4 and SciPy 1.17 require it). The versions below are those of the author's environment when the package was built (macOS,
Python 3.14.4). The October 2026 census was run on macOS, but the package versions in use then were not recorded.

```
python3 -m venv venv
venv/bin/pip install -r requirements.txt
tar -xJf biomodels_cache_ebi_full.tar.xz
```

The last command creates `biomodels_cache_ebi_full/`. To check that every SBML file is byte-identical to the one the
census analysed, compare it with the `sha256` field of its census record:

```
venv/bin/python -c "import json,hashlib; R=[json.loads(l) for l in open('lie/runs/ebi_user_full_v43/torus_results.jsonl')]; print(sum(hashlib.sha256(open('biomodels_cache_ebi_full/'+r['file'],'rb').read()).hexdigest()==r['sha256'] for r in R), 'of', len(R))"
```

The expected output is `1058 of 1058`. Below, `venv/bin/python` is written `python3`.

BM2-B also needs Julia (1.13 was used) with StructuralIdentifiability.jl v0.5.34, and, for the StrikePy part,
Python 3.11 with StrikePy at commit `26386200d116077158d37f5ade7bea1c219d8692`.

## 3. The census engine: v4.3 and v4.4

The census was run once, with v4.3 and random seed 20261011, on macOS. Its results are in
`lie/runs/ebi_user_full_v43/`.

After the census, the exact recomputation showed a scope error in v4.3. `fix_exponents` substitutes every symbol of an
exponent by its model value. In BIOMD 225 and 236 (Westermark 2003), the dynamic species FBP appears in the Hill
exponent of the PFK rate law, so v4.3 froze FBP at its initial concentration in both rate laws that contain it, and
the system it analysed was not the declared ODE.

v4.4 adds a single guard. A model in which a species that an active reaction changes appears in an exponent is
skipped as "dynamic species in an exponent". Nothing else changes, as the diff produced by `apply_engine_v44.py`
shows.

`v44_guard_scan.py` runs v4.4's `load` and `fix_exponents` on all 1058 files. The guard fires on three:
- BIOMD 225 and 236;
- BIOMD 633, which v4.3 had already skipped as "non-linear weight constraint".

On every other file v4.4 follows the v4.3 code path with the same per-model seed, so its results are the v4.3 results.
`derive_v44_results.py` therefore writes `lie/runs/ebi_user_full_v44_derived/torus_results.jsonl`: the v4.3 file
with those three records replaced and every other line copied byte for byte. That gives 626 analysed, 423 skipped,
7 at the time limit and 2 libSBML crashes.

The full census has not been rerun with v4.4 (see Section 6).

## 4. Reproducing the manuscript, item by item

Section and table numbers refer to the manuscript after patch 5.

**Census figures (Sections 5.1–5.6, Tables 2 and 3, Discussion).** All counts, shares, medians and quartiles, the
gate outcomes and the selection counts:

```
python3 torus_paper/analysis/census_numbers.py lie/runs/ebi_user_full_v44_derived/torus_results.jsonl
```

The command prints, for example, `analysed 626`, `param_acting_dim>0 ... 582 / 626` and `floor_conc>0: 264`.
Running it on `lie/runs/ebi_user_full_v43/torus_results.jsonl` gives the pre-correction figures for 628 models.
The rows of Table 2 (models not analysed) are the `reason` counts of the derived file:

```
python3 -c "import json,collections; R=[json.loads(l) for l in open('lie/runs/ebi_user_full_v44_derived/torus_results.jsonl')]; print(collections.Counter(r['status'] for r in R)); print(collections.Counter(r.get('reason') for r in R if r['status']=='skipped'))"
```

**The census run itself.** About 0.55 h on one macOS machine (median 1.3 s per model, 240 s limit):

```
python3 lie/biomodels_torus.py --sbml biomodels_cache_ebi_full/BIOMD*.xml --out rerun_v43 --timeout 240 --seed 20261011
```

Use `biomodels_torus.py` (v4.4) in place of `lie/biomodels_torus.py` for the corrected engine, and `--resume` to
continue an interrupted run. Dimensions, ranks, floors, panels, selection and synergy counts do not depend on the
platform. A few validity-gate outcomes do (Section 5.2): on Linux, BIOMD 579 and 723 time out, BIOMD 704, 985 and,
in our checks, 182 change their gate-2 verdict, and the steady-state numeric dimension of BIOMD 385 differs.

**The v4.4 exclusion (Sections 4.1–4.2).** About 2 min:

```
python3 torus_paper/review_2026-11-30/v44_guard_scan.py . biomodels_torus.py scan.jsonl
python3 torus_paper/review_2026-11-30/derive_v44_results.py .
```

`scan.jsonl` should equal `torus_paper/review_2026-11-30/v44_guard_scan.jsonl` record for record. The second command
rewrites `lie/runs/ebi_user_full_v44_derived/torus_results.jsonl` with identical bytes (SHA-256 `7a3cfdfc…`).
`v44_guard_scan.py` checks the v4.4 hash.

**Exact rational recomputation (Section 2.3).** The twelve integers per model (dim 𝔤, parameter-acting dimension,
concentration rank, concentration-and-flux rank and the two floors, in each regime) are recomputed over ℚ with FLINT
and compared with v4.3. `exact_census.py` was frozen before it was run (`FREEZE_2026-11-30.txt`). It checks for engine
v4.3 at `<repo>/biomodels_torus.py`, so it needs a small tree that contains v4.3 at that place:

```
mkdir -p ../v43tree/lie/runs
cp lie/biomodels_torus.py ../v43tree/
ln -s "$PWD/lie/runs/ebi_user_full_v43" ../v43tree/lie/runs/ebi_user_full_v43
ln -s "$PWD/biomodels_cache_ebi_full" ../v43tree/biomodels_cache_ebi_full
python3 torus_paper/review_2026-11-30/exact_census.py --repo ../v43tree --out exact.jsonl
python3 torus_paper/review_2026-11-30/exact_census.py --repo ../v43tree --summarize exact.jsonl
```

The full run takes about 2 min. Expected outcome: 7,536 of 7,536 integers equal to v4.3 under both readings of the
decimals, as in `exact_census_summary.txt`. `--only FILE1,FILE2` runs a subset.
`exact_census_posthoc.py` gives the post-hoc diagnostics (written after the run; see `EXACT_CENSUS_RESULT_v0.1.md`).

**Comparison with dimensional analysis (Sections 2.4 and 5.3).**

```
python3 torus_paper/review_2026-11-29/units_vs_g.py lie/runs/ebi_user_full_v44_derived/torus_results.jsonl biomodels_cache_ebi_full units
```

`units.csv` and `units_summary.txt` should equal the files in `torus_paper/review_2026-11-30/units_v44/`. The species
test gives 329 of 625 models (dynamic) and 566 of 625 (steady state).

**Exception audit, BM2-A (Sections 4.5 and 6.1, Table 4).** The 12 models whose numeric Lie algebra differed from
𝔤 are adjudicated in 60-digit arithmetic:

```
python3 lie/bm2a_exceptions.py --engine lie/biomodels_torus.py --cache biomodels_cache_ebi_full --models 217 246 293 320 321 385 426 463 608 863 1022 1042 --out bm2a_out
```

The original run used the mirror files. The source audit found the EBI and mirror files semantically identical. The
recorded outputs are `lie/bm2/EXCEPTION_REGISTER.json` and `lie/bm2/SYMMETRY_CERTIFICATES.json`, and
`lie/bm2/BM2A_REPORT.md` explains the labels. `light385.py` and `light426.py` are the targeted follow-ups for
BIOMD 246, 385 and 426. They contain the absolute paths of the environment in which they were run and need those
paths edited before use.

**Independent identifiability comparison, BM2-B (Sections 4.6 and 6.2, Table 5).** The specification and its
amendments are frozen by `lie/bm2/BM2B_FREEZE*.sha256`.

- Regenerate the Julia files and predictions:

  ```
  python3 lie/bm2/bm2b_sijl.py generate --engine lie/biomodels_torus.py --cache biomodels_cache_ebi_full --models <the 21 rational models> --out bm2b_sijl_new
  ```

  The models are listed in `bm2b_sijl/manifest.txt`.
- Run them: `cd bm2b_sijl && python3 run_bm2b_resume.py --timeout 900`. This calls `julia`, one process per file, and
  appends to `sijl_results.tsv`.
- Recompute the comparison from the recorded verdicts:

  ```
  python3 lie/bm2/bm2b_sijl.py compare --out bm2b_sijl --results bm2b_sijl/sijl_results.tsv
  ```

  This prints the H1/H2/H3 summary: 37 completed runs and no contradictions. The per-run counts behind Table 5
  are in `bm2b_sijl/bm2b_comparison.json`.

**Cross-source comparison (Sections 4.2 and 5.2).** The mirror-cohort results are in `lie/runs/v41_all/` and
`lie/runs/v42_subst/` (605 analysed). `lie/runs/ebi_user_full_v43/source_audit.json` is the output of
`lie/ebi_source_audit.py`, which needs the mirror files from <https://github.com/sys-bio/temp-biomodels> (not
included).

## 5. Checks run when this package was built

Each check below ran on the packaged files in a fresh Linux environment (Python 3.13, versions from
`requirements.txt`):

- All 1058 SBML files in the archive have the SHA-256 recorded by the census.
- `census_numbers.py` on the derived results gives the same output as on the author's machine. The one exception is
  the last digits of a floating-point sum of run times.
- `units_vs_g.py` reproduces `units_v44/units_vs_g.csv` and `units_vs_g_summary.txt` byte for byte.
- `derive_v44_results.py` reproduces the derived results file byte for byte.
- `v44_guard_scan.py` on all 1058 files reproduces `v44_guard_scan.jsonl` record for record.
- `exact_census.py` on BIOMD 27, 182 and 574 reproduces the recorded exact integers.
- Engine v4.4 on BIOMD 27 and 574 reproduces every substantive field of their census records, and it skips BIOMD 225
  with the new reason.
- `bm2b_sijl.py compare` reproduces `bm2b_sijl/bm2b_comparison.json` except one error message (see Section 6).

## 6. Known gaps

- **No full v4.4 rerun.** The v4.4 results are derived from the v4.3 run as Section 3 describes, not produced by
  rerunning the census on macOS.
- **Platform dependence.** On Linux, a few validity-gate verdicts differ from the macOS run (Section 4).
- **BM2-B comparison file.** `bm2b_comparison.json` was written before the amendment-3a rerun of BIOMD 863 was appended
  to `sijl_results.tsv`. Recomputing the comparison therefore reports "timeout after 10800 s" for that run where the
  file says "timeout after 900 s". No count changes.
- **BM2-B raw logs.** The logs of the second batch of BM2-B runs were deleted before archiving (as reported in the
  manuscript).
- **Mirror files.** The mirror SBML files used by the source audit and the mirror-cohort runs are not included.

## 7. Licences

The terms of the repository's root `LICENSE.md` apply to this folder:
- code (`*.py`, `*.jl`) is under the MIT License (`LICENSE_MIT.txt`);
- specifications, records, reports and results are under CC BY 4.0 (`LICENSE_CC_BY_4.0.txt`).

The SBML files in `biomodels_cache_ebi_full.tar.xz` come from BioModels and are redistributed unmodified under the
CC0 Public Domain Dedication, under which BioModels releases its models.
