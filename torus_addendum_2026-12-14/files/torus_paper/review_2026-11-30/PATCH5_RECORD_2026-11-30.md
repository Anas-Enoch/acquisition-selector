# TORUS patch 5 and engine v4.4 — record (2026-11-30, applied 01:24 UTC)

## Engine v4.4
- **Change:** `apply_engine_v44.py` adds one guard to `fix_exponents`: a species that an active reaction changes
  may not appear in an exponent ("dynamic species in an exponent"). The docstrings are updated; nothing else changes.
- **Hashes:** v4.3 `f50f5049…` became v4.4 `21131e7bd5b1992cab84339efd63c21a0bb51803bf19be136821df1e668f8170`.
  `lie/TORUS_SPEC.md` gained a v4.4 entry (`ae91432e…` → `164c3a48…`). The v4.3 files are in `pre_v44_20261130T012400Z/`.
- **Where the guard fires:** `v44_guard_scan.py` ran v4.4 `load` + `fix_exponents` on all 1058 files
  (`v44_guard_scan.jsonl`). The guard fires on three:
  - BIOMD 225 and 236, which v4.3 analysed;
  - BIOMD 633, which v4.3 had already skipped as "non-linear weight constraint".
  
  Every other file takes the v4.3 code path, with the same seed.
- **Derived results:** `derive_v44_results.py` wrote `lie/runs/ebi_user_full_v44_derived/torus_results.jsonl`
  (`7a3cfdfc…`): the v4.3 file with those three records replaced and every other line copied byte for byte.
  - Counts: 626 analysed, 423 skipped, 7 time limit, 2 crashes.
  - The full census was not rerun, because these results are what v4.4 would produce. A Linux rerun would also differ
    in the platform-dependent gate outcomes already reported.
  - Spot check on Linux: v4.4 skips BIOMD 225 and 633 with the new reason. On BIOMD 3, 27 and 182 every substantive
    field equals the v4.3 record. Round-off differs, and so does BIOMD 182's gate 2 verdict (8.8e-6 on Linux against
    1.24e-5 on macOS), which is the documented platform dependence.
- **Units comparison:** rerun on the derived results (`units_v44/`). Its 626 rows are identical to the 29 Nov rows.

## Patch 5 (`apply_fixes_5.py`, sha256 `db80eb81…`)
Hash-gated and idempotent; it writes all files or none. The originals are in `pre_fix5_20261130T012400Z/`.
1. **Exclusion of BIOMD 225 and 236.** Every cohort count and share was recomputed:
   - `analysis/census_numbers.py` on the derived results;
   - the units counts from `units_v44/`;
   - the mirror overlap (603 → 595);
   - the exclusion table (new row "Dynamic species in an exponent (v4.4)": 3; "non-linear weight constraint" removed).
   
   Headline shares at the precision used in the abstract are unchanged: 93%, 42% and 96%. Table and text values move
   by at most 0.2 points, for example 42.4% → 42.2% and 95.9% → 95.8%. The median steady-state dim g goes from 8
   to 8.5.
2. **Methods §2.3:** the exact rational recomputation (FLINT) and the singular-value margin. **Methods §4.2:** the
   v4.4 correction. **Methods §4.1:** the amendment list. **Software:** python-flint.
3. **Flux statements narrowed** in Results §5.4 and Discussion §7.1. Added to the absolute concentrations of every
   species, fluxes break no detected symmetry in time courses, but a flux can take the place of an unmeasured
   concentration.
4. **Discussion §7.2:** a paragraph distinguishing Gross & Blüthgen (2020) and a sentence on Villaverde & Massonis
   (2021). Both entries, and FLINT, are added to the bibliography.
5. **Code availability:** engine v4.4 with its full hash, v4.3 (with which the census was run), and the exact
   recomputation.
6. **`analysis/check_manuscript_numbers.py`:** the phrases now give the 626-model figures. The check gives BAD: 0
   against the derived results.

## Build
In the cloud replica, from byte-identical sources (TeX Live 2023):
- 24 pages;
- 0 errors, 0 undefined references or citations, 0 overfull boxes, 0 BibTeX warnings;
- pages 5, 9, 15 and 19 were inspected.

The PDF is `torus_full_2026-11-30_patch5.pdf`.

## Reproducing the exact census
`exact_census.py` checks for engine v4.3. Run it against a tree that contains the v4.3 file from
`pre_v44_20261130T012400Z/`.
