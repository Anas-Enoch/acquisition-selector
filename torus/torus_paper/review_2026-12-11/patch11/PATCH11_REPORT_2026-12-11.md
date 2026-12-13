# TORUS manuscript, patch 11: report

11 December 2026. Authorised by the owner at 20:01. No commit, no push, no package, no DOI.

Patch 11 applies CA-1 v1.0 section 4 (the 25-row audit), the three held items (H1a, H1b, H2) and the owner's
instructions of 20:01, from the post-patch-10 sources. It is one hash-gated script with 55 replacements in five files
and one new file. The bibliography is unchanged.

## Before the patch

| Check | Result |
| --- | --- |
| Six post-patch-10 hashes on the Mac | equal (main `c92214d2…`, intro `6e23cf8e…`, methods `8ab5f972…`, results `adf2357a…`, discussion `305a8449…`, bib `2c0a6485…`) |
| Anchors H1a, H1b (before, after), H2 (before, after) | each occurs exactly once |
| Git | HEAD `5f0123b`, nothing committed |

## After the patch

| File | SHA-256 |
| --- | --- |
| `torus_main.tex` | `7e38a379a0557ab6972d8361036b5bedc62503974a812e70cca2c80e5ab23941` |
| `torus_intro.tex` | `d867c5fe601504302a5b3b17b642222972c6c790faa4e4380950dc2ba90f0418` |
| `torus_methods.tex` | `3518e3bbe40a704a85c95d07bcfc49a41ab5c6864666e2ae32ac18ddf4db6607` |
| `torus_results.tex` | `35dbafa31f443adf5a6d9688cb47580f24f86143161e78ee43cfc94f5e53a4b7` |
| `torus_discussion.tex` | `f82d5cc11ed14dcfd75c9132b77bbad0442e1702f1f7a33dd4b3389180c8da07` |
| `torus_supplement.tex` (new) | `f759c1ff5676427497f6ffbac51d31736d4457ac9c47fc11e333ce64fbfb48f4` |
| `torus_references.bib` | unchanged |

Compilation (pdflatex through latexmk, class files as in `torus_paper/`): main text 32 pages, supplement 5 pages, no
undefined reference, no overfull box. The compile was made in the cloud workspace from sources whose hashes equal the
ones above. The abstract has 241 words by the counter that gives 242 for the previous abstract.

Number trace: `check_patch11_numbers.py`, 81 checks (68 facts recomputed from the records and searched as phrases in
the patched TeX, 12 phrases that must be absent, the abstract length). All pass. Three negative tests of the script
(a wrong expected value, a wrong phrase, a reinstated 96% clause) each fail as they should.

## Audit rows and where each was applied

| Row | Applied in (tags of `apply_fixes_11.py`) |
| --- | --- |
| 1 abstract 96% | ABSTRACT: clause deleted, nothing substituted; 88.5 occurs nowhere |
| 2 abstract BM3 | ABSTRACT: new sentence (447 completed, no contradiction, 124 of 149, 97 more in the other 25) |
| 3 four models | ABSTRACT, INTRO-C1, D-PRIOR-ODE: attributed to the time-course comparison; steady comparator named |
| 4 Sect. 3.1, Table 1 | M-FUNC, M-TAB1-CAP, M-TAB1-FN: nonzero-observable condition, defined ratio, formal and observational constraint, "known nonzero initial state" |
| 5 Remarks 2 and 3 | M-FLUX, M-TRACER |
| 6 Table 3 rows 1–2 | R-TABLE (caption, "≥ 608", footnote 1), R-PREV, R-STEADY, M-RESID |
| 7 Table 3 row 3 | R-TABLE ("≥ 323 of 625", footnote 2), R-STEADY; dynamic 264 unchanged |
| 8 Table 3 rows 4–5 | R-TABLE (steady entries moved), R-STEADY, Supplementary Table S1 |
| 9 the 264 identity | R-STEADY: kept for the original formal pool only |
| 10 synergy | R-SEL2, D-SYNERGY, Supplementary Table S2 (98 of 525; 9693 pairs) |
| 11 stalls, brute force | R-SEL2, D-SYNERGY, Supplementary Table S2 (127 of 620; 2 of 298) |
| 12 concentration-pool figures | R-SEL1, R-SEL2: kept, formal label, maximum-rank check separated from myopic selection |
| 13 BM3 | M-STATUS-BM3, M-BM3-FORMAL, M-BM3-POSTHOC, R-BM3, R-BM3-POSTHOC |
| 14 Discussion, Conclusion | D-THIRD, D-CONCL |
| 15 equation-wise comparator | M-EQWISE, M-ODE, R-ODE1, R-ODE2 (the owner's sentence, verbatim), D-INCOMPLETE, Supplement S6 |
| 16 time-dependent models, existence | R-COST |
| 17 validation scope | D-VALSCOPE |
| 18 units | R-UNITS, D-UNITS |
| 19 median concentration count | R-TABLE, R-STEADY, Supplementary Table S1 |
| 20 BIOMD 1–100 | D-STATUS; Supplementary Table S1 (72, 72, 67) |
| 21 provenance | M-HDR, R-HDR, M-STATUS-CENSUS, M-STATUS-BM3, M-COHORT-FIG, M-COHORT-V45, R-OPEN, D-STATUS2 |
| 22 pools | M-SCEN, R-TABLE caption, D-MEASMODEL |
| 23 title, greedy scope | TITLE (O5), ABSTRACT, INTRO-C2, M-MATROID-SEC, M-MATROID-RESTR, M-PARAM, D-PRIOR-MATROID, D-PRIOR-GREEDY, D-CONCL |
| 24 declarations | DATA, CODE, SUPPINFO; Supplementary Table S3 |
| 25 platform, run time | R-COST, R-PLATFORM, D-PRIOR-ODE |

CA-1 erratum E1 was followed: rows 6, 7, 8, 19 and 22 were applied to Table 3 (`tab:ladder`).

Held items: H1a and H1b in Remark 1, H2 in the Discussion, each verbatim.

Instructions of 20:01: the 626-model original census is stated as the census of record (Sect. 4.2); every
original-versus-reduced comparison uses the same 625 models (264 → 323; 599 → 553), labelled formal; BIOMD 579 is
explained in Sect. 4.2, Sect. 5.5 and Supplement S4; exact census v0.2 is described as verifying the reduced-pool rank
and floor conditional on the shared model translation and weight construction; the frozen BM3 result and the post hoc
recomputation are separate paragraphs; the acceptance record is given as R1 failed, R2–R4 passed.

## Judgement calls that are the owner's to accept or change

1. **O4 placement.** "Supplementary material" was read literally: a new file `torus_supplement.tex` with Tables S1–S3.
   The steady entries of the three lower rows of Table 3 now point to Table S1. The paired count 599 → 553 is in
   Table S1 only; the paired count 264 → 323 is in Table 3, Sect. 5.5 and Table S1.
2. **Abstract.** No recorded owner's sentence for the BM3 addition was found in the repository or in earlier
   conversations, so the wording is mine. To stay within 242 words the clause on the 22 misses (4 outside the algebra,
   18 non-scaling) was dropped, "We present TORUS, which" became "TORUS", and the first sentence was shortened. H1 and
   H2 are still side by side.
3. **A term and four sentences not dictated by a row.** "Equation-wise" is defined in Sect. 2.2 so that rows 15 and
   16 have a referent. Sect. 3.2 states the two steady-state qualifications of CA-1 section 0. Sect. 3.3 names a
   fourth restriction of Proposition 2 (formal rank). A new Limitations item "Corrective recomputation" states that
   the correction is post-probe, that R1 failed and that the omitted model is the extreme one for blocked reactions.
4. **Sect. 4.2 on the 792 gate diagnostics.** The text says they differed in 212 files without any change in a
   verdict, dimension or count, and that their cause was not established. No explanation is offered.
5. **Sect. 4.3 names the 11 rate-law-forced zero fluxes** (BIOMD 802, 863, 882, 914, 924) as known fluxes that the
   reduced pool retains, from CA-1 section 2 item 5.
6. **Table 3, first row label** lost "(no functional)" to remove an overfull box; the caption and Sect. 4.3 carry it.
7. **Code availability** keeps a bracketed placeholder and now says that version 1.2.0 predates CA-1 and that the
   version with the v4.5 material has not been built.
8. **Not added:** Tanburn et al. 2025; any figure from the 1800 s exploratory run other than the disclosed 97 of 167.

## What was not done

No reproduction package, no commit, no push. `torus_references.bib`, the engines, CA-1, the frozen BM3 files and all
records are untouched. The originals of the five TeX files are in `review_2026-12-11/pre_fix11_<UTC time>/`.

## Files (`torus_paper/review_2026-12-11/patch11/`)

`apply_fixes_11.py`, `torus_supplement.tex` (the copy the script installs), `check_patch11_numbers.py`,
`check_patch11_numbers_output.txt`, `patch11.diff`, `torus_full_2026-12-11_patch11.pdf`,
`torus_supplement_2026-12-11_patch11.pdf`, `HASHES_PATCH11.txt`, this report.
