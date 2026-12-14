# D17: qualification report for the staged TORUS reproduction package 2.0.0-rc1

13 December 2026, prepared under the owner's decision D17 (adopted at 20:59, "i adopt D17", applied as written).

**What this report covers.** The work was bounded by D17:
- No manuscript file was changed.
- No engine, harness or record was changed.
- Nothing was committed, pushed, released or submitted.
- No computation of the manuscript was re-executed.

The staged candidate and this report are in `torus_paper/review_2026-12-13_d17/`. Public release needs a separate
decision by the owner.

**Who did the work.** I (Claude) built the package and ran its checks, and I wrote this report. That makes this a
self-check, not independent verification.

## 1. Outcome in brief

- **Package.** The candidate holds 3135 files (127 MB): `SHA256SUMS.txt` and the 3134 files it lists. The release archive is `staging/torus-reproduction-2.0.0-rc1.tar.gz`,
  39.0 MB, and its SHA-256 is in the `.sha256` file beside it. The archive is byte-reproducible: two builds gave
  identical bytes.
- **Record reconstruction.** Every manuscript number recomputed by the package's checks matches its frozen record.
  - The audit ledger: 93 of 93 entries.
  - Census figures: identical.
  - BM2-B and BM3 comparisons: identical.
  - ODE-level facts: 24 of 24.
  - BM3 facts: 14 of 14.
  - CA-1 and reduced-pool facts: 97 of 99 phrase checks. The other 2 are wording, with values unchanged.
  - Every SHA-256 value printed in the manuscript resolves to a package file, except the 2 withheld reviewer files.
- **Three checks fail as written, for documented reasons.** No value is wrong in any of them.
  - `manifests`: 11 freeze-record lines hash superseded code or specification states that are not preserved anywhere.
  - `census_text` and `patch13_text`: phrases written for earlier manuscript states, plus the patch-13 abstract-length
    limit, which D16 superseded.
- **New discrepancy found in the frozen manuscript.** Sect. 4.9 says the production records "do not record the
  simulator versions". Every production archive's `RUN/environment.json` records roadrunner 2.12.0 and COPASI 4.49.313.
  The manuscript was not changed. Correcting the sentence needs an owner decision.
- **Re-execution.** None was run. D17 authorised none, and the amendment that would have allowed a bounded smoke test
  was not adopted. The re-execution instructions for the material new in 2.0.0 are therefore untested.

## 2. What was staged

Location: `torus_paper/review_2026-12-13_d17/staging/`.
- `torus-reproduction-2.0.0-rc1.tar.gz` and its `.sha256`: the release-candidate archive. It was built with sorted
  names, a fixed modification time (2026-12-13 00:00 UTC), numeric owner 0 and `gzip -n`, so rebuilding it gives the
  same bytes.
- `torus-reproduction-2.0.0-rc1/`: the archive, extracted.
  - Its `SHA256SUMS.txt` was verified in place: 3134 of 3134 files.
  - This folder was first extracted from an earlier build of the archive. The two files that changed (`MANIFEST.csv`
    and `TRACEABILITY.md`) and `SHA256SUMS.txt` were then overwritten in place, because files on this computer cannot
    be deleted from here.

Supporting folders:
- `build_inputs/`: the package documents and the new check script, as written for 2.0.0.
- `tools/`:
  - `build_rc.py` (selection and copying);
  - `gen_meta.py` (`MANIFEST.csv`, `EXCLUDED.tsv`, `SHA256SUMS.txt`);
  - `scan_rc.py` (privacy, credential, licence and unrelated-content scan);
  - `tar_dupcheck.py` (duplicate-archive check);
  - `make_archive.sh`.
- `qualification/`: the log of the qualification run and the check outputs.
- `trial/`: the archive of the second trial build. It is superseded; see Section 6.

The build copied files only. For each file, the SHA-256 of the copy was compared with that of its source at copy time.
Every 1.2.0 file was also checked against the 1.2.0 `SHA256SUMS.txt` (627 of 627). Nothing in the research repository
was moved, edited or deleted.

### Inventory by D17 item

| D17 item | Files | What |
|---|---|---|
| B1 Original analyses | 1057 | census, exact recomputation, ODE-level and units comparisons, BM2-A, BM2-B, BM3, including the 450 BM3 run logs missing from 1.2.0 |
| B2 Engines | 48 | v4.3, v4.4, v4.5; specification log (append-only extension); freeze records v1–v4.5; erratum; v4.5 build, tests, fixtures |
| B3 CA-1 | 88 | amendment, erratum, freeze; acceptance report with addenda (R1 failed); v4.5 and diagnostic runs; exact census v0.2; reduced-pool BM3 Part A; exploratory probes |
| B4 Semantic audit | 1788 | specifications, fixture qualification v1–v3, frozen protocol and supplements, owner decisions D1–D9, wrappers, acceptance, aggregation, drivers, operations, production archives and reports |
| B5 D10–D13, D1 | 23 | D10 packet, Layer 3 supplement, BIOMD 579 reconciliation, erratum E1; D11 and D12 records; D1 closure record; D16 clarification; D1 reproduction kit archive |
| B6 Manuscript | 105 | D16-A1 sources and compiled PDFs; ledgers, reports, diffs and verifiers of patches 11–13 and of D15, D16 and D16-A1; manuscript states before patches 11–13 |
| B7 Environment, provenance, documentation | 23, plus `EXCLUDED.tsv`, `MANIFEST.csv` and `SHA256SUMS.txt` | README, ENVIRONMENT, PROVENANCE, TRACEABILITY, KNOWN_LIMITATIONS, RELEASE_NOTES, CITATION, licences, requirements, the 1.2.0 metadata, the check scripts, the archive builder |

`MANIFEST.csv` gives every file's role, origin (1.2.0 or 2.0.0), D17 item and licence. `EXCLUDED.tsv` lists the 252
files that were left out from inside the folders drawn on, each with its SHA-256 and the reason.

## 3. Redistribution, privacy and unrelated content

- **Licences.**
  - Code: MIT.
  - Records: CC BY 4.0.
  - desr port: Apache 2.0, and its `diophantine.py` carries its own MIT notice.
  - SBML: CC0, confirmed against the BioModels terms of use, which dedicate the whole dataset to the public domain
    under CC0.
- **Not included: the Springer Nature template.** `sn-jnl.cls` and `sn-mathphys-num.bst` are left out: their header
  permits distribution only together with the LaTeX base system.
- **Withheld: three reviewer-authored D13 files.** These are the audit report, the checker and the row-level results.
  - The manuscript's Table S5 cites two of them by SHA-256.
  - `audit_numbers` needs the results file.
  - Adding them later changes no other file.
- **Manuscript files.** They are marked "no licence granted in this candidate". Before submission you need to decide
  whether a public release that contains the manuscript is acceptable: it is equivalent to a preprint, so check the
  target journal's policy.
- **Scan results.**
  - No credentials or keys were found.
  - Absolute paths occur in frozen records: the owner's macOS home folder in 26 files, the cloud workspace, and a TeX
    path. They were not edited, because the records are bound by hash.
  - Emails: yours (from the manuscript) and the two upstream authors' (from desr's own metadata).
- **Unrelated content.**
  - A git status snapshot in the D15 folder listed files of the closed acquisition programme, so it was excluded.
  - The remaining mentions are the repository name Anas-Enoch/acquisition-selector, in the 1.2.0 release notes and in
    the provenance notes, where version 1.0.0 lives.
  - "G1" and "Metabolite_…" hits are SBML symbol names in the audit records, not acquisition material.
- **Left out as duplicates.**
  - 39 transfer archives. `tar_dupcheck.py` confirmed that every member is byte-identical to the included file at its
    folder path. One further archive (`ops_d9_A1_prerun`) holds a superseded `clearance.py` and was kept.
  - The extracted D1 kit (171 files), whose archive is included.
  - The transfer splits of PDFs and of the D1 kit.

## 4. Reproduction test report

Run on 13 December 2026 at 21:49 UTC (log in `qualification/D17_QUALIFICATION_RUN.log`).
- Machine: Linux x86_64 cloud machine, 2 cores, Python 3.13.18.
- `venv/` was built from `requirements.txt`: numpy 2.4.4, scipy 1.17.1, sympy 1.14.0, mpmath 1.3.0,
  python-libsbml 5.21.2, python-flint 0.9.0.
- The archive was extracted into an empty folder.
- The run was `./reconstruct.sh`, then `--only audit_numbers --rev` with the withheld file, whose recorded SHA-256 was
  confirmed.

| Check | Outcome | Detail |
|---|---|---|
| package | PASS | 3134 of 3134 files; none unlisted |
| manifests | FAIL | 3476 OK; 16 earlier states of append-only specification logs; 2 composite Julia-set hashes recomputed; 63 path updated with the hashed bytes kept elsewhere; 1450 moved or inside an included archive; 157 deliberately excluded; **11 MISMATCH**; 0 absent |
| manuscript_hashes | PASS | 30 full and 2 abbreviated SHA-256 values: 30 resolve, 2 withheld, 0 unresolved |
| v120_records | PASS | SBML 1058 of 1058; census figures 62 of 62 lines; v4.4-derived records byte for byte; BM2-B totals identical (one known BIOMD 863 message); BM3 identical (B1 0, B2 124 of 149, B3 0) |
| census_text | FAIL | 29 facts, 25 found, 4 reworded |
| odelevel_text | PASS | 24 of 24 |
| bm3_text | PASS | 14 of 14 |
| patch13_text | FAIL | 97 of 99; 1 reworded phrase, 1 superseded abstract limit |
| audit_numbers | SKIPPED alone; PASS with the withheld file | 93 of 93 |

The text failures were adjudicated by hand against the D16-A1 sources:

| Failed item | Value | Where the value appears in D16-A1 |
|---|---|---|
| census_text: 600 (95.8%) | moved | Supplement S2, line 72 |
| census_text: 18 (2.9%) | moved | Supplement S2, line 72 |
| census_text: 10,568 pairs | moved | Supplement S3 table, line 100 |
| census_text: "exactly in 615" | reworded | Results 5.2: "agreed with g in 615 models" (D16 change) |
| patch13_text: 447 completed, 124 of 149, 97, 25 | reworded | Results 6.4, lines 299–302 |
| patch13_text: abstract length 252 > 242 | — | The limit was patch 13's; D16 asked for about 250 words |

**The 11 MISMATCH lines.**
- **Engine versions v2 to v4.2** (`lie/TORUS_FREEZE_v2…v4_2.sha256`): 7 lines. Those versions survive nowhere in the
  research repository or its archives. Version 1 survives and is listed as excluded.
- **ODE-level comparison** (`FREEZE_ITEM3_A1.txt`): 4 lines.
  - 3 are working versions of `ode_scaling.py` that are not preserved.
  - 1 is a state of `ODE_SCALING_SPEC_v0.1.md` that is not a prefix of the final text. The freeze record itself says
    "spec text corrected (partial v0.2 summary had been read)".

Every other older specification state hashed in a freeze record was verified as a line-ending prefix of the current
file. That shows `TORUS_SPEC.md`, `BM2B_SPEC.md` and, apart from that one state, `ODE_SCALING_SPEC_v0.1.md` grew
append-only.

**What this test does not show.**
- It re-executed nothing, so it does not show that the engines, the exact recomputations, the simulators or the
  identifiability tool would reproduce their records.
- The checkers that compare numbers with the text were written by the same AI-assisted process as the records.
- The only independent check in the history is the reviewer's D13 static audit, and its files are withheld.

## 5. Findings that need an owner decision (not acted on)

1. **Simulator-version sentence (Sect. 4.9).**
   - The statement "the production records … do not record the simulator versions" is contradicted by
     `RUN/environment.json` in every production archive: roadrunner 2.12.0 and COPASI 4.49.313, as reported at launch.
   - The D16 ledger entry S07 cited the wrapper and test environments and the `components` hashes in `B.jsonl`, but not
     this file.
   - The manuscript is frozen; this needs a separate correction decision.
2. **Withheld reviewer files.** Get the reviewer's permission to redistribute the three D13 files, or keep them
   withheld and change the Data availability wording (Section 7 below).
3. **Manuscript licence and public release.** Decide whether the public package should contain the manuscript sources
   and PDFs before journal submission. The alternative is to release the package without `torus_paper/torus_*.tex` and
   the compiled PDFs: the record-level checks that read the text would then need the sources supplied separately.
4. **Supplement captions.** Table S3 ("not yet part of a published reproduction package") and the S8 lead-in say the
   same as the Data availability statement. A declarations-only patch would leave them inconsistent, so the patch
   scope should include them.

## 6. Process notes

- **Two earlier trial builds.**
  - The first trial run found the manifest crawler too narrow. It did not look inside the SBML archive, did not resolve
    paths relative to parent folders, and treated append-only specifications and composite Julia-set hashes as
    mismatches. It reported 950 ABSENT and 24 MISMATCH.
  - The crawler was corrected before the final run: archive members indexed, parent-folder lookup, prefix and
    composite verification, and use of the exclusion register when the path holds a later version.
  - The manuscript states before patches 11 to 13 were added. The 1.2.0 archive and engine v1 were registered as
    excluded.
  - The rule that MISMATCH and ABSENT fail was not changed. The 11 remaining failures are reported, not reclassified.
- **`trial/` holds the second trial's archive.** It is superseded by `staging/`. It remains only because files on this
  computer cannot be deleted from here.
- **Fact corrections in the documents.** These were made before the final build:
  - two rows of `TRACEABILITY.md` were corrected against the manuscript text: the exact-recomputation claim (Sect. 2.3)
    and the units-comparison claim (Sect. 5.3);
  - `README.md` was corrected on which manuscript backups the package holds.
- **The final archive.** The two document-only rebuilds produced the final archive. The full check run was repeated on
  that archive (Section 4), with the same outcome as before.

## 7. Proposed release version, location and declaration text

See `D17_DECLARATIONS_AND_RELEASE_PROPOSAL.md` in this folder.

## 8. State after D17

Checked at 21:46 UTC; the details are in `qualification/POST_D17_STATE_CHECK.txt`.

- **Manuscript.** The seven D16-A1 sources match `POST_D16A1_HASHES.sha256`, and `D16A1_MANIFEST.sha256` passes 12 of
  12. The two D16-A1 PDFs are preserved and match.
  - The D16-A1 `torus_main.bbl` listed there was not preserved when D16-A1 was compiled. This predates D17.
  - The bibliography in the PDFs is the authoritative one.
- **Production integrity manifest.** 21 loose files are OK. The 15 store entries exist only inside the production
  archives and the D1 kit, as before D17.
- **The 1.2.0 folder.** `torus/` passes its own `SHA256SUMS.txt`, 627 of 627.
- **Engines.** The hashes of v4.3, v4.4 and v4.5 are unchanged.
- **Git.**
  - HEAD is 5f0123b.
  - The same five pre-existing tracked changes are present.
  - All D17 material is under the untracked `torus_paper/`.
- **Not done.** No commit, push, release or submission was made.
- **Closed or failed items.** Production, NQ1 and D1 are closed; NQ2 is parked; R1 and B2 remain failed.
