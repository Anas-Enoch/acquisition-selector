# TORUS cohort driver v1 — implementation manifest

Hashed before the run of record in `DRIVER_PRE_RUN.sha256` (20:51:55Z; verified on the Mac 20:52:15Z). Implements
`COHORT_DRIVER_SPECIFICATION_v1.md` with errata E1 (expectations) and E2 (runner resolution), schema
`RECORD_SCHEMA_v1.1.json`. Bindings version `torus-driver-bindings/1`.

| File | SHA-256 | Lines | Implements |
| --- | --- | --- | --- |
| `impl/cohort_driver.py` | `f9ed382366775ea66558195f1446807621bde1ce9e2d9b69ec70bddac059e990` | 568 | spec §1–2: command line (`verify`, `plan`, `run`, `status`, `aggregate`) and the pass A–D task plans; §4 record assembly and `record_id`; §5 the store (records, claims and quarantine, torn-tail quarantine, corruption refusal, duplicate refusal), the forked child with limits, the lost-process retry rule, clean stop and resume; §6 applicability and missingness; §7 environment and identity; §8 the log; aggregation through aggregation v1 + C1 |
| `impl/drv_components.py` | `b50bb873a7c004e42e331f038030c3da556eac989461a4e7f9aeaa5cf89afafd` | 210 | spec §3: binding loading and verification; loading of the frozen components (module paths checked, engines by hash, `e3_hash` and `int_rows` from `cw_accept.py`, `numeric`, `eval_case` and `JULIA_BLOCKS` from `run_qualification_v3.py`, by AST from hash-checked source); spec §4: component calls and the Layer 1 transcription rule including L1-H |
| `impl/build_case_table.py` | `fc8c72e1f9115db8e96189cbb76445bb7f9b768ee7cfcaa712ef5b3ccaca27ec` | 109 | spec §4: the cohort case table and symbol maps from the dry-run maps, the populations and the BM3 `predictions.json` (production only; qualified on data) |
| `qual/qualify_driver.py` | `75b5d6f4fedcda9ddbfe52d462c6619e4e2c683d20e4b278a8e0665187a57c74` | 481 | spec §9: Q1–Q11 and K1–K14; direct calls through its own loading code in forked processes |
| `qual/decide_driver.py` | `47b42b33d8648ff53566cc029d160874951d56f46123bcabec5da9008f2bccf7` | 18 | spec §9 decision: PASS only if all 26 criteria hold |
| `S1/qualify_driver_S1.py` | `76ce66161d4d59e3465357a074f763abf2c6cba71fe15ba4537ace24b7554da0` | 134 | supplement S1 (hashed in `S1_PRE_RUN.sha256` before it ran) |

The driver's own manifest hash, as recorded in every record and in `environment.json`:
`5b1ab600a125e155a296f87f758b9315789e0bf1bd304aebedb6daedecec099d`.

**Frozen components it calls, never modifies:**
- engines v4.3 `f50f5049…`, v4.4 `21131e7b…` and v4.5 `7cf19f2b…`;
- harness v3 (`HARNESS_v3.sha256`, 8 files) and wrapper v0.3 (`WRAPPER_v0.3.sha256`, 7 files);
- exact census `857983e2…`, reader X `b556a3df…` and item-3 `ode_scaling.py` `94003284…`;
- aggregation v1 + C1 (`C1_PRE_RUN.sha256`).

The bindings name each one with its hash, and `verify` refuses any mismatch.

**Mocks** (`TORUS_DRIVER_QUAL_MOCKS`) are honoured only when the bindings' mode is `qualification`. The mock kinds are
sleep, raise, exit137, kill_driver, layer1_norow, layer3_r5 and rerun_crash. A mocked record is labelled in
`components.MOCK` on the attempt where the mock acts. Mocks are refused in production mode.
