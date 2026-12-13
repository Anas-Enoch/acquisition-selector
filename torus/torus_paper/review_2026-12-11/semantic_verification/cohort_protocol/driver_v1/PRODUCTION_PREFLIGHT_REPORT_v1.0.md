# TORUS cohort driver v1 — production preflight report v1.0

**Date:** 2026-12-12, 21:25–21:45 UTC. **Authorisation:** D7 (`OWNER_DECISIONS_D7_2026-12-12.md`), production preflight
only. **Author:** the same author as the driver; not independent.
**Stop:** after this report. No production pass was launched. No scientific component was called on a cohort model. No
census, extraction rerun, solver call, engine or wrapper change, manuscript revision, packaging, commit or push. R1
remains failed.

## 0. Outcome

| | |
| --- | --- |
| Data, bindings, generated inputs, plan, environment | all ten D7 §B steps complete; every check passed |
| `verify` on the production bindings | exit 0, `ok: true`, 529 bound files, no problem |
| Plan | A 3,756, B 626, C 1,553, D 4,375; total 10,310 tasks |
| Substantive implementation defect | none found. The driver does what its frozen specification says. |
| Findings for the owner | 1. My anticipated chunk procedure was wrong (erratum E3-2). 2. A child process survives the death of the driver (§10, F2). 3. The aggregation shows a doubly lost task only as `crash`. 4. The 24 h budget is a procedure, not a driver function. |

Finding 2 is outside the frozen specification. I handle it with a mandatory check before every launch rather than a
code change. If you judge it substantive, a driver v1.1 with its own version, hash and qualification would come before
production.

## 1. Steps (D7 §B)

| # | Step | Result |
| --- | --- | --- |
| 1 | Transfer | One archive from the Mac (15.6 MB, `598bc751…`), built from the frozen inventory's own file list: 1,058 snapshot files, 495 comparator sources, both `predictions.json`, and the v4.3 `torus_summary.json`. Unpacked into an empty folder `/home/claude/torus_production/data`, with no unsafe path. |
| 2 | Membership and identity | On the Mac, 1,555 inventory hashes equal before packing. In the cloud: snapshot 1,058/1,058, no extra, no missing, no hash or size difference; comparator 495/495; 1,556/1,556 equal to the Mac manifest. The Mac folder also holds `provenance.json`, which is not in the inventory and was not transferred. |
| 3 | Bindings | `B_PROD.json` (`11e9abfb…`): every path absolute; mode `production`; no mock flag; limits and seed as frozen. |
| 4 | Case table and maps | `build_case_table.py --bindings B_PROD --out CASES.json --maps MAPS` (erratum E3-1): 494 cases, 494 maps, 2 local copies mapped from their originals. A second build gave byte-identical output. Every S_panel case (150) carries a panel from BM3 `predictions.json` (1–4 species); no other case has one. |
| 5 | Generated inputs bound | `case_table` and 494 `map:*` entries in `B_PROD.json`, so `verify` checks them at every start and end; listed in `GENERATED_INPUTS.sha256` (`6611ffbc…`) |
| 6 | Historical accounting | 492 originals (BM3 450, BM2-B 42); local copies `bm2b_sijl/local863/BIOMD0000000863_S_{abs,rel}_local.jl`; runner `bm2b_sijl/run_bm2b.jl`; both BIOMD 12 instances (BM2-B `S_abs`, `S_rel`, historical status "error"); roles historical 492, local copy 2, runner 1. BM2-B and BM3 `BIOMD0000000863_S_abs.jl` are byte-identical, and so are the two `S_rel`: separate instances with the same content. |
| 7 | `verify` | exit 0 (`VERIFY_AND_PLAN_OUTPUT.txt`) |
| 8 | Plan | see §5 |
| 9 | Environment | equal to the qualified environment (§6) |
| 10 | Store, logging, persistence, budget | §8 |

Every step read files only. Building the case table reads the dry-run maps and predictions; `verify` and `plan` hash
files and list tasks. No engine, harness or wrapper function ran on a cohort model.

## 2. Bindings and fingerprints

| File | SHA-256 |
| --- | --- |
| `preflight/B_PROD.json` (the production bindings; working copy `/home/claude/torus_production/B_PROD.json`) | `11e9abfba12c5923526d3fc424e3b19849767cdfa329a887fcbbd8f35868b2f2` |
| `preflight/B_PROD_stage1.json` (before the generated inputs were bound; used only to build them) | `9fe60e81…` |
| `preflight/generated/CASES.json` | `94bfa4f3398c36bcd6eac77287696dfbf7218315336e96e57a225eddc35cee69` |
| `preflight/GENERATED_INPUTS.sha256` (case table and 494 maps) | `6611ffbc…` |
| transfer archive on the Mac, `cohort_protocol/production_sources_transfer_2026-12-12.tar.gz` | `598bc751882e33834597309aeda6fdfc32c3c52a7afb7d994f427173d5bf6702` |

The bindings fill the four records the template left open:
- BM3 `predictions.json` `b1c705bc…` and BM2-B `predictions.json` `171247be…`;
- seed records v4.3 `fb04967e…` and v4.5 `80e0df08…`.

Each path was checked against its template hash before it was written. The extraction outputs bound for production
are `julia_extraction_bm3.jsonl` (`7154e742…`) and `julia_extraction_bm2b.jsonl` (`20a6172c…`). The misplaced fixture
file on the Mac (`julia_extraction_v3.jsonl`) is not a production input.

## 3. Sources

`SOURCE_INTEGRITY.json` (`962eda41…`), written by `preflight/preflight_sources.py`, holds:
- the inventory's populations;
- the snapshot and comparator membership and hashes;
- the records;
- the comparison with the Mac manifest;
- the accounting in §1.

## 4. Generated inputs

The case table and maps are deterministic outputs of bound inputs (the frozen dry-run maps `09fda787…`, populations
`7d64f424…`, BM3 `predictions.json`) and of the hashed builder. A second build reproduced them byte for byte. Each map is
bound by path and hash, so a changed map refuses the run at its start. The case table's hash also enters every
comparator record's `inputs`.

## 5. Plan and applicability (`PLAN_AND_ENVIRONMENT.json`, `74885726…`)

| Pass | Tasks | Kinds |
| --- | --- | --- |
| A | 3,756 | reconstruction 626, manifest 626, endpoint 1,252, steady 1,252 |
| B | 626 | layer1 626 |
| C | 1,553 | l1g 1,058, comparator 495 |
| D | 4,375 | reconstruction 625, manifest 625, endpoint 1,250, steady 1,250, layer1 625 |
| Total | 10,310 | |

- **BIOMD 579:** in A, B and C (C covers all 1,058 snapshot files), not in D.
- **BIOMD 12:** both instances are in C.
- **Order:** every pass is in byte order.
- **Applicability:** v4.3 626 members and v4.5 625. Per population, 470 are E3-applicable and 76 carry an
  `initialAssignment`; those 76 stay PARTIAL on L1-H, as accepted in D7.
- **The driver's own data check:** run over every task of the four passes, no file missing or different.
- **Extraction outputs:** both are of record (Julia 1.13.1, extraction script as in the inventory). 450 of 450 BM3
  cases and 44 of 44 BM2-B cases have an extraction record. Side T is v4.4 for BM3 and v4.3 for BM2-B.

## 6. Environment

Production is the qualified environment, the same interpreter `/home/claude/semver/venv/bin/python` in the same
workspace:

| | |
| --- | --- |
| Python | 3.13.18 |
| Packages | sympy 1.14.0, numpy 2.4.4, scipy 1.18.1, libsbml 5.21.2, RoadRunner 2.12.0, COPASI 4.49.313, python-flint 0.9.0 |
| Platform | Linux x86-64, 2 CPUs |
| Disk | 26 GB free |
| Driver code | equal to `DRIVER_PRE_RUN.sha256` (5/5); driver manifest `5b1ab600…`, as in every qualification record |

The production environment equals the qualified one in Python, packages and platform.

## 7. Clarifications (D7 §C), from the code

| Question | Answer |
| --- | --- |
| Semantics of `--max-seconds T` | Checked only between tasks: once `T` seconds have passed since the run began and at least one task has run, no further task starts. The run then verifies the bindings, logs "clean stop" and exits with no open claim. This is the frozen §5 rule; K13 showed it. |
| Can an active task exceed the chunk budget? | Yes. A running task is never interrupted by `T`. It ends by its own limits: 900 s per model and pass, spent over the model's records (240 s for the engine rerun inside it); 900 s for an L1-G or comparator task. A chunk therefore lasts up to `T` plus one task. "Foreground chunks of at most 9 minutes" was wrong (erratum E3-2). |
| Cloud interruption versus component timeout | A component timeout is decided inside a living driver: the child is killed and the record is `time limit` with "limit n s", "engine analysis limit 240 s", "preflight limit 60 s" or "model budget of 900 s exhausted". An interruption kills the driver, so no record is written; the claim stays open. On resume the task runs again (attempt 2). If it is lost again, it is written `crash` with "lost process: no terminal record after 2 attempts" (K4, K5). An interruption is therefore never recorded as `time limit`. Two limits: the driver cannot tell an interruption from any other death of its own process, such as the out-of-memory killer; and the aggregation tallies statuses, so such a task appears there as `crash` (record text distinguishes it; §10, F3). |
| 24 h budget across resumes | Not tracked by the driver. The frozen specification sets it as a production stopping condition (§10), not a driver function. Accounting comes from the driver's own log with `preflight/budget_from_log.py`. Each run is counted from its first event ("bindings verified", start) to "run end" or "clean stop", summed over all runs and passes. A killed run counts to its last logged event and is flagged as a lower bound. Tested on qualification stores: 149 s for the run of record's four passes; K4's killed run flagged. Time spent in a lost attempt is not charged to the model's 900 s, by the frozen §5 wording ("spent over its records"). |
| Binding of the generated case table and maps | As bound files: `case_table` and one `map:<name>` entry per map, with path and SHA-256. `verify` checks every bound file at the start and end of every run and refuses on any difference. The frozen driver reads maps from `dirs.maps` without its own check, so this binding is what makes them verified inputs. |
| Mock exclusion | Mocks enter only through `TORUS_DRIVER_QUAL_MOCKS`. The driver refuses that variable unless the bindings' mode is `qualification`: with it set, `plan` on the production bindings exited 2 with "mocks are refused outside qualification bindings". The production bindings carry no `mock` flag, and the launch command removes the variable (`env -u`). The driver does not itself refuse a `mock` flag on a bound file in production mode; the preflight checks there is none, and any later bindings change would change their hash. |
| v4.5 guard and timeout | The driver calls the engine's own `_worker(path, seed, q, ack)` and acknowledges the guard at once. It applies 60 s from launch to the guard message and 240 s from the guard message, excluding the guard comparison as the engine's main does. Two differences, recorded in erratum E3-3: the driver does not charge launch-to-comparison-start (milliseconds under `fork` here; the module start-up under `spawn` in the Mac census of record), and it does not write the guard to disk before letting the worker go on (the guard is kept in `detail`). |

## 8. Execution budget and persistence

| Item | Arrangement |
| --- | --- |
| Store | `/home/claude/torus_production/RUN` (created by the first run): records, claims, quarantine, `log.jsonl`, `environment.json`, later `aggregation/` |
| Chunk logs | `/home/claude/torus_production/chunk_logs/<pass>_<UTC>.txt` (the driver's stdout and stderr, outside the store) |
| Persistence | Cloud workspace files persist across turns, up to about 30 days. Programs left running after a reply are stopped within minutes, so a chunk runs only while a session is active and is waited for before the reply ends. After every chunk the store is copied to `/mnt/user-data/outputs/torus_production_RUN/`. At the end of each pass it is archived and committed to the Mac under `cohort_protocol/production_run/`, then verified there. |
| Budget | 86,400 s, counted by `budget_from_log.py` from the store's log. Before every chunk: remaining time `R`. If `R` < 900 s, stop and report coverage. Otherwise `T = min(2400, R − 900)`, so no chunk can start work that the budget cannot cover. |
| Interruption control | Before every launch, `pgrep -af cohort_driver.py` must print nothing. A leftover process from an earlier chunk is one I started: it is stopped by its pid and noted in the chunk log (§10, F2). |
| Pass order | A, B, C, D. A pass is complete when its terminal count equals its planned count and it has no open claim. Then the next pass starts. Aggregation follows D. |

## 9. Anticipated launch and resume commands (not executed)

Working directory `/mnt/user-data/outputs/torus_cohort_protocol/driver_v1`, with:

```
PY=/home/claude/semver/venv/bin/python
B=/home/claude/torus_production/B_PROD.json
RUN=/home/claude/torus_production/RUN
LOGS=/home/claude/torus_production/chunk_logs
```

Before every chunk (launch and resume alike):

```
pgrep -af cohort_driver.py
(cd .. && grep -v '^#' driver_v1/DRIVER_PRE_RUN.sha256 | sed 's#  torus_paper/review_2026-12-11/semantic_verification/cohort_protocol/#  #' | sha256sum -c -)
env -u TORUS_DRIVER_QUAL_MOCKS $PY -I -B impl/cohort_driver.py verify --bindings $B
$PY -I -B preflight/budget_from_log.py $RUN
```

These must give, in order:
- no process;
- 5/5 OK;
- exit 0;
- the remaining budget `R`, from which `T` is set (`budget_from_log.py` needs the store's log, so the first chunk takes
  `R` = 86,400).

Chunk:

```
mkdir -p $LOGS
(nohup env -u TORUS_DRIVER_QUAL_MOCKS $PY -I -B impl/cohort_driver.py run --bindings $B --pass A --out $RUN --max-seconds T > $LOGS/A_$(date -u +%Y%m%dT%H%M%SZ).txt 2>&1 &)
```

While it runs, poll with `pgrep -af cohort_driver.py` and `$PY -I -B impl/cohort_driver.py status --out $RUN`, without
ending the session. Resume uses the same chunk command:
- terminal records are skipped;
- a task with one open claim reruns as attempt 2;
- a task with two is written as a lost process.

After pass D:

```
env -u TORUS_DRIVER_QUAL_MOCKS $PY -I -B impl/cohort_driver.py aggregate --bindings $B --out $RUN
```

Exit 0 means accepted with no invariant problem. Exit 3 means not accepted. Exit 4 at any point means store corruption:
stop and report.

## 10. Findings and decisions for the owner

| # | Finding | Status |
| --- | --- | --- |
| F1 | My anticipated procedure (spec §10, qualification report §7) claimed 9-minute foreground chunks. `--max-seconds` bounds task starts, not chunk length; foreground commands stop at 600 s. | Documentation error, corrected by erratum E3-2; procedure in §8–9 |
| F2 | A forked child survives the death of the driver. Tested in qualification mode with a mock sleep and no component call: after `kill -9` of the driver, its child kept running with parent pid 1 until I stopped it. In production an orphan would keep computing, with no limit, beside the resumed driver on two CPUs, and could cause spurious time limits. It writes nothing to the store. | Outside the frozen specification; controlled by the mandatory check before every launch. A code fix (a parent-death signal for children) would be driver v1.1, with its own version, hash and qualification. Not made. |
| F3 | Aggregation v1 + C1 tallies execution statuses, so a task lost twice shows as `crash`, the same as a component crash; the record's error text distinguishes them. | Frozen aggregation unchanged; a production report would count lost-process records from the records themselves |
| F4 | The 24 h budget is not tracked by the driver | Log-based accounting (§8), a lower bound when a run was killed |
| F5 | Time spent in a lost attempt is not charged to the model's 900 s | As the frozen §5 states |
| F6 | v4.5 timing and guard persistence differ from the engine's main in the two respects of erratum E3-3 | Documented |

**For you:**
1. Accept or reject the preflight.
2. Decide whether F2 needs driver v1.1 before production, or whether the launch check suffices.
3. Production execution is not authorised; D7 §E's stop holds.

## 11. Files on the Mac (repository working tree, not committed)

| File | Role |
| --- | --- |
| `cohort_protocol/OWNER_DECISIONS_D7_2026-12-12.md` | D7 record |
| `driver_v1/DRIVER_v1_ERRATUM_E3.md` | the append-only erratum |
| `driver_v1/PRODUCTION_PREFLIGHT_REPORT_v1.0.md` | this report |
| `driver_v1/preflight/` | bindings (both stages), generated case table and maps, `GENERATED_INPUTS.sha256`, `SOURCE_INTEGRITY.json`, `PLAN_AND_ENVIRONMENT.json`, `VERIFY_AND_PLAN_OUTPUT.txt`, the three preflight scripts, `TRANSFER_MANIFEST_MAC.sha256` |
| `driver_v1/PREFLIGHT_DELIVERABLES.sha256` | hashed manifest of all of these |
| `cohort_protocol/production_sources_transfer_2026-12-12.tar.gz` | the transfer archive (15.6 MB). I cannot delete files on the Mac; you may remove it. |

The frozen driver specification `a73a1ee7…` and record schema v1.1 `71ce6249…` are attached as frozen, together with
the driver deliverables manifest `5e826edc…`. The decision records are kept unchanged: the decision of record
`9035ddfc…` and the S1 results `5671d2bc…`.
