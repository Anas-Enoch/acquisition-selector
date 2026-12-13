# TORUS cohort semantic audit — cohort driver: specification v1

12 December 2026. Owner ruling D6. **Frozen with the record schema v1.1, the qualification setup, the qualification
expectations and the coverage matrix before any driver code exists.** The protocol of record (draft v0.2, A1, A2), the
harness v3, the wrapper v0.3, the engines and the aggregation (v1 with correction C1) are used unchanged. The driver
adds no scientific endpoint. It dispatches frozen functions and writes records. Labels: **[reading]** a reading of a
frozen text, or a mapping that the frozen code does not fix by itself, stated here before any run; **[limit]** something the
frozen components cannot provide.

## 1. Execution contract

The driver (`cohort_driver.py`) is one command with five actions:

| Action | Effect |
| --- | --- |
| `verify --bindings B` | checks every binding of `B` (section 3) against its SHA-256; writes nothing; non-zero exit on any mismatch |
| `plan --bindings B --pass P` | lists the tasks of pass `P` in execution order without executing any |
| `run --bindings B --pass P --out D [--max-seconds T] [--only FILE ...]` | verifies the bindings, loads the store of `D`, runs every task without a terminal record (section 5), and stops cleanly after the task in progress once `T` seconds have passed |
| `status --out D` | counts the terminal records, open claims and quarantined lines; writes nothing |
| `aggregate --bindings B --out D` | the qualified aggregation (v1 with C1) of the records of `D` and the inventory of `B`, written to `D/aggregation/` |

Inputs: a bindings file (JSON) and nothing else. Outputs: the store of `D` (section 5), its log and its environment
record. The driver never edits a component, a frozen file or an input. It writes only under `D`.

## 2. Passes A–D (protocol v0.2 §10; A1 §2)

Within a pass, files and paths are taken in byte order of their names (C locale). For each model the records are
written in the order given.

| Pass | Engine | Population (inventory) | Records per member | Saved record source |
| --- | --- | --- | --- | --- |
| A | v4.3 | `in_engine["v4.3"]`: the census of record, 626 | reconstruction, manifest, endpoint a, endpoint b, steady a, steady b | census of record (`ebi_user_full_v44_derived`, `7a3cfdfc…`) |
| B | v4.3 | the same 626 | layer1 | — |
| C | — | snapshot, 1,058; comparator paths, 495 | l1g per snapshot file; comparator per path (492 historical, 2 local copies, 1 runner) | statuses: census of record, v4.3 run (`2069cf2e…`), v4.5 run (`502374c2…`) |
| D | v4.5 | `in_engine["v4.5"]`: 625 | the six of A, then layer1 | v4.5 run (`502374c2…`) |

BIOMD 579 is in A and B and not in D. The two BIOMD 12 instances are tasks of C. A v4.5 record carries engine v4.5's
hash, and the aggregation labels every v4.5 table with "R1 failed".

## 3. Bindings

A bindings file names every input by path and SHA-256. The driver verifies all of them before the first task and
again after the last. It refuses to start if any differs.

| Role | SHA-256 |
| --- | --- |
| engine v4.3 `lie/biomodels_torus.py` | `f50f50498d4c…` |
| engine v4.4 `biomodels_torus.py` (comparator side T for BM3; protocol §3.1) | `21131e7bd5b1…` |
| engine v4.5 `biomodels_torus_v4_5.py` | `7cf19f2ba501…` |
| harness v3: `sv_core.py`, `sv_contract.py`, `sv_export.py`, `sv_scan.py`, `run_qualification_v3.py` (manifest `2e05529c…`) | as in `HARNESS_v3.sha256` |
| wrapper v0.3: `cw_endpoint.py`, `cw_exact.py`, `cw_accept.py` (manifest `52dc5ece…`) | as in `WRAPPER_v0.3.sha256` |
| exact census v0.1 `exact_census.py` | `857983e2a783…` |
| reader X `exact_census_v0_2_r3.py` | `b556a3dfd7ac…` |
| item-3 code `ode_scaling.py` | `94003284d48b…` |
| reason table: `expected_v3.json` of fixture set v3 (key `engine_reason_class`) | via `FIXTURES_v3.sha256` (`8833c8cc…`) |
| aggregation v1 with C1: `impl_c1/` (`C1_PRE_RUN.sha256`) | as recorded |
| inventory builder input: source inventory TSV, populations record, census JSONLs, item-3 results, historical result files | as in aggregation `inventory.py` |
| census seed records: `torus_summary.json` v4.3 (`fb04967e…`) and v4.5 (`80e0df08…`), both `seed: 20261011` | as given |
| extraction outputs: `julia_extraction_bm3.jsonl` (`7154e742…`), `julia_extraction_bm2b.jsonl` (`20a6172c…`) | as given |
| symbol maps `SYMBOL_MAPS_DRYRUN_v0.2.json` | as in the freeze |
| BM3 `predictions.json` (`b1c705bc…`), BM2-B `predictions.json` (`171247be…`) | as given |
| data: the SBML snapshot and the Julia sources | by the inventory hashes, per file |

Functions that the frozen files define at module level inside a script are executed **from their own source text**.
The driver parses the hash-checked file, takes the definition node of the named function and compiles it in a
namespace that it supplies. This covers `int_rows` and `e3_hash` of `cw_accept.py`, and `numeric` and `eval_case` of
`run_qualification_v3.py`. No line of them is retyped.

## 4. Record production (schema v1.1)

Every record has the v1 fields: `schema` (`torus-cohort-record/1`), `kind`, key fields, `sha256` of the file read,
`producer` and `execution {status, seconds, error}`. Schema v1.1 adds:
- `execution.available` (the E-levels formed before a failure, reconstruction only);
- `execution.attempt`;
- `driver {name, version, manifest_sha256}`;
- `components` (the SHA-256 of every code file the record depends on);
- `inputs` (the SHA-256 of every data file read);
- `record_id` (section 7).

The `producer` field keeps the v1 component-family label that the aggregation validates. The exact code provenance is in
`components` and `driver`. Every payload is the component output passed once through `json.dumps(…, default=str)` and back,
as the wrapper's run of record stored it.

**endpoint** (A, D). `cw_endpoint.endpoint(E, X, path, contract)` with the pass engine `E` and the exact census `X`.
The payload is its output, unchanged.

**steady** (A, D). `sv_contract.l2c(E, X, md, info, mode="steady", variant=contract)`, with `md` from `E.load` and
`E.fix_exponents`, and `info` from `sv_core.sbml_info`. The payload is its output, unchanged; its `status` is in the
schema's vocabulary (A1 §4, A2 §4).

**manifest** (A, D). `sv_contract.manifest(info, md)`. The payload holds:
- `rows` (the rows unchanged);
- `CONFORMING`, `UNDOCUMENTED`, `INCONSISTENT` (from `manifest_summary`; 0 when absent);
- `domain_flags: []`.

[reading] The frozen manifest function computes no domain flag. Per-instance domain flags are those of Layer 3
(column F) and do not enter the summary row (reading R1 of the aggregation).

**reconstruction** (A, D). Two child tasks.
1. *Rerun.* The engine's own `_worker` with the engine's own call protocol (the census code path: the rng is built from
   seed 20261011 and the file name).
   - v4.3 and v4.4: `_worker(path, seed, q)`, one result message, 240 s from launch.
   - v4.5: `_worker(path, seed, q, ack)`. The guard message is acknowledged at once. The limits are 60 s from launch to
     the guard message and 240 s from the guard message, as engine v4.5's main charges them. The guard message is kept in
     `detail`.
2. *Exact.* SHA-256 of the file (E1). Then `X.exact_system(E, md, "dynamic")`, `g = sv_contract._nullspace(A, N)`, and
   `e3_hash(g, N)` of `cw_accept.py` with item 3's `kernel` and `rows_of` (E3), limited to the rest of the model's budget.

The levels, against the saved record of the pass and the item-3 results:

| Level | PASS when | Otherwise |
| --- | --- | --- |
| E1 | file hash equals the saved record's `sha256` | FAIL; MISSING if no saved record of status `ok` |
| E2a | in both modes (dynamic, steady), each of `dim_g`, `param_acting_dim`, `n_constraints`, `rank_abs_conc`, `rank_conc_and_flux`, `param_dim_after_all_abs_conc`, `param_dim_after_all_conc_and_flux` equals the saved value | FAIL, also when the rerun's status is not `ok` |
| E2b | in both modes, `abs_panel_theoremA` and the `greedy_set` of `param_selection_conc` and of `param_selection_conc_flux` equal the saved ones (absent on both sides counts as equal) | FAIL, as above |
| E3 | applicable when the inventory says so; `e3_hash` equals the saved `hnf_sha256` | FAIL; NOT APPLICABLE when not applicable |

The payload holds the four verdicts and a `detail` object: every compared value on both sides, both hashes and the rerun status.

If the rerun ends in time limit or crash, the record takes that status, with payload null and `execution.available`
holding E1 and E3 when they were formed (D6 B1). If the exact child fails, the record takes its status, with E2 in
`available` when it was formed.

**layer1** (B, D). `sv_core.run_layer1(E, path, workdir, xreader=XR)` with the defaults of the cohort: `fixed=()` (the
engine's fixed exponents), `targeted=()`, `times=(0.0,)`, `expected=None`. Points are seeded by the file name. The
harness output is kept whole in `payload.harness`. `payload.blocks` maps to the schema as follows [reading, protocol §9,
derived from the harness counters; where the counters cannot separate two outcomes, the less favourable one is taken]:
- *verdicts:* L1-A to L1-F as the harness returns them;
- *L1-B, L1-C, L1-D outcomes:* over the two side-T pairs (T~R1, T~R2), let `ok`, `bad`, `skipped` be the harness
  counts, `RND` the harness rounding count of the block, and `TSO` the sum of `term_scale_only`. Then
  - `discrepancy = bad`;
  - `not_formed = skipped`;
  - `reference_disagreement` = R1~R2 `bad + band`;
  - `band_rounding_term_scaled = min(RND, TSO)`;
  - `band_rounding_value_scaled = RND − min(RND, TSO)`;
  - the remaining term-scaled comparisons, `TSO − min(RND, TSO)`, are `outside_qualified_regime` if a side-T pair of the
    block has a largest κ above the fixture maximum (3.0 for L1-C, 2,874.9 for L1-D; protocol §9), otherwise
    `term_scaled_only`;
  - `value_scaled = ok − max(RND, TSO)`;
- *largest κ:* the largest over the block's pairs (L1-C, L1-D), otherwise null;
- *configurations:* `configs_tested` is the harness `n_points` (L1-A to L1-D; 0 for L1-E, L1-F).
  `configs_not_formed` is `n_points − min(finite points of the two references)` (L1-B to L1-D) or the largest readback
  mismatch count (L1-A), and `n_points` when a reference was rejected.
- **L1-H** [limit]: NOT APPLICABLE when the file has no `initialAssignment`. Otherwise PARTIAL, with zero counts and the
  note "no frozen component forms L1-H for a cohort model: the harness specification v0.3 §3.4 requires a libSBML-only
  evaluation of the assignment formula, and the frozen harness formed it only against hand-typed fixture formulas". By
  §8.2 such a model cannot reach rows 7–8. This affects at most the 76 census models with an `initialAssignment`.

**l1g** (C). `sv_scan.scan(path)`. For each status source (census, v4.3, v4.5), the saved status and reason of the file go
through `sv_scan.engine_class(status, reason, TABLE)`, then `sv_scan.verdict(found, class, None)`; `hand` is None in
the cohort, as the harness says. The payload holds `scanner`, `verdicts`, and `statuses` (status, reason, class per source).
No engine is run.

**comparator** (C). For a runner path: role, `extraction: null`, `L3: null`, `domain_flag: false`; only the hash is read.
For every other path, the case of the case table (below) goes through the frozen `eval_case`, executed from its source
with these globals:
- `EXP = {"julia_cases": {id: case}}`;
- `F`, which resolves the case's file, map and model names;
- `SHA = {intended: inventory intended hash}`;
- `JREC`, `JENV` from the bound extraction output;
- `E`, the side-T engine of the family: v4.4 for BM3, v4.3 for BM2-B and its local copies (protocol §3.1); v4.5 for
  the fixture family, as in the harness qualification.

The payload holds:
- `role`;
- `extraction` (the bound extraction record unchanged, or null if there is none, in which case L3-C is PARTIAL by the harness);
- `L3`, the eight verdicts L3-A to L3-H;
- `domain_flag = (L3-E flags non-empty)`;
- `layer3_detail`, the `eval_case` output.

The **case table** gives, per path, `file`, `intended`, `map`, `model`, `scenario` and, for S_panel, `panel`.
- For the fixtures it is `CASE_TABLE_FIXTURE.json` (frozen in the setup).
- For the cohort, `build_case_table.py` (frozen with the driver) builds it from frozen data only:
  - scenario from the file name;
  - model from the BIOMD identifier;
  - panel from the `"<model>|meta"` entry of BM3 `predictions.json` (the field the BM3 generator wrote, `bm3.py` line 413);
  - the map converted from the dry-run maps [reading]: state → `states [sid, j]`; global parameter, and species value used as
    a parameter → `parameters [sid, j]`; local parameter `r|p` → `parameters ["r::p", j]`; observation gain of species →
    `gains [sid, j]`. Any other role, or an ambiguous or missing entry, stops the build.

## 5. Execution, store, retry and resume

**Children.** Every component call runs in a forked child of the driver, which has already imported the bound modules. The
result comes back through a pipe.
- If the limit passes, the child is killed and the status is `time limit`.
- If the child dies without a result, the status is `crash`, with error "worker died (exit code n)".
- If the component raises, the status is `crash`, with the exception text (at most 400 characters).

A component that returns has the status `completed`.

**Limits** (protocol §10).
- 900 s per model and pass, spent over its records in order.
- 240 s for the engine rerun inside it.
- When the model's budget is used up, each remaining record is written `time limit` with the error "model budget of 900 s
  exhausted", without starting a child.
- L1-G and comparator tasks have 900 s each.

**Store** of `D`:
- `records/<pass>.jsonl`: one terminal record per line, as `{record_id, record}`;
- `claims/<pass>.jsonl`: one line per attempt, as `{key, attempt, pid, started}`, written and synced before the child starts;
- `quarantine/<pass>.jsonl`;
- `log.jsonl`;
- `environment.json`.

Lines are appended, flushed and synced. Nothing is ever rewritten.

**Loading.**
- Every line is parsed and its `record_id` recomputed.
- A final line without its newline that does not parse is a torn write: it is copied to quarantine, removed from the
  record file by truncating it to the last complete line (the only truncation the driver makes, logged with the
  quarantined bytes), and its task counts as a lost process.
- Any other unreadable line, or any record whose `record_id` does not match, stops the driver ("store corruption"),
  and nothing is written.
- Two terminal records for one key stop the driver too.

**Resume.**
- A task with a terminal record is skipped.
- A task with claims and no terminal record is a lost process:
  - one claim: it runs again (attempt 2), which is the protocol's "one retry only after a lost process";
  - two claims: a terminal `crash` record with the error "lost process: no terminal record after 2 attempts" is
    written, and the task is not run.
- A recorded time limit or crash is terminal and is never retried.

The store refuses a second terminal record for a key (`DuplicateRecord`).

**Clean stop.** With `--max-seconds T`, no task starts once `T` has passed; the run ends with no open claim. A clean stop is
not a lost process.

## 6. Applicability and missingness

| Kind | Expected for | When not run |
| --- | --- | --- |
| endpoint, steady | every member of the pass engine's population × {a, b} | missing; the aggregation counts it "missing or not computed" |
| reconstruction, manifest, layer1 | every member of the population | missing; column A "not completed" |
| l1g | every snapshot file | missing |
| comparator | every inventory comparator path | missing; its historical denominator is kept |

Within a record:
- E3 applies when the inventory says so;
- L1-B follows the harness;
- L1-H follows section 4;
- a runner has no Layer 3.

The driver never removes a member because of its result.

## 7. Environment, provenance and identity

`environment.json` holds:
- Python, the platform, and the versions of SymPy, NumPy, SciPy, libSBML, libRoadRunner, COPASI and python-flint;
- the bindings file's own hash and the verified binding hashes;
- the seeds: census 20261011, and the harness defaults.

`record_id` is the SHA-256 of the canonical JSON of the record without `execution.seconds`, `execution.error`,
`execution.attempt` and `record_id`. These are the explicitly variable execution metadata (D6 D8). Scientific
content, keys, statuses, inputs and components enter it.

## 8. Logging and integrity

`log.jsonl` holds one event per line: run start and end, binding verification (both), each claim, each terminal
record (key, status, seconds), quarantine, refusals and clean stop. The bindings are verified before the first task and after the
last. The qualification adds a pre-run hash of the driver and decision script, and a post-run check.

## 9. Qualification (D6 D1–D14)

**Population.** Fixtures only, as frozen by the setup (`qsetup_driver_v1.py`):
- the 44 SBML instances of the wrapper v0.3 endpoint acceptance, the 35 L1-G fixture files, and the four fixture files
  without an `initialAssignment` (F01, F11, both levels) so that both L1-H branches occur: 83 snapshot files, of which 50
  are in each engine's population;
- census-style reference runs of the frozen `_worker` of v4.4 (as the census), v4.3 and v4.5;
- item-3 hashes from the wrapper's E3 qualification;
- the 14 Layer 3 cases of record, with their extraction of record (`julia_extraction_v3.jsonl`);
- one runner;
- the qualification inventory QINV.

No cohort model is executed. The plan on the real inventory lists tasks and runs none.

**Parts and expected outcomes** (`QUAL_EXPECTATIONS_DRIVER_v1.json`). "Direct call" means the same frozen function
called by the qualification script itself, in a separate process, with the same arguments.

| Id | D6 | Part | Expected |
| --- | --- | --- | --- |
| Q1 | D1 | `verify` on the qualification bindings; and on a copy with one hash changed | passes; refused, naming the binding |
| Q2 | D2, D13 | `plan` on the production inventory, every pass | 3,756 / 626 / 1,058 + 495 / 4,375 tasks for A / B / C / D; BIOMD 579 in A and B, not in D; both BIOMD 12 instances in C; byte order |
| Q3 | D2, D4, D10 | passes A–D on QINV with the real components | every expected record present; every payload equal to a direct call of its component (canonical JSON) |
| Q4 | D3 | endpoint records against the v0.3 run of record | 176/176 payloads equal to the recorded outputs without the key `seconds` |
| Q5 | D2 | reconstruction on QINV | E1, E2a, E2b PASS on every member of each population; E3 PASS on every applicable member; NOT APPLICABLE elsewhere |
| Q6 | D2 | L1-H applicability | NOT APPLICABLE exactly where the file has no `initialAssignment`; otherwise PARTIAL with the note |
| Q7 | D5, D10 | comparator records of the 14 cases | the eight verdicts and the L3-E flags equal those of `results_v3.json`; extraction and mathematical status in separate fields; runner hash-only |
| Q8 | D10 | L1-G records | v4.5 statuses equal to the engine statuses of `results_v3.json` on its 35 files; verdicts equal to a direct call |
| Q9 | D11 | `aggregate` on the qualification store | accepted; invariants and structural rules hold; every member has a per-model row |
| Q10 | D8 | passes A and B twice on six members, in two stores | identical `record_id`s and payloads |
| Q11 | D4 | data-only check of `build_case_table.py`: the map conversion over all 494 dry-run entries, and the panel lookup on a synthetic `predictions.json` | total, one-to-one, no unknown role; panels as typed |

**Controls** (mocks are labelled `MOCK` in the record's `components` and in the log; they never touch a component file):

| Id | D6 | Control | Expected |
| --- | --- | --- | --- |
| K1 | D6 | MOCK component sleeping 60 s under a 2 s limit | `time limit`, payload null; not rerun on resume |
| K2 | D6 | MOCK component raising `RuntimeError("mock crash")` | `crash`, error containing that text |
| K3 | D6 | MOCK component exiting with code 137 | `crash`, "worker died (exit code 137)" |
| K4 | D7, D9 | MOCK kill of the driver during the 9th task of a 6-member pass A, then resume | completed records kept; the task runs once more (attempt 2); final `record_id`s equal those of an uninterrupted run; no duplicate |
| K5 | D9 | MOCK killing the driver on the same task twice, then resume | terminal `crash` "lost process: no terminal record after 2 attempts"; a further resume runs nothing |
| K6 | D7 | torn final line in the store | quarantined; the task reruns; log event |
| K7 | D7 | one byte changed in a middle record | refusal "store corruption"; store unchanged |
| K8 | D9 | a second terminal record for an existing key | `DuplicateRecord`; store unchanged |
| K9 | D12 | missing required provenance: the extraction record of one fixture case without `sha256` (a MOCK copy of the extraction output) | aggregation provenance "not recorded" 1 |
| K10 | D12 | no applicable summary row: MOCK Layer 1 component returning L1-C FAIL with reference disagreement | "no row applies" with reason and columns; I8 holds |
| K11 | D12 | missing reconstruction evidence: MOCK rerun crash for one member | `crash` with `available` {E1, E3}; evidence "not computed", kept; row 1 |
| K12 | D12 | comparator outside R5: MOCK Layer 3 returning L3-E NOT APPLICABLE | "status not determined by R5", listed with its evidence |
| K13 | D9 | clean stop with `--max-seconds 0` after one task, then resume | no open claim; resume completes; identities as uninterrupted |
| K14 | D14 | log and environment | every terminal record has its log event; bindings verified twice; environment complete |

**Decision.** PASS only if every part and every control is as expected. No partial pass. The decision script is
hashed before the run of record.

## 10. Production (anticipated; not executed)

1. Transfer from the Mac:
   - the snapshot `biomodels_cache_ebi_full/` (1,058 files, 180 MB, 15.5 MB compressed);
   - the 495 Julia sources (0.5 MB) and the two `predictions.json`.

   The run records, extraction outputs, dry-run maps and item-3 results are already in the cloud.
2. `build_case_table.py --bindings B_PROD --out CASES.json`, then add its hash to `B_PROD`.
3. `cohort_driver.py verify --bindings B_PROD`.
4. `cohort_driver.py run --bindings B_PROD --pass A --out RUN --max-seconds 540`, repeated until `status` shows no remaining
   task; then the same for B, C and D in that order.
5. `cohort_driver.py aggregate --bindings B_PROD --out RUN`.

**Resources** [estimate, protocol §11]: A under 1 h, B 3–8 h, C under 2 h, D about A + B; 24 h approved. Disk under
2 GB. Memory as the harness. The cloud workspace stops background programs soon after a reply, so production runs
as foreground chunks of at most 9 minutes (`--max-seconds 540`), each resumable. The Mac's VM lacks RoadRunner and
COPASI and is not a target.

**Stopping conditions:**
- the 24 h budget is spent: stop where it is and report coverage;
- a wrapper defect: stop and go to the owner;
- a binding mismatch: refused at start;
- store corruption: stopped;
- one retry only after a lost process; nothing is corrected silently; no result-dependent exclusion.

## 11. Limits and items for the owner

- **L1-H cannot be formed for cohort models** with the frozen harness (section 4). The 76 census models with an
  `initialAssignment` are PARTIAL on L1-H and cannot reach rows 7–8. A libSBML-only evaluator would be new code with its
  own qualification.
- **Unreachable cases.** The frozen `run_layer1` returns FAIL only when the references agree, so "no row applies" cannot
  arise from it. The frozen `eval_case` returns L3-E in PASS, FAIL or PARTIAL, so "status not determined by R5" cannot
  arise from it either. Both are qualified by mocks only.
- **Bounded Layer 1 outcome counts.** The split of rounding and term-scaled comparisons, and of the configurations not
  formed, are bounds derived from harness counters (section 4). They do not move the summary row.
- **The cohort case table is qualified on data only.** Its map conversion is checked on all 494 dry-run entries and its panel lookup on a
  synthetic file. Its first use on cohort sources is in production.
- **Independence.** One author wrote the specification, the setup, the expectations and the driver. Agreement between
  driver records and direct calls shows faithful dispatch and transfer. It does not verify the mathematics of any component.
