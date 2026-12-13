# Aggregation qualification v1 — coverage matrix

12 December 2026. Frozen with specification v0.2, the record schema, the synthetic records and the expectations,
before any aggregation code exists. "Hand" means typed in `write_aggregation_expectations_v1.py`; "arith" means
also recomputed there from the hand-typed per-model facts; "inv" means caught by the output check's invariants or
structural rules, not by a typed cell.

## 1. Rulings and requirements

| Requirement | Synthetic evidence | Check |
| --- | --- | --- |
| OC1 uncertain membership; propagation into P4 and percentages; inventory first | contract a: B2a (v4.3 time limit), B3a (no admissible configuration), C2f (provenance unavailable), FIA5 (v4.5 crash), C2f under v4.5 (no record at all: P3 from the saved record, O-abs not established) | populations P2, P3, P4 (hand, arith); status, ratio classes and pooled ratio over P2/P4 not established (hand, arith); percentage ranges (hand, arith) |
| OC2 ratio of sums; exclusions by reason with known mass | 13 eligible blocks; one of each exclusion reason; unknown mass under O-abs (C2f, v4.5) | pooled cells over P1, P2, P4 and the uncertain strata (hand, arith); IM01; OM02; OM12 |
| OC3 fallback blocks with their bounds | C1a, C2f, B2a enter as [0, d] | pooled sums (hand, arith) |
| OC4 overlapping and combination counts | C1a, C2f, B2a carry two or three reasons | unresolved cells, contracts a and b (hand) |
| OC5 §8.2 precedence, A1 for E2b | one model or more per row, both engines; FIA5 (panel discrepancy only, row 7); NC01 (rows 1 and 3, row 1 wins); NC07 (rows 2 and 5); FIA1 (rows 3 and 4) | per-model summary rows (hand); row counts (hand, arith); OM05 |
| OC6 identical once, conflict refuses | NC08 duplicated; IM02; IM19 | validation cells (hand); IM02, IM19 |
| OC7 three engine populations | FBD absent from v4.5; FIA5 crash (v4.5, a); B2a time limit (v4.3, a); NC01 missing (v4.3, b); C2f missing (v4.5) | engines cells (hand) |
| OC8 joint distribution, total and projected apart | NC07 and B7b and C2d differ between total and projected | reductions cell (hand) |
| OC9 four scope classes | F01, F11 (none); FIA5 a (present, none in scope); C1a a (in scope through an auxiliary target); three not established | status by scope, a and b (hand, arith) |
| OC10 BIOMD 12 label; both instances kept | the two real extraction records, the historical first line from the frozen result file | comparator cells (hand); IM12 |
| Expected keys, missingness, applicability, seven kinds | schema file; missing endpoint records under both engines; E3 not applicable for three models | validation missing (hand); IM14, IM15 |
| Exact P3 ranks, O-abs, empty domain | every block of the v0.3 run of record (176 + 128 + 88) and 8 input-building blocks; B3a, C2b, B6c b | ranks rule; empty-domain values (hand); IM16 |
| Caps preserved, never applied twice | FIA6 (cap 1), B7b (cap 3), NC08 and C2d (closure) | IM06, IM18 (record checks); OM03 (output) |
| Conflicting instance verdicts per content | BIOMD 3 abs: equal (BM3) against inconsistent equations (BM2-B) | distinct-content cell (hand); OM09 |
| Input against output mutations apart | 19 input, 12 output | sections 2 and 3 |
| Frozen L2-C never authoritative | IM09: changing it changes nothing; OM11 | output identical (IM09); structural rule (OM11) |
| R1 stamp on v4.5 tables | labels | cells (hand); OM07 |
| Local copies outside historical denominators | two local copies | comparator cells (hand); IM11; OM08 |

## 2. Input mutations (each an altered copy of the frozen record set or inventory)

| Id | Alteration | Expected |
| --- | --- | --- |
| IM01 | endpoint record removed | accepted; P1 unchanged; one more missing; pooled and summary counts changed as typed |
| IM02 | duplicate with a changed status | refused: conflict |
| IM03 | record for a file outside the population | refused: population |
| IM04 | wrong SBML hash | refused: hash |
| IM05 | unresolved block relabelled certified compatible | refused: payload |
| IM06 | upper end raised above the cap | refused: payload |
| IM07 | lower end above upper end | refused: payload |
| IM08 | regimes added to a no-admissible block | refused: payload |
| IM09 | frozen L2-C field changed | accepted; output identical |
| IM10 | v4.5 record keyed as v4.3 | refused: engine |
| IM11 | local copy presented as historical | refused: population |
| IM12 | a BIOMD 12 comparator record removed | accepted; denominator kept; missing 1 |
| IM13 | unknown schema | refused: schema |
| IM14 | E3 reported where it does not apply | refused: payload |
| IM15 | inventory counts an initial assignment the record lacks | refused: payload |
| IM16 | `g` differs between contracts | refused: payload |
| IM17 | producer hash not of record | refused: producer |
| IM18 | cap removed everywhere and upper end raised | refused: payload (a witness in the subspace implies a cap) |
| IM19 | a second identical duplicate | accepted; duplicates 2; counts unchanged |

## 3. Output mutations (each an altered copy of the aggregator's output on the frozen set)

| Id | Alteration | Caught by |
| --- | --- | --- |
| OM01 | P1 reduced | cell; invariant |
| OM02 | missing model entered as [0, 0] | cell |
| OM03 | cap applied twice (Σ hi lowered) | cell; invariant (interval against sums) |
| OM04 | percentage over P2 removed | structural rule |
| OM05 | a PARTIAL model promoted to row 8 | per-model fact; invariant |
| OM06 | an unresolved block dropped in an untyped stratum | invariant only |
| OM07 | R1 stamp removed | cell; structural rule |
| OM08 | local copies counted as historical | cell |
| OM09 | conflicting verdicts suppressed | cell |
| OM10 | P2 not established folded into P2 | cell |
| OM11 | frozen L2-C value written into the output | structural rule |
| OM12 | pooled interval inconsistent with its sums, untyped table | invariant only |

## 4. What the qualification does not show

- That a future cohort driver fills the schema correctly. The synthetic records exercise the aggregator, not a
  producer.
- Anything about the six synthetic kinds' real content: their values are invented.
- Independence: one author wrote the specification, the synthetic records, the expectations and (next) the code.
  The arithmetic check found four errors in my typed ratio-class cells (an upper end below 1 classed undecided);
  they were corrected before this freeze, and the check was then extended to every stratum it can recompute.
- Mathematical verification of any endpoint: the record checks test records against their own fields.
