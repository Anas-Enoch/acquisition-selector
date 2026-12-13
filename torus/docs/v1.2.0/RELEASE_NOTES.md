# Release notes — TORUS reproduction package

Version 1.0.0 is on the `torus` branch of the GitHub repository Anas-Enoch/acquisition-selector (30 November 2026).
Versions 1.1.0 and 1.2.0 have not been published. The manuscript's Code availability statement names version 1.2.0.

## 1.2.0 (prepared 2 December 2026; finalised 11 December 2026)
- Structural measurement benchmark BM3: specification and freeze records, `lie/bm3/bm3.py` (exact Part A, generation of
  the StructuralIdentifiability.jl inputs, comparison), the 450 Julia files, the raw verdicts, the comparison and the
  post-hoc analysis (`lie/bm3/`, `bm3_sijl/`).
- Two reproduction checks: `bm3` (default) recomputes the BM3 endpoints from the recorded verdicts; `bm3_exact`
  (`--full`) recomputes BM3 Part A.
- 11 December 2026, documentation only: README updated to the manuscript after revision patch 10, platform and
  download notes, `RELEASE_NOTES.md` and `CITATION.cff` added. No code, record or result changed.

## 1.1.0 (1 December 2026)
- Comparison with the ODE-level scaling algebra (Hubert–Labahn) for the 487 rational models, with its specification,
  amendment and results, the desr cross-check and the Python 3 port of desr (`torus_paper/review_2026-12-01/`).
- Per-model SBML checksums (`checksums/sbml_sha256.txt`).
- One-command reproduction: `reproduce.sh` and `tests/reproduce.py`.

## 1.0.0 (30 November 2026)
- Census engine v4.3 (with which the census was run) and v4.4, specification and amendment log, census results,
  v4.4-derived results, exact rational recomputation, units comparison, BM2-A and BM2-B, and the 1058 SBML files.
