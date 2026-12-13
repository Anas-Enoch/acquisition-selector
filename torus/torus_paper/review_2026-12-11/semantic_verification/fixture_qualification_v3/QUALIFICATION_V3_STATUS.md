# TORUS semantic verification — corrective qualification (A3): status before the run of record

12 December 2026. Status: qualification failed in v1.0; corrective qualification pending. The single authorised
corrective run has **not** been made. It waits for the real Julia extraction, which runs only on the owner's machine.
Nothing below is a result of record.

## Done, in this order

| Step | Time (UTC) | SHA-256 |
| --- | --- | --- |
| Amendment A3 (O8, the FIA6 witness rule, extraction provenance) | 01:20:57 | `3b6be05d22e6d9931433efd2c3cc6daec7084495384ce2f25cb9e4afab8c5dae` |
| Fixture set v3 hashed (v2 files byte for byte, plus `expected_v3.json`, `mutations_v3.json`); harness v3 not begun | 01:21:09 | manifest `8833c8cc72168627c9b66eface844121a7b9b4e8f45933b6ce0bc7baae492fc5` |
| Harness v3 and extraction script v3 written; development runs | after 01:21 | not frozen |

Kept unchanged: the v1.0 record, erratum E1, A2 with its erratum, fixture set v2 and its manifest, harness v2 and the
v2 development records.

## Development results (not of record)

Without any extraction: every fixture result as expected (270 layer-1 block results, 35 L1-G files, 18 L2-C results,
manifest rows); 45 mutation and control rows matched, 0 mismatched, 21 unexecuted (all need the Julia model); the
qualification does not pass, as it must not, because the extraction is incomplete (0 of 12 records).

| Item | Result |
| --- | --- |
| C-O1a | L1-C FAIL; R1–R2 agree; R1–R2 sub-verdict unchanged by the injection |
| C-O1b | L1-C UNRESOLVED; R1–R2 disagree; unchanged by the `T_r` inflation |
| C-O1c | **L1-C FAIL** (was PASS under A2); block verdicts identical with and without the `T_r` inflation |
| C-B1, C-B2 | as under A2 (PASS with 24 and 44 rounding labels; FAIL) |
| FIA6, both levels | certified 0; interval from the weight conditions `[0, 2]`; exact witness found, direction `(p2: 1, x2: 1)`, a member of `g`; point `(p1, p2) = (1, e)`, image `(1, 2e)`, the relation requires `e`; interval `[0, 1]`; numerical observation reported separately |
| Cancellation | no comparison agreed only under the term scale; largest `kappa` about 2.9e3, in a derivative of `FIA5_value_setting`; largest `T_r / U_r` 1.0 without injections |
| `U_r` undefined | for no reaction of any fixture |

Development check of the witness guard, outside the fixtures: for `p2 = p3 exp(p1)` the search returned no witness
for the compatible direction `(p2, p3)` and none for a direction moving `p1`; it returned one for `p2` alone; it
refused a point where `log` evaluates to 0. The witness search has one positive case in the fixtures and no negative
one; this is recorded as a limitation.

With the extraction emulated from the harness's own parser (development only), the Julia-side code paths run and
all 66 rows match; that emulation is circular for L3-D by construction. The harness now refuses any extraction whose
first line does not carry the SHA-256 of the hashed v3 script and an active project: it is then treated as absent, and
with an explicit development flag the verdict reads "DEVELOPMENT ONLY: extraction not of record". Both paths were
checked.

## What the owner runs

In the Julia environment that ran BM3, from `semantic_verification/fixture_qualification_v3`:

```
julia --startup-file=no julia/extract_models.jl julia_extraction_v3.jsonl fixtures/files/*.jl
head -n 1 julia_extraction_v3.jsonl
wc -l julia_extraction_v3.jsonl
grep -c '"status":"ok"' julia_extraction_v3.jsonl
```

Expected: 13 lines; the first records Julia, the active project with the hashes of its Project.toml and
Manifest.toml, StructuralIdentifiability 0.5.34, AbstractAlgebra, Nemo and the script's hash; 12 records with status
ok. If the script stops or a record has status error, the error text is what is needed. Use the v3 script, not the v2
one: the v2 script records no project or manifest hashes.

## Then

1. Read the extraction. Log any change to the script or the reader.
2. Hash harness v3.
3. The single corrective qualification on fixture set v3 with that extraction.
4. Report every fixture, mutation, control and required block as matched, mismatched or unexecuted; extraction,
   source fidelity and agreement with TORUS kept apart.
5. Stop. No further run without authorisation; no cohort, BM3 or BM2-B execution.
