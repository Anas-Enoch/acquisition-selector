# Changelog of the reproduction package

Package version 1.N.x goes with manuscript version 1.N. No frozen protocol, script, record or saved result has
changed since package version 1.12.0; each entry below says which files did change.

## 1.19.2 — 14 December 2026

- **New layout.** The repository root now holds only the entry point (`reproduce.py`), the README, the licences, the
  citation file and the two hash lists. Everything else moved, byte for byte, into three folders:
  - `study_files/`: the protocols, scripts, frozen records and saved results, at the relative paths the scripts
    expect and S1 Table gives;
  - `checks/`: the four scripts that check saved results (`paper_number_check_v0.1.py`, `h_result_check.py`,
    `reviewer_validity_checks_v0.1.py`, `nhanes_simple_rule_and_residual_checks_v0.1.py`) and the saved outputs of
    the two review checks;
  - `docs/`: `REPRODUCTION_GUIDE.md` and this changelog.
- **Added.** `study_files/README.md`, an index of the study files by study and paper section that marks the files S1
  Table lists. This changelog, whose entries for 1.14.0 to 1.19.1 were formerly at the top of `README.md`.
- **Updated for the new locations.** `reproduce.py` (script version 1.3.0; same checks, same outputs), `README.md`,
  `docs/REPRODUCTION_GUIDE.md`, `LICENSE.md`, `.gitignore`, `CITATION.cff`, `MANIFEST.csv` and `SHA256SUMS.txt`.
- Git records each of the 109 moves as a 100% rename. A clone of 1.19.1 is still available as tag `v1.19.1`.

## 1.19.1 — 10 December 2026

- Added `.gitattributes`, which stops Git from converting line endings. Before it, a clone made with
  `core.autocrlf=true`, the default of Git for Windows, rewrote 106 of the 116 hashed files on checkout and
  `reproduce.py verify` failed. If an older clone fails the hash check, clone the repository again.
- Updated `README.md`, the guide's header and closing note, `CITATION.cff` and the two hash lists.

## 1.19.0 — 10 December 2026

- Goes with manuscript version 1.19, which changes two phrases in the Discussion (Section 5) and nothing else: no
  number, table, citation or section number. The two phrases now say that G1's pick did not vary across refits
  *within either cycle*.
- `reproduce.py verify` gained one figure: the 2011–12 half of that statement (G1's five fold picks are identical in
  each of the five blocks). The 2013–14 half was already in the number check.
- Updated `README.md`, `REPRODUCTION_GUIDE.md`, `CITATION.cff` and the two hash lists.

## 1.18.0 — 10 December 2026

- **Added.** Two check scripts written after external review, with their saved outputs:
  `reviewer_validity_checks_v0.1.py` and `nhanes_simple_rule_and_residual_checks_v0.1.py`. They produce the post hoc
  figures added to the manuscript in versions 1.16 and 1.17 and recompute the power bound of §2.3.
  `reproduce.py verify` runs them.
- **Relabelled, not removed.** Manuscript versions 1.12 to 1.14 printed results recorded on an earlier 186-record
  archive of public study records. Version 1.15 removed them, because the pipeline that built the archive is not
  public and the results cannot be regenerated from public inputs. Their saved records stay in the package unchanged,
  and `reproduce.py` still checks them, marked "legacy".

## 1.14.0 — 9 December 2026

- Added `reproduce.py`, one command for the Level A checks and the Level B replays.
- The former README became `REPRODUCTION_GUIDE.md`; a new paper-facing `README.md` replaced it.
- Later the same day: the author's macOS arm64 replay was added to the verification record, and the author clarified
  the cross-platform wording.

## 1.12.0 to 1.12.3 — 19 November to 9 December 2026

- 1.12.0 (19 November): package assembled from public commit `ab90106` of
  [Anas-Enoch/Pathway_Identifiability](https://github.com/Anas-Enoch/Pathway_Identifiability); the build checks are
  in `REPRODUCTION_GUIDE.md` §18.
- 1.12.2 and 1.12.3 (9 December): README revisions, citation metadata (`CITATION.cff`) and one ignore rule. No study
  file changed.
