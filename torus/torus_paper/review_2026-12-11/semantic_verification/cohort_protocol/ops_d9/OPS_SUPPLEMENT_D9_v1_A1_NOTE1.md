# Amendment A1 — note N1: where the amended code lives (append-only)

`OPS_SUPPLEMENT_D9_v1_A1.md` says the change is made in `clearance.py`. Made in place, it would break
`COHORT_FREEZE_v1.0_SUPPLEMENT_D9_OPS.txt`, which pins `clearance.py` at its v1 hash. The Mac correctly refused to
overwrite the file. So:

| File | Status |
| --- | --- |
| `clearance.py`, `run_chunk.py` | v1, unchanged; `clearance.py` restored to `8565edfc…` in the cloud |
| `clearance_a1.py` | `clearance.py` plus the A1 change: contained survivors charged through containment (`DIFF_clearance_v1_to_clearance_a1.diff`, 6 lines) |
| `run_chunk_a1.py` | `run_chunk.py` with one line changed: it imports `clearance_a1` |
| `test_ops_A1b.py` | test T11, run against `clearance_a1.py` |
| `OPS_D9_A1_PRE_RUN.sha256` | superseded: its `clearance.py` line never matched on the Mac, and no test ran under it |
| `OPS_D9_A1_PRE_RUN_v2.sha256` | the pre-run hashes of record for A1 |

Production runs use `run_chunk_a1.py`.
