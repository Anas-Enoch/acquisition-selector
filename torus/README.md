# TORUS reproduction package, version 2.0.0

**For readers and reviewers of:** A. Enoch, "TORUS: reaction-wise scaling symmetries and measurement selection in SBML
models" (manuscript, 2026).

Author: Anas Enoch, Mohammed VI University of Sciences and Health (UM6SS), Casablanca, Morocco.

The package holds:
- the code;
- the specifications, frozen before each analysis was run;
- the per-model records;
- the checks that let you trace every quantity reported in the paper to the file it comes from.

The manuscript itself is not included.

> **In one sentence.** Run `./reconstruct.sh` to confirm, in about a minute, that the package is intact and that the
> paper's numbers follow from its records. Read `KNOWN_LIMITATIONS.md` before relying on any number. Read Section 2 to
> see what such a check can and cannot show.

**Do not move or rename files.** Several scripts hard-code paths or check their inputs by SHA-256.

---

## Contents

1. [Quick start](#1-quick-start)
2. [What a check can show: three kinds of reproducibility](#2-what-a-check-can-show-three-kinds-of-reproducibility)
3. [Where each result comes from](#3-where-each-result-comes-from)
4. [Re-running the computations](#4-re-running-the-computations)
5. [Layout](#5-layout)
6. [Failures, open questions and results that cannot be reproduced](#6-failures-open-questions-and-results-that-cannot-be-reproduced)
7. [What is not included](#7-what-is-not-included)
8. [Checks run when this version was built](#8-checks-run-when-this-version-was-built)
9. [Licences, privacy and citation](#9-licences-privacy-and-citation)

---

## 1. Quick start

You need Python 3.11 or later and an internet connection for the first run, which downloads about 45 MB of pinned
packages. All commands run from this folder.

```
sha256sum -c SHA256SUMS.txt        # macOS: shasum -a 256 -c SHA256SUMS.txt
./reconstruct.sh                   # creates venv/ from requirements.txt, then runs the record-level checks
```

On Windows, create the environment yourself and run the script directly:

```
python -m venv venv
venv\Scripts\pip install -r requirements.txt
venv\Scripts\python tests\reconstruct_records.py
```

**What you should see.** Nine lines, one per check, then a summary. Section 8 lists the outcome of every check when
this version was built.
- **PASS: package integrity, and the record-level checks of version 1.2.0.** The second covers the SBML checksums, the
  census figures, the v4.4-derived records, and the BM2-B and BM3 endpoints recomputed from the recorded tool verdicts.
- **SKIPPED: six checks.** Five read the manuscript text, which is not part of the package. One needs a file that is
  not redistributed (Section 7).
- **FAIL: the hash-manifest check, for a documented reason.** 11 freeze-record lines refer to superseded code that no
  longer exists anywhere (Section 6).

**If you have the manuscript sources** (for example as a reviewer), point the checks at them:

```
./reconstruct.sh --tex /path/to/manuscript/sources
```

The checks then also recompute the numbers quoted in the text, and look up every SHA-256 value printed in the paper.

---

## 2. What a check can show: three kinds of reproducibility

| Kind | What it means | How | Run when this version was built? |
|---|---|---|---|
| **Record reconstruction** | Recompute the paper's numbers from the frozen per-model records, and verify the records against the hashes frozen when they were made. | `./reconstruct.sh` | Yes (Section 8) |
| **Re-execution** | Run the computations again from the SBML files and compare the new records with the frozen ones. | `./reproduce.sh` for the original analyses; script-level instructions for the rest (Section 4) | No |
| **Historical results that cannot be reproduced** | Outcomes of past runs whose conditions are not recoverable, or whose evidence is missing. | — | Listed in `KNOWN_LIMITATIONS.md` |

The re-execution checks of the original analyses were last run on Linux on 1, 2 and 11 December 2026, on version
1.2.0 of this package (`docs/v1.2.0/README.md`, Section 5). The material added in 2.0.0 has recorded historical runs,
but it has not been re-executed from this package. That material is engine v4.5 and its acceptance run, exact census
v0.2, the reduced-pool BM3 recomputation and the semantic audit.

**Record reconstruction is not validation.** It shows that the numbers follow from the records and that the records
are intact. It does not show that the records are correct, or that running the computations again would give them.

Most of the code, records and checks were written with the assistance of an AI model (Claude, Anthropic) and reviewed
by the author. Agreement between such checks is not independent verification.

---

## 3. Where each result comes from

`TRACEABILITY.md` has one row per group of results. Each row gives the paper section, the records, the check that
reconstructs the result, how to re-execute it, and what cannot be reproduced. In short:

| Paper | Results | Main records |
|---|---|---|
| Sect. 4.2, Table 2 | 1058 files, 626 analysed, reasons for the rest | `lie/runs/ebi_user_full_v44_derived/torus_results.jsonl` |
| Sect. 5, Table 3 | Census: prevalence, floors, panels, selection | same file; `torus_paper/analysis/census_numbers.py` |
| Sect. 2.3 | Exact rational recomputation | `torus_paper/review_2026-11-30/` |
| Sect. 2.4, 5.3 | Comparison with dimensional analysis | `torus_paper/review_2026-11-30/units_v44/` |
| Sect. 4.5, 6.1, Table 4 | Exception audit BM2-A | `lie/bm2/` |
| Sect. 4.6, 6.2 | ODE-level scaling algebra; desr cross-check | `torus_paper/review_2026-12-01/` |
| Sect. 4.7, 6.3, Table 5 | StructuralIdentifiability.jl comparison BM2-B | `bm2b_sijl/`, `lie/bm2/` |
| Sect. 4.8, 6.4 | Structural measurement benchmark BM3 (primary endpoint failed) | `lie/bm3/`, `bm3_sijl/` |
| Suppl. S2–S5, S7 | Corrective amendment CA-1, engine v4.5, reduced pool, exact census v0.2 | `torus_paper/review_2026-12-11/`, `tests_v4_5/`, `lie/runs/ebi_user_full_v45/` |
| Sect. 4.9, 6.5, Table 6, Suppl. S8 | Post hoc semantic and modelling-contract audit | `torus_paper/review_2026-12-11/semantic_verification/` |

---

## 4. Re-running the computations

None of these was run when this version was built (Section 2).

- **Original analyses.** These are the census, the exact recomputation, the units and ODE-level comparisons, BM2-A,
  BM2-B and BM3.
  ```
  ./reproduce.sh            # about 15 min
  ./reproduce.sh --full     # 2-3 h more: census rerun with v4.3, v4.4 guard scan, desr cross-check, BM3 Part A
  ```
  Each check reruns a computation and compares its output with the packaged record. The guide is
  `docs/v1.2.0/README.md`, Sections 3 and 4.
- **Engine v4.5 and its acceptance checks** (`torus_paper/review_2026-12-11/ENGINE_v4_5_IMPLEMENTATION_NOTE.md`):
  ```
  python3 biomodels_torus_v4_5.py --sbml biomodels_cache_ebi_full/BIOMD*.xml --out rerun_v45 --seed 20261011 --timeout 240 --jobs 4
  python3 tests_v4_5/test_ca1_v4_5.py biomodels_torus_v4_5.py --v44 biomodels_torus.py --cache biomodels_cache_ebi_full --slow --out test_report.json
  ```
  The acceptance evaluation is `tests_v4_5/acceptance/acceptance_R1_R4.py`. The recorded acceptance run failed check R1
  because BIOMD 579 timed out at 240 s. Whether a rerun times out depends on the machine.
- **Exact census v0.2.** Run `exact_census_v0_2_r3.py run RECORDS.jsonl SBML_DIR OUT_DIR` and
  `exact_census_v0_2_reduced.py run --repo . --records … --r3 … --out …`, in
  `torus_paper/review_2026-12-11/exact_census_v0_2/`. The specifications were frozen before the runs. The exact command
  lines were not recorded.
- **BM3 Part A on the reduced pool.** Run `bm3_partA_reduced.py run --repo . --records … --out …`, in
  `torus_paper/review_2026-12-11/bm3_partA_reduced/`.
- **Semantic audit.**
  - The production run executed 10,310 tasks in four passes on a Linux cloud machine. It charged 16,496 s of a
    24-hour budget.
  - It needs the reference simulators libRoadRunner 2.12.0 and COPASI 4.49.313 (`ENVIRONMENT.md`).
  - It is not packaged as a one-command run. Start from
    `semantic_verification/cohort_protocol/production/PRODUCTION_AUDIT_REPORT_2026-12-13.md` and the driver and
    operations specifications it cites.
- **StructuralIdentifiability.jl analyses (BM2-B, BM3 Part B).** These need Julia with StructuralIdentifiability.jl
  v0.5.34. BM3 Part B takes about 3 h on a laptop. See `docs/v1.2.0/README.md`, Section 4.

Extract the SBML files first: `tar -xJf biomodels_cache_ebi_full.tar.xz`. The `sbml` check of `reconstruct.sh` also
extracts them.

---

## 5. Layout

Every file sits at the path it has in the research repository, so that the scripts find their inputs.

| Path | What it is |
|---|---|
| `biomodels_cache_ebi_full.tar.xz`, `checksums/` | The 1058 curated SBML files (BioModels, retrieved from EBI in October 2026) with per-file SHA-256 |
| `lie/biomodels_torus.py` | Engine **v4.3**, with which the census was run (SHA-256 `f50f5049…`) |
| `biomodels_torus.py` | Engine **v4.4**: v4.3 plus one guard (`21131e7b…`) |
| `biomodels_torus_v4_5.py` | Engine **v4.5**, corrective amendment CA-1 (`7cf19f2b…`); a diagnostic, because acceptance check R1 failed |
| `lie/TORUS_SPEC.md`, `lie/TORUS_FREEZE*.sha256` | Specification and amendment log (append-only), and the freeze records of each engine version |
| `lie/runs/` | Per-model records: the census (v4.3), the v4.4-derived census of record, v4.5, and the mirror-cohort runs |
| `lie/bm2/`, `bm2b_sijl/` | Exception audit BM2-A and the StructuralIdentifiability.jl comparison BM2-B |
| `lie/bm3/`, `bm3_sijl/` | Structural measurement benchmark BM3: specification, code, the 450 Julia inputs, verdicts, logs |
| `tests_v4_5/` | v4.5 build script, unit tests, fixtures and acceptance evaluation |
| `torus_paper/analysis/` | Census-figure script and number checkers |
| `torus_paper/review_2026-11-29/`, `review_2026-11-30/`, `review_2026-12-01/` | Units comparison, exact recomputation, v4.4 correction, ODE-level comparison, desr port |
| `torus_paper/review_2026-12-11/` | CA-1 and its acceptance record, exact census v0.2, the reduced-pool BM3 recomputation, exploratory probes, the patch records of manuscript revisions 11–13 |
| `torus_paper/review_2026-12-11/semantic_verification/` | The semantic audit: specification, fixture qualification, the frozen protocol, the owner's decisions D1–D9, wrappers, drivers, aggregation, and production records (store archives, aggregation output, report, D10–D16 records, the D1 reproduction kit) |
| `torus_paper/review_2026-12-13_d15/`, `_d16/`, `_d16a1/` | Claim–evidence ledgers and verification scripts of the last revision rounds |
| `tests/`, `reconstruct.sh`, `reproduce.sh` | Record-level checks (new) and the re-execution suite (from 1.2.0) |
| `docs/v1.2.0/` | The 1.2.0 README, release notes, citation file, manifest and checksums, unchanged |
| `TRACEABILITY.md` | Results → records → checks |
| `KNOWN_LIMITATIONS.md` | Failures, incomplete runs, discrepancies, missing evidence |
| `ENVIRONMENT.md`, `PROVENANCE.md` | Environments of the historical runs; origin of the inputs |
| `EXCLUDED.tsv` | Every file left out from the folders drawn on, with SHA-256 and reason |
| `MANIFEST.csv`, `SHA256SUMS.txt` | Role, origin and licence of every file; checksums |

---

## 6. Failures, open questions and results that cannot be reproduced

`KNOWN_LIMITATIONS.md` gives the full list. The main points:
- **Two pre-specified criteria failed and are reported as failures.**
  - The CA-1 acceptance check R1 failed: BIOMD 579 timed out under v4.5.
  - BM3's primary endpoint B2 failed, holding in 124 of 149 models.
- **Some outcomes are unresolved or not reproduced.**
  - BIOMD 239 is unresolved in the ODE-level comparison.
  - BIOMD 863 is inconclusive in the StructuralIdentifiability.jl runs.
  - BIOMD 183 and 966 are unresolved in the audit's Layer 1, and three Layer 3 failures in BIOMD 966 are unexplained.
  - The historical execution of the identifiability comparisons was not reproduced.
- **Some code and evidence are gone.**
  - Engine versions v2 to v4.2 and three working versions of the ODE-level code no longer exist. Their freeze records
    remain, so the `manifests` check fails on those 11 lines.
  - The package versions of the October 2026 census run were not recorded.

---

## 7. What is not included

- **The manuscript**: sources, PDFs, snapshots and diffs. It is not distributed before journal submission. The
  claim–evidence ledgers and the number checkers are included.
- **Three reviewer-authored files of the independent D13 audit**: its report, checker and row-level results.
  - No permission to redistribute them has been established.
  - The paper identifies the checker and the results by SHA-256 (Table S5). They are available from the author on
    request, with the reviewer's agreement.
  - With the results file, `./reconstruct.sh --rev PATH` also runs `audit_numbers`, the 93 audit-ledger checks.
- **Duplicates**: transfer archives whose every member is included at its own path, and the extracted D1 kit, whose
  archive is included.
- **Not drawn on at all**:
  - CA-1 drafts;
  - manuscript backups and drafts;
  - engine versions before v4.3 (version 1 survives in the research repository);
  - the exploratory BM4 line;
  - session notes;
  - every file unrelated to TORUS.

`EXCLUDED.tsv` lists every left-out file from the folders drawn on, with its SHA-256 and the reason.

---

## 8. Checks run when this version was built

13 December 2026. The archive of this folder was extracted into an empty folder on a Linux x86_64 cloud machine
(Python 3.13.18), and `./reconstruct.sh` was run without manuscript sources, as a reader would run it.

| Check | Outcome | Detail |
|---|---|---|
| `package` | PASS | 3066 of 3066 files match `SHA256SUMS.txt`; no unlisted file |
| `manifests` | **FAIL** | See the line counts and the 11 failing lines below this table. |
| `manuscript_hashes` | SKIPPED | needs the manuscript sources |
| `v120_records` | PASS | SBML 1058 of 1058; census figures 62 of 62 lines; v4.4-derived records rebuilt byte for byte; BM2-B totals identical (one known BIOMD 863 message, `docs/v1.2.0/README.md` Sect. 6); BM3 comparison identical (B1 0 contradictions, B2 124 of 149, B3 0 exceptions) |
| `census_text`, `odelevel_text`, `bm3_text`, `patch13_text` | SKIPPED | need the manuscript sources |
| `audit_numbers` | SKIPPED | needs the withheld reviewer results file |

**Manifest lines.** The statuses of the manifest lines were:

| Status | Lines |
|---|---|
| OK | 3418 |
| OK_AS_PREFIX: earlier states of the append-only specification logs | 14 |
| OK_COMPOSITE: the two Julia-set hashes, recomputed | 2 |
| PATH_UPDATED_CONTENT_KEPT | 7 |
| MOVED_OR_ARCHIVED (SBML archive included) | 1443 |
| EXCLUDED (listed in `EXCLUDED.tsv`, the manuscript files among them) | 280 |
| MISMATCH | 11 |
| ABSENT | 0 |

The 11 MISMATCH lines hash code and specification states that are preserved nowhere:
- engine versions v2 to v4.2 (`lie/TORUS_FREEZE_v2.sha256` to `lie/TORUS_FREEZE_v4_2.sha256`);
- three working versions of `ode_scaling.py` and one state of its specification
  (`torus_paper/review_2026-12-01/FREEZE_ITEM3_A1.txt`, which itself records that the specification text was corrected
  after a partial summary had been read).

**The author's additional run.** The author also ran the checks with the final manuscript sources (`--tex`) and with
the withheld reviewer results file (`--rev`). Every number the checks recompute matches its record:
- `audit_numbers`: 93 of 93 ledger entries match.
- `odelevel_text`: 24 of 24 facts. `bm3_text`: 14 of 14.
- `census_text`: 25 of 29 phrases found; the 4 others stand in the text in other words.
- `patch13_text`: 97 of 99. One phrase was reworded; the other check is an abstract-length limit of an earlier
  revision.
- Every SHA-256 value printed in the paper resolves to a file of this package, except the two withheld reviewer files.

The adjudication of each reworded phrase is in `TRACEABILITY.md`.

**What these outcomes show.** The records are intact, and the paper's numbers follow from them. They do not show that
running the computations again would reproduce the records (Section 2).

---

## 9. Licences, privacy and citation

- **Licences.** `MANIFEST.csv` gives the licence of every file.
  - Code (`*.py`, `*.jl`, `*.sh`, `*.zsh`): MIT (`LICENSE_MIT.txt`).
  - Specifications, records, reports and results: CC BY 4.0 (`LICENSE_CC_BY_4.0.txt`).
  - `torus_paper/review_2026-12-01/desr_py3/`: a Python 3 port of desr by Richard Tanburn (github.com/tanbur/desr,
    commit cbebb5db), under the Apache License 2.0. The changes are in `CHANGES_FROM_UPSTREAM.diff`.
    `desr_py3/diophantine.py` carries its own MIT notice (Copyright 2015 Thomas G. Close).
  - SBML files: redistributed unmodified from BioModels, which releases its dataset under the CC0 Public Domain
    Dedication.
- **Privacy.**
  - No credentials are present.
  - Some frozen records contain the absolute paths of the machines that produced them: the author's macOS home folder,
    a cloud workspace and a TeX installation. They were not edited, because their hashes are frozen.
- **Citation.** See `CITATION.cff`.
- **Versions.** See `RELEASE_NOTES.md`.
