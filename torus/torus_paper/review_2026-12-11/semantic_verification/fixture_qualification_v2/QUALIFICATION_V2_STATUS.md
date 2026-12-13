# TORUS semantic verification — second fixture qualification: status before the run of record

12 December 2026. The one corrective rerun authorised under O7 has **not** been run. It waits for the Julia
extraction (O4), which can only run on the owner's machine. Nothing below is a result of record.

## Done, in this order

| Step | Time (UTC) | SHA-256 |
| --- | --- | --- |
| Amendment A2 (decisions O1–O7, controls, required blocks per mutation) | 23:33:05 | `a0a3299b55e560f8ce767db2506ea91a1d5bf6ae96874e246c954f0e9d9d0f57` |
| Fixture set v2 hashed; harness v2 not begun | 23:36:31 | manifest `8549f2c582c4d302b07a8a9d595d45529ae5574288b297f91855a4547d032a16` (104 files) |
| A2 erratum 1 (K3 row covers the participants of a removed reaction) | 23:37:40, before any harness v2 code | `6145fdce9c9046df51a22f3d704c2891e8474319c66d4917c0b9a6c224e12de7` |
| Erratum E1 to report v1.0 (mutation × block count; "exact witness") | — | `baa3f52e8c4dc024971917199222edfac4ffbdfa0ef9326bff59c59d91d5c68f` |
| Harness v2 written; development runs | after 23:37 | not frozen (development hashes below) |

Fixture set v2 contains the 50 v1 fixture files byte for byte, and adds: 35 L1-G files (one positive per scanner class
and level, one admissible control), the Michaelis–Menten model `F11_mm_cancel` (2 files), 8 new Julia sources (the
domain-flag control and the mutated sources of mutations 12–15d), 8 declared symbol maps, `expected_v2.json` and
`mutations_v2.json` (22 mutations, 6 controls, each with its required blocks).

## Found during development (harness v2, before any run of record)

1. Harness v1 applied the 50-digit re-evaluation of side T to rates only. A2, Section 2, extends it to derivatives
   and rule targets; control C-B1 would have produced a false FAIL in L1-D without that.
2. The engine's `analyze`, which A2 uses for the engine status in L1-G, imports SciPy. SciPy 1.18.1 was added to the
   harness environment (`env/`).
3. Harness v2 counts a numerical block as PASS only if every configuration passed readback (v0.2, Part V, rule 2).
   No v1 fixture other than `F03c_zero_size` had a readback failure, so no v1 result would change.
4. With the Julia extraction **emulated from the harness's own parser** (development only), every required row of
   every mutation and control matched. That emulation is circular for L3-D by construction and says nothing about
   what Julia constructs. Without any extraction, the 21 rows that need Julia are "unexecuted".

Development hashes of harness v2 (will be re-hashed, and any change listed, immediately before the run of record):
`run_qualification_v2.py 87b29312…`, `sv_core.py c6ae7feb…`, `sv_contract.py 2c76c714…`, `sv_export.py 4e27d98b…`,
`sv_scan.py cf33d8a6…`, `julia/extract_models.jl 2b5490ba…`.

## What the owner runs (O4)

In the Julia environment that ran BM3, from this folder:

```
julia --startup-file=no julia/extract_models.jl julia_extraction_v2.jsonl fixtures/files/*.jl
```

It reads the `@ODEmodel` block of each of the 12 Julia fixtures, builds the model, writes it out and calls no
identifiability function. The first line of `julia_extraction_v2.jsonl` records the Julia and package versions; the
qualification requires StructuralIdentifiability 0.5.34. If the script stops with an error, the error text is what is
needed.

## Then

1. Read the extraction. If its format differs from what the script was written to produce, fix the script or the
   reader, and list the change.
2. Hash harness v2.
3. One run of record on fixture set v2 with that extraction. Report: per fixture and block; per mutation and control
   and required block (matched, mismatched, unexecuted); extraction, source fidelity and agreement with TORUS kept
   apart.
4. Stop. Cohort execution needs separate authorisation.
