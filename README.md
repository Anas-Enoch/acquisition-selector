# TORUS: reaction-wise scaling symmetries and measurement selection in SBML models

**Reproduction package** for A. Enoch, "TORUS: reaction-wise scaling symmetries and measurement selection in SBML
models" (manuscript, 2026).

Author: Anas Enoch, Mohammed VI University of Sciences and Health (UM6SS), Casablanca, Morocco.

The manuscript itself is not in this repository.

---

## What this branch holds

| Folder | What it is |
|---|---|
| [`torus/`](torus/) | **The reproduction package the paper cites, version 2.0.0.** Code, frozen specifications, per-model records and the checks that trace each reported number to its source. Start with [`torus/README.md`](torus/README.md). |
| [`torus_addendum_2026-12-14/`](torus_addendum_2026-12-14/) | **Records added after the release, three lost code states rebuilt byte for byte, and a dated erratum** to the package's text. Start with [`torus_addendum_2026-12-14/README.md`](torus_addendum_2026-12-14/README.md). |

The package is frozen: nothing in `torus/` changes after release, so the SHA-256 printed in the paper keeps
identifying it. Corrections and later records go beside it, in the addendum.

This branch holds only TORUS; the paper cites it. The repository's `main` branch holds the package of a different
paper. The `.gitattributes` file stops Git from converting line endings, so every file keeps the bytes that its hash
records.

---

## 1. Check that you have the version the paper cites

```
git clone --branch torus https://github.com/Anas-Enoch/acquisition-selector.git
cd acquisition-selector
sha256sum torus/SHA256SUMS.txt                  # macOS: shasum -a 256 torus/SHA256SUMS.txt
```

The hash must be:

```
722ccc9ef527826ba9070a6d78eb41eeeb268712e8f06148ab2da737f321f703
```

## 2. Run the checks

You need Python 3.11 or later, and an internet connection for the first run. That run downloads about 45 MB of pinned
packages.

```
cd torus
sha256sum -c SHA256SUMS.txt                     # macOS: shasum -a 256 -c SHA256SUMS.txt
./reconstruct.sh
```

`reconstruct.sh` prints nine lines, one per check. Without the manuscript sources, expect three outcomes:

| Outcome | Checks | Why |
|---|---|---|
| **PASS** | 2 | `package`: all 3,066 files match their hashes. `v120_records`: the record-level checks of version 1.2.0 (SBML checksums, census figures, v4.4-derived records, BM2-B and BM3 endpoints). |
| **FAIL** | 1 | `manifests`: 11 freeze-record lines name code and specification states that were not kept. The failure is expected and documented. No result reported in the paper depends on these states. Three of the 11 have since been rebuilt byte for byte; see the addendum. |
| **SKIPPED** | 6 | Five checks read the manuscript text, which is not distributed. One needs the D13 reviewer's results file, which is withheld. |

[`torus/README.md`](torus/README.md) Section 8 lists every outcome when the package was built. It also gives the
author's run with the manuscript sources and the reviewer's file.

## 3. What the checks can and cannot show

| Kind | What it means | Done for 2.0.0? |
|---|---|---|
| **Record reconstruction** | The paper's numbers are recomputed from the frozen per-model records, and the records are checked against the hashes frozen when they were made. | Yes |
| **Re-execution** | The computations are run again from the SBML files, and the new records are compared with the frozen ones. | No. The original analyses were last re-executed in full on version 1.1.0 (1 December 2026), and with the default checks on 1.2.0 (2 and 11 December). The material new in 2.0.0 has never been re-executed from the package. |
| **Historical results that cannot be reproduced** | Results whose conditions cannot be recovered, or whose evidence is missing. | Listed in [`torus/KNOWN_LIMITATIONS.md`](torus/KNOWN_LIMITATIONS.md) |

**Record reconstruction is not validation.** It shows that the paper's numbers follow from the records and that the
records are intact. It does not show that the records are correct, or that running the computations again would
give them.

## 4. Failures and gaps to know before relying on a number

- **Two pre-specified criteria failed, and are reported as failures.**
  - Acceptance check R1 of the corrective amendment CA-1 failed: BIOMD 579 timed out.
  - The primary endpoint B2 of the structural benchmark BM3 failed: it held in 124 of 149 models.
- **11 code and specification states were not kept.** They are engine versions v2 to v4.2, three working versions of
  `ode_scaling.py`, and one state of its specification. A search of the author's Mac on 14 December 2026 did not find
  them ([`torus_addendum_2026-12-14/SEARCH_RECORD.md`](torus_addendum_2026-12-14/SEARCH_RECORD.md)).
  - **Three have since been rebuilt byte for byte:** engines v4.1 and v4.2, and `ode_scaling.py` v0.3. Each is
    derived from a later packaged version, and each one's SHA-256 equals its freeze-record hash
    ([recovery record](torus_addendum_2026-12-14/files/torus_paper/review_2026-12-14_addendum/recovered/RECOVERY_RECORD.md)).
  - **Eight remain lost:** engine versions v2, v3, v3.1, v3.2 and v4, the two v0.2 states of `ode_scaling.py`, and
    the specification state.
  - **No result reported in the paper depends on them.** They are working versions that later versions replaced.
    The engine and `ode_scaling.py` results in the paper come from engine versions 4.3, 4.4 and 4.5 and
    `ode_scaling.py` v0.3.1, all in the package. The one earlier-engine result it quotes, the run on the public
    mirror, is from engine v4.2, rebuilt above.
- **BM2-B amendment 3 has no surviving specification or freeze record.** See erratum E1.4.
- **No third party has executed this package.** The only independent check in its history is the D13 reviewer's static
  audit of the D1 manifest rows.

The full list is in [`torus/KNOWN_LIMITATIONS.md`](torus/KNOWN_LIMITATIONS.md) and in the
[erratum](torus_addendum_2026-12-14/README.md#1-erratum-e1-to-package-200).

## 5. Corrections to the package's text

[Erratum E1](torus_addendum_2026-12-14/README.md#1-erratum-e1-to-package-200), dated 14 December 2026, corrects five
statements of the package. Read it alongside `torus/README.md`:
1. **E1.1:** which version the original analyses were re-executed on.
2. **E1.2:** that 162 files were neither included nor listed as excluded.
3. **E1.3:** what "preserved nowhere" rests on.
4. **E1.4:** the final BM2-B status and amendment 3.
5. **E1.5:** a wrong invariant in the BM2-A report.

## 6. What is not included

- **The manuscript.** It is not distributed before journal submission.
- **The three files of the independent D13 audit**: its report, checker and row-level results. They were written by the
  reviewer, and no permission to redistribute them has been established. The paper identifies the checker and the
  results by SHA-256 (Table S5). They are available from the author (anas_nour@um5.ac.ma) on request, with the
  reviewer's agreement.
- **Everything else left out**, each file with its reason, is listed in
  [`torus/EXCLUDED.tsv`](torus/EXCLUDED.tsv) and
  [`torus_addendum_2026-12-14/NOT_INCLUDED.tsv`](torus_addendum_2026-12-14/NOT_INCLUDED.tsv).

## 7. Licences, citation, AI assistance

- **Licences.**
  - Code: MIT ([`torus/LICENSE_MIT.txt`](torus/LICENSE_MIT.txt)).
  - Specifications, records, reports and text: CC BY 4.0 ([`torus/LICENSE_CC_BY_4.0.txt`](torus/LICENSE_CC_BY_4.0.txt)).
  - SBML files: redistributed unmodified from BioModels, which releases its models under CC0.
  - The Python 3 port of desr: Apache 2.0, with `diophantine.py` under MIT (see `torus/README.md` Section 9).
- **Citation.** [`torus/CITATION.cff`](torus/CITATION.cff).
- **AI assistance.** Most of the code, records and checks were written with the assistance of an AI model (Claude,
  Anthropic) and reviewed by the author. Agreement between such checks is not independent verification.
