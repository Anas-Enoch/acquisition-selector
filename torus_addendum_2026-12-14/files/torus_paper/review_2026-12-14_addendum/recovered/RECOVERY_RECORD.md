# Three lost TORUS code states, rebuilt byte for byte (14 December 2026)

The freeze records of the TORUS package name 11 code and specification states that were not kept
([`../../../../SEARCH_RECORD.md`](../../../../SEARCH_RECORD.md) lists them). Three of them have now been rebuilt
exactly:

| File | SHA-256 | Named in | Rebuilt from |
|---|---|---|---|
| `biomodels_torus_v4_2.py` (engine v4.2) | `8032cd1b8c4ee0cd1e12cb0d54e4cd193b7b398de087c58bd3cd785ad1be745a` | `torus/lie/TORUS_FREEZE_v4_2.sha256` | engine v4.3, `torus/lie/biomodels_torus.py` |
| `biomodels_torus_v4_1.py` (engine v4.1) | `420fd40b7b20491cb5db354f436842d5980abce723c72fffa99e2a8791853cad` | `torus/lie/TORUS_FREEZE_v4_1.sha256` | engine v4.2, above |
| `ode_scaling_v0.3.py` (`ode_scaling.py` v0.3) | `516bc505dd8a2ff30dead372617400fcf7129cc2255c136ca28ec3388bd26c6c` | `torus/torus_paper/review_2026-12-01/FREEZE_ITEM3_A1.txt` | v0.3.1, `torus/torus_paper/review_2026-12-01/ode_scaling.py` |

## What "rebuilt" means here

Each file was derived from a later version in the package. The derivation reverses only the changes that the later
version's own notes document:

- **Engine v4.3 → v4.2.** `torus/lie/TORUS_SPEC.md`, section "v4.3", lists two changes, both reversed:
  - the SVD fallback to LAPACK `gesvd`: removed `_svd()`, and numpy's SVD is called directly again;
  - the EBI files-API download: removed that block and the `urllib.parse` import it needs.

  The version in the file's header goes back to v4.2.
- **Engine v4.2 → v4.1.** The section "v4.2" lists one change, reversed: `nullspace()` uses the purely relative rank
  tolerance again.
- **`ode_scaling.py` v0.3.1 → v0.3.** The file's own docstring lists one change, reversed: the non-rationality reason
  is no longer chosen deterministically, because atoms are iterated in set order again, unsorted.

A rebuilt file is accepted only if its SHA-256 equals the hash in the freeze record. With SHA-256, an equal hash
means identical bytes. **An accepted file is therefore the frozen original itself, not an approximation of it.** All
three were accepted.

There is a second, independent confirmation for the two engines. The saved run summaries record the hash of the
code that produced them, and these are the hashes of the rebuilt files:
- `files/lie/runs/ebi_user_v41/torus_summary.json`, `code_sha256` `420fd40b…` (engine v4.1);
- `files/lie/runs/ebi_user_v42/torus_summary.json` and `files/lie/runs/ebi_user_full_v42/torus_summary.json`,
  `code_sha256` `8032cd1b…` (engine v4.2).

## How to check

From the repository root:

```
python3 torus_addendum_2026-12-14/files/torus_paper/review_2026-12-14_addendum/recovered/reconstruct_lost_code.py torus /tmp/rebuilt
sha256sum /tmp/rebuilt/*                 # macOS: shasum -a 256 /tmp/rebuilt/*
grep -h -e 8032cd1b -e 420fd40b torus/lie/TORUS_FREEZE_v4_*.sha256
grep -h 516bc505 torus/torus_paper/review_2026-12-01/FREEZE_ITEM3_A1.txt
```

The script reads the packaged files and refuses to run unless their hashes are those of package 2.0.0. It prints
each rebuilt file's SHA-256 and whether it equals the freeze record's hash. Its output equals the three files kept
beside it.

The package's own `manifests` check (`torus/reconstruct.sh`) still reports 11 `MISMATCH` lines. The package is
frozen, and its check does not look in this addendum.

## What could not be rebuilt

The other eight states were not attempted, or were attempted without a match, for the reasons below:

- **Engine versions v2, v3, v3.1, v3.2 and v4.** Each contains code that survives in neither neighbour:
  - the surviving engine v1 (`lie/biomodels_torus_v1.py` in the research repository, `6ab6a005…`) is the earlier
    neighbour, and engine v4.1 the later one;
  - code found only in these versions includes v2's one-scale sampling and the complex-step derivatives of v3.2 to v4.

  A byte-exact guess of that code is improbable, so no file is offered.
- **`ode_scaling.py` before and after the A1 fix (two v0.2 states).** Their tier order and run loop survive in
  neither v0.1 nor v0.3.
- **One state of `ODE_SCALING_SPEC_v0.1.md`** (`a3cc49b1…`), the A1 revision before its text was corrected. 245
  candidate wordings and line wrappings of the corrected paragraph were tried, and none matched.

No file that failed the hash test is kept or offered as a lost version.
