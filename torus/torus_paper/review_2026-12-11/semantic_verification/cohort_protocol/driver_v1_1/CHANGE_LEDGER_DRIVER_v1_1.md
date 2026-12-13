# TORUS cohort driver v1.1 — change ledger (D8 round)

| # | When (UTC) | Change | Record |
| --- | --- | --- | --- |
| 1 | 21:56 | Owner adopts D7 and D8 and authorises the bounded correction | `OWNER_DECISIONS_D8_2026-12-12.md` |
| 2 | 22:00 | A v1 defect found: v4.5 reconstruction identities contain a clock reading (all 50 differ between two v1 runs) | same record, final section |
| 3 | 22:03:42 | Correction specification, expectations, coverage matrix, schema v1.2 frozen, before any v1.1 code; verified on the Mac 22:05:02 | supplement D8_SPEC |
| 4 | 22:07 | v1.1 `cohort_driver.py` produced from v1's by 23 asserted replacements; `supervise.py` written; the two other implementation files copied unchanged | `apply_v1_1_patch.py`, `DIFF_cohort_driver_v1_to_v1_1.diff` |
| 5 | 22:09 | Direct start from an interactive shell refused (exit 2), as §1.1 specifies; development runs use `setsid` | no change |
| 6 | 22:11:16 | Erratum E1 (V8-3 timings), found by reasoning before any run; verified on the Mac 22:11:23 | supplement D8_SPEC_E1 |
| 7 | 22:14 | Development run 1 stopped at V4(a): the supervisor correctly refused a 20 s window | — |
| 8 | 22:19 | Erratum E2 (V4(a) chunk 60 s), found by development run 1; verified on the Mac 22:19:59 | supplement D8_SPEC_E2 |
| 9 | 22:20–22:30 | Development run 2: all pass except V6 (script bug: mock key taken from `task`); script fixed; V6 checked alone | `dev_runs/d2` |
| 10 | 22:37:01 | Pre-run hashes (11 files) verified on the Mac | `DRIVER_v1_1_PRE_RUN.sha256` |
| 11 | 22:37:02–22:47:06 | Run of record: PASS 15/15 | `qualification_run/` |
| 12 | 22:49 | Production bindings revalidated against v1.1; nothing rebuilt | `revalidation/REVALIDATION_OUTPUT.txt` |

Development runs `dev_runs/d1` and `d2` stay in the cloud workspace. They are not transferred to the Mac and not
listed in the deliverables manifest.
