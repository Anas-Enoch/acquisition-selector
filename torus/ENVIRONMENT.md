# Environments

This file gives the environment of each historical computation, as far as the records of that computation state it.
Where a record does not state something, this file says so. Nothing here was inferred from later runs.

| Computation | Machine and platform | Software, as recorded | Record |
|---|---|---|---|
| Census, engine v4.3 (October 2026) | The owner's Mac | Package versions **not recorded** | `docs/v1.2.0/README.md` Sect. 2 |
| Version 1.2.0 re-execution checks (1, 2 and 11 Dec 2026) | Linux, 2 cores, Python 3.13 | `requirements.txt`: numpy 2.4.4, scipy 1.17.1, sympy 1.14.0, mpmath 1.3.0, python-libsbml 5.21.2, python-flint 0.9.0 | `docs/v1.2.0/README.md` Sect. 5 |
| BM2-B, StructuralIdentifiability.jl | The owner's Mac | Julia 1.13, StructuralIdentifiability.jl v0.5.34. StrikePy part: Python 3.11, StrikePy commit `26386200d116077158d37f5ade7bea1c219d8692` | `docs/v1.2.0/README.md` Sect. 2 |
| BM3 Part B, StructuralIdentifiability.jl | The owner's Mac | StructuralIdentifiability.jl v0.5.34. Julia version **not recorded** | `docs/v1.2.0/README.md` Sect. 6 |
| Engine v4.5 unit tests and full run (11 Dec 2026) | Unit tests on a cloud machine and on the owner's Mac; full run on the Mac | Package versions of the Mac run not stated in the run records | `torus_paper/review_2026-12-11/ENGINE_v4_5_IMPLEMENTATION_NOTE.md`, `tests_v4_5/test_report_*.json`, acceptance report |
| Exact census v0.2 (R3 and reduced) and BM3 Part A on the reduced pool | Cloud machine | Python 3.13.18, SymPy 1.14.0, libSBML 5.21.2, python-flint 0.9.0 | Result and specification files in `exact_census_v0_2/` and `bm3_partA_reduced/` |
| Semantic audit, fixture qualification v3 and the wrapper suites | Cloud machine, Linux x86_64, glibc 2.39 | Python 3.13.18, libroadrunner 2.12.0, python-copasi 4.49.313, python-libsbml 5.21.2, python-flint 0.9.0, numpy 2.4.4, scipy 1.18.1, sympy 1.14.0, mpmath 1.3.0. Binary SHA-256 values of the simulator modules are recorded. | `semantic_verification/fixture_qualification_v3/env/` |
| Semantic audit, production (13 Dec 2026) | Cloud machine, Linux x86_64 (`Linux-6.18.44-fc-v1607-x86_64-with-glibc2.39`) | Python 3.13.18. Package versions recorded by the driver at launch: COPASI 4.49.313, libsbml 5.21.2, numpy 2.4.4, python-flint 0.9.0, roadrunner 2.12.0, scipy 1.18.1, sympy 1.14.0. Seeds: census 20261011; L2-C 20261212; Layer 1 points seeded by file name. | `RUN/environment.json` in each production archive under `semantic_verification/cohort_protocol/production/` |
| Historical Julia extraction for the semantic audit (12 Dec 2026) | macOS 14.5, Apple M2, 8 GB | Julia 1.13.1, default environment. Only the SHA-256 of `Manifest.toml` and `Project.toml` is recorded; the files are not in the package. | `semantic_verification/cohort_protocol/julia_extraction_v1/ENVIRONMENT_AT_EXTRACTION.txt` |
| Record-level checks of this package | Linux x86_64 cloud machine, Python 3.13.18 | `requirements.txt` (the checks import sympy, python-flint and libsbml through the BM2-B and BM3 comparison scripts) | Section 5 of `README.md` |

**On the simulator versions in the production records.** Every production archive contains `RUN/environment.json`,
which records roadrunner 2.12.0 and COPASI 4.49.313 as reported when the run started. The per-model records identify
the harness and the engines by SHA-256 only.

An earlier state of the manuscript said that the production records do not record the simulator versions. The final
text states the versions recorded in `RUN/environment.json`.
