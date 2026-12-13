# TORUS cohort semantic audit — production aggregation: specification v0.2

12 December 2026. Owner ruling D5. Append-only: draft v0.1 (`0ba0508f…`) and D4 are unchanged; where they differ,
v0.2 governs. **Frozen with the record schema, the synthetic records, the expectations and the coverage matrix,
before any aggregation code exists.** No cohort model is read or run; no wrapper, engine or harness is changed.

## 0. Change ledger against v0.1

| # | v0.1 | v0.2 | Ruling |
| --- | --- | --- | --- |
| 1 | §5.2 P2 | four scope classes; P2, P3, P4 three-valued (yes, no, not established); inventory first | OC1, OC9 |
| 2 | §6.7 percentages | point value over established members, and the exact range over every membership the records allow | OC1 |
| 3 | §6.4 pooled ratio | option (i) only; exclusions by reason with known baseline mass; (iii) deferred | OC2 |
| 4 | §6.1 reasons | overlapping and combination tables | OC4 |
| 5 | §7 summary row | the §8.2 table of v0.2 reproduced, with A1 §4 | OC5 |
| 6 | §4.5 duplicates | identical once and counted; conflicting refuses the set | OC6 |
| 7 | §8 engines | three populations; evaluability per contract and regime | OC7 |
| 8 | §6.2 reductions | joint distribution of (lower, upper) ends, total and projected apart | OC8 |
| 9 | §3 schema | expected keys, missingness and applicability for the seven kinds (section 3) | D5 B |
| 10 | §5.3 ranks | exact ranks qualified on every qualified v0.3 block and on empty-domain blocks | D5 B |
| 11 | — | caps read, never applied; record checks that catch a stripped cap | D5 B |
| 12 | §7 comparator | conflicting instance verdicts listed in the distinct-content table; construction today and historical record kept in separate fields | D5 B, v0.2 §8.1 |
| 13 | §10 controls | input mutations and output mutations kept apart | D5 B |

## 1. Readings of frozen text (stated; no new convention)

- **R1. The §8.2 precedence uses columns A to D.** Rows 7 and 8 require "every required block PASS". Column E (the
  compatibility endpoint) has statuses, never PASS; if it were a required block, rows 7 and 8 could never be
  reached. Column F is per source instance, not per model. So E and F are reported beside the summary row and do
  not enter it. L1-G is a block of the snapshot population (v0.2 §7), reported in its own table.
- **R2. "a required record or file is absent" (row 2)** is an applicable evidence level of the reconstruction
  record reported MISSING. A record the driver did not produce is execution (row 1), not historical evidence.
- **R3. Column A of a model** is completed only when every per-model record of that engine is present and
  completed: endpoint and steady state under both contracts, reconstruction, Layer 1, manifest.
- **R4. Evidence level reached** follows v0.2 §3.3 and A1 §4: discrepancy at the first failing level among E1,
  E2a, E3; else missing evidence if an applicable level is MISSING; else E3; E2 when E3 does not apply and E2a,
  E2b pass; E2a only when E2b differs or does not apply; E1 only. A panel discrepancy (E2b FAIL) is counted apart
  and, where E3 passes, the level is written "E3, panel discrepancy".
- **R5. Mathematical status of a source instance** (v0.2 §8.1 F) from the Layer 3 verdicts: not constructible
  (construction failed); inconsistent, naming each of binding (L3-B), equations (L3-E), observation (L3-G), call
  (L3-H) that fails; unresolved if one of them is UNRESOLVED or PARTIAL; equal as rational functions when L3-E
  passes and none fails; not assessed when Layer 3 was not run. Numerical agreement (L3-F) and the domain flag are
  separate fields.
- **R6. Percentage ranges.** Where membership of `n_u` models is not established, of which `u_X` have the property
  counted, the percentage over the population can be any value of `(n_X + s_X)/(N + s)` for a subset of them; its
  exact range is `[n_X/(N + u_¬X), (n_X + u_X)/(N + u_X)]`. No probability is attached. An empty denominator gives
  no value.

## 2. What the aggregator does and does not do

A pure function of an inventory and a record set. It reads no SBML, runs no engine, wrapper or solver, and the
only computation on mathematical content is the rank of coordinate projections of bases the records carry. It
never reads the field `frozen_l2c`. Internal consistency checks of records are checks of records, not independent
mathematical verification.

## 3. Inputs

### 3.1 Inventory (`torus-aggregation-inventory/1`)

Engine names and hashes; the wrapper manifest hash (`52dc5ece…`); the harness manifest hash (`2e05529c…`); the
extraction script hash (`72d3cdc5…`). Per SBML file: hash, membership in the snapshot and in each engine's
population, status under the census of record, v4.3 and v4.5, number of `initialAssignment` elements, saved
parameter-acting dimension per engine, E3 applicability (item-3 algebras equal). Per comparator source file: hash,
role (historical, local copy, runner), family, content identity (hash), historical record (result, error with its
first line, or absent). For the cohort, `inventory.py` builds it from the frozen files only; its qualification
reproduces the frozen counts (section 8).

### 3.2 Records (`torus-cohort-record/1`), one JSON object per line

Common fields: `schema`, `kind`, key fields, `sha256` of the file, `producer` {name, sha256}, `execution`
{status: completed, time limit, crash, not run; seconds; error}, `payload` (null unless completed).

| Kind | Key | Expected for | Producer | Payload |
| --- | --- | --- | --- | --- |
| endpoint | engine, file, contract | every file of the engine's population × {a, b} | cohort wrapper v0.3 | the wrapper output verbatim |
| steady | engine, file, contract | same | frozen harness v3 | `status` |
| reconstruction | engine, file | every file of the engine's population | frozen harness v3 | E1, E2a, E2b, E3 ∈ PASS, FAIL, NOT APPLICABLE, MISSING; E3 NOT APPLICABLE exactly where the inventory says so |
| layer1 | engine, file | same | frozen harness v3 | blocks L1-A to L1-F and L1-H, each: verdict ∈ PASS, FAIL, UNRESOLVED, PARTIAL, NOT APPLICABLE; outcome counts (value-scaled; band rounding value-scaled; band rounding term-scaled; term-scaled only; outside the qualified regime; not formed; reference disagreement; discrepancy); largest κ; configurations tested and not formed |
| manifest | engine, file | same | frozen harness v3 | CONFORMING, UNDOCUMENTED, INCONSISTENT counts; domain flags |
| l1g | file | every snapshot file | frozen harness v3 | scanner result; verdicts under census, v4.3 and v4.5 statuses |
| comparator | path | every comparator source file | extraction script v3 with frozen harness v3 | `role`; the extraction record as produced (null for the runner); Layer 3 verdicts L3-A to L3-H or null when not run; domain flag |

Engine records carry `engine` {name, sha256}; the name must match the hash. A missing expected key is
**missing**: execution "not run", every denominator kept.

## 4. Validation (before anything is counted; any refusal stops the aggregation)

Refusal classes: schema; producer; engine; population (file or path outside the kind's population); hash;
conflict (same key, different content); payload. Identical records are counted once and listed (OC6). Payload
checks of an endpoint record: file, contract and version match; status allowed; "no admissible configuration"
carries `g` and coordinates and none of `dim_h`, `U`, `L`, `cap`, `regimes`, `movement`; every other status
carries both regimes; in each regime `dim_L = dim_h[0] ≤ dim_h[1] ≤ dim_U ≤ dim_g`, `dim_h[1] = min(dim_U, cap)`
when a cap is set; the same for each projection; `R` null exactly when the projected dimension is 0, otherwise
`R = h + [g]` of the common projection; the status agrees with `dim_h` and `dim g` (certified compatible: lower
end equals `dim g`; demonstrated reduction: ends equal and below `dim g`; unresolved: ends differ); top-level cap
equals the O-alg/O-rel cap; closure implies cap equals the lower end; a witness in the subspace implies a cap;
provenance "no initial assignment" exactly when the inventory counts no `initialAssignment`; the same `g` under
both contracts; the exact ranks of section 5.3 equal the record's projected `g` in both regimes.

## 5. Populations

### 5.1 Fixed by the inventory

Snapshot; each engine's population; comparator historical instances (per instance and per content), local copies
(never in a historical denominator), runner (hash only).

### 5.2 Scope class (OC9) and P2, per engine and contract

- No initial assignment: inventory count 0. Not in P2.
- Contract b, initial assignment present: assignments in scope (every assignment is in scope under b). In P2.
- Contract a, completed endpoint with exact or no-initial-assignment provenance and a classification: assignments
  in scope when `in_scope ∪ auxiliary_in_scope` is non-empty (P2), otherwise assignments present, none in scope
  (not in P2).
- Contract a otherwise (provenance unavailable, no admissible configuration, endpoint not completed or missing):
  scope not established (P2 not established).

### 5.3 P3 per engine and regime

Source in order: the `g` of any completed endpoint record of the model under that engine (both contracts carry the
same `g`), including a "no admissible configuration" record; otherwise, for O-alg/O-rel only, the saved
parameter-acting dimension of that engine; otherwise not established. The rank is computed exactly from `g` and
the coordinates: parameter rows of `g`, and for O-abs parameter rows of `g ∩ {w_x = 0}` over the states. Where `g`
and the saved value disagree on `> 0`, membership follows `g` and the model is listed as a disagreement.

### 5.4 P4 = P2 ∩ P3

Yes if both yes; no if either no; otherwise not established.

## 6. Endpoint tables, per engine, contract and regime

1. Populations P1 to P4 (yes, no, not established; P3 by source).
2. Status over P1, P2, P2 not established, P4, P4 not established: certified compatible; demonstrated reduction;
   unresolved; no admissible configuration; missing or not computed. Percentages over P1, P2, P4 (R6).
3. Status by scope class over P1.
4. Unresolved over P1: reasons overlapping; reason combinations (sum to the unresolved count); fallback count and
   fallback reasons; provenance unavailable; joint domain not established.
5. Classes of `R`: R = 1 certain; R < 1 certain; undecided; R undefined (projected dimension 0); no interval (no
   admissible configuration); not computed. Over the same strata; percentages as in 2.
6. Pooled ratio (OC2 i) over P1, P2, P2 not established, P4, P4 not established: eligible blocks (interval and
   projected dimension above 0); `Σ lo`, `Σ hi`, `Σ d` and the interval `[Σ lo/Σ d, Σ hi/Σ d]` in lowest terms; the
   upper ends as recorded (the cap is already in them and is not applied again); excluded blocks by one reason
   each, in this order: not computed; no admissible configuration; projected dimension 0. The known baseline mass
   of an excluded block is its projected dimension from section 5.3 (from `g` of the model's other completed
   record, else the saved value for O-alg/O-rel); where none exists the block is counted as of unknown mass. The
   pooled interval is null when no block is eligible.
7. Reductions over P1, blocks with an interval: joint counts of (lower, upper) for `dim g − dim h` and for
   `dim π(g) − dim π(h)`, kept apart.
8. Parameter counts over P1: retained, lost, unresolved, retained with weight but not moving, generic
   certificates (O-rel and O-abs; none is claimed under O-alg), dependent targets, of which changing along a
   retained direction (O-alg/O-rel only), identically zero movement.

## 7. Other tables

- Per model: column A, evidence level, summary row (§8.2), endpoint status and scope class per contract, P3 per
  regime with source, P4 and class of `R` per contract and regime.
- Summary-row counts per engine (rows 1 to 8).
- Evidence levels per engine, and the panel-discrepancy count.
- Layer 1, per engine and block: verdict counts, outcome sums, largest κ, configurations tested and not formed.
- Manifest, per engine: row sums; models with an UNDOCUMENTED row, an INCONSISTENT row, a domain flag.
- L1-G over the snapshot: verdict counts under each of the three statuses; UNRESOLVED and PARTIAL files listed.
- Steady state, per engine and contract: counts of no initial assignment, certified compatible, demonstrated
  reduction, unresolved, missing or not computed.
- Comparator: historical instances by family; construction today (constructed, not constructed, not run when the
  record is missing); historical record (result, error, absent); labels, by first lines compared: "not constructed
  — same error text at construction; historical stage not on record" (A2 §3), "not constructed — error text
  differs from the historical record", "constructed in the present environment; historical record holds an error;
  historical stage not on record";
  mathematical status (R5); provenance (matches, differs); missing; distinct contents with the instances' statuses,
  **conflicting instance verdicts listed**; local copies and runner apart.
- Engines (OC7): common frozen population; per contract the jointly completed population; per contract and regime
  the jointly interval-evaluable and jointly ratio-evaluable populations; status cross-table v4.3 × v4.5 over the
  jointly completed population. Every v4.5 table carries "diagnostic; R1 failed: v4.5 does not reproduce the
  census of record (BIOMD 579)".

## 8. Qualification

1. **Inventory builder on the frozen files**: reproduces the frozen counts (expectations, section `inventory`).
2. **Exact ranks**: on every endpoint block of the v0.3 run of record and the two input-building payloads, the
   computed ranks equal the record's projected `g` in both regimes; on the empty-domain blocks, the hand values.
3. **Synthetic population**: 16 models; endpoint payloads are the v0.3 run-of-record outputs of 14 qualified cases
   and the outputs of the frozen v0.3 on two fixture files without initial assignment (input building, not a
   qualification of v0.3); the other kinds are synthetic. Per-model facts and headline aggregates hand-derived
   (`AGGREGATION_EXPECTATIONS_v1.json`, coverage matrix).
4. **Input mutations**: each an altered copy of the record set or inventory, with its expected refusal class or its
   expected changed counts.
5. **Output mutations**: each an altered copy of the aggregator's output, which the output check must reject.
6. Decision criteria and decision script hashed before the run of record. Development runs kept.
