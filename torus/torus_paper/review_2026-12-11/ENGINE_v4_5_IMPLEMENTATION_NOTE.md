# TORUS engine v4.5 — implementation note (CA-1 v1.0, order of work, step 2)

11 December 2026. Authorised by the owner the same day ("start implementing CA-1 v1.0 as engine v4.5, as a new file
beside v4.4 with its hash and amendment-log entry and no commit"). This note covers step 2 of CA-1 only: the engine,
its unit tests, its hash, the amendment-log entry and the freeze record. **The full run, R1 to R4, the exact census
v0.2, BM3 Part A, patch 11 and the package are not done.**

## 1. What exists

| File | Role |
|---|---|
| `biomodels_torus_v4_5.py` | engine v4.5, SHA-256 `7cf19f2ba50176bb09c607c7789d6442ae082936eaa29b1ce7cb468249950f52` |
| `biomodels_torus.py` | engine v4.4, unchanged (`21131e7b…`) |
| `tests_v4_5/build_v4_5.py` | builds v4.5 from the v4.4 source by 11 exact single-occurrence replacements; reproduces the engine file byte for byte |
| `tests_v4_5/test_ca1_v4_5.py`, `tests_v4_5/fixtures/`, `tests_v4_5/make_guard_toys.py` | the unit tests fixed with the engine, their eight fixtures, the generator of three of them |
| `tests_v4_5/test_report_cloud.json` | test outcome on the cloud machine |
| `tests_v4_5/rehearsal/` | exploratory cloud rehearsal: scripts and outputs |
| `lie/TORUS_SPEC.md` | amendment log, entry "v4.5" appended |
| `lie/TORUS_FREEZE_v4_5.sha256` | freeze record |

v4.5 removes 23 lines of v4.4 and adds 287. The analysis functions of v4.4 (`load`, `fix_exponents`, `weight`,
`algebra`, `candidates`, `param_selection`, the three checks) are untouched; the changes are in `analyze` (new steady
fields after the v4.4 ones), in the worker and in the parent loop.

## 2. CA-1 section 2, item by item

| Item | Implementation |
|---|---|
| 1, coefficient | `exact_references` reads the raw XML with the standard library (no libSBML) and keeps each `stoichiometry` attribute as written; `_exact_coefficient` turns it into a `Fraction`. Level 2 with no attribute: 1. `stoichiometryMath`, unset Level 3, a reference targeted by a rule or by an initial assignment: no coefficient, with the reason |
| 1, sum | per (reaction, species), as fractions, before any filtering |
| 1, rows and columns | `blocked_reactions`: rows are species that are neither boundary nor constant with a nonzero exact net coefficient; columns are reactions with a nonzero exact net coefficient on such a species |
| 1, B | SymPy rationals, reduced row echelon form: r is blocked iff it is a pivot column whose pivot row has no other entry (equivalent to e_r in the row space, and to the rank criterion of CA-1 section 1) |
| 1b, comparison | `stoich_guard`: exact net coefficient against the float sum rebuilt as the v4.4 path builds it (same two libSBML conversions, reactants then products, start value 0.0). Two lists, by direction. No random numbers |
| 1b, order | first action of the worker, before `load` |
| 1b, persistence | the worker sends the guard result and waits; the parent appends it to `torus_guard.jsonl`, flushes and syncs, then acknowledges; the result is merged into the final record whatever its status |
| 1b, time limits | `time.monotonic_ns()` for launch, comparison start and acknowledgement. Preflight limit 60 s. The analysis limit charges elapsed time from launch minus the interval from comparison start to acknowledgement |
| 1b, outcome | `guard_status` on every final record: `completed`, `incomplete`, `not_completed` |
| 2 | steady regime: the flux candidates of the new fields are the active reactions not in B |
| 3 | new fields only; see section 3 |
| 4 | dynamic regime, gates and seeds unchanged; the random generator is created and used exactly as in v4.4 |
| 5 | stated in the engine's docstring; nothing is done about the 11 rate-law zero fluxes |
| 6 | version 4.5, hash, amendment-log entry, freeze record |

## 3. New record fields

Top level, every file: `guard_status`; `exact_zero_float_nonzero`, `float_zero_exact_nonzero`, `guard_uncomparable`,
`guard_pairs` (when a result reached the parent); `guard_reason`, `guard_phase` (when `not_completed`);
`guard_times_ns` (launch, comparison start, acknowledgement, and whether they are ordered).
Timeout records: `timeout_phase` (`preflight` or `analysis`).
Analysed files: `exact_stoichiometry_unsupported` (true or false); `blocked_reactions` when it is false.
Steady record of analysed, supported files: `rank_conc_and_flux_excl_blocked`,
`param_dim_after_all_conc_and_flux_excl_blocked`, `param_selection_conc_flux_excl_blocked` (greedy panel, stall flag,
brute-force minimum; present under the same condition as its v4.4 counterpart), `synergy_pairs_excl_blocked`.
Summary file: `engine_version`, `guard` counts, `test_hook`.

## 4. Readings made while implementing — for the owner's review

These are choices where the frozen text leaves room. None changes a v4.4 field.

1. **File name and place.** `biomodels_torus_v4_5.py` at the repository root, beside v4.4. The validation scripts
   still import v4.4; pointing them at v4.5 belongs to steps 3 and 4.
2. **Unsupported flag is wider than the text.** CA-1 flags a file whose species reference is set by an initial
   assignment. The engine sets `exact_stoichiometry_unsupported` whenever the comparison of an analysed file is not
   `completed`, whatever the reason, and also if the exact computation raises (then with
   `exact_stoichiometry_error`). In those cases B and the new fields are not computed.
3. **A failed comparison.** If the guard itself raises (for example malformed XML), the worker sends the error, the
   parent stores it, the outcome is `not_completed` with reason `error: <type>`, and the v4.4 analysis runs as before.
4. **libSBML returns no model.** Every pair is then uncomparable with that reason: `incomplete`.
5. **Clock.** The guard interval is refunded only if launch ≤ comparison start ≤ acknowledgement on the monotonic
   clock; otherwise nothing is refunded and the record says the timestamps are not ordered.
6. **Reduced-pool quantities are always recomputed**, also when B is empty, so that R2 is a real check and not a
   copy. This costs run time in every analysed model (section 6).
7. **Test hooks.** The three persistence tests need a worker that hangs or a parent that withholds the
   acknowledgement. They are switched by the environment variable `TORUS_TEST_HOOK`. When it is set, the engine prints
   a warning, every record carries `test_hook`, and so does the summary. A production run must show
   `test_hook: null` in `torus_summary.json`.
8. **Crash path.** v4.4 waited once for a late message from a dead worker; v4.5 waits up to twice, because a guard
   message and a result can both be waiting.
9. **Preflight reason text.** A preflight timeout has reason `preflight timeout 60s`; an analysis timeout keeps the
   v4.4 text `timeout 240s`.

## 5. Unit tests (CA-1 section 2, last paragraph)

Run on the cloud machine with the pinned environment (Python and library versions of the package): **13 of 13 passed**, none failed, none skipped (`tests_v4_5/test_report_cloud.json`).

| Test | Outcome | Detail |
|---|---|---|
| recorded toy values | PASS | TOY_A to TOY_E: blocked sets and floors as recorded |
| no blocked reaction: reduced pool equals formal pool | PASS | 4 toy models without a blocked reaction |
| blocked fluxes leave the reduced pool | PASS | no blocked flux in a reduced-pool panel; dynamic records unchanged in shape |
| blocked set against the kernel definition | PASS | kernel definition agrees on four toys |
| TOY_F guard | PASS | exact 0, float -5.551115123125783e-17 |
| TOY_G guard | PASS | exact 1/100000000000000000, float 0.0 |
| partial result (initial assignment) | PASS | incomplete; R4 uncomparable; TOY_F entry kept; no reduced-pool fields |
| guard file and clock order | PASS | 8 stored guard results; launch <= comparison start <= acknowledgement in every record |
| persistence 1: stopped after acknowledgement | PASS | timeout record carries the completed guard and the TOY_F entry |
| persistence 2: hang before the guard result | PASS | not_completed after 60.1 s; nothing stored |
| persistence 3: acknowledgement withheld | PASS | stored result kept after 60.1 s without acknowledgement |
| v4.4 fields unchanged on the fixtures | PASS | 718 v4.4 field values identical over 8 files (run time excluded) |
| BIOMD 60, 113, 150 recorded values | PASS | floors after concentrations, with all fluxes, without blocked fluxes: (3,2,3), (2,0,1), (1,0,1) |

They have not been run on the Mac. The two preflight tests take 60 s each by design.

The three BIOMD checks use the values recorded on 11 December (`census_probe.jsonl`): floors after all
concentrations, with all fluxes, and without blocked fluxes of (3, 2, 3), (2, 0, 1) and (1, 0, 1) for BIOMD 60, 113
and 150.

## 6. Cloud rehearsal — exploratory, not the acceptance run

Three checks on the cloud machine (two cores). They rehearse parts of R1 to R4; they do not replace them, and the
platform differs from the Mac.

**Guard and blocked sets on all 1058 files** (`rehearsal_scan.py`; guard and loader only, no analysis):
- comparison completed on 1054 files, incomplete on 2 (BIOMD 40 and 437, both
  skipped by the engine, 25 pairs with `stoichiometryMath`), no result on
  2 (BIOMD 429 and 499, where libSBML crashes);
- 162799 pairs compared; **no entry in either mismatch list** in any file;
- blocked sets equal those of the 11 December probe in 626 of 626 analysed models
  (226 models with a blocked reaction, 1489 blocked reactions);
- longest comparison 11.02 s, against a preflight limit of 60 s; longest blocked-set computation
  0.937 s.

**Engine v4.5 on a sample of 101 files** (every twelfth file plus fifteen named ones; `rehearsal_compare.py`),
against the Mac's v4.4-derived records:
- status and reason unchanged in every file (63 analysed, 35
  skipped, 2 crashes, 1 timeout);
- no difference in any substantive v4.4 field of the analysed models. The comparison leaves out run time and the
  platform-dependent gate outputs; the only two differences found are the bookkeeping key `derived_from_v43_status`
  of the two derived v4.4 records (BIOMD 225 and 236), which no engine writes;
- every record carries `guard_status`; the one timeout (BIOMD 907) has `timeout_phase: analysis` and
  `guard_status: completed`; the two crashes have `not_completed`;
- reduced pool equal to the formal pool in all 38 sampled models without a blocked reaction;
- blocked sets and reduced-pool floors equal the probe's in all 63 analysed sample models.

**Run-time cost on one machine**, v4.4 against v4.5, the six slowest sample models, one at a time:

| Model | v4.4 seconds | v4.5 seconds | guard interval (s) | blocked reactions |
|---|---|---|---|---|
| BIOMD 49 | 34.3 | 47.6 | 0.1 | 2 |
| BIOMD 457 | 42.5 | 53.3 | 10.16 | 0 |
| BIOMD 505 | 25.7 | 25.2 | 0.84 | 12 |
| BIOMD 397 | 5.3 | 5.2 | 0.1 | 29 |
| BIOMD 385 | 15.8 | 13.7 | 0.12 | 0 |
| BIOMD 13 | 4.7 | 6.1 | 0.03 | 0 |

Total 128.3 s against 151.1 s, a factor of 1.18.

Per model the change ranged from 13% faster to 39% slower; differences of about ten per cent either way are noise on
this machine. For BIOMD 457 the guard interval of about 10 s is not charged against the 240 s limit.

**Predicted exception to R1, not measured.** Two analysed models took 189.2 s (BIOMD 579) and 169.8 s (BIOMD 723)
under v4.4 on the Mac, so they have 27% and 41% of headroom under the 240 s limit. v4.5 adds work inside the same
limit, as CA-1 requires: a third parameter selection, on the reduced pool. In BIOMD 579, 97 of 167 reactions are
blocked and the steady parameter-acting dimension is 130, so that selection is a large computation and cannot be
skipped. If it adds more than 27%, BIOMD 579 becomes a timeout under v4.5, R1 fails for that file, and CA-1 requires
this to be reported before anything else and decided by the owner. Neither model was run here: the cloud machine is
slower than the Mac by an unknown factor, so a timeout here would say nothing about the Mac. Avoiding the exception
would need a change to what the 240 s limit charges, which CA-1 v1.0 fixes; it is not an implementation choice.

## 7. What remains, in CA-1's order

3. Full run on the owner's Mac (O2), then R1 to R4 and the three-line report.
4. Exact census v0.2 (R3 needs it) and BM3 Part A post hoc.
5. Patch 11, including the two held sentences.
6. Package, local only.

Command for step 3, from the repository root, with the project's virtual environment:

```
.venv/bin/python tests_v4_5/test_ca1_v4_5.py biomodels_torus_v4_5.py --v44 biomodels_torus.py --cache biomodels_cache_ebi_full --slow --out tests_v4_5/test_report_mac.json
.venv/bin/python biomodels_torus_v4_5.py --sbml biomodels_cache_ebi_full/BIOMD*.xml --out lie/runs/ebi_user_full_v45 --seed 20261011 --timeout 240 --jobs 4
```

The first line runs the unit tests on the Mac (about three minutes). The second is the full run; `--jobs` is the
owner's choice and `--resume` continues an interrupted run. Nothing is downloaded.
