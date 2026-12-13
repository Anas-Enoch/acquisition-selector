# Input provenance

## SBML models

- **Source.** The curated branch of BioModels, BIOMD0000000001 to BIOMD0000001099. Of these, 1058 files were retrieved
  from EBI in October 2026, each through
  `https://www.ebi.ac.uk/biomodels/model/download/<ID>?filename=<ID>_url.xml`.
- **Archive.** `biomodels_cache_ebi_full.tar.xz` holds the 1058 files unmodified, with the downloader's
  `provenance.json`, which gives the URL, SHA-256 and size of each file.
- **Per-model hashes.** `checksums/sbml_sha256.txt` gives one SHA-256 per file. The census records repeat each value in
  their `sha256` field.
- **Licence.** BioModels releases its dataset under the CC0 Public Domain Dedication (BioModels terms of use).
- **Not included: the mirror cohort.** The public mirror files used for the mirror cohort and the source audit
  (github.com/sys-bio/temp-biomodels) are not included. `lie/ebi_source_audit.py` compared them semantically with the
  EBI files.
- **Not included: the date of retrieval.** It is given as October 2026. The records in this package do not state the
  exact date of retrieval.

## Semantic audit inputs

- **SBML snapshot.** The audit's inputs are the EBI files of the census, each pinned by SHA-256 in its bindings file
  (bindings SHA-256 `11e9abfb…b2f2`, recorded in `RUN/environment.json`).
- **D1 reproduction kit.** The archive `D1_REPRODUCTION_KIT_2026-12-13.tar.gz` carries the 133 SBML files it needs,
  with their bound hashes.

## Derived inputs

- **v4.4-derived records.** These are the v4.3 census records with three records replaced from the v4.4 guard scan.
  See `docs/v1.2.0/README.md`, Section 3, and `torus_paper/review_2026-11-30/derive_v44_results.py`.
- **Reduced pool.** The reduced-pool quantities come from the 625 completed v4.5 records
  (`lie/runs/ebi_user_full_v45/`). BIOMD 579 is marked as an analysis timeout. The 1800 s exploratory cloud run of
  BIOMD 579 is excluded from every reported reduced-pool quantity (CA-1 acceptance report, Addendum A2).

## Lineage of this package

- **1.0.0** (30 November 2026): on the `torus` branch of the GitHub repository Anas-Enoch/acquisition-selector.
- **1.1.0 and 1.2.0:** prepared but not published. The 1.2.0 release archive `torus-reproduction-1.2.0.tar.gz` has
  SHA-256 `89ca38d9…908d` (`docs/v1.2.0/torus-reproduction-1.2.0.tar.gz.sha256`).
- **2.0.0** (this version) was built on 13 December 2026 from the 1.2.0 package folder and the research repository.
  - Every file was copied and its SHA-256 compared with its source at copy time.
  - The build tools and the qualification report stay in the research repository; they are not in the package.
  - It replaces 1.0.0 on the `torus` branch (pull request #2).
