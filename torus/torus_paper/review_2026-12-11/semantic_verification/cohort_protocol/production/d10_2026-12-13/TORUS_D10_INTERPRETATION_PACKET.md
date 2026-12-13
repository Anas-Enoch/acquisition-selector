# TORUS cohort semantic audit — D10 reporting reconciliation and scientific interpretation packet

13 December 2026, under owner decision D10. Append-only. No rerun, no new scientific computation, no change to the engines, wrapper,
harness, aggregation v1+C1 or manuscript, no commit. R1 remains failed.

Every number here is read from:
- the frozen aggregation output `AGGREGATION_OUTPUT.json` (`9d8c584c…`) and `CHECK.json` (`9ada60dc…`);
- the production records (`RUN/records/A–D.jsonl`; hashes in `PRODUCTION_INTEGRITY_2026-12-13.sha256`, `5420cac4…`);
- the frozen inventory and plans that driver v1.1 builds from the pinned bindings.

The counting itself was done in recorded runs, from those files alone. The few statements about why a test behaves as it does come
from reading the frozen code, and are marked as such.

Evidence classes are kept apart throughout:
- **Mathematical computation:** the exact L2-C endpoint inside TORUS's algebra, and statements S1–S6.
- **Symbolic consistency checks:** E3, L3-D, L3-E and the manifest.
- **Numerical observations:** Layer 1 and L3-F, at finitely many configurations.
- **Execution outcomes:** completions, crashes and time limits.

## 1. Production closure (D10 A)

The production audit is closed. The four passes contain 10,310 terminal records. Records and the frozen plans agree, task by task, in
membership and in order: A 3,756, B 626, C 1,553 and D 4,375 planned, executed and recorded, with none missing and none extra
(`BIOMD579_RECONCILIATION_D10.json`, `plan_versus_execution`). The aggregation output, the records, the execution evidence, the archives
and the integrity manifests are preserved unchanged.

## 2. Layer 3 reporting conformance (D10 B)

**L3-F is required by the frozen texts and is missing from the output.** Three frozen texts require it as a separate field:
- protocol v0.2 (`bdb18bd4…`), §8.1: "Numerical agreement and exact symbolic equality are separate columns";
- the same protocol, §5: "Per source instance the report keeps apart … numerical agreement with the two reference simulators (L3-F …)";
- aggregation specification v0.2 (`603ed9c7…`), R5: "Numerical agreement (L3-F) and the domain flag are separate fields."

The list of comparator tables in the aggregation specification (§7) leaves L3-F out, and the code follows that list. The omission is
therefore a reporting-conformance defect of the frozen aggregation specification (§7 against R5 and the protocol), carried faithfully
into the code. It is not a coding deviation from §7.

**L3-D is required by the protocol only.** Protocol §5 lists "interpreter consistency (L3-D)" among the per-instance results that the
report keeps apart. The aggregation specification names L3-D nowhere.

Aggregation v1+C1 is not modified. The supplement `LAYER3_REPORTING_SUPPLEMENT_D10.json` gives every Layer 3 result from the records.

### 2.1 Verdicts and denominators (492 historical instances: BM3 450, BM2-B 42)

| Block | PASS | FAIL | PARTIAL | UNRESOLVED | NOT APPLICABLE | other | completed | unsuccessful execution | inventory |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L3-A | 485 | 0 | 0 | 0 | 0 | 0 | 485 | 7 | 492 |
| L3-B | 485 | 0 | 0 | 0 | 0 | 0 | 485 | 7 | 492 |
| L3-C | 485 | 0 | 0 | 0 | 0 | 0 | 485 | 7 | 492 |
| L3-D | 476 | 9 | 0 | 0 | 0 | 0 | 485 | 7 | 492 |
| L3-E | 479 | 6 | 0 | 0 | 0 | 0 | 485 | 7 | 492 |
| L3-F | 441 | 44 | 0 | 0 | 0 | 0 | 485 | 7 | 492 |
| L3-G | 485 | 0 | 0 | 0 | 0 | 0 | 485 | 7 | 492 |
| L3-H | 485 | 0 | 0 | 0 | 0 | 0 | 485 | 7 | 492 |


Every verdict is counted as recorded, and no non-FAIL verdict is read as PASS. As it happens, the 485 completed instances carry only PASS
and FAIL; PARTIAL, UNRESOLVED and NOT APPLICABLE do not occur.

| Family | instances | completed | not completed | no FAIL block | L3-D FAIL | L3-E FAIL | L3-F FAIL | models with a FAIL block |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BM2-B | 42 | 38 | BIOMD 12 (abs) crash, BIOMD 12 (rel) crash, BIOMD 863 (abs) time limit, BIOMD 863 (rel) time limit | 36 | 0 | 0 | 2 | 98 |
| BM3 | 450 | 447 | BIOMD 863 (abs) time limit, BIOMD 863 (panel) time limit, BIOMD 863 (rel) time limit | 396 | 9 | 6 | 42 | 98, 113, 114, 115, 216, 296, 630, 657, 716, 717, 721, 773, 774, 802, 890, 935, 966 |


### 2.2 Reconciliation of the 486 completed comparator records

486 = 485 historical instances (all constructed today, each with L3-A to L3-H) + 1 runner record. The runner check is hash-only, with
`L3` and `extraction` null. Neither local copy of BIOMD 863 completed: both reached 900 s. The 7 historical instances that did not
complete are five BIOMD 863 time limits and two BIOMD 12 crashes ("TypeError: 'Symbol' object is not callable").

The historical record holds a result for 484 instances and an error for 8. Of those 8, BIOMD 76 (absolute data) was constructed
today and completed. The other 7 are the instances above.

There are 460 distinct file contents; 32 of them occur twice (BM2-B files identical to BM3 files). No block verdict and no execution
outcome differs between instances of the same content.

### 2.3 Failed-block intersections and the evidence recorded with them

Per instance: no FAIL block 432; L3-F alone 44; L3-D alone 3; L3-D with L3-E 6. No instance fails L3-A, L3-B, L3-C, L3-G or L3-H.

Domain flags (the record's `domain_flag`, from L3-E flags): 0. L3-D flags (domain differences between the harness's parse of the
`.jl` text and the Julia construction): non-empty in 44 instances.

Reference comparisons in L3-F: 49,156 agreements and 2,252 disagreements over all
completed instances, counted per state, per configuration and per reference simulator.

The failing models, with the Layer 1 result of the same model (TORUS side T against the same two references):

| Model | Layer 3 FAIL | L3-F comparisons (bad/total), per instance | Layer 1 (side T vs references) | manifest INCONSISTENT | summary row v4.3 |
| --- | --- | --- | --- | --- | --- |
| BIOMD 98 | L3-F | L3-F 48/48 bad | L1-B NOT APPLICABLE, L1-C PASS, L1-D PASS, L1-H NOT APPLICABLE | no | 8 |
| BIOMD 113 | L3-F | L3-F 72/96 bad | L1-B PASS, L1-C PASS, L1-D PASS, L1-H NOT APPLICABLE | yes | 4 |
| BIOMD 114 | L3-F | L3-F 48/48 bad | L1-B PASS, L1-C PASS, L1-D PASS, L1-H NOT APPLICABLE | yes | 4 |
| BIOMD 115 | L3-F | L3-F 48/48 bad | L1-B PASS, L1-C PASS, L1-D PASS, L1-H NOT APPLICABLE | yes | 4 |
| BIOMD 216 | L3-F | L3-F 24/120 bad | L1-B PASS, L1-C PASS, L1-D PASS, L1-H NOT APPLICABLE | yes | 4 |
| BIOMD 296 | L3-D | L3-F 0/96 bad | L1-B PASS, L1-C PASS, L1-D PASS, L1-H NOT APPLICABLE | no | 7 |
| BIOMD 630 | L3-F | L3-F 48/96 bad | L1-B NOT APPLICABLE, L1-C PASS, L1-D PASS, L1-H NOT APPLICABLE | yes | 4 |
| BIOMD 657 | L3-F | L3-F 72/72 bad | L1-B NOT APPLICABLE, L1-C PASS, L1-D PASS, L1-H NOT APPLICABLE | yes | 4 |
| BIOMD 716 | L3-D, L3-E | L3-F 0/96 bad | L1-B PASS, L1-C PASS, L1-D PASS, L1-H PARTIAL | no | 6 |
| BIOMD 717 | L3-D, L3-E | L3-F 0/96 bad | L1-B PASS, L1-C PASS, L1-D PASS, L1-H PARTIAL | no | 6 |
| BIOMD 721 | L3-F | L3-F 96/120 bad | L1-B NOT APPLICABLE, L1-C PASS, L1-D PASS, L1-H PARTIAL | yes | 4 |
| BIOMD 773 | L3-F | L3-F 72/72 bad | L1-B PASS, L1-C PASS, L1-D PASS, L1-H NOT APPLICABLE | yes | 4 |
| BIOMD 774 | L3-F | L3-F 48/48 bad | L1-B PASS, L1-C PASS, L1-D PASS, L1-H NOT APPLICABLE | yes | 4 |
| BIOMD 802 | L3-F | L3-F 48/96 bad | L1-B PASS, L1-C PASS, L1-D PASS, L1-H NOT APPLICABLE | yes | 4 |
| BIOMD 890 | L3-F | L3-F 22/72 bad; L3-F 24/72 bad | L1-B PASS, L1-C PASS, L1-D PASS, L1-H NOT APPLICABLE | yes | 4 |
| BIOMD 935 | L3-F | L3-F 46/48 bad; L3-F 48/48 bad | L1-B NOT APPLICABLE, L1-C PASS, L1-D PASS, L1-H NOT APPLICABLE | yes | 4 |
| BIOMD 966 | L3-F | L3-F 24/168 bad | L1-B NOT APPLICABLE, L1-C UNRESOLVED, L1-D UNRESOLVED, L1-H NOT APPLICABLE | no | 5 |


Three patterns are recorded. Their mechanisms are **not established** by the records.

1. **L3-F failures (14 models, 44 instances).** In 13 models, L3-E PASS says that the Julia construction equals TORUS side T as
   rational functions, and Layer 1 L1-C and L1-D PASS say that side T agrees with both references at the tested configurations. Yet L3-F
   says that the Julia construction disagrees with the same references. These records are mutually inconsistent unless the difference
   lies in how L3-F maps and sets values at its sampled configurations. The parser reading (F-parser) fails in the same instances.
   BIOMD 966 differs: there Layer 1 is UNRESOLVED because the references disagree with each other. 12 of the 14 models also carry a
   manifest INCONSISTENT row; that is an association, not an explanation. Status: **unresolved**, an internal inconsistency between two
   harness tests.
2. **BIOMD 716 and 717 (L3-D and L3-E FAIL, L3-F PASS 96 of 96).** The BM3 Julia sources agree numerically with both references at
   every tested configuration, and Layer 1 says side T does too. The two systems are nonetheless unequal as rational functions. Any
   difference is therefore invisible at the sampled configurations. Status: **confirmed symbolic inequality between the comparator input
   and TORUS side T**, with no numerical consequence observed.
3. **BIOMD 296 (L3-D FAIL only).** The harness's parse of the `.jl` text differs from the Julia construction. L3-E and L3-F pass, so
   the Julia model equals TORUS side T and agrees numerically with the references. Status: a harness-parser discrepancy, not a comparator
   discrepancy.

## 3. BIOMD 579 and the engine denominators (D10 C)

No v4.5 reconstruction of BIOMD 579 exists. The production report's statement that one completed is a reporting error, corrected by
the append-only erratum `PRODUCTION_AUDIT_REPORT_2026-12-13_ERRATUM_E1.md`.

The frozen inventory gives 579 `in_engine = {v4.3: true, v4.5: false}` and records the v4.5 status as `timeout: timeout 240s`, from the
saved v4.5 run. The frozen v4.3 population is 626; the frozen v4.5 population is 625; 579 is the only model in the first and not the
second. 579 has 8 records:
- pass A: reconstruction (time limit, 241.5 s), manifest, endpoint (a), endpoint (b), steady (a) and steady (b), all completed except
  the reconstruction;
- pass B: Layer 1, completed;
- pass C: L1-G, completed.

There is no pass D task for 579, so there is no execution deviation from the plan. Its v4.3 per-model entry:
- endpoint "certified compatible" under both contracts (no initial assignment);
- R = 1 certain for O-alg/O-rel, R undefined for O-abs;
- evidence level "not computed", column A "not completed", summary row 1.

**"624 jointly completed" is endpoint-specific.** It is defined per initial-assignment contract (aggregate.py, lines 481–491): of the 625
models common to both frozen populations, those whose endpoint status under that contract is not "missing or not computed" in both
engines. The one exclusion is BIOMD 784, whose endpoint crashed in both engines under both contracts. BIOMD 723 is included: its endpoint
completed, although its reconstruction reached the 240 s limit in both engines.

## 4. Scientific results (D10 D)

### 4.1 Endpoint L2-C: survival of detected scaling directions under initial assignments (v4.3, census of record)

This is a **TORUS-side mathematical computation**. It is exact within TORUS's algebra and has no independent comparator.
- P1 is the 626 models.
- P2 is the models with an in-scope assignment under the contract.
- P3 is the models with dim π(g) > 0 in the observation regime.
- P4 is P2 ∩ P3.

R = dim π(h)/dim π(g). It is given as an interval from the subspaces L and U, and is defined only when dim π(g) > 0. Percentages are exact
fractions, with the R6 range where membership is not established. No threshold is applied.

#### Contract K-IA(a), dependency-preserving and value-relaxed (primary)

**Observation regime O-alg/O-rel.** Populations:
- P1 626.
- P2 yes 74, no 551, not established 1.
- P3 yes 582, no 44, not established 0. Source of P3: {'none': 0, 'reconstruction': 625, 'saved record': 1}; saved disagreements: 0.
- P4 yes 69, no 556, not established 1.

| Status | P1 | P2 | P2 not established | P4 | P4 not established |
| --- | --- | --- | --- | --- | --- |
| certified compatible | 592 | 41 | 0 | 37 | 0 |
| demonstrated reduction | 15 | 15 | 0 | 15 | 0 |
| unresolved | 18 | 18 | 0 | 17 | 0 |
| no admissible configuration | 0 | 0 | 0 | 0 | 0 |
| missing or not computed | 1 | 0 | 1 | 0 | 1 |

| Class of R | P1 | P2 | P2 not established | P4 | P4 not established |
| --- | --- | --- | --- | --- | --- |
| R = 1 certain | 549 | 37 | 0 | 37 | 0 |
| R < 1 certain | 15 | 15 | 0 | 15 | 0 |
| undecided | 17 | 17 | 0 | 17 | 0 |
| R undefined (projected dimension 0) | 44 | 5 | 0 | 0 | 0 |
| no interval (no admissible configuration) | 0 | 0 | 0 | 0 | 0 |
| not computed | 1 | 0 | 1 | 0 | 1 |

| Percentage (exact; R6 range where membership is not established) | P1 | P2 | P4 |
| --- | --- | --- | --- |
| status: certified compatible | 296/313 (0.946) | 41/74 (0.554); range 41/75–41/74 (0.547–0.554) | 37/69 (0.536); range 37/70–37/69 (0.529–0.536) |
| status: demonstrated reduction | 15/626 (0.024) | 15/74 (0.203); range 1/5–15/74 (0.200–0.203) | 5/23 (0.217); range 3/14–5/23 (0.214–0.217) |
| status: unresolved | 9/313 (0.029) | 9/37 (0.243); range 6/25–9/37 (0.240–0.243) | 17/69 (0.246); range 17/70–17/69 (0.243–0.246) |
| status: no admissible configuration | 0 | 0 | 0 |
| status: missing or not computed | 1/626 (0.002) | 0; range 0–1/75 (0.000–0.013) | 0; range 0–1/70 (0.000–0.014) |
| R: R = 1 certain | 549/626 (0.877) | 1/2 (0.500); range 37/75–1/2 (0.493–0.500) | 37/69 (0.536); range 37/70–37/69 (0.529–0.536) |
| R: R < 1 certain | 15/626 (0.024) | 15/74 (0.203); range 1/5–15/74 (0.200–0.203) | 5/23 (0.217); range 3/14–5/23 (0.214–0.217) |
| R: undecided | 17/626 (0.027) | 17/74 (0.230); range 17/75–17/74 (0.227–0.230) | 17/69 (0.246); range 17/70–17/69 (0.243–0.246) |
| R: R undefined (projected dimension 0) | 22/313 (0.070) | 5/74 (0.068); range 1/15–5/74 (0.067–0.068) | 0 |
| R: not computed | 1/626 (0.002) | 0; range 0–1/75 (0.000–0.013) | 0; range 0–1/70 (0.000–0.014) |

Pooled retention ratio (option i): Σ dim π(h) over Σ dim π(g), as an interval from L and U.

| Population | Eligible | Interval | Σ dim π(g) | Σ lower | Σ upper | Excluded, by reason |
| --- | --- | --- | --- | --- | --- | --- |
| P1 | 581 | [27/28, 675/679] (0.964–0.994) | 2716 | 2619 | 2700 | not computed: 1 (known mass 1, unknown mass 0); projected dimension 0: 44 (known mass 0, unknown mass 0) |
| P2 | 69 | [244/341, 325/341] (0.716–0.953) | 341 | 244 | 325 | projected dimension 0: 5 (known mass 0, unknown mass 0) |
| P2 not established | 0 | — | 0 | 0 | 0 | not computed: 1 (known mass 1, unknown mass 0) |
| P4 | 69 | [244/341, 325/341] (0.716–0.953) | 341 | 244 | 325 |  |
| P4 not established | 0 | — | 0 | 0 | 0 | not computed: 1 (known mass 1, unknown mass 0) |

Reductions over 625 endpoint blocks, as (lower, upper) ends of dim π(g) − dim π(h): projected {'0,0': 593, '0,1': 5, '0,11': 1, '0,19': 1, '0,2': 3, '0,3': 2, '0,5': 1, '0,6': 2, '0,8': 1, '0,9': 1, '1,1': 14, '2,2': 1}; total {'0,0': 592, '0,1': 6, '0,12': 1, '0,19': 1, '0,2': 2, '0,3': 3, '0,5': 1, '0,6': 2, '0,8': 1, '0,9': 1, '1,1': 14, '2,2': 1}.

Parameters (S4, S5, S6):
- S6 certificates: 12598.
- Retained: 12616; lost: 17; unresolved: 262.
- Dependent targets: 348, of which changing along a retained direction: 23.
- Identically zero: 0; retained weight that does not move: 0.

Unresolved models: 18.
- Reasons, overlapping: {'auxiliary symbol': 17, 'dependencies not enumerated': 10, 'joint domain not established': 16, 'known quantity: an assignment that targets it is a dependency': 5, 'non-rational': 1}.
- Reason combinations: {'auxiliary symbol': 2, 'auxiliary symbol + dependencies not enumerated + joint domain not established': 9, 'auxiliary symbol + joint domain not established': 1, 'auxiliary symbol + joint domain not established + known quantity: an assignment that targets it is a dependency': 4, 'auxiliary symbol + joint domain not established + known quantity: an assignment that targets it is a dependency + non-rational': 1, 'dependencies not enumerated + joint domain not established': 1}.
- Fallback: 16, with reasons {'auxiliary quantity of unestablished status': 10, 'dependencies not enumerated': 10, 'known quantity: an assignment that targets it is a dependency': 5}.
- Joint domain not established: 16; provenance unavailable: 0.

| Status by scope class | assignments in scope | assignments present, none in scope | no initial assignment | scope not established |
| --- | --- | --- | --- | --- |
| certified compatible | 41 | 1 | 550 | 0 |
| demonstrated reduction | 15 | 0 | 0 | 0 |
| missing or not computed | 0 | 0 | 0 | 1 |
| no admissible configuration | 0 | 0 | 0 | 0 |
| unresolved | 18 | 0 | 0 | 0 |

**Observation regime O-abs.** Populations:
- P1 626.
- P2 yes 74, no 551, not established 1.
- P3 yes 264, no 361, not established 1. Source of P3: {'none': 1, 'reconstruction': 625, 'saved record': 0}; saved disagreements: 0.
- P4 yes 37, no 588, not established 1.

| Status | P1 | P2 | P2 not established | P4 | P4 not established |
| --- | --- | --- | --- | --- | --- |
| certified compatible | 592 | 41 | 0 | 17 | 0 |
| demonstrated reduction | 15 | 15 | 0 | 12 | 0 |
| unresolved | 18 | 18 | 0 | 8 | 0 |
| no admissible configuration | 0 | 0 | 0 | 0 | 0 |
| missing or not computed | 1 | 0 | 1 | 0 | 1 |

| Class of R | P1 | P2 | P2 not established | P4 | P4 not established |
| --- | --- | --- | --- | --- | --- |
| R = 1 certain | 245 | 18 | 0 | 18 | 0 |
| R < 1 certain | 11 | 11 | 0 | 11 | 0 |
| undecided | 8 | 8 | 0 | 8 | 0 |
| R undefined (projected dimension 0) | 361 | 37 | 0 | 0 | 0 |
| no interval (no admissible configuration) | 0 | 0 | 0 | 0 | 0 |
| not computed | 1 | 0 | 1 | 0 | 1 |

| Percentage (exact; R6 range where membership is not established) | P1 | P2 | P4 |
| --- | --- | --- | --- |
| status: certified compatible | 296/313 (0.946) | 41/74 (0.554); range 41/75–41/74 (0.547–0.554) | 17/37 (0.459); range 17/38–17/37 (0.447–0.459) |
| status: demonstrated reduction | 15/626 (0.024) | 15/74 (0.203); range 1/5–15/74 (0.200–0.203) | 12/37 (0.324); range 6/19–12/37 (0.316–0.324) |
| status: unresolved | 9/313 (0.029) | 9/37 (0.243); range 6/25–9/37 (0.240–0.243) | 8/37 (0.216); range 4/19–8/37 (0.211–0.216) |
| status: no admissible configuration | 0 | 0 | 0 |
| status: missing or not computed | 1/626 (0.002) | 0; range 0–1/75 (0.000–0.013) | 0; range 0–1/38 (0.000–0.026) |
| R: R = 1 certain | 245/626 (0.391) | 9/37 (0.243); range 6/25–9/37 (0.240–0.243) | 18/37 (0.486); range 9/19–18/37 (0.474–0.486) |
| R: R < 1 certain | 11/626 (0.018) | 11/74 (0.149); range 11/75–11/74 (0.147–0.149) | 11/37 (0.297); range 11/38–11/37 (0.289–0.297) |
| R: undecided | 4/313 (0.013) | 4/37 (0.108); range 8/75–4/37 (0.107–0.108) | 8/37 (0.216); range 4/19–8/37 (0.211–0.216) |
| R: R undefined (projected dimension 0) | 361/626 (0.577) | 1/2 (0.500); range 37/75–1/2 (0.493–0.500) | 0 |
| R: not computed | 1/626 (0.002) | 0; range 0–1/75 (0.000–0.013) | 0; range 0–1/38 (0.000–0.026) |

Pooled retention ratio (option i): Σ dim π(h) over Σ dim π(g), as an interval from L and U.

| Population | Eligible | Interval | Σ dim π(g) | Σ lower | Σ upper | Excluded, by reason |
| --- | --- | --- | --- | --- | --- | --- |
| P1 | 264 | [905/939, 928/939] (0.964–0.988) | 939 | 905 | 928 | not computed: 1 (known mass 0, unknown mass 1); projected dimension 0: 361 (known mass 0, unknown mass 0) |
| P2 | 37 | [81/115, 104/115] (0.704–0.904) | 115 | 81 | 104 | projected dimension 0: 37 (known mass 0, unknown mass 0) |
| P2 not established | 0 | — | 0 | 0 | 0 | not computed: 1 (known mass 0, unknown mass 1) |
| P4 | 37 | [81/115, 104/115] (0.704–0.904) | 115 | 81 | 104 |  |
| P4 not established | 0 | — | 0 | 0 | 0 | not computed: 1 (known mass 0, unknown mass 1) |

Reductions over 625 endpoint blocks, as (lower, upper) ends of dim π(g) − dim π(h): projected {'0,0': 606, '0,1': 3, '0,2': 2, '0,3': 1, '0,5': 1, '0,8': 1, '1,1': 11}; total {'0,0': 606, '0,1': 3, '0,2': 2, '0,3': 1, '0,5': 1, '0,8': 1, '1,1': 11}.

Parameters (S4, S5, S6):
- S6 certificates: 2749.
- Retained: 2749; lost: 23; unresolved: 78.
- Dependent targets: 348, of which changing along a retained direction: None.
- Identically zero: 0; retained weight that does not move: 0.

Unresolved models: 18.
- Reasons, overlapping: {'auxiliary symbol': 17, 'dependencies not enumerated': 10, 'joint domain not established': 16, 'known quantity: an assignment that targets it is a dependency': 5, 'non-rational': 1}.
- Reason combinations: {'auxiliary symbol': 2, 'auxiliary symbol + dependencies not enumerated + joint domain not established': 9, 'auxiliary symbol + joint domain not established': 1, 'auxiliary symbol + joint domain not established + known quantity: an assignment that targets it is a dependency': 4, 'auxiliary symbol + joint domain not established + known quantity: an assignment that targets it is a dependency + non-rational': 1, 'dependencies not enumerated + joint domain not established': 1}.
- Fallback: 16, with reasons {'auxiliary quantity of unestablished status': 10, 'dependencies not enumerated': 10, 'known quantity: an assignment that targets it is a dependency': 5}.
- Joint domain not established: 16; provenance unavailable: 0.

#### Contract K-IA(b), initial-assignment-preserving (secondary)

**Observation regime O-alg/O-rel.** Populations:
- P1 626.
- P2 yes 76, no 550, not established 0.
- P3 yes 582, no 44, not established 0. Source of P3: {'none': 0, 'reconstruction': 625, 'saved record': 1}; saved disagreements: 0.
- P4 yes 71, no 555, not established 0.

| Status | P1 | P2 | P2 not established | P4 | P4 not established |
| --- | --- | --- | --- | --- | --- |
| certified compatible | 591 | 41 | 0 | 37 | 0 |
| demonstrated reduction | 15 | 15 | 0 | 15 | 0 |
| unresolved | 19 | 19 | 0 | 18 | 0 |
| no admissible configuration | 0 | 0 | 0 | 0 | 0 |
| missing or not computed | 1 | 1 | 0 | 1 | 0 |

| Class of R | P1 | P2 | P2 not established | P4 | P4 not established |
| --- | --- | --- | --- | --- | --- |
| R = 1 certain | 548 | 37 | 0 | 37 | 0 |
| R < 1 certain | 15 | 15 | 0 | 15 | 0 |
| undecided | 18 | 18 | 0 | 18 | 0 |
| R undefined (projected dimension 0) | 44 | 5 | 0 | 0 | 0 |
| no interval (no admissible configuration) | 0 | 0 | 0 | 0 | 0 |
| not computed | 1 | 1 | 0 | 1 | 0 |

| Percentage (exact; R6 range where membership is not established) | P1 | P2 | P4 |
| --- | --- | --- | --- |
| status: certified compatible | 591/626 (0.944) | 41/76 (0.539) | 37/71 (0.521) |
| status: demonstrated reduction | 15/626 (0.024) | 15/76 (0.197) | 15/71 (0.211) |
| status: unresolved | 19/626 (0.030) | 1/4 (0.250) | 18/71 (0.254) |
| status: no admissible configuration | 0 | 0 | 0 |
| status: missing or not computed | 1/626 (0.002) | 1/76 (0.013) | 1/71 (0.014) |
| R: R = 1 certain | 274/313 (0.875) | 37/76 (0.487) | 37/71 (0.521) |
| R: R < 1 certain | 15/626 (0.024) | 15/76 (0.197) | 15/71 (0.211) |
| R: undecided | 9/313 (0.029) | 9/38 (0.237) | 18/71 (0.254) |
| R: R undefined (projected dimension 0) | 22/313 (0.070) | 5/76 (0.066) | 0 |
| R: not computed | 1/626 (0.002) | 1/76 (0.013) | 1/71 (0.014) |

Pooled retention ratio (option i): Σ dim π(h) over Σ dim π(g), as an interval from L and U.

| Population | Eligible | Interval | Σ dim π(g) | Σ lower | Σ upper | Excluded, by reason |
| --- | --- | --- | --- | --- | --- | --- |
| P1 | 581 | [654/679, 675/679] (0.963–0.994) | 2716 | 2616 | 2700 | not computed: 1 (known mass 1, unknown mass 0); projected dimension 0: 44 (known mass 0, unknown mass 0) |
| P2 | 70 | [63/88, 21/22] (0.716–0.955) | 352 | 252 | 336 | not computed: 1 (known mass 1, unknown mass 0); projected dimension 0: 5 (known mass 0, unknown mass 0) |
| P2 not established | 0 | — | 0 | 0 | 0 |  |
| P4 | 70 | [63/88, 21/22] (0.716–0.955) | 352 | 252 | 336 | not computed: 1 (known mass 1, unknown mass 0) |
| P4 not established | 0 | — | 0 | 0 | 0 |  |

Reductions over 625 endpoint blocks, as (lower, upper) ends of dim π(g) − dim π(h): projected {'0,0': 592, '0,1': 5, '0,11': 1, '0,19': 1, '0,2': 3, '0,3': 3, '0,5': 1, '0,6': 2, '0,8': 1, '0,9': 1, '1,1': 14, '2,2': 1}; total {'0,0': 591, '0,1': 6, '0,12': 1, '0,19': 1, '0,2': 2, '0,3': 4, '0,5': 1, '0,6': 2, '0,8': 1, '0,9': 1, '1,1': 14, '2,2': 1}.

Parameters (S4, S5, S6):
- S6 certificates: 12593.
- Retained: 12611; lost: 17; unresolved: 267.
- Dependent targets: 366, of which changing along a retained direction: 23.
- Identically zero: 0; retained weight that does not move: 0.

Unresolved models: 19.
- Reasons, overlapping: {'auxiliary symbol': 17, 'dependencies not enumerated': 10, 'joint domain not established': 17, 'known quantity: an assignment that targets it is a dependency': 5, 'non-rational': 1}.
- Reason combinations: {'auxiliary symbol': 2, 'auxiliary symbol + dependencies not enumerated + joint domain not established': 9, 'auxiliary symbol + joint domain not established': 1, 'auxiliary symbol + joint domain not established + known quantity: an assignment that targets it is a dependency': 4, 'auxiliary symbol + joint domain not established + known quantity: an assignment that targets it is a dependency + non-rational': 1, 'dependencies not enumerated + joint domain not established': 1, 'joint domain not established': 1}.
- Fallback: 16, with reasons {'auxiliary quantity of unestablished status': 10, 'dependencies not enumerated': 10, 'known quantity: an assignment that targets it is a dependency': 5}.
- Joint domain not established: 17; provenance unavailable: 0.

| Status by scope class | assignments in scope | assignments present, none in scope | no initial assignment | scope not established |
| --- | --- | --- | --- | --- |
| certified compatible | 41 | 0 | 550 | 0 |
| demonstrated reduction | 15 | 0 | 0 | 0 |
| missing or not computed | 1 | 0 | 0 | 0 |
| no admissible configuration | 0 | 0 | 0 | 0 |
| unresolved | 19 | 0 | 0 | 0 |

**Observation regime O-abs.** Populations:
- P1 626.
- P2 yes 76, no 550, not established 0.
- P3 yes 264, no 361, not established 1. Source of P3: {'none': 1, 'reconstruction': 625, 'saved record': 0}; saved disagreements: 0.
- P4 yes 38, no 587, not established 1.

| Status | P1 | P2 | P2 not established | P4 | P4 not established |
| --- | --- | --- | --- | --- | --- |
| certified compatible | 591 | 41 | 0 | 18 | 0 |
| demonstrated reduction | 15 | 15 | 0 | 12 | 0 |
| unresolved | 19 | 19 | 0 | 8 | 0 |
| no admissible configuration | 0 | 0 | 0 | 0 | 0 |
| missing or not computed | 1 | 1 | 0 | 0 | 1 |

| Class of R | P1 | P2 | P2 not established | P4 | P4 not established |
| --- | --- | --- | --- | --- | --- |
| R = 1 certain | 245 | 19 | 0 | 19 | 0 |
| R < 1 certain | 11 | 11 | 0 | 11 | 0 |
| undecided | 8 | 8 | 0 | 8 | 0 |
| R undefined (projected dimension 0) | 361 | 37 | 0 | 0 | 0 |
| no interval (no admissible configuration) | 0 | 0 | 0 | 0 | 0 |
| not computed | 1 | 1 | 0 | 0 | 1 |

| Percentage (exact; R6 range where membership is not established) | P1 | P2 | P4 |
| --- | --- | --- | --- |
| status: certified compatible | 591/626 (0.944) | 41/76 (0.539) | 9/19 (0.474); range 6/13–9/19 (0.462–0.474) |
| status: demonstrated reduction | 15/626 (0.024) | 15/76 (0.197) | 6/19 (0.316); range 4/13–6/19 (0.308–0.316) |
| status: unresolved | 19/626 (0.030) | 1/4 (0.250) | 4/19 (0.211); range 8/39–4/19 (0.205–0.211) |
| status: no admissible configuration | 0 | 0 | 0 |
| status: missing or not computed | 1/626 (0.002) | 1/76 (0.013) | 0; range 0–1/39 (0.000–0.026) |
| R: R = 1 certain | 245/626 (0.391) | 1/4 (0.250) | 1/2 (0.500); range 19/39–1/2 (0.487–0.500) |
| R: R < 1 certain | 11/626 (0.018) | 11/76 (0.145) | 11/38 (0.289); range 11/39–11/38 (0.282–0.289) |
| R: undecided | 4/313 (0.013) | 2/19 (0.105) | 4/19 (0.211); range 8/39–4/19 (0.205–0.211) |
| R: R undefined (projected dimension 0) | 361/626 (0.577) | 37/76 (0.487) | 0 |
| R: not computed | 1/626 (0.002) | 1/76 (0.013) | 0; range 0–1/39 (0.000–0.026) |

Pooled retention ratio (option i): Σ dim π(h) over Σ dim π(g), as an interval from L and U.

| Population | Eligible | Interval | Σ dim π(g) | Σ lower | Σ upper | Excluded, by reason |
| --- | --- | --- | --- | --- | --- | --- |
| P1 | 264 | [905/939, 928/939] (0.964–0.988) | 939 | 905 | 928 | not computed: 1 (known mass 0, unknown mass 1); projected dimension 0: 361 (known mass 0, unknown mass 0) |
| P2 | 38 | [83/117, 106/117] (0.709–0.906) | 117 | 83 | 106 | not computed: 1 (known mass 0, unknown mass 1); projected dimension 0: 37 (known mass 0, unknown mass 0) |
| P2 not established | 0 | — | 0 | 0 | 0 |  |
| P4 | 38 | [83/117, 106/117] (0.709–0.906) | 117 | 83 | 106 |  |
| P4 not established | 0 | — | 0 | 0 | 0 | not computed: 1 (known mass 0, unknown mass 1) |

Reductions over 625 endpoint blocks, as (lower, upper) ends of dim π(g) − dim π(h): projected {'0,0': 606, '0,1': 3, '0,2': 2, '0,3': 1, '0,5': 1, '0,8': 1, '1,1': 11}; total {'0,0': 606, '0,1': 3, '0,2': 2, '0,3': 1, '0,5': 1, '0,8': 1, '1,1': 11}.

Parameters (S4, S5, S6):
- S6 certificates: 2749.
- Retained: 2749; lost: 23; unresolved: 78.
- Dependent targets: 366, of which changing along a retained direction: None.
- Identically zero: 0; retained weight that does not move: 0.

Unresolved models: 19.
- Reasons, overlapping: {'auxiliary symbol': 17, 'dependencies not enumerated': 10, 'joint domain not established': 17, 'known quantity: an assignment that targets it is a dependency': 5, 'non-rational': 1}.
- Reason combinations: {'auxiliary symbol': 2, 'auxiliary symbol + dependencies not enumerated + joint domain not established': 9, 'auxiliary symbol + joint domain not established': 1, 'auxiliary symbol + joint domain not established + known quantity: an assignment that targets it is a dependency': 4, 'auxiliary symbol + joint domain not established + known quantity: an assignment that targets it is a dependency + non-rational': 1, 'dependencies not enumerated + joint domain not established': 1, 'joint domain not established': 1}.
- Fallback: 16, with reasons {'auxiliary quantity of unestablished status': 10, 'dependencies not enumerated': 10, 'known quantity: an assignment that targets it is a dependency': 5}.
- Joint domain not established: 17; provenance unavailable: 0.


### 4.2 Steady state (assignments free of species initial values; a convention of the formal analysis)

| Steady state | v4.3 contract (a) | v4.3 contract (b) | v4.5 contract (a) | v4.5 contract (b) |
| --- | --- | --- | --- | --- |
| no initial assignment | 550 | 550 | 549 | 549 |
| certified compatible | 66 | 64 | 66 | 64 |
| demonstrated reduction | 7 | 9 | 7 | 9 |
| unresolved | 1 | 1 | 1 | 1 |
| missing or not computed | 2 | 2 | 2 | 2 |


### 4.3 Matched engine comparison (v4.5 diagnostic; R1 failed)

| Engines, matched | contract (a) | contract (b) |
| --- | --- | --- |
| common frozen population | 625 | 625 |
| jointly completed (endpoint) | 624 | 624 |
| jointly interval-evaluable | 624 | 624 |
| jointly ratio-evaluable, O-alg/O-rel | 580 | 580 |
| jointly ratio-evaluable, O-abs | 264 | 264 |
| v4.3 × v4.5: certified compatible \| certified compatible | 591 | 590 |
| v4.3 × v4.5: demonstrated reduction \| demonstrated reduction | 15 | 15 |
| v4.3 × v4.5: unresolved \| unresolved | 18 | 19 |


### 4.4 Historical reconstruction and summary rows

| Evidence level reached | v4.3 | v4.5 |
| --- | --- | --- |
| E1 only | 0 | 0 |
| E2 | 154 | 154 |
| E2a only | 0 | 0 |
| E2a only, panel discrepancy | 0 | 0 |
| E3 | 470 | 470 |
| E3, panel discrepancy | 0 | 0 |
| discrepancy at E1 | 0 | 0 |
| discrepancy at E2a | 0 | 0 |
| discrepancy at E3 | 0 | 0 |
| missing evidence | 0 | 0 |
| not computed | 2 | 1 |


| Row | Meaning | v4.3 (626) | v4.5 (625, diagnostic) |
| --- | --- | --- | --- |
| 1 | Execution failure | 6 | 5 |
| 2 | Missing historical evidence | 0 | 0 |
| 3 | Historical reconstruction discrepancy | 0 | 0 |
| 4 | Confirmed semantic discrepancy (as classified; see §4.6) | 110 | 110 |
| 5 | Unresolved | 2 | 2 |
| 6 | Partial or conditional | 56 | 56 |
| 7 | Agreement at every tested configuration, undocumented assumptions or domain flags | 179 | 179 |
| 8 | Agreement at every tested configuration, contract documented | 273 | 273 |


### 4.5 Layer 1: dynamical semantics (numerical observations at tested configurations)

| Block (v4.3) | PASS | PARTIAL | FAIL | UNRESOLVED | NOT APPLICABLE | configs tested | not formed | largest κ | non-zero outcomes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L1-A | 621 | 3 | 0 | 0 | 0 | 7488 | 36 | — |  |
| L1-B | 269 | 14 | 3 | 0 | 338 | 3432 | 43 | — | discrepancy 32; not_formed 242; value_scaled 38594 |
| L1-C | 609 | 12 | 1 | 2 | 0 | 7488 | 67 | 5.35e+20 | band_rounding_value_scaled 2; discrepancy 92; not_formed 312; reference_disagreement 60; value_scaled 351374 |
| L1-D | 609 | 12 | 1 | 2 | 0 | 7488 | 67 | 7.6e+04 | band_rounding_term_scaled 8; discrepancy 166; not_formed 950; reference_disagreement 120; value_scaled 215560 |
| L1-E | 624 | 0 | 0 | 0 | 0 | 0 | 0 | — |  |
| L1-F | 624 | 0 | 0 | 0 | 0 | 0 | 0 | — |  |
| L1-H | 0 | 75 | 0 | 0 | 549 | 0 | 0 | — |  |

| Block (v4.5, diagnostic) | PASS | PARTIAL | FAIL | UNRESOLVED | NOT APPLICABLE |
| --- | --- | --- | --- | --- | --- |
| L1-A | 620 | 3 | 0 | 0 | 0 |
| L1-B | 269 | 14 | 3 | 0 | 337 |
| L1-C | 608 | 12 | 1 | 2 | 0 |
| L1-D | 608 | 12 | 1 | 2 | 0 |
| L1-E | 623 | 0 | 0 | 0 | 0 |
| L1-F | 623 | 0 | 0 | 0 | 0 |
| L1-H | 0 | 75 | 0 | 0 | 548 |


L1-G (eligibility scanner against the census record):

| L1-G (1,058 files) | PASS | PARTIAL | FAIL | UNRESOLVED | NOT APPLICABLE |
| --- | --- | --- | --- | --- | --- |
| census | 1045 | 12 | 0 | 1 | 0 |
| v4.3 | 1043 | 13 | 0 | 2 | 0 |
| v4.5 | 1044 | 13 | 0 | 1 | 0 |


### 4.6 Manifest (modelling contract)

| Manifest | v4.3 | v4.5 |
| --- | --- | --- |
| rows CONFORMING | 32999 | 32544 |
| rows INCONSISTENT | 346 | 346 |
| rows UNDOCUMENTED | 1475 | 1413 |
| models with an INCONSISTENT row | 110 | 110 |
| models with an UNDOCUMENTED row | 292 | 291 |
| models with a domain flag | 0 | 0 |


**Reading of the frozen manifest code.** A symbol that TORUS fixes is CONFORMING only if its name is in `exponent_names`.
- `exponent_names` holds the bare names found in MathML exponents, such as `n`.
- The manifest lists a local parameter under the scoped name `reactionId::localId`, such as `J0::n`.
- So for a local parameter the test cannot succeed. Consistent with this, none of the local parameters that TORUS fixes is CONFORMING.

What the records then show:
- 200 of the 346 INCONSISTENT rows are local parameters.
- 47 of the 110 models with an INCONSISTENT row rest only on such rows; 46 of them are in summary row 4 for no other reason.
- 63 models have at least one global-parameter row. Of the global parameters that TORUS fixes, 61 are CONFORMING and 146 INCONSISTENT.
- `_exponent_names` does not expand function-definition bodies. Whether that explains the global-parameter rows is **not established**.

Summary row 4 therefore cannot be read as 110 confirmed semantic discrepancies. Under the frozen rules the classification stands as
recorded; its interpretation needs the owner's ruling.

### 4.7 Layer 3

See section 2 and `LAYER3_REPORTING_SUPPLEMENT_D10.json`.

## 5. Claims, evidence and limitations

Statuses:
- **Supported:** consistent with the audit within the tested scope.
- **Restricted:** holds only with a narrower statement.
- **Contradicted:** a recorded result conflicts with it.
- **Unresolved:** the records do not decide.
- **Untested by this audit:** outside the audit's scope.

H1 is reported beside H2, as the governing instruction requires.

| Manuscript claim | Evidence class | Audit evidence | Status | Limitation |
| --- | --- | --- | --- | --- |
| Eligibility: 626 of 1,058 curated BioModels analysed, with the exclusion reasons of the census table | Execution outcome and record check: L1-G scanner against the eligibility record | census statuses: PASS 1045, PARTIAL 12, UNRESOLVED 1 (BIOMD 633), FAIL 0 | Supported, restricted | 12 statuses lie outside the frozen reason table (PARTIAL). BIOMD 633 is unresolved, the case of the TORUS_SPEC erratum. This checks accounting, not scientific content. |
| The census integers (dim g, parameter-acting dimension, ranks, panels) are those of engine v4.3 on the 626 files | Reconstruction (L0): E1 input hash, E2a integers, E2b panels, E3 exact lattice hash | E3 470, E2 154, not computed 2 (BIOMD 579 and 723: reconstruction reached the 240 s limit); no discrepancy at E1, E2a or E3; panel discrepancy 0 | Supported as reproducibility on 624 of 626 | Reproduction is not correctness. E3 shows the same algebra, not the same ODE. For 579 and 723 the census rests on the saved record alone. |
| TORUS's reading of each SBML model (rates, derivatives, rule targets) matches SBML semantics | Numerical observation: Layer 1, side T against libRoadRunner and COPASI at sampled configurations | L1-C rates: PASS 609, PARTIAL 12, FAIL 1 (BIOMD 393), UNRESOLVED 2 (183, 966). L1-D the same. L1-B rule targets: FAIL 3 (393, 584, 608). Two crashes (498, 739: piecewise). | Supported at tested configurations; contradicted for BIOMD 393, 584 and 608 | Finite configurations, not proof of equality. The census numbers of 393, 584 and 608 describe an ODE that differs from the SBML semantics at tested points. 183 and 966 are unresolved because the references disagree. |
| The analysed system follows the stated modelling contract (for example, only exponent parameters are fixed at model values) | Structural check: Layer 2 manifest | INCONSISTENT: 346 rows in 110 models, all with the reason 'fixed, but it occurs in no exponent'. 200 of the rows are local parameters, for which the frozen test cannot return CONFORMING. 47 models rest only on such rows. 63 models have a global-parameter row. UNDOCUMENTED: 1475 rows in 292 models. | Unresolved; needs adjudication | Summary row 4 (110 models) cannot be read as 110 confirmed discrepancies. For the global-parameter rows the mechanism is not established. UNDOCUMENTED marks a choice the text does not state, not an error. |
| Relative time-course data leave a parameter-acting scaling symmetry in 582 models (93.0%); absolute concentrations in 264 (42.2%) | Mathematical computation (TORUS-side): endpoint L2-C under initial-assignment contracts | P3 reproduced: O-alg/O-rel yes 582, O-abs yes 264 (1 not established). Under K-IA(a), among the 582: R = 1 certain 549, R < 1 certain 15, undecided 17, not computed 1. Among the 264 (O-abs): R = 1 certain 245, R < 1 certain 11, undecided 8. | Restricted | The census counts belong to the historical relaxed experiment (initial assignments ignored). R < 1 means part of the parameter-acting dimension is lost, not that all of it is. The frozen output does not count models in which none survives. No independent comparator for L2-C. |
| Detected symmetries certify non-identifiability (sufficient certificates) | Mathematical statement S6 (conditional) and counted certificates | S6 parameter certificates under K-IA(a): O-rel 12598, O-abs 2749; lost 17 / 23; unresolved 262 / 78 | Supported conditionally | S6 assumes (i) that every w in g is a symmetry of the dynamics, the manuscript's proposition, which the audit does not re-prove. Proofs were checked by their author only. Nothing is claimed for O-alg. |
| BM2-B: 37 completed StructuralIdentifiability.jl runs, no contradiction (H1); completeness 98% relative, 69% absolute (H2) | Symbolic and numerical checks of the comparator inputs: Layer 3 | BM2-B: 38 of 42 instances constructed today. L3-E (Julia source equals TORUS side T as rational functions) PASS in all 38. L3-G and L3-H PASS in all. L3-F FAIL in 2 (BIOMD 98), where L3-E and Layer 1 pass. | Input fidelity supported; identifiability results untested | The audit ran no identifiability function. H1 and H2 are not re-verified, only shown to compare the same equations that TORUS analysed. The BIOMD 98 numerical failure is unresolved. |
| BM3: 447 completed analyses, no contradiction (B1, B3); primary endpoint B2 failed | Layer 3 | BM3: 447 of 450 constructed. L3-E FAIL in 6 (BIOMD 716, 717, all three scenarios). L3-F FAIL in 42 instances in 13 models, with L3-E PASS. L3-D FAIL in 3 (BIOMD 296), with L3-E and L3-F PASS. | Restricted | For 716 and 717 the BM3 runs analysed a system that is not TORUS's side T as rational functions, so they do not test TORUS's predictions for those models. Whether 716 or 717 are among the 25 B2-failure models is not in the audit records. B2 itself is untested. |
| BIOMD 863 is inconclusive | Execution outcome | All 7 comparator instances (BM2-B, local copies, BM3) reached the 900 s limit again | Supported | — |
| Steady-state counts (algebraic, conditional on an admissible steady state) | Mathematical computation: steady endpoint (assignments free of species initial values) | Contract (a): certified compatible 66, demonstrated reduction 7, unresolved 1, no initial assignment 550, missing 2. Contract (b): 64, 9, 1, 550, 2. | Restricted; counts otherwise untested | In 7 models under (a) and 9 under (b) the steady algebra is reduced once assignments are imposed. The 608 and 323 counts and the reduced-pool figures were not recomputed by this audit. |
| v4.5 reduced-pool diagnostic agrees with v4.3 on the endpoint | Matched engine comparison | Common 625; jointly completed 624 per contract (784 excluded); the status cross-table is entirely diagonal; summary rows are identical for the 625 shared models | Supported (diagnostic) | R1 remains failed: BIOMD 579 is outside the v4.5 population. |
| Platform dependence: BIOMD 579 and 723 time out on Linux | Execution outcome | v4.3 reconstruction of 579 (241.5 s) and 723 (240.3 s) reached the 240 s limit in the cloud run; v4.5 of 723 as well | Supported | Run-time limits, not verdicts. |
| Exception audit (BM2-A), ODE-level comparison (4 of 487), selection theory (matroid, greedy, non-submodularity), BM3 A1/A2, units comparison, desr | — | Not tested by this audit. E3 links the census algebra to the 1 December exact recomputation for 470 models. | Untested by this audit | Separate evidence in the manuscript; no new check here. |


### 5.1 What the audit does not establish

- It establishes no identifiability result: no identifiability function was run.
- It does not show that every detected scaling is a symmetry of the dynamics. S6 takes that as the manuscript's proposition.
- It does not show completeness of the reaction-wise algebra, nor any novelty or priority over existing scaling-symmetry methods.
- It describes the 626 analysed models under TORUS's modelling contract, not BioModels as a whole.

### 5.2 Constraints the audit places on the contribution claim

Facts for the next review, not a verdict.
1. The reaction-wise reading of SBML agrees with two independent simulators at the tested configurations in 609 of 626 models for rates.
   It disagrees in 1 model (393) and for rule targets in 3 (393, 584, 608). This is numerical evidence of translation fidelity, not a
   proof.
2. The census integers are reproducible from engine v4.3 on 624 of 626 models.
3. The detected parameter-acting scaling survives the dependency-preserving initial-assignment contract with R = 1 certain in 549 of the
   582 models with such a direction (O-rel). It is certainly reduced in 15 and undecided in 17. That survival is computed inside TORUS's
   own algebra.
4. The independent comparisons (BM2-B, BM3) used inputs equal to TORUS's system in every completed instance except BIOMD 716 and 717.
   Their identifiability outcomes were not re-run.
5. Two harness-level issues limit the reading of the audit itself: the manifest scope issue (§4.6) and the L3-F inconsistency (§2.3).

## 6. Operational amendment A1 (D9) and its fingerprints

Production used the amended launcher `run_chunk_a1.py` with `clearance_a1.py`. A1 charges an ended execution through the containment of
any surviving process. The 2,400 s chunk window is the default of the frozen driver correction specification v1.1
(`launch … [--chunk 2400]`) and of the D7 preflight rule `T = min(2400, R − 900)`. It bounds when a chunk stops taking new tasks. It does
not change task order, task content or results: the record order equals the plan order in all four passes.

| File | SHA-256 |
| --- | --- |
| `ops_d9/OPS_SUPPLEMENT_D9_v1.md` | `25969f7c2258bff4b9720a009d58c05dbd7c13b9788ae3f16b8fecb11aff1799` |
| `ops_d9/OPS_SUPPLEMENT_D9_v1_A1.md` | `73ff9de6afa59eb6a15496046c7f8feba70d4f32ffbab8634987c654aa141fba` |
| `ops_d9/OPS_SUPPLEMENT_D9_v1_A1_NOTE1.md` | `7a8e37529ee03c04f419916415f811a5c9f09ec812f86a37be2d34466989a7a4` |
| `ops_d9/clearance_a1.py` | `f0601608f9a22f130301966e3e462d660321923799587aa51314f1ac8f2e37a8` |
| `ops_d9/run_chunk_a1.py` | `e400039c590886671c3f5568cdfdbda71248dc716c11c7af7112dc7a7d8f64df` |
| `ops_d9/DIFF_clearance_v1_to_clearance_a1.diff` | `15a90660cfc53f8fe1180703e7cff200e6133d1c68ecdb31b2803c3fbf8bdce5` |
| `ops_d9/OPS_D9_A1_PRE_RUN_v2.sha256` | `1cdb737dcc8f530ad7bea917a99267e2ba46aa31308d6c08992660dcccf4c04c` |

`OPS_D9_A1_PRE_RUN_v2.sha256` verifies 10 of 10 files today. Every one of the 9 executions has an exact end line, and none had a
surviving process. A1's containment charge was never applied in production: conservative and supervisor charges are equal for all nine
executions.

## 7. Files of this packet

- `TORUS_D10_INTERPRETATION_PACKET.md` (this file)
- `LAYER3_REPORTING_SUPPLEMENT_D10.json`
- `BIOMD579_RECONCILIATION_D10.json`
- `PRODUCTION_AUDIT_REPORT_2026-12-13_ERRATUM_E1.md`
- `D10_MANIFEST.sha256`
- The frozen `AGGREGATION_OUTPUT.json`, `CHECK.json` and `PRODUCTION_INTEGRITY_2026-12-13.sha256` are returned unchanged, beside this
  packet.
