# Erratum E1 to PRODUCTION_AUDIT_REPORT_2026-12-13.md

13 December 2026, under owner decision D10 (C). Append-only: the report (`174e7924…78b0`) is not changed.
Every count in it stands. Evidence: `BIOMD579_RECONCILIATION_D10.json`.

## E1.1 BIOMD 579 under v4.5 (reporting error)

**The report says** (§2): "BIOMD 579: v4.3 reconstruction, time limit (241.5 s). In pass D, the v4.5 reconstruction of 579 completed."
§4, item 2, says "while v4.5 completed it". The closing message of that turn repeated it.

**Correct statement.** BIOMD 579 is not in the frozen v4.5 population. The inventory gives `in_engine = {v4.3: true, v4.5: false}`, with the
v4.5 status `timeout: timeout 240s` taken from the saved v4.5 run. The frozen pass D plan therefore holds no task for 579, and no v4.5
record of 579 exists. Pass D's 4,375 tasks are 625 models × 7. The v4.3 reconstruction of 579 reached the 240 s analysis limit in
production. Its v4.3 endpoint, steady-state, manifest, Layer 1 and L1-G tasks completed. Item 2 of §4 is corrected to:
"The census-of-record engine timed out on BIOMD 579 here; 579 is outside the v4.5 population, as the R1 record says."

**How it arose.** 579 was missing from the list of non-completed pass D records. That absence was read as completion,
without checking the plan.

**Membership check.** Records and the frozen plan agree in membership and in order in all four passes (A 3,756, B 626, C 1,553,
D 4,375). There is no execution deviation.

## E1.2 "Regime a / b" (terminology error)

In §3 (steady state, endpoint table, engines) **"regime a" and "regime b" should read "contract (a)" and "contract (b)".** These are the
initial-assignment contracts:
- K-IA(a), dependency-preserving and value-relaxed (primary);
- K-IA(b), initial-assignment-preserving (secondary).

The observation regimes are O-alg/O-rel and O-abs. The counts are unchanged.

## E1.3 "624 jointly completed" (clarification)

The figure is endpoint-specific, and it is computed per contract. It counts the models of the 625 common models whose endpoint status is not "missing
or not computed" in both engines. The one exclusion is BIOMD 784, whose endpoint crashed in both engines under both contracts.
BIOMD 723 is included, although its reconstruction timed out.

The figure does not mean that 624 models completed every task.
