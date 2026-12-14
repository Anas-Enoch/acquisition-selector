# TORUS reproduction package v1.1.0: independent default run

- Date: 2 December 2026, about 01:55 UTC
- Environment: clean Linux cloud container, Python 3.13.18, pinned requirements.txt, fresh venv
- Package: torus_overlay_v1.1.0.tar.gz, SHA-256 db1a99b5f5a17e1fe9ae72906781dc511d1abc7cba609f28d7e958a5cdfa4aad
- SBML archive: github.pathway/torus/biomodels_cache_ebi_full.tar.xz, added beside the package. The overlay tarball does not contain it.
- Mode: default (./reproduce.sh). --full was not run.

```
PASS  package checksums (SHA256SUMS.txt)  (0 s)  159 of 159 files match
PASS  SBML files: per-model checksums (checksums/sbml_sha256.txt)  (1 s)  1058 of 1058 SBML files match
PASS  census figures (census_numbers.py on the v4.4-derived results)  (0 s)  62 lines compared (run-time line excluded)
PASS  v4.4-derived results rebuilt byte for byte (derive_v44_results.py)  (0 s)  identical to the packaged file
PASS  units comparison (units_vs_g.py)  (9 s)  csv and summary identical
PASS  exact rational recomputation (exact_census.py, 628 models of the v4.3 run)  (115 s)  summary identical (90 lines; run-time line excluded)
PASS  ODE-level scaling algebra, item 3 (ode_scaling.py, 626 models)  (430 s)  626 of 626 per-model records identical (run time excluded)
PASS  BM2-B comparison recomputed from the recorded verdicts (bm2b_sijl.py compare)  (0 s)  totals identical; run records differ only in ['BIOMD0000000863|S_rel'] (expected: the BIOMD 863 timeout message)

8 of 8 checks passed; outputs and logs in reproduce_out/
exit 0
```
