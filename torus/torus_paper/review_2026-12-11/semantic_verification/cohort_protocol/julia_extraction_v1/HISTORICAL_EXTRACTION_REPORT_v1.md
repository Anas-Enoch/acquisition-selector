# TORUS — historical Julia extraction report, v1

12 December 2026. Stage authorised by owner-decision supplement D1 and continued by ruling D2. The owner ran the frozen
extraction script on his Mac; this report reads its outputs. No identifiability function was called, no source file
was changed, nothing was rerun or repaired. No cohort model was run and no equation was compared with TORUS.

Three things are kept apart throughout:

| Level | Meaning | Result |
| --- | --- | --- |
| Execution success | both Julia processes ended with exit code 0 | **yes, both** |
| Extraction success | a model object was constructed from the `@ODEmodel` block and written out | **490 of 492 historical instances; 2 of 2 local copies** |
| Mathematical equivalence with TORUS | the extracted equations equal side T (block L3-E) | **not tested** |

## 1. Execution

| | BM3 | BM2-B (with local copies) |
| --- | --- | --- |
| Arguments | 450 | 44 |
| JSONL lines (1 environment record + 1 per argument) | 451 | 45 |
| Exit code | 0 | 0 |
| Started, finished (UTC) | 16:37:59, 16:38:18 | 16:38:18, 16:38:25 |
| Elapsed (`/usr/bin/time`) | 19.27 s (17.37 s user) | 6.64 s (6.52 s user) |
| Maximum resident memory | 640 MB | 622 MB |
| Output SHA-256 | `7154e742edc327efe6d379d90b840c2291f462f2d061a47f206e68e7319cf361` | `20a6172cced8c6ec6abbacc523d27daedd4807860e7a9ca2e07b00bec167418b` |

Both output hashes equal the owner's terminal record and the file `OUTPUT_HASHES.txt` written by the run. The final
message of the shell script is not a verdict; the statements here rest on the recorded exit codes, the records
themselves and the two bookkeeping scripts.

## 2. Arguments against the frozen inventory

Checked path by path, not by count (`ARGUMENTS_AND_DETAILS_v1.json`).

| | BM3 | BM2-B with local copies |
| --- | --- | --- |
| Arguments / paths in the frozen inventory | 450 / 450 | 44 / 44 (42 + 2) |
| Same set | yes | yes |
| In the arguments and not in the inventory | 0 | 0 |
| In the inventory and not in the arguments | 0 | 0 |
| Duplicated arguments | 0 | 0 |
| Order | the inventory's order | the inventory's order: the 42 files, then the 2 local copies |
| Record `i` of the output is argument `i` | all 450 | all 44 |

`run_bm2b.jl` (the runner, not a model) was not passed, as frozen.

## 3. Extraction outcome by population

| Population | Expected | Extracted | Failed | Missing | Partial |
| --- | --- | --- | --- | --- | --- |
| BM3 historical source instances | 450 | 450 | 0 | 0 | 0 |
| BM2-B historical source instances | 42 | 40 | **2** | 0 | 0 |
| Historical source instances, total | 492 | 490 | 2 | 0 | 0 |
| Local control copies (`local863`) | 2 | 2 | 0 | 0 | 0 |
| Distinct historical source contents (by SHA-256) | 460 | 458 | 2 | — | — |

- Instances were not merged. 32 source contents occur twice, once in BM3 and once in BM2-B; each instance has its own
  record. No content has instances with different outcomes.
- The two local copies have contents of their own; neither is a historical content.
- The bookkeeping script prints "distinct source files extracted: 460". That number is 458 historical contents plus
  the 2 local copies. It equals the 460 of the inventory by coincidence and must not be read as "all 460 extracted".

## 4. The two failures: BIOMD 12

Both BM2-B files of BIOMD0000000012 (`_S_abs.jl`, `_S_rel.jl`) failed. BIOMD 12 has no file in BM3.

What happened today, in this environment: evaluating the `@ODEmodel` block raised

```
LoadError: ArgumentError: The system does not seem to have rational (polynomial divided by polynomial) right-hand side.
More precisely: function log is nonarithmetic one.
```

identically for both files. No model object was constructed, so the record holds only `file`, `status` and `error`.
The script never reads the lines after the block, so the error arose in the macro and not in any identifiability
call.

What this does not establish: at which stage the historical BM2-B run failed. The historical record carries a tool
error that begins with the same sentence. This extraction shows where the error arises now; it is not evidence about
the control flow of the historical run.

The failures are reported, not repaired. The two source files are unchanged (section 8).

## 5. Hash correspondences

| Check | Result |
| --- | --- |
| Source hash written by Julia equals the frozen inventory hash | 492 of 492 extracted records |
| Failed records | 2; the script writes no hash on failure. Their files match the inventory by the independent check of section 8 |
| Source hash of the declared symbol map equals the extracted source hash | 490 of 490 |
| Identical source bytes, different extraction | 0 |
| Identical model block, different extraction | 0 |
| BM2-B instance against the BM3 instance of the same name | 32 pairs: bytes identical 32, block identical 32, extraction identical 32 |
| Local copy against its frozen original | 2 pairs: bytes differ (as recorded in the inventory), block identical 2, extraction identical 2 |

Extracted model blocks: 449 distinct among the 492 extracted records. 38 blocks are shared by more than one instance
(81 instances): 30 by a BM3 and a BM2-B file of the same name; 2 by a BM3 file, a BM2-B file and the local copy
(BIOMD 863); 6 by BM3 files of different names (15 instances), where scenarios of one model have the same block.

## 6. Structure and symbol maps

Structure of the 492 extracted records: every state has an equation (492), every output has an equation (492), the
generators are exactly the states, outputs, inputs and parameters (492), no record has an input (0). States per model
1 to 8; parameters 1 to 28.

Declared symbol maps (frozen, `SYMBOL_MAPS_DRYRUN_v0.2.json`), names only:

| | Result |
| --- | --- |
| Extracted historical instances whose states and parameters equal the declared map exactly | 490 of 490 |
| Symbols extracted / declared | 8,699 / 8,699 |
| Extracted and not declared; declared and not extracted | 0; 0 |
| Number of outputs equals the declared number | 490 of 490 |
| Local copies, read against the map of their frozen original | 2 of 2 covered |
| Not assessed | the 2 failed BIOMD 12 instances: there is no extracted model to compare |

A map that covers the names says the names are bound. It does not say the equations are the same as TORUS's.

## 7. Environment

| | |
| --- | --- |
| Machine | Apple M2, arm64, 8 CPUs, 8 GB; macOS 14.5 (23F79) |
| Julia | 1.13.1, `/Users/nour/.juliaup/bin/julia`, `--startup-file=no` |
| Active project | `/Users/nour/.julia/environments/v1.13/Project.toml`; `JULIA_PROJECT`, `JULIA_LOAD_PATH`, `JULIA_DEPOT_PATH` unset |
| StructuralIdentifiability / AbstractAlgebra / Nemo | 0.5.34 / 0.50.3 / 0.56.2 |
| `Manifest.toml` | `e6f3fd8b…`, 69 packages, `julia_version = "1.13.1"`; copy kept as `Manifest_v1.13_at_extraction.toml` |
| `Project.toml` | `8051cf63…`; one dependency, StructuralIdentifiability |
| Modification time of the manifest | 2026-10-13 03:37:37 +0100 |
| Extraction script | `72d3cdc5…`, the frozen v3, recorded by Julia in both environment records |
| Both runs | identical environment records |
| Against the fixture extraction of 12 December 01:40Z | identical in every recorded field |

Historical environment identity is **not established**. The manifest's modification time is earlier than the BM3 run
of 2 December; its relation to the dates of the BM2-B runs was not examined here. By the frozen protocol an earlier
modification time is supporting evidence, not proof: a modification
time is not a record of what a past process loaded, and no manifest was recorded when BM3 or BM2-B ran. What this
report establishes is the environment of today's extraction.

## 8. Integrity

| Moment (UTC) | Where | Result |
| --- | --- | --- |
| 16:15 and 16:21, before the run | owner's Mac | freeze 57 of 57; supplements E1 20 of 20, B1 45 of 45, D1 17 of 17; 495 Julia source files equal the frozen inventory; no extraction output present; script hash `72d3cdc5…` |
| 16:37:58, by the run script | owner's Mac | script hash verified before the first command |
| 16:43, after the run | owner's Mac | the same manifests, all entries; **495 of 495 Julia source files unchanged**; no file in `bm3_sijl` or `bm2b_sijl` newer than the run script; wrapper and acceptance records unchanged; git HEAD `5f0123b`, no commit |

`POST_RUN_INTEGRITY_EXTRACTION_v1.txt` holds the post-run output as written on the Mac.

## 9. Limits

- Equivalence of the extracted equations with TORUS (L3-E), numerical agreement with the reference simulators (L3-F),
  the observation model (L3-G) and the call contract (L3-H) are cohort blocks and were not run.
- The extraction shows what StructuralIdentifiability.jl 0.5.34 constructs today from each file. It is current
  extraction fidelity, not historical environment fidelity.
- The Julia sources leave every initial condition free. They say nothing about initial assignments.
- `verify_arguments_v1.py` was written after the run, to answer the owner's item 3; `check_extraction_v1.py` and the
  run script were written and hashed before it (supplement D1).
- The run script records the two exit codes and does not turn them into an exit code of its own.

## 10. Files

In `julia_extraction_v1/`: this report; `run_historical_extraction_v1.zsh`, `check_extraction_v1.py` (both in D1);
`verify_arguments_v1.py`; the records written by the run (argument lists, environment record, manifest and project
copies, times, output hashes, standard output and error); `EXTRACTION_CHECK_v1.json`; `ARGUMENTS_AND_DETAILS_v1.json`;
`POST_RUN_INTEGRITY_EXTRACTION_v1.txt`; `DELIVERABLES_EXTRACTION_v1.sha256`.
The two outputs are where the frozen commands wrote them, in `cohort_protocol/`.
