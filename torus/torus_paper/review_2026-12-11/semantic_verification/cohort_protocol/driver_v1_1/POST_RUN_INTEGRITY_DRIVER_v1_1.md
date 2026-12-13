# TORUS cohort driver v1.1 — post-run integrity record

Cloud, 2026-12-12 22:49:37Z, after the run of record (22:37:02–22:47:06Z) and the production revalidation. Counts are
verified entries over listed entries, with the number of content failures.

| Manifest | Result |
| --- | --- |
| COHORT_FREEZE_v1.0.txt; supplement D1 | 40/57 and 13/17, 0 content failures; the rest absent from the cloud mirror and verified on the Mac |
| supplements B1, D2, D4, D5, D5_E1, D6_C1, D6_DRIVER, D6_DRIVER_E1, D6_DRIVER_E2, D7, E1, S1, S1_A1 | complete, 0 failures |
| supplements D8_SPEC, D8_SPEC_E1, D8_SPEC_E2 | 5/5, 2/2, 2/2 |
| HASHES_COHORT_A1 | 2/2 |
| aggregation v1 pre-run; C1 pre-run | 6/6; 7/7 |
| driver v1 pre-run; S1 pre-run; driver v1 deliverables; preflight deliverables | 5/5; 2/2; 114/114; 514/514 |
| driver v1.1 pre-run | 11/11 (also verified on the Mac at 22:37:01Z, before the run) |
| harness v3; wrapper v0.3 | 8/8; 7/7 |
| engines | v4.3 `f50f5049…`, v4.4 `21131e7b…`, v4.5 `7cf19f2b…` |
| driver v1 `cohort_driver.py` | `f9ed3823…`, unchanged |
| processes | no driver process left after the run |

## Run outputs

| File | SHA-256 (prefix) |
| --- | --- |
| `qualification_run/v1_1_results.json` | `5f18d7672b46a20e…` |
| `qualification_run/DRIVER_v1_1_QUALIFICATION_DECISION.json` | `1ae300bee0368c26…` |
| `qualification_run/run_of_record.log` | `cce29953b2a11391…` |
| `qualification_run/V13/DRIVER_QUALIFICATION_DECISION.json` (v1 criteria against v1.1) | `7e510322e86e794d…` |
| `qualification_run/V13_S1_RESULTS.json` | `8065163439a00dbf…` |
| `qualification_run/V13/store_main/aggregation/AGGREGATION_OUTPUT.json` | `2a1cf971f2f4c9a1…`, identical to v1's run of record |

Every file of `qualification_run/` (6.7 MB) is listed with its full hash in `DELIVERABLES_DRIVER_v1_1.sha256`.
