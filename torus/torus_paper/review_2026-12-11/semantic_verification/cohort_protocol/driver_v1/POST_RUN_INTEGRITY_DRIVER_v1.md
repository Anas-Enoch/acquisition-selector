# TORUS cohort driver v1 — post-run integrity record

Checks after the run of record (20:52:18–20:58:49Z) and after supplement S1 (21:04:00–21:04:06Z). Counts are verified
entries over listed entries. "Absent" means the file is not in that machine's copy; it is not a content failure.

## Mac (`github.pathway`, from the repository root unless stated), 21:00:40Z; S1 pre-run 21:03:59Z

| Manifest | Result |
| --- | --- |
| COHORT_FREEZE_v1.0.txt | 57/57 |
| supplements B1, D1, D2, D4, D5, D5_E1, D6_C1, D6_DRIVER, D6_DRIVER_E1, D6_DRIVER_E2, E1, S1, S1_A1 | 45/45, 17/17, 42/42, 4/4, 11/11, 1/1, 3/3, 107/107, 2/2, 2/2, 20/20, 9/9, 10/10 |
| HASHES_COHORT_A1.txt | 2/2 from the cohort folder (its paths are relative to that folder; from the root 1/2, by path only) |
| aggregation v1 pre-run; C1 pre-run; driver pre-run | 6/6; 7/7; 5/5 |
| S1 pre-run | 2/2 |
| wrapper v0.3 (`WRAPPER_v0.3.sha256`) | 7/7 |
| harness v3 (`fixture_qualification_v3/HARNESS_v3.sha256`) | 7/8 by path, 8/8 by content: `julia_extraction_v3.jsonl` is at the folder top, not in `extraction/`; its hash `c6b61d3d…` equals the manifest's (left as found) |
| git | HEAD `5f0123b`; tracked changes: `.gitignore` and `README.md` modified, three outline/protocol files deleted, the same five as before this round; nothing committed or pushed |

## Cloud, 21:04:51Z (after S1)

| Manifest | Result |
| --- | --- |
| supplements B1, D2, D4, D5, D5_E1, D6_C1, D6_DRIVER, D6_DRIVER_E1, D6_DRIVER_E2, E1, S1, S1_A1; A1 | all in full |
| COHORT_FREEZE_v1.0.txt; supplement D1 | 40/57 and 13/17, 0 content failures; the rest absent from the cloud mirror (verified on the Mac) |
| aggregation v1 pre-run; C1 pre-run; driver pre-run; S1 pre-run | 6/6; 7/7; 5/5; 2/2 |
| harness v3; wrapper v0.3 | 8/8; 7/7 |
| engines | v4.3 `f50f5049…`, v4.4 `21131e7b…`, v4.5 `7cf19f2b…`, as bound |
| run of record during S1 | results `3e9ed084…`, decision `9035ddfc…`, log `2c035f89…`: identical before and after S1 |

## Run outputs

| File | SHA-256 |
| --- | --- |
| `qualification_run/qualification_results.json` | `3e9ed084c97c4217b62c8c2b2ac8efd8a09fe4062e36eafda2e82ce1646143e3` |
| `qualification_run/DRIVER_QUALIFICATION_DECISION.json` | `9035ddfc8f80322f4b46bffc9818b7e5798c7a55c964f41acef05427420c2bca` |
| `qualification_run/run_of_record.log` | `2c035f89d88fd7a367a9707aaa05b03e9774a6fd0928c48aa5d4fc60fca1982a` |
| `qualification_run/store_main/aggregation/AGGREGATION_OUTPUT.json` | `2a1cf971f2f4c9a132ff68161e61613fdfb5d0d8a4cba508c3e50f48b7280bfb` |
| `qualification_run/store_main/aggregation/CHECK.json` | `00b7a485134022f341566b4a3027980f8e561aaf078722ddd439f2ec9f1987fb` |
| `S1/S1_RESULTS.json` | `5671d2bca46cd88831df5b5d6e29d623a27a8aec3fac3fb9d2ed2e14638a4ba3` |
| `S1/S1_run.log` | `2ca8f73d3855cabeabd9a874f745e92a12613413a81d02305bee68eacd351d84` |

The whole `qualification_run/` directory (13 stores, 4.9 MB) is in the deliverables manifest file by file.
