# TORUS_SPEC.md — erratum of 12 December 2026

This note stands beside `lie/TORUS_SPEC.md` (SHA-256
`6ba777ab27a6c80f7d7ab1ff8e6193399801d0122d167a1da5b3aa27781b0e27`, listed in `TORUS_FREEZE_v4_5.sha256`). That file is
not changed. Authorised by the owner on 12 December 2026.

## What is corrected

Entry "v4.4 (2026-11-30; one scope correction, found by the exact census)", second item. It reads:

> The guard fires on BIOMD 225 and 236 only (torus_paper/review_2026-11-30/v44_guard_scan.jsonl, all 1058 files), so
> for every other file v4.4 executes the v4.3 code path with the same seeds, and the v4.4 census results are the v4.3
> results with these two records replaced (runs/ebi_user_full_v44_derived/).

It should read:

> The guard fires on three files: BIOMD 225 and 236, which v4.3 analysed, and BIOMD 633, which v4.3 had already
> skipped as "non-linear weight constraint" (torus_paper/review_2026-11-30/v44_guard_scan.jsonl, all 1058 files). For
> every other file v4.4 executes the v4.3 code path with the same seeds. The v4.4 census results are the v4.3 results
> with these three records replaced: two change from analysed to skipped, and one keeps the status skipped and
> changes its reason (runs/ebi_user_full_v44_derived/).

## Evidence

- `torus_paper/review_2026-11-30/v44_guard_scan.jsonl` (SHA-256 `028ad6eec285c8a38054b8df569bf9d025451bdd56ec2d1d634110e62cc99913`):
  `guard_fires` is true for BIOMD0000000225, BIOMD0000000236 and BIOMD0000000633, and for no other of the 1,058 files.
- `lie/runs/ebi_user_full_v43/torus_results.jsonl`: BIOMD 633 is `skipped`, reason "non-linear weight constraint".
- `lie/runs/ebi_user_full_v44_derived/torus_results.jsonl`: BIOMD 633 is `skipped`, reason "dynamic species in an
  exponent", with `derived_from_v43_status: "skipped"`.
- `torus_paper/review_2026-11-30/derive_v44_results.py` replaces every record on which the guard fires.

## What is not affected

- The number of analysed models: 628 under v4.3, 626 in the census of record.
- The manuscript. `torus_methods.tex` (SHA-256 `77bf5c17…`) already states that the guard fires "on these two models
  and on BIOMD 633, which v4.3 had skipped for another reason", and its exclusion table lists three models under
  "Dynamic species in an exponent (v4.4)"; the table sums to 432.
- `PATCH5_RECORD_2026-11-30.md` and `torus/README.md`, which already name the three files.
- Any engine, result file or frozen hash.

## Other copy

`torus/lie/TORUS_SPEC.md` (SHA-256 `164c3a48…`), in the packaged folder, carries the same sentence. It has not been
changed and this erratum has not been copied there.

This is a correction of documentation. No computation was found to be wrong.
