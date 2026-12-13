# TORUS — D9 (2026-12-13, 01:06 UTC): received, not yet adopted

**How it arrived:** the reviewer's document "D9 Driver v1.1 Acceptance and Production Execution Clearance", forwarded
whole with no line typed by the owner. D9 §C makes production execution "subject to explicit owner adoption of D9 and
successful completion of section B". So no production pass has been launched.

## What D9 asks

- **A. Acceptance.**
  - Accept driver v1.1's PASS of record (15/15), errata E1 and E2, the regression (26/26), S1 (5/5) and the declared
    guard-related changes.
  - Accept the correction of the v1 identity defect.
  - Preserve driver v1, its records, the development failures and the frozen components.
  - Close the D8 correction.
- **B. Mandatory operational safeguards**, recorded as an append-only supplement before production, with no change to
  the driver or the frozen components:
  - B1: conservative budget accounting from durable start to confirmed inactivity, with reliable timestamps; stop if
    no defensible bound exists; use the more conservative remaining budget.
  - B2: complete execution clearance before and after each chunk: the ledger, inactivity of every recorded session
    (ended ones included), no surviving supervisor or concurrent launch, checkpoint integrity and the bindings pin.
    Contain survivors, or stop if identity or containment is uncertain.
- **C. Production**, subject to adoption and to B:
  - the frozen audit with driver v1.1, passes A 3,756, B 626, C 1,553 and D 4,375, with pinned bindings, the
    supervised procedure and the conservative accounting;
  - no mocks, selective execution, result-dependent exclusions, reordering or retrospective thresholds;
  - after the first pass A chunk, record a stated set of checks, then continue with no further approval between
    ordinary chunks or passes.
- **D. Stopping conditions:**
  - a substantive soundness defect, a binding mismatch, store corruption, an unexplained ledger inconsistency,
    unresolved containment, or an exhausted conservative budget;
  - the one-retry rule stands;
  - timeouts, crashes, unresolved endpoints and disagreements are audit outcomes.
- **E. Reporting:**
  - complete denominators and missingness;
  - component crashes apart from twice-lost processes, and guard preflight failures apart from analysis timeouts;
  - archives of records, ledger, claims, guard evidence, logs and checkpoints;
  - the frozen aggregation after D, or an incomplete-coverage report.
- **F. Scope:** no extraction rerun, new endpoint, engine or wrapper modification, manuscript revision, packaging,
  commit or push. R1 remains failed.

## Done under D9 §B (procedure only)

- The operational supplement `ops_d9/OPS_SUPPLEMENT_D9_v1.md` and its tools.
- Their pre-run hashes, verified on the Mac at 01:12:00Z.
- Tests T1–T10, all as expected (`ops_d9/tests/run1/OPS_TESTS_D9.json`).

Production awaits the owner's own adoption of D9.
