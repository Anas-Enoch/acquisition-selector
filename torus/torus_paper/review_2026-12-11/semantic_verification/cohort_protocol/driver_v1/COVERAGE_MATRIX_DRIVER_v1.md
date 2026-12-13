# Cohort driver v1 — coverage matrix

Frozen with the specification before any driver code exists. Each D6 requirement is listed against the part or control
that tests it, and against what that test does not show.

| D6 | Requirement | Tested by | Not shown |
| --- | --- | --- | --- |
| D1 | exact bindings | Q1: `verify` on B_QUAL passes; one altered hash refused, naming the role. Every record's `components` and `inputs` | — |
| D2 | dispatch and applicability per pass | Q2: plan counts on the production inventory, BIOMD 579 in A and B and not in D, BIOMD 12 in C, byte order; Q3: record counts per pass on QINV; Q5: E3 applicability (48 + 2 per engine); Q6: L1-H both branches (4 / 46 per engine) | the plan does not execute cohort tasks |
| D3 | faithful transfer of wrapper outputs | Q4: 176 endpoint payloads against the v0.3 run of record | the cohort endpoint values themselves |
| D4 | all seven record kinds | Q3: endpoint, steady, reconstruction, manifest, layer1 (A/B/D), l1g, comparator (C), on real components; Q11: the cohort case-table conversion, data only | Layer 3 on a cohort source before production |
| D5 | provenance apart from mathematical status | Q7: comparator payloads keep `extraction` and `L3` apart, and the aggregation reports provenance and status in separate fields; K9 | — |
| D6 | absent, partial, failed, timed-out blocks | K1 (time limit), K2 (raise), K3 (worker death), K11 (rerun crash with available evidence); the aggregation's missingness on each | a real cohort timeout |
| D7 | persistence across interruptions | K4 (kill mid-pass, resume), K6 (torn line), K7 (corruption refused) | power loss of the host machine |
| D8 | deterministic outputs and identities | Q10: passes A and B twice, identical `record_id`s and payloads; K4 and K13: identities equal to an uninterrupted run | determinism across machines |
| D9 | retry and resume without duplicates or overwriting | K4, K5 (two lost processes → terminal crash, no third attempt), K8 (second terminal record refused), K13 (clean stop) | — |
| D10 | exact correspondence of component outputs and records | Q3: every payload equal to a direct call in a separate process; Q7: Layer 3 equal to `results_v3.json`; Q8: L1-G verdicts equal to direct calls | the mathematics of the components |
| D11 | end-to-end ingestion | Q9: `aggregate` on the qualification store is accepted, with invariants and structural rules and a per-model row for every member | the cohort's counts |
| D12 | the three untested cases and missing provenance | K10 (no row applies), K11 (not computed), K12 (outside R5), K9 (provenance not recorded), each through driver and aggregation | K10 and K12 are unreachable from the frozen components; they are qualified by mocks only |
| D13 | BIOMD 12, BIOMD 579, historical denominators, R1 | Q2 on the production inventory; the aggregation labels on v4.5 tables (S2 rule, C1); the BIOMD 12 label is qualified in aggregation v1 | the BIOMD 12 records are not produced in qualification (cohort sources) |
| D14 | logging and integrity | K14: a log event per terminal record, bindings verified twice, environment complete; pre- and post-run hashes of the driver | — |

Real execution: the passes on QINV call engines v4.3 and v4.5 (v4.4 ran only in the setup, as the census reference, and is BM3 side T in production), the harness, the
wrapper, the exact census, reader X, item-3 code, RoadRunner and COPASI, on fixtures only. Mocks appear in K1–K5 and K9–K12
only, and are labelled MOCK in each record's `components` and in the log.

Also not shown: the mathematics of any frozen component; the cohort's own timings and timeouts; the Mac or any other
host. One author wrote the specification, setup, expectations and driver.
