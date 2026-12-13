# Cohort wrapper v0.1 — development defect and correction ledger

Every development run is listed, with what failed and what was changed. Frozen files and expectations were never changed.

| Run | Time (UTC) | Wrapper hashes (endpoint / driver) | Outcome | Defect found | Correction |
| --- | --- | --- | --- | --- | --- |
| dev 1 | 03:40 | 3612f13e / 8e1e9cdc | stopped at the integrity check, nothing else ran | The workspace copy of `lie/TORUS_SPEC.md` was a stale copy staged on 11 December (not the frozen `6ba777ab…`). The file on the Mac verifies (57 of 57). Not a defect of the wrapper: the stop rule worked. | Fresh copies of `TORUS_SPEC.md` and of the three `frozen_v1` files staged from the Mac; the driver's path table extended to the three files so that all 57 entries are checked in the workspace too. |
| dev 2 | 03:41 | 3612f13e / 2f8068ac | ran to the end: integrity 57/57; control reproduces the record; engine v4.3 differs only on the two FG14 files, as expected; E3 qualified; endpoint 4,632 of 4,688 values as expected per engine | (1) **Wrapper defect.** NC12 (`3*(p1 - 1)/(p1 - 1)`) was classified as a dependency: the computer algebra distributes the 3 and then does not cancel, so the expression kept a free symbol. 44 values per engine wrong (both levels, both contracts). (2) **Not a wrapper defect.** `O-abs.cap` in FIA6, NC08, NC11: the wrapper gives the global cap as A1 section 3.4 says; the expectations give no cap where the restricted algebra is zero. 12 values per engine. | (1) Rational expressions are reduced to lowest terms before classification, as v0.2 section 6.2 requires (two lines in `cw_endpoint.py`). (2) Nothing changed: neither the wrapper nor the expectations. Reported for the owner's ruling. |
| dev 3 | 03:43 | e5960806 / 2f8068ac | ran to the end; as dev 2, with endpoint 4,676 of 4,688 values as expected per engine | Only the 12 `O-abs.cap` values per engine remain (FIA6, NC08, NC11; both levels; contracts a and b). Cause as in dev 2, item (2). | None. The wrapper was hashed after this run and not changed again. |

Changes to `cw_report.py` (the formatter that turns the results file into the report) are not listed as defects: it computes nothing. A limitations section was added to it after dev 3 and before the hash.

No frozen file, fixture, expectation or harness module was changed at any point. Development runs are kept in `dev_run2/` and `dev_run3/` (dev 1 stopped before producing results).

Launch note: the first launch of the run of record (03:44:09) failed before the driver started, because the shell has no `/usr/bin/time`. Nothing ran and no result was produced. The run was launched again without it; the driver records peak memory itself.
