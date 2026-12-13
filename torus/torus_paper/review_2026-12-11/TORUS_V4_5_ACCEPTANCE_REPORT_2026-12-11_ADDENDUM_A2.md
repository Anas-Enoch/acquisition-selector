# TORUS engine v4.5 — acceptance report, Addendum A2

11 December 2026. Adds to `TORUS_V4_5_ACCEPTANCE_REPORT_2026-12-11.md` (SHA-256 `f09bc8c0…`) and Addendum A1
(SHA-256 `007885a0fafa6a40ebf71db0bfc9c7bf5560573e771c9c1be698ad5e02fa14c8`), neither of which is modified.
Records the result of R3 and the final acceptance state, as decided by the owner on 11 December 2026 at 18:49.
No engine, record, frozen text or manuscript file is changed. No commit.

## A2.1 R3: passed

R3 is recorded as **passed for all 625 completed v4.5 models**. The exact census v0.2, part R3
(`exact_census_v0_2/EXACT_CENSUS_v0_2_R3_RESULT.md`, SHA-256 `1ecee240b213077f37ae3a4d87503242762ce1a64d7ebf5b1d51433e4e27dcd5`)
reproduced every blocked reaction ID in every record: 0 mismatches, 0 unevaluable models.

The 178 partly blocked models are the strongest part of the check: there, agreement requires identifying which
reactions are blocked, not only recognising that every reaction is or none is.

**What kind of check this is.** R3 is agreement between separately implemented computations of the same frozen
definition. It checks implementation consistency. A shared misreading of the definition could survive both
implementations.

## A2.2 Final acceptance state under CA-1 v1.0

| Check | State |
|---|---|
| R1 | **Failed** on the status of BIOMD 579 (Addendum A1) |
| R2 | Passed |
| R3 | Passed |
| R4 | Passed |

**The acceptance run remains a failure under the frozen criteria.** Option 1 (Addendum A1) settles which records are
used: the formal census of record stays at 626 models; the reduced-pool quantities come from the 625 completed v4.5
records, with BIOMD 579 marked as an analysis timeout.

## A2.3 Confirmations recorded for patch 11 (not applied; patch 11 is pending)

- The 1800 s cloud result for BIOMD 579 stays exploratory evidence and is excluded from every reported reduced-pool
  quantity (the reading in Addendum A1, section A1.5, confirmed by the owner).
- Every formal-versus-reduced comparison uses the same 625 models on both sides.
- The missing model is disclosed: 97 of its 167 reactions were blocked in the exploratory run, against a maximum of
  74 among the 625 completed models.
- The formal census still covers 626 models, and R1 remains failed on BIOMD 579.

## A2.4 Pending

BM3 Part A on the reduced pool (started under its own post hoc protocol, `bm3_partA_reduced/`); the remaining work
of census v0.2 (reduced-pool steady rank and floor for all models); patch 11.

**What changed:** this addendum is a new file; no existing file was modified.
**What remains open:** BM3 Part A on the reduced pool; the rest of census v0.2; patch 11; the nine implementation
readings; the cause of the float shifts in 211 files.
**The next check:** BM3 Part A on the reduced pool, under its frozen post hoc protocol.
