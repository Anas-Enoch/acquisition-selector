# Reproduction package: TORUS — reaction-wise scaling symmetries and measurement selection in SBML models

Author: Anas Enoch, Mohammed VI University of Sciences and Health (UM6SS), Casablanca, Morocco.
Package version 1.2.0, prepared 2 December 2026 and finalised for release on 11 December 2026, for the TORUS
manuscript in its state after revision patch 10 (patch 10 changed wording only; section numbers are those of patch 9).
Not yet published. The manuscript itself is not part of this package. `RELEASE_NOTES.md` lists what each version
added; `CITATION.cff` says how to cite the package. Version 1.1.0 added the comparison with the ODE-level scaling algebra,
per-model SBML checksums and a one-command reproduction script; version 1.2.0 adds the structural measurement
benchmark BM3 (Section 4).

## One command

```
./reproduce.sh            # about 15 min: every check below except the four long ones
./reproduce.sh --full     # adds the v4.4 guard scan, the desr cross-check, the census rerun and BM3 Part A (2-3 h more)
```

The script creates `venv/` with the pinned packages (Python 3.11 or later must be on the path as `python3`), then runs
`tests/reproduce.py`, which recomputes each result into `reproduce_out/`, compares it with the packaged file and prints
PASS or FAIL per check. It changes nothing in the package.

This folder is self-contained: it needs nothing outside it. It holds every script, specification, frozen record and per-model result that the
manuscript's figures rest on, and the 1058 curated SBML files of the census.

Every file sits at the path it has in the research repository, relative to this folder, except this README,
`requirements.txt`, `MANIFEST.csv`, `SHA256SUMS.txt`, `RELEASE_NOTES.md`, `CITATION.cff`, the SBML archive,
`checksums/`, `tests/`, `reproduce.sh` and the two licence files. Several scripts hard-code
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
| `torus_paper/review_2026-12-01/` | Comparison with the ODE-level scaling algebra (Hubert–Labahn): `ODE_SCALING_SPEC_v0.1.md` (with amendment A1), `ode_scaling.py`, results, summary, `compare_gate1.py` and its output, `desr_check.py` and its output, `desr_py3/` (Python 3 port of desr, Apache 2.0, with the diff from upstream), freeze records, `ODE_SCALING_RESULT_v0.1.md` |
| `lie/bm3/` | Structural measurement benchmark BM3: `BM3_SPEC_v1.0.md`, freeze records, `bm3.py` (Part A, Part B generation and comparison), `run_bm3.py`, Part A results (`bm3_A.jsonl`, `bm3_A_summary.txt`), `bm3_posthoc.py`, `BM3_RESULT_v1.0.md` |
| `bm3_sijl/` | BM3 with StructuralIdentifiability.jl: 450 Julia files, `manifest.txt`, `predictions.json`, `run_bm3.py`, raw results (`sijl_results.tsv`), `bm3_comparison.json`, `bm3_summary.txt`, `bm3_posthoc.txt` (run logs not included) |
| `RELEASE_NOTES.md`, `CITATION.cff` | What each package version added; citation metadata |
| `checksums/sbml_sha256.txt` | SHA-256 of each of the 1058 SBML files, one line per model |
| `tests/reproduce.py`, `tests/expected/`, `reproduce.sh` | One-command reproduction and its reference outputs |
| `torus_paper/review_2026-11-30/` | Exact rational recomputation (`EXACT_CENSUS_SPEC_v0.1.md`, `exact_census.py`, `FREEZE_2026-11-30.txt`, results, summary, post-hoc diagnostics, `EXACT_CENSUS_RESULT_v0.1.md`); the v4.4 correction (`apply_engine_v44.py`, `v44_guard_scan.py` and its output, `derive_v44_results.py`); the units comparison on the 626 models (`units_v44/`) |

## 2. Setup

Python 3.11 or later (NumPy 2.4 and SciPy 1.17 require it). The versions below are those of the author's environment when the package was built (macOS,
Python 3.14.4). The October 2026 census was run on macOS, but the package versions in use then were not recorded.
Binary wheels of every pinned version exist on PyPI for CPython 3.11 to 3.14 on macOS (Apple silicon and Intel),
Linux (x86_64) and Windows (checked 11 December 2026), so nothing is compiled; the first run downloads about 45 MB.
`reproduce.sh` is a POSIX shell script; on Windows, install the requirements and run `python tests/reproduce.py`.

```
python3 -m venv venv
venv/bin/pip install -r requirements.txt
tar -xJf biomodels_cache_ebi_full.tar.xz
```

The last command creates `biomodels_cache_ebi_full/`. `sha256sum -c checksums/sbml_sha256.txt` (on macOS,
`shasum -a 256 -c checksums/sbml_sha256.txt`) checks every SBML file. The same values are in the `sha256` field of the
census records:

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

Section and table numbers refer to the manuscript after patch 7.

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

**Independent identifiability comparison, BM2-B (Sections 4.7 and 6.3, Table 5).** The specification and its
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

**Comparison with the ODE-level scaling algebra (Sections 4.6 and 6.2).** For each of the 626 analysed
models, the ODE is rebuilt with exact rationals; for the 487 rational models, the full diagonal scaling algebra is
computed by Hubert and Labahn's method with FLINT and compared with the reaction-wise algebra. When expansion exceeds
the size bound or 3 GiB, a certified upper bound (Euler identity at random points modulo 2^31 − 1) is used instead.
About 4 min with two processes:

```
python3 torus_paper/review_2026-12-01/ode_scaling.py --repo . --out ode.jsonl --jobs 2
python3 torus_paper/review_2026-12-01/ode_scaling.py --repo . --summarize ode.jsonl
python3 torus_paper/review_2026-12-01/compare_gate1.py ode.jsonl lie/runs/ebi_user_full_v44_derived/torus_results.jsonl
```

Expected: the summary of `ode_scaling_summary.txt` — equality in 482 of 487 rational models in both regimes; exact gaps
in BIOMD 320, 321, 463 and 863; BIOMD 239 unresolved. Per-model records equal `ode_scaling_results.jsonl` except the
run time. The desr cross-check (slow; 120 s limit per model):

```
python3 torus_paper/review_2026-12-01/desr_check.py --repo . --desr torus_paper/review_2026-12-01/desr_py3 --scaling torus_paper/review_2026-12-01/ode_scaling_results.jsonl --out desr.jsonl --jobs 2
```

Recorded run (`desr_check.jsonl`, `desr_check_summary.txt`): identical lattice in all 421 models desr completed, 53
exactly computed models timed out (which ones depends on the machine), and the 12 models beyond the size bound are
refused before desr is called. `ODE_SCALING_RESULT_v0.1.md` summarises the comparison and its amendments; the code
versions and outputs of the stopped runs are in `superseded/`.

**Structural measurement benchmark, BM3 (Sections 4.8 and 6.4).** Specification frozen before any run. Part A (exact;
about 10 min with two processes) and the Part B comparison from the recorded tool verdicts:

```
python3 lie/bm3/bm3.py exact --repo . --out bm3_A.jsonl --jobs 2
python3 lie/bm3/bm3.py summary-a --a bm3_A.jsonl
python3 lie/bm3/bm3.py compare --out bm3_sijl
```

`compare` writes `bm3_comparison.json` and prints B1-B3; run it on a copy of `bm3_sijl/` to keep the packaged files.
Expected: A1 2337 of 2337 panels; A2 equal in every model with g_T = g_ODE; B1 0 contradictions in 447 runs; B2 124 of
149 models (FAIL, the frozen primary endpoint); B3 0 exceptions among 204. To rerun the tool (Julia with
StructuralIdentifiability.jl v0.5.34; about 3 h on a laptop): `cd bm3_sijl && python3 run_bm3.py --jobs 2 --julia
PATH_TO_JULIA` on a copy without `sijl_results.tsv`. `python3 lie/bm3/bm3_posthoc.py bm3_sijl bm2b_sijl/sijl_results.tsv`
gives the post-hoc analysis.

**Cross-source comparison (Sections 4.2 and 5.2).** The mirror-cohort results are in `lie/runs/v41_all/` and
`lie/runs/v42_subst/` (605 analysed). `lie/runs/ebi_user_full_v43/source_audit.json` is the output of
`lie/ebi_source_audit.py`, which needs the mirror files from <https://github.com/sys-bio/temp-biomodels> (not
included).

## 5. Checks run when this package was built

`./reproduce.sh --full` was run on a fresh copy of this folder (Linux, 2 cores, Python 3.13, versions from
`requirements.txt`), in parts (`--only`), on 1 December 2026 (v1.1.0); for v1.2.0 every default check and the BM3 Part A
recomputation were run again on 2 December 2026, and every default check once more on 11 December 2026 on a fresh
extraction of the release archive `torus-reproduction-1.2.0.tar.gz`. Every check passed:

| Check | Outcome |
|---|---|
| package checksums | 627 of 627 files match `SHA256SUMS.txt` |
| SBML checksums | 1058 of 1058 files match `checksums/sbml_sha256.txt` |
| census figures | `census_numbers.py` output identical, 62 lines (the run-time line excluded) |
| v4.4-derived results | rebuilt byte for byte |
| units comparison | csv and summary identical |
| exact rational recomputation | summary identical (628 models of the v4.3 run; run-time line excluded); 2.7 min |
| ODE-level comparison | 626 of 626 per-model records identical (run time excluded); 5.3 min |
| BM2-B comparison | totals identical; one run record differs, the BIOMD 863 timeout message (Section 6) |
| v4.4 guard scan (`--full`) | record for record identical; 2 min |
| census rerun with v4.3 (`--full`) | 1056 of 1058 records agree on status, dimensions, ranks, floors, selection sizes and synergy; BIOMD 579 and 723 time out at 240 s on this machine (Section 4); 37 min |
| desr cross-check (`--full`) | identical lattice in all 425 models desr completed (421 in the recorded run); 50 timed out at 120 s, 12 refused by the size bound; 79 min |
| BM3 comparison (v1.2.0) | comparison and summary identical: B1 0 contradictions, B2 124 of 149, B3 0 exceptions |
| BM3 Part A (`--full`, v1.2.0) | 622 of 622 per-model records identical (run time excluded); 5 min |

The ODE-level comparison was also run twice in full by its author (code v0.3 and v0.3.1), with identical records.

## 6. Known gaps

- **Platforms tested.** The checks of Section 5 were run on Linux only. The package has not been run end to end on
  macOS or Windows.
- **No full v4.4 rerun.** The v4.4 results are derived from the v4.3 run as Section 3 describes, not produced by
  rerunning the census on macOS.
- **Platform dependence.** On Linux, a few validity-gate verdicts differ from the macOS run (Section 4).
- **ODE-level comparison.** It covers the 487 rational models only. BIOMD 239 is unresolved (the exact computation
  exceeds 3 GiB and its constant π blocks the certified bound). desr finishes 421 of the 474 exactly computed models
  within 120 s on a 2-core machine; the set that times out depends on the machine.
- **BM2-B comparison file.** `bm2b_comparison.json` was written before the amendment-3a rerun of BIOMD 863 was appended
  to `sijl_results.tsv`. Recomputing the comparison therefore reports "timeout after 10800 s" for that run where the
  file says "timeout after 900 s". No count changes.
- **BM2-B raw logs.** The logs of the second batch of BM2-B runs were deleted before archiving (as reported in the
  manuscript).
- **BM3.** BIOMD 863 timed out in all three tool scenarios. The tool's run logs are not included. The tool runs
  were made on the owner's Mac with StructuralIdentifiability.jl v0.5.34; the Julia version was not recorded. This
  package recomputes their comparison, not the runs.
- **Mirror files.** The mirror SBML files used by the source audit and the mirror-cohort runs are not included.

## 7. Licences

Copyright 2026 Anas Enoch, except `torus_paper/review_2026-12-01/desr_py3/`:
- code (`*.py`, `*.jl`, `reproduce.sh`) is under the MIT License (`LICENSE_MIT.txt`);
- specifications, records, reports and results are under CC BY 4.0 (`LICENSE_CC_BY_4.0.txt`);
- `desr_py3/` is a Python 3 port of desr by Richard Tanburn (github.com/tanbur/desr, commit cbebb5db), under the
  Apache License 2.0 (`desr_py3/LICENSE`); the changes from upstream are in `desr_py3/CHANGES_FROM_UPSTREAM.diff`.

The SBML files in `biomodels_cache_ebi_full.tar.xz` come from BioModels and are redistributed unmodified under the
CC0 Public Domain Dedication, under which BioModels releases its models.
