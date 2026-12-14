# TORUS records addendum, 14 December 2026

This folder adds records to the TORUS reproduction package without changing it.

Package 2.0.0 in [`../torus/`](../torus/) is unchanged. Its `SHA256SUMS.txt` still has the SHA-256
`722ccc9ef527826ba9070a6d78eb41eeeb268712e8f06148ab2da737f321f703`, the value printed in the manuscript. The addendum
has its own [`SHA256SUMS.txt`](SHA256SUMS.txt).

**Why it exists.** On 14 December 2026 package 2.0.0 was compared, file by file and by SHA-256, with the author's
research repository. The comparison found three things:
- records the paper relies on that the package did not include;
- files that the package neither included nor listed as excluded;
- five statements in the package's own text that need correcting.

Any edit inside `torus/` would change the hash that the manuscript cites. So the records are added here and the
corrections are made here, as a dated erratum, beside the frozen package.

---

## Contents

1. [Erratum E1 to package 2.0.0](#1-erratum-e1-to-package-200)
2. [What is added](#2-what-is-added)
3. [What is still missing](#3-what-is-still-missing)
4. [What is still not included, and why](#4-what-is-still-not-included-and-why)
5. [How to check this folder](#5-how-to-check-this-folder)
6. [How it was made; licences; privacy](#6-how-it-was-made-licences-privacy)

---

## 1. Erratum E1 to package 2.0.0

Dated 14 December 2026. Each item gives the text of package 2.0.0 that it corrects, and the correction.

**E1.1 Which package version the original analyses were re-executed on.**
- *Corrected text:* `torus/README.md` Section 2 says the re-execution checks of the original analyses "were last run
  on Linux on 1, 2 and 11 December 2026, on version 1.2.0". `torus/KNOWN_LIMITATIONS.md` Section 5 says the same.
- *Correction:* the full re-execution checks (`./reproduce.sh --full`) ran on 1 December 2026 on version 1.1.0, not
  1.2.0. They are the census rerun with engine v4.3, the v4.4 guard scan and the desr cross-check. Version 1.2.0 was
  checked twice:
  - on 2 December, with every default check and the BM3 Part A recomputation;
  - on 11 December, with every default check.

  This is what `torus/docs/v1.2.0/README.md`, Section 5, records. The record of a default run of version 1.1.0 on
  2 December is added here: [`files/TORUS_REPRO_RUN_2026-12-02.md`](files/TORUS_REPRO_RUN_2026-12-02.md).

**E1.2 Whether `EXCLUDED.tsv` lists every left-out file.**
- *Corrected text:* `torus/README.md` Section 7 and the header of `torus/EXCLUDED.tsv` say that it lists every
  left-out file from the folders the package draws on.
- *Correction:* 162 files in those folders were neither in the package nor listed:
  - 97 are not copies of packaged files. 25 of them are added here; the other 72 are listed in
    [`NOT_INCLUDED.tsv`](NOT_INCLUDED.tsv) with the reason.
  - 48 are copies of packaged files.
  - 17 are system or cache files.

**E1.3 Whether the lost code "exists anywhere".**
- *Corrected text:* `torus/README.md` Sections 1, 6 and 8 say that the superseded code "no longer exists anywhere",
  "no longer exist", and is "preserved nowhere".
- *Correction:* read "was not found in the places searched on 14 December 2026". Those places are listed in
  [`SEARCH_RECORD.md`](SEARCH_RECORD.md). The Trash, backups and other machines were not searched.
  `torus/KNOWN_LIMITATIONS.md` Section 4, "not kept anywhere in the research repository", stands as written.
- Three of the 11 states have since been rebuilt byte for byte, and eight remain lost (Section 2, group D).

**E1.4 The BM2-B status, and amendment 3.**
- *Corrected text:* `torus/lie/bm2/BM2B_STATUS.md` is the state of 13 October 2026, which has amendments 1 and 2 only.
- *Correction:* the final status of 14 October 2026 (closed; amendments 1–3) is added here as
  [`files/BM2B_STATUS.md`](files/BM2B_STATUS.md).
- Amendment 3 has no surviving specification text or freeze record:
  - `lie/bm2/BM2B_SPEC.md` and the BM2-B freeze records stop at amendment 2;
  - the terminal record that the final status cites, `sijl_user_local863/terminal_2026-10-13.txt`, was not found.
- The logs and inputs of the local check of BIOMD 863 are packaged, at `torus/bm2b_sijl/local863/`.
- The manuscript states that this check (amendment 3(b)) was "specified and frozen before running". That statement
  therefore rests on the final status note alone, which says it was frozen and that the file checksums were verified.

**E1.5 The BIOMD 863 invariant in the BM2-A report.**
- *Corrected text:* in `torus/lie/bm2/BM2A_REPORT.md`, the BIOMD 863 row reads "U·alpha² invariant".
- *Correction:* read "alpha·U² invariant". Under U ↦ λU and alpha ↦ λ⁻²·alpha, the product alpha·U² is unchanged,
  while U·alpha² scales by λ⁻³.
- The report of 14 October 2026 has the correct invariant and is added here as
  [`files/torus_bm2a_report.md`](files/torus_bm2a_report.md). The manuscript's Results state the correct form,
  αU².

---

## 2. What is added

57 files, 7.3 MB, under [`files/`](files/). Each keeps the path it has in the research repository.
[`MANIFEST.csv`](MANIFEST.csv) gives, for each file, its size, its SHA-256, its group and a one-line description.

**Group D: lost code rebuilt byte for byte (5 files).** Three of the 11 lost states, each rebuilt and identical to
the frozen original:
- engine v4.2 (`8032cd1b…`);
- engine v4.1 (`420fd40b…`);
- `ode_scaling.py` v0.3 (`516bc505…`).

Each was derived from a later version in the package by reversing only the changes that version's own notes
document. Each was accepted only because its SHA-256 equals the hash in the freeze record; equal SHA-256 means
identical bytes. The saved run summaries of engines v4.1 and v4.2 record the same hashes as the code that produced
them. The group also holds:
- the script that rebuilds the three files and checks their hashes;
- a record of the method, and of the eight states that could not be rebuilt.

All five files are in
[`files/torus_paper/review_2026-12-14_addendum/recovered/`](files/torus_paper/review_2026-12-14_addendum/recovered/);
start with its [`RECOVERY_RECORD.md`](files/torus_paper/review_2026-12-14_addendum/recovered/RECOVERY_RECORD.md).

**Group A: evidence the paper relies on (25 files, 6.9 MB).**
- **BM2-B and BM2-A.** The final BM2-B status of 14 October and the corrected BM2-A report (E1.4 and E1.5).
- **Re-execution record.** [`files/TORUS_REPRO_RUN_2026-12-02.md`](files/TORUS_REPRO_RUN_2026-12-02.md), the default
  re-execution of version 1.1.0 on 2 December 2026: 8 of 8 checks passed (E1.1).
- **The specification as frozen with engine v4.3**, the engine of the census of record:
  `files/torus_paper/review_2026-11-30/pre_v44_20261130T012400Z/TORUS_SPEC.md`. Its hash is in
  `torus/lie/TORUS_FREEZE_v4_3.sha256`. The packaged `lie/TORUS_SPEC.md` is its append-only continuation.
- **Run outputs of the engine versions whose code was not kept.** With the packaged v4.3 records, they let a reader see
  what amendments v4.1 and v4.2 changed in the outputs:
  - engine v1 on BIOMD 1–100: `files/lie/runs/v1_biomd_1_100/`;
  - engine v4.1: `files/lie/runs/ebi_user_v41/` and `files/torus_out_ebi/`;
  - engine v4.2: `files/lie/runs/ebi_user_v42/`, `files/lie/runs/ebi_user_full_v42/`, `files/torus_out_ebi_v42/` and
    `files/torus_out_ebi_full_v42/`.
- **The census run of record (v4.3).** The JSON form of its results:
  `files/torus_out_ebi_full_v43/torus_results.json`. Its JSONL and summary were already in the package.
- **The selector theory notes** of 13 and 14 October 2026, which the Methods name as a source, and the early selector
  and verification code of 11 October.
- **October checks.** The census figures and the manuscript number check of 15 October 2026:
  `files/torus_paper/review_2026-10-15/`.

**Group B: how the package was built and checked (16 files).**
- **The build script of 2.0.0:** `files/torus_paper/review_2026-12-14_addendum/build_2.0.0/build_rc.py`. It existed
  only in a temporary working folder and was preserved on 14 December.
- **The release candidate's build script,** and the scripts used for both builds: `gen_meta.py` (writes
  `EXCLUDED.tsv`, `MANIFEST.csv` and `SHA256SUMS.txt`), `scan_rc.py` (privacy and licence scan), `make_archive.sh`
  (byte-reproducible archive) and `tar_dupcheck.py`. All are in `files/torus_paper/review_2026-12-13_d17/tools/`.
- **The qualification records of the release candidate:** its report, run log, privacy and licence scan, duplicate
  check and post-build state check.
- **The log of the 2.0.0 checks** reported in `torus/README.md` Section 8, with these outputs:
  - the reader run;
  - the author's run: its summary, the 93 audit-ledger totals, and where each SHA-256 value printed in the paper
    resolves.

**Group C: records of 29 and 30 November 2026 (11 files).**
- the enhancement record and its addendum A1;
- the BM2-C protocol draft (BM2-C was never run);
- the records of manuscript patches 5 and 6, and their hash records;
- two isomorphism-check scripts;
- the 628-model units comparison of the v4.3 run, superseded by the v4.4 version in the package.

---

## 3. What is still missing

- **Eight of the 11 lost code and specification states** named by the package's freeze records:
  - engine versions v2, v3, v3.1, v3.2 and v4;
  - the two v0.2 states of `ode_scaling.py`, before and after the A1 fix;
  - one state of `ODE_SCALING_SPEC_v0.1.md`.

  They were searched for by SHA-256 across 72,404 files and 369 archives on the author's Mac and not found
  ([`SEARCH_RECORD.md`](SEARCH_RECORD.md)). They could not be rebuilt byte for byte either (group D). The other
  three, engines v4.1 and v4.2 and `ode_scaling.py` v0.3, were rebuilt.
- **Any specification text, freeze record or terminal log of BM2-B amendment 3** (E1.4).
- **The package versions used by the October 2026 census run.** They were not recorded
  (`torus/KNOWN_LIMITATIONS.md` Section 4).

---

## 4. What is still not included, and why

[`NOT_INCLUDED.tsv`](NOT_INCLUDED.tsv) lists every TORUS file of the research repository that is none of these:
- in the package;
- listed in `torus/EXCLUDED.tsv`;
- added here.

Each row gives the file's SHA-256, size, path and reason. The reasons, in brief:
- **Copies.** Copies of files in the package, in `EXCLUDED.tsv` or in this addendum, and two folders of copies: the
  1.2.0 package folder and the 2.0.0 release-candidate staging folder.
- **The manuscript.** Manuscript text, backups and compiled drafts. The manuscript is not distributed before journal
  submission. This includes the author's phrase-level text-check outputs, which quote unpublished wording.
- **Drafts.** CA-1 drafts, superseded by the frozen CA-1 v1.0 in the package.
- **Separate research lines,** not part of the paper.
- **Working notes and handoff material.**
- **Archives,** each with a count of its members that are already in the package or here.
- **System and cache files.**

---

## 5. How to check this folder

```
cd torus_addendum_2026-12-14
sha256sum -c SHA256SUMS.txt          # macOS: shasum -a 256 -c SHA256SUMS.txt
```

[`MANIFEST.csv`](MANIFEST.csv) maps each added file to its path in the research repository. Every added file was
compared by SHA-256 with its source when this folder was built.

---

## 6. How it was made; licences; privacy

- **How it was made.** [`make_addendum.py`](make_addendum.py) built this folder on 14 December 2026, in the virtual
  machine of the Claude desktop app on the author's Mac:
  - `collect` copies the files and writes `MANIFEST.csv` and `NOT_INCLUDED.tsv`. It reads the published 2.0.0 archive
    to decide what the package already holds, and refuses to run on any other archive.
  - `finalize` writes `SHA256SUMS.txt`.
- **Licences.** The same terms as the package:
  - code under the MIT licence ([`../torus/LICENSE_MIT.txt`](../torus/LICENSE_MIT.txt));
  - records, reports and text under CC BY 4.0 ([`../torus/LICENSE_CC_BY_4.0.txt`](../torus/LICENSE_CC_BY_4.0.txt)).
- **Privacy.** As in the package (`torus/KNOWN_LIMITATIONS.md` Section 6), some records contain absolute paths of the
  machines that produced them.
- **AI assistance.** The search, the comparison, the script and this text were produced with the assistance of an AI
  model (Claude, Anthropic) and reviewed by the author. Agreement between such checks is not independent verification.
