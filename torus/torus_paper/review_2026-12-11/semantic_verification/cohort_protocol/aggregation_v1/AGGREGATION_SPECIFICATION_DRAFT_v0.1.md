# TORUS cohort semantic audit — production aggregation: specification, DRAFT v0.1

12 December 2026. Owner directive "v0.3 Acceptance and Production Aggregation Authorisation" (record D4).
**Draft for approval. Nothing is frozen, no aggregation code exists, no expectation is written.** Section 9 lists
the points the frozen protocol does not settle; the directive requires them to come back before anything is
chosen. Hand-derived expectations and the code follow the rulings.

The protocol of record is draft v0.2 with amendments A1 and A2 (freeze v1.0), with owner decisions D1 to D4,
safeguard S1 and its addendum. This specification adds no endpoint. Every reported quantity below is tied to the
clause that defines it.

## 1. What the aggregator is

A pure function from (a) the frozen population files and (b) a set of per-model records to the tables of v0.2 §6.5,
§7 and §8. It reads no SBML file, calls no engine, wrapper or solver, and computes no algebra except ranks of
coordinate projections of bases that the records carry (section 5.3). It decides nothing about a model that a
record does not state.

**What it presupposes and what does not exist.** The per-model records of the cohort would come from a cohort
driver: the frozen harness blocks (L0, L1-A to L1-H, manifest, L1-G, Layer 3) and wrapper v0.3, run model by
model. The frozen harness has no such driver; `run_qualification_v3.py` evaluates fixtures against their
expectations. The driver is neither written, authorised nor qualified. This specification fixes the record schema
it must produce (section 3). Aggregation qualification uses synthetic records and the outputs of the v0.3 run of
record; it cannot show that a future driver fills the schema correctly.

## 2. Sources of record for each output

| Output | Clause |
| --- | --- |
| Populations and provenance; 626 primary, 625 diagnostic, 1,058 snapshot, 492 + 2 + 1 comparator files, 460 distinct contents | v0.2 §2; D1 (no deduplication of identical sources) |
| P1 to P4 per contract and observation regime; P3 per regime | v0.2 §6.5; A1 §3.4 |
| Per-model endpoint quantities, intervals with the cap, ratio `R` as an interval | v0.2 §6.4; A1 §3.4; wrapper v0.3 output |
| Status classes; "no admissible configuration"; joint domain; fallback | v0.2 §6.3 S2 case 3; A2 §2; D2; S1 |
| Retained, lost, unresolved (S4a); dependent targets; fixed at zero; movement (A1 §3.3); generic certificates (A2 §3) | v0.2 §6.3–6.4 |
| Evidence levels E1, E2a, E2b, E3; reconstruction discrepancy stratum; panel discrepancy counted apart | v0.2 §3.3; A1 §4 |
| Six columns per model; summary row; denominators | v0.2 §8.1–8.3 (§8.2 is marked "[proposed]": section 9, OC5) |
| Numerical outcome counts, largest `κ`, configurations tested and not formed | v0.2 §9; A1 §4 |
| L1-G with scanner–engine disagreement UNRESOLVED; PARTIAL statuses | v0.2 §7 |
| Comparator: source provenance and mathematical status in separate fields | v0.2 §8.1 F |
| BIOMD 12: "same error text at construction", historical stage unknown | A2 §3; D4 §3 |
| v4.3 primary, v4.5 diagnostic, matched population; R1 failed | v0.2 §3.1, §6.5; standing ruling |
| Steady state: frozen harness outputs only | A2 §4 |
| L2-C a comparator only | D4 §1.6 |
| Automatic compatibility of models without initial assignment not presented as a result; affected population first | A1 §5 |

## 3. Input schema (the contract a cohort driver must meet)

Every record carries `schema: "torus-cohort-record/1"`, `kind`, the model file name, the SBML SHA-256 and the
producing code's name and hash. Keys:

| Kind | Key | Payload |
| --- | --- | --- |
| `endpoint` | engine, file, contract | `execution` (completed, time limit, crash, not run); wrapper version and hash; the wrapper v0.3 output **verbatim**, or null when not completed |
| `reconstruction` | engine, file | E1, E2a, E2b, E3: each PASS, FAIL, NOT APPLICABLE or MISSING, with the compared values |
| `layer1` | engine, file | verdicts of L1-A to L1-F and L1-H as the frozen harness names them; per block the count of each outcome of v0.2 §9; largest `κ`; configurations tested and not formed |
| `manifest` | engine, file | counts of CONFORMING, UNDOCUMENTED, INCONSISTENT with symbols; domain flags |
| `l1g` | file (1,058) | scanner result; engine status under the census of record, v4.3 and v4.5 |
| `steady` | engine, file, contract | the frozen harness's steady-state fields only |
| `comparator` | source path (494 + runner) | the extraction record as produced (`julia_extraction_bm3.jsonl`, `…_bm2b.jsonl`), source hash, L3-A to L3-H verdicts when run |

Engines: `v4.3` for the primary population, `v4.5` for the diagnostic. Contracts: `a`, `b`. Observation regimes are
inside the endpoint payload (`O-alg/O-rel`, `O-abs`).

## 4. Validation of a record set, before anything is counted

1. Schema, kind, engine, contract and code hash recognised; wrapper hash equal to `WRAPPER_v0.3.sha256`. Otherwise
   the set is refused.
2. Every record's file belongs to the population of its kind (frozen inventory); its SHA-256 equals the inventory's.
   A record outside the population, or with another hash, refuses the set: no result-dependent inclusion.
3. The endpoint payload is consistent with its own status: fields allowed to be absent only where the wrapper omits
   them ("no admissible configuration" has no interval, regimes or movement); otherwise refused.
4. Missing: every (engine, file, contract) of the population without a record is counted as **missing**, column A
   "not run", and stays in every denominator. Never zero, never dropped.
5. Duplicates and conflicts: section 9, OC6.

## 5. Population accounting

### 5.1 Fixed populations

Snapshot 1,058; census of record 626 (primary, engine v4.3); diagnostic 625 (engine v4.5; BIOMD 579 is in the
census and absent from the diagnostic, the R1 exception); comparator 450 BM3 + 42 BM2-B historical instances, 460
distinct contents, the 2 local copies of BIOMD 863 counted apart and never in a historical denominator, the runner
hashed only. All counts come from the frozen files, not from the records.

### 5.2 P1 to P4, per engine, contract and observation regime

- P1: the population of the engine (626 or 625).
- P2: models with at least one initial assignment **in scope under the contract**. Reading: an assignment is in
  scope whatever its target class, unknown, auxiliary or known quantity, i.e. `in_scope ∪ auxiliary_in_scope`
  non-empty in the wrapper output (case C1a has `in_scope = []`, `auxiliary_in_scope = [n]` and is affected).
  Under contract b every assignment is in scope, so P2(b) is the set of models with an initial assignment. Where
  the record does not establish membership under contract a, see OC1.
- P3: `dim π(g_O) > 0`, recomputed per regime (A1 §3.4). For O-alg/O-rel it is checked against the saved census
  field `param_acting_dim`; a disagreement is counted as a reconstruction discrepancy, not resolved.
- P4: P2 ∩ P3.

### 5.3 The one computation the aggregator makes

A block "no admissible configuration" carries `g` and the coordinates but no regimes. Its P3 membership is computed
as the rank of the parameter rows of `g`, and of `g ∩ {w_x = 0}` for O-abs. Where regimes are present the same rank
is recomputed and must equal the wrapper's `pi_common.g`; a difference refuses the set.

## 6. Quantities, in each population, engine, contract and observation regime (v0.2 §6.5)

1. **Models by status.** Certified compatible; demonstrated reduction; unresolved, with reasons (OC4); no admissible
   configuration; missing or not computed. Within unresolved, separate counts: conservative fallback (and its
   reason), exact provenance unavailable, joint domain not established. Within certified compatible over P1: with no
   initial assignment, and with assignments (OC9).
2. **Dimension reductions with interval ends.** `dim g − dim h` and `dim π(g) − dim π(h)`, each an interval from the
   block's `dim_h` with the cap (A1 §3.4). Reading in OC8.
3. **`R` classes.** `R = 1` certain (interval `[1, 1]`), `R < 1` certain (upper end below 1), undecided; `R`
   undefined when `dim π(g_O) = 0`; blocks without interval apart.
4. **Pooled ratio as an interval** (OC2).
5. **Parameter counts** summed over models: retained, lost, unresolved (S4a, from the regime lists); dependent
   targets, and those changing along a retained direction; fixed at zero (contract b); retained with weight but not
   moving; generic certificates under O-rel and O-abs, and never under O-alg (S6, A2 §3).
6. **Split by evidence level** reached: E3, E2 (E2a and E2b match), E2a only with a panel discrepancy (counted
   apart, A1 §4), E1 only, reconstruction discrepancy at a named level, missing evidence.
7. **Percentages.** A percentage over P1 is never printed without the same over P2 and P4 beside it.

Every interval is reported with both ends. Where a status is unresolved, the lower end is never printed as the
dimension (v0.2 §6.4).

## 7. Per-model report and the other blocks

- The six columns of v0.2 §8.1, never merged; column E is the v0.3 endpoint; the frozen L2-C value, where the
  record carries it, is shown as "TORUS-side historical comparator", never as the endpoint.
- The summary row of v0.2 §8.2 (OC5). No row is called complete verification.
- §8.3: full population and evaluable models side by side; PARTIAL, UNRESOLVED and unexecuted never counted as
  agreement.
- §9 outcome counts per block, largest `κ`, configurations tested and not formed; a model reaches rows 7–8 only if
  every comparison was formed and value-scaled or band-rounding.
- L1-G on 1,058 files: scanner–engine disagreement UNRESOLVED; the 12 PARTIAL statuses of the census of record and
  13 under v4.3's own statuses listed; BIOMD 225 and 236 under v4.3's statuses reported as the defect v4.4 corrected.
- Comparator per source instance: provenance and mathematical status in two fields; counted per instance (492)
  and per distinct content (460) separately; local copies apart; BIOMD 12 "not constructed — same error text at
  construction; historical stage not on record", in every historical denominator.
- Steady state: counts of the frozen harness's statuses only.

## 8. Engines

The v4.3 tables are primary. The v4.5 tables are a separate diagnostic and are never merged with them. Every
comparison is on the matched population (OC7) and in addition to the two separate tables. Every v4.5 table carries
"R1 failed: v4.5 does not reproduce the census of record (BIOMD 579)".

## 9. Open conventions (for approval; none is implemented)

| # | Question | Options | Recommendation |
| --- | --- | --- | --- |
| **OC1** | P2 membership under contract a where the record cannot establish it: exact provenance unavailable (no assignment is classified), and "no admissible configuration" (the wrapper stops before classification) | (i) separate stratum "P2 membership not established", reported beside P2 and P4 and in neither; P2 shown as `[established, established + not established]` (ii) counted in P2 (iii) counted outside P2 | (i). (ii) and (iii) each choose a side the record does not support |
| **OC2** | Pooled ratio | (i) ratio of sums `[Σ lo_i, Σ hi_i] / Σ d_i` over blocks with an interval and `d_i > 0`, upper ends with the cap; blocks without interval (no admissible configuration, missing) excluded from both sums and counted beside it (ii) mean of per-model ratios (iii) as (i), plus for O-alg/O-rel a population-wide interval that enters missing models as `[0, d_i]`, `d_i` from the saved census | (i) and (iii). (i) is the reviewer's formula and the qualified B3 tally rule. The population-wide interval is possible only for O-alg/O-rel: the saved records hold no `dim π(g_O)` for O-abs |
| **OC3** | Fallback blocks in the pooled interval | They carry an interval `[0, dim π(g)]` and enter it as such | No choice needed; stated for the record |
| **OC4** | Unresolved with several reasons (the wrapper joins them with ";") | (i) each model once in the status table; a reason table where a model counts under each of its reasons (rows do not sum to the total, said so); a table of exact reason combinations (rows sum) (ii) one primary reason by a fixed order | (i): loses nothing and invents no order |
| **OC5** | v0.2 §8.2 (summary row per model) is marked "[proposed]" in the frozen text and was never ruled on | adopt as written; amend; drop | Adopt as written, with A1 §4 (an E2b difference alone does not reach row 3) |
| **OC6** | Two records with the same key | (i) identical: counted once and reported; different: the set is refused (ii) any duplicate refuses the set | (i): an identical rerun of a model is not a contradiction; a conflicting one is |
| **OC7** | Matched population for v4.3 against v4.5 ("models evaluable under both") | (i) in both populations and endpoint completed under both, with excluded counts beside (ii) in both populations, whatever the outcome | (i), with (ii) shown as the denominator beside it |
| **OC8** | "Distribution of the two dimension reductions with interval ends" | (i) for each reduction, the count of models at each (lower, upper) pair (ii) two marginal histograms of the ends | (i): the pairs keep the information; marginals can be read from them |
| **OC9** | Certified compatible over P1 | split "no initial assignment" from "assignments in scope" | Split (A1 §5) |
| **OC10** | BIOMD 12 label | A2 §3 "same error text at construction" | As A2; the extraction report's word "failed" is corrected in D4, not in the report |

## 10. Qualification plan (expectations are written after the rulings, by hand, before any code)

Inputs: synthetic records built by a recorded script, and the 88 corrective, 176 regression and 128 branch outputs
of the v0.3 run of record wrapped as `endpoint` records by a recorded adapter. No cohort file is read.

Synthetic population: a small invented cohort (about 30 models, both engines) chosen to exercise every row of
sections 4 to 8, with every expected table derived by hand. Negative controls, each a single altered copy of a valid
record set, each with its expected refusal or expected changed count:

| Control | Detects |
| --- | --- |
| a model's record removed | missing counted as zero or dropped (denominator drift) |
| a record duplicated identically; duplicated with one value changed | duplicate counting; silent choice between conflicting records |
| a record for a file outside the population; a record with another SBML hash | result-dependent inclusion; provenance |
| an unresolved block relabelled certified compatible in a field the status does not show | promotion of a partial result |
| upper end of one interval lowered below its lower end; cap ignored | incorrect interval aggregation |
| pooled ratio computed with a missing model as `[0, 0]` | missing treated as zero retention |
| a block "no admissible configuration" given an interval | empty domain entering a sum |
| frozen L2-C value placed in the endpoint field | L2-C used as authority |
| a v4.5 record keyed as v4.3 | merging the diagnostic into the primary |
| a local copy of BIOMD 863 keyed as a historical instance; BIOMD 12 instances removed | comparator denominators |
| a percentage over P1 without P2 and P4 | reporting rule |
| a Layer 1 block PARTIAL in a model otherwise PASS | partial counted as agreement |

The decision criteria and the decision script are written and hashed before the run of record. Development failures
are kept. Every earlier record stays.

## 11. Not in this stage

No cohort driver; no cohort model; no change to wrapper v0.3, the frozen harness or the engines; no new endpoint;
no threshold, pass criterion or scenario label on cohort results (v0.2 §6.5).
