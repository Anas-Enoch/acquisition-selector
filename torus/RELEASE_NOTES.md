# Release notes: TORUS reproduction package

Publication status:
- **1.0.0** was put on the `torus` branch of the GitHub repository Anas-Enoch/acquisition-selector on 30 November 2026.
- **1.1.0 and 1.2.0** were prepared but not published.
- **2.0.0** replaces 1.0.0 on the same branch (pull request #2).

## 2.0.0 (13 December 2026)

This version accompanies the final manuscript; the manuscript itself is not included. Every file of 1.2.0 is kept at its
path, byte for byte, except the four metadata files and `lie/TORUS_SPEC.md`. All five are kept unchanged in
`docs/v1.2.0/`.

**Added**
- **Corrective amendment CA-1.**
  - The amendment itself, with its erratum and freeze record, and engine v4.5 with its build script, unit tests,
    fixtures, full-run records and diagnostic runs.
  - The acceptance evaluation and report, including the failed check R1 (BIOMD 579) and addenda A1 and A2.
  - Exact census v0.2 (R3 and reduced rank and floor), and the post hoc recomputation of BM3 Part A on the reduced pool.
  - The exploratory probes behind CA-1.
- **Specification log.** `lie/TORUS_SPEC.md` is extended with the v4.5 entry; the extension is append-only. The dated
  erratum on the BIOMD 633 wording is added.
- **Post hoc semantic and modelling-contract audit.**
  - The specification drafts and amendments, the fixture qualifications and the frozen cohort protocol with its
    supplements.
  - The owner's decision records D1 to D9.
  - The wrappers, acceptance suites, aggregation and drivers.
  - The production store archives and the aggregation output, with the production report and its erratum.
  - The integrity manifest and the D10 to D16 records.
  - The D1 reproduction kit archive.
- **Manuscript revision records.** For patches 11 to 13 and the D15, D16 and D16-A1 rounds: the claim–evidence ledgers,
  the reports and the number checkers. The manuscript sources, PDFs, snapshots and diffs are not included.
- **BM3 run logs.** The 450 StructuralIdentifiability.jl run logs of BM3 (`bm3_sijl/logs/`).
- **Record-level checks.** `reconstruct.sh` and `tests/reconstruct_records.py`.
- **Documentation.** `TRACEABILITY.md`, `KNOWN_LIMITATIONS.md`, `ENVIRONMENT.md`, `PROVENANCE.md` and `EXCLUDED.tsv`.

**Withheld**
- Three reviewer-authored files of the D13 audit, because redistribution permission has not been established. They
  are listed in `EXCLUDED.tsv` with their SHA-256.
- The manuscript. It is not distributed before journal submission.

**Checks**
- `tests/reconstruct_records.py` takes `--tex DIR`, so the checks that read the manuscript text can run when the sources
  are available.

**Not changed**
- Every code file, specification, record and result of 1.2.0. `tests/reproduce.py` and `reproduce.sh` are unchanged.

## 1.2.0 (prepared 2 December 2026; finalised 11 December 2026)
- **Structural measurement benchmark BM3.**
  - Its specification and freeze records, and `lie/bm3/bm3.py` (exact Part A, generation of the
    StructuralIdentifiability.jl inputs, comparison).
  - The 450 Julia files, the raw verdicts, the comparison and the post-hoc analysis (`lie/bm3/`, `bm3_sijl/`).
- **Two reproduction checks.**
  - `bm3` (default) recomputes the BM3 endpoints from the recorded verdicts.
  - `bm3_exact` (`--full`) recomputes BM3 Part A.
- **11 December 2026, documentation only.**
  - README updated to the manuscript after revision patch 10, with platform and download notes.
  - `RELEASE_NOTES.md` and `CITATION.cff` added.
  - No code, record or result changed.

## 1.1.0 (1 December 2026)
- **Comparison with the ODE-level scaling algebra (Hubert–Labahn).**
  - For the 487 rational models, with its specification, amendment and results.
  - The desr cross-check, and the Python 3 port of desr (`torus_paper/review_2026-12-01/`).
- **Per-model SBML checksums** (`checksums/sbml_sha256.txt`).
- **One-command reproduction:** `reproduce.sh` and `tests/reproduce.py`.

## 1.0.0 (30 November 2026)
- Census engine v4.3 (with which the census was run) and v4.4, with the specification and amendment log.
- The census results and the v4.4-derived results.
- The exact rational recomputation and the units comparison.
- BM2-A and BM2-B.
- The 1058 SBML files.
