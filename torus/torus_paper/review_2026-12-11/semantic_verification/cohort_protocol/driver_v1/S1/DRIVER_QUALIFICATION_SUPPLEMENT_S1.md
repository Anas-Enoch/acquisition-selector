# TORUS cohort driver v1 — qualification supplement S1 (declared before execution)

**Status:** declared 2026-12-12, after the run of record (20:52:18–20:58:49Z) and before any S1 check ran.
**Author:** the same author as the driver, its specification and its qualification script. This is not an
independent review.

## 1. Why S1 exists

While I was writing the qualification report, I read the frozen specification §9 text against the qualification
script of record. The script is narrower than three frozen expectations.

| Frozen text (§9) | What `qualify_driver.py` of record checked | Gap |
| --- | --- | --- |
| Q3: "every payload equal to a direct call of its component (canonical JSON)" | 783 of 798 records by a direct call. The 15 comparator records were skipped (`else: continue`). | The 14 Layer 3 payloads and the runner payload were not compared with a direct call. Q7 compared only their eight verdicts and L3-E flags with `results_v3.json`. |
| Q2: "byte order" | the order of passes A, B and D, and the L1-G tasks of pass C | the order of the 495 comparator tasks in pass C was not checked |
| K4: "no duplicate" | records gathered into a dictionary by key | a duplicate line would have collapsed silently |
| Q7: "runner hash-only" | the runner payload | the record's source hash was not compared with the frozen runner |

None of these gaps came from a result. The run of record reported every part and control as expected.

## 2. What S1 does not change

- The run of record, its store and its outputs are read only. S1 writes nothing under `driver_v1/qualification_run/`. It
  checks the hashes of the run's results, decision and log before and after.
- The decision of record (`DRIVER_QUALIFICATION_DECISION.json`, PASS from the hashed `decide_driver.py`) is kept as
  produced. It is reported together with the gap above.
- No driver, component, specification or expectation is changed.

## 3. Checks and expected outcomes (fixed here, before the run)

| Id | Frozen item | Check | Expected |
| --- | --- | --- | --- |
| S1-a | Q3 | For each of the 14 fixture comparator records of the main store, a fresh direct call of the frozen `eval_case`. The call runs in a forked process. Its namespace is built by this script: `numeric`, `eval_case` and `JULIA_BLOCKS` are taken from the hash-checked `run_qualification_v3.py`, and the harness modules are imported directly. The arguments are reconstructed from the specification §4 text: case-table entry, resolver, intended hash, extraction record and of-record environment, and side-T engine v4.5. The full payload `{role, extraction, L3, domain_flag, layer3_detail}` is compared in canonical JSON. | 14/14 equal |
| S1-b | Q3 | each record's `layer3_detail` against the v3 run-of-record output `results_v3.json` `layer3[<case>]`, without the two keys that run added after `eval_case` returned when the case carried `expect` (`expected`, `matrix`) | 14/14 equal |
| S1-c | Q3, Q7 | the runner record: payload `{role: runner, extraction: null, L3: null, domain_flag: false}`; record `sha256` equal to the hash of the bound runner source and to the `julia/extract_models.jl` entry of `HARNESS_v3.sha256` | equal |
| S1-d | Q2 | the comparator tasks of pass C, and pass C as a whole within each kind, in byte order on the production template and on QINV | byte order |
| S1-e | K4, D9 | the raw lines of every `records/*.jsonl` in every store of the run of record, keyed by (kind, engine, file or path, contract) | no key appears twice |

## 4. Rule

The frozen §9 criterion counts as met only if the decision of record is PASS **and** S1-a to S1-e all meet their
expectations. Otherwise the qualification is reported as FAIL on the item concerned. Nothing is repaired in this round:
a repair would be a new driver version with its own qualification.
