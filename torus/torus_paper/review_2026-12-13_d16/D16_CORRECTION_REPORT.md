# TORUS manuscript, D16 bounded correction: report for independent review

13 December 2026. Written under owner decision D16. D15 is a completed revision round, not final acceptance.

**Scope and boundaries**
- Production remains closed. R1 and B2 remain failed. D1 remains closed. NQ1 is closed and NQ2 parked.
- No new scientific execution was run. The only computations were read-only recounts from frozen records (`verify_d16_numbers.py`) and LaTeX builds.
- No engine or harness was modified, and there was no rerun, benchmark, release, submission, commit or push.
- Work stops here.

**Location**
- This report and its evidence: `torus_paper/review_2026-12-13_d16/`.
- Revised sources: `torus_paper/*.tex` and `torus_references.bib`.
- The D10 clarification: `review_2026-12-11/semantic_verification/cohort_protocol/production/d16_2026-12-13/`.

## 1. Correction checklist

| Item | Requirement | Done | Where | Evidence |
|---|---|---|---|---|
| A | Accept Sections 4.9, 6.5 and S8, the K-IA(b) placement, the positioning and the baseline preservation | kept | — | — |
| A | Check each new reference's attributed statement against the original publication | done | Sect. 4.6; bib comments | `REFERENCE_CHECK_D16.md`: Hubert–Sedoglavic checked against the paper text (Sect. 4.1, Remarks 9–10). The wording was changed to match the paper, and the parts that are not theirs are marked standard. libRoadRunner and COPASI are cited only to identify the software; versions are not attributed to the papers. |
| B1 | Correct the abstract's survival wording; keep the counts | done | abstract | The D15 abstract did not contain "none survived" (see Sect. 2 of this report). It read "one survived for certain in 562 and 254 models respectively", which could be misread. It now reads "a parameter-acting direction survived for certain in 562 and 254 models respectively". The counts are unchanged. |
| B2 | Certificate conditions throughout | done | Sect. 3.2 (C1)–(C5), with each condition marked as established by the construction or assumed; referenced in the abstract, Sect. 1, the predictions of 4.7 and 4.8, 4.9, 5.3, 6.5, 7.1, 7.2 and the conclusion | protocol S6; A1 Sect. 3.5; A2 Sect. 3 (ledger S01). Movement: a nonzero weight establishes movement only where the parameter is nonzero. The BM2-B and BM3 prediction rules are frozen; they are kept and qualified by (C5). |
| B3 | Sect. 4.9: rational assignments; $L\subseteq\mathfrak h(C)\subseteq U$; when equality holds | done | Sect. 4.9 | "Exactly for explicit rational assignments" removed. $L$ is sufficient. $U$ uses the rational graph condition only when the joint domain is established, otherwise $U=\mathfrak g$. A witness caps the bound. Status is certified compatible, demonstrated reduction or unresolved. A cancelled factor, a non-rational assignment or an unestablished joint domain can leave a model unresolved. (ledger S02) |
| B4 | Observation-specific algebras, projections, denominators | done | Sect. 4.9; Table 6 caption and row labels; Table S4 caption | O-rel uses $\mathfrak g$; O-abs uses $\mathfrak g_O$, $L_O$ and $U_O$. $\pi$ projects onto all parameter coordinates, including assignment targets. Classes and the retained fraction are taken relative to $\dim\pi(\mathfrak g_O)$; P3 and P4 are defined per regime; counts are over P1 and P4. (ledger S03) |
| B5 | Remove Remark 3 (isotope tracers); check cross-references | done | Sect. 3.1 | No `\ref` or text pointed to it. Its only citation (`jazmin2013`) drops out of the bibliography. Remarks are numbered automatically. |
| B6 | Separate the high-precision exception audit from exact verification | done | abstract, Sect. 1, 4.5, 6.1 (text, Table 4 footnote), 6.3 H3, 7.3, 7.4 | BM2-A is described as 60-digit numerical evidence. Exactness of the four missed symmetries comes from the exact ODE-level comparison. "certified" was removed where it meant the 60-digit check. (ledger S08) |
| B7 | E3 provenance | done | Sect. 4.9, 6.5 | E1 and E2 compare with the October census record. E3 compares the exactly rebuilt lattice with the fingerprint from the 1 December exact comparison, and applies in 470 models. The limits of E3 are stated. (ledger S05) |
| B8 | D1 limitations; rows versus parameters; classifications preserved | done | Sect. 6.5, 7.3 | Each of the 346 rows is a distinct model–symbol pair; there are 236 distinct names. The D1 statement now says "346 rows" instead of "346 parameters". Limitations restored: two rows without a positive-base witness (BIOMD 51 `vPFK::nPFK`, BIOMD 246 `n_ex1`), 22 inconclusive kinetic-law checks, reader not replayed, libSBML preprocessing not reproduced, and the reviewer's parser not qualified. Classifications are unchanged. (ledger D16 entries; S11) |
| B9 | Simulator-version provenance; frozen Layer 1 decision rule | done | Sect. 4.9 | Versions are attributed to the qualification and test environments, and the text states that the production records carry hashes only. The rule is rewritten from the frozen harness (`sv_core.py`, `9fdf534f…`): one scale per quantity; agreement at $10^{-9}s$; a band to $10^{-6}s$ with 50-digit re-evaluation of TORUS's value; block verdicts FAIL, UNRESOLVED, PARTIAL and PASS as coded; at least eight finite configurations per simulator. The D15 text had left out UNRESOLVED for a disagreement with a single simulator. (ledger S06–S07) |
| B10 | Keep apart reconstructed input equality, numerical input fidelity and historical outcomes | done | Sect. 4.9 (Layer 3), 6.3, 6.4, 6.5, 7.3, abstract | Each input-fidelity paragraph now labels the three. Historical identifiability outcomes were not recomputed. (ledger S09) |
| B11 | Remove unsupported efficiency claims; separate diagonal-scaling completeness from identifiability completeness | done | Sect. 3.3, 7.2, 7.3, 7.5, 6.3 (H2) | Removed: "cheap", "more cheaply", "fast first stage" and "at low cost". The 1.3 s median run time is kept, with "no comparison is made". The ODE-level comparison is described as complete for diagonal scalings and not for identifiability. H2 is described as coverage of the tool's verdicts. |
| B12 | Append-only clarification of D10 on BIOMD 584/608 | done | `production/d16_2026-12-13/D10_CLARIFICATION_C1_BIOMD584_608.md` (`fb4bcd96…`) | D10 and its manifest (8/8 OK) are unchanged. Row-4 classifications are unchanged. |
| C | Abstract of about 250 words with the essential qualifiers; D15 abstract kept | done | abstract (252 words by a whitespace count of the source) | Keeps the relaxed-contract label, the K-IA(a) counts with "inside TORUS's algebra, without independent validation", the B2 failure, and the certificate qualifier. Dropped for length: the BM2-A sentence and the B1 sentence (both stay in the results). The D15 abstract is in `d15_sources/torus_main.tex`. |
| D | Check the revised mathematics against the frozen protocol and amendments | done | — | ledger S01–S07; protocol v0.2 (`bdb18bd4…`), A1 (`eaf18f21…`), A2 (`67570ed8…`); frozen harness code |
| D | Review every affected occurrence of the seven terms | done | — | `TERM_REVIEW_D16.csv`: 387 rows (one per line and term), 421 occurrences, each read. 140 occurrences are on lines revised or new in D16; the rest were reviewed and left unchanged. The "Independent validation" section title was renamed (Sect. 2, decision 3). |
| D | Preserve frozen numbers; report new discrepancies | done | — | `verify_d16_numbers.py`: 93 checks, 0 mismatches. A comparison of the numbers in the D15 and D16 sources shows numbers removed only from the abstract (12, 447, 441). |
| E | PDFs, D15-to-D16 diff, ledger, checklist, hashes, compile status, disagreements; D15 preserved | done | this folder | Sect. 3–5 below |

## 2. Remaining disagreements with the reviewer, and decisions to flag

1. **B1 wording.** The phrase "none survived for certain" does not occur in the D15 sources or the D15 PDF; both were searched. The D15 text was "one survived for certain …". I treated the item as a request to remove an ambiguity, and the counts stand. If the reviewer saw "none" in a different file, that file is not one of the D15 deliverables.
2. **Frozen label kept in Table 4.** The BM2-A label "Exact missed symmetry" is a frozen protocol label, so I kept it. A footnote says it was assigned from a 60-digit residual and that exactness came later from the ODE-level comparison. The reviewer may prefer to rename the label. That would change a frozen term, so I left the decision to the owner.
3. **Section title.** "Independent validation" (Sect. 6) is renamed "Exception audit and comparisons", because BM2-A is not independent. D16 did not ask for this.
4. **Certificate conditions.** The conditions are stated once (Sect. 3.2) and referenced elsewhere. They are not repeated beside every census count. The census tables count weight support ($d_\pi(S)>0$), as frozen, and their captions are unchanged.
5. **Simulator versions.** Provenance is qualified but cannot be improved without new execution: the production records do not contain the versions.
6. **Hubert–Sedoglavic.** Two things in the D15 text had to be removed:
   - "a poor choice can only add spurious solutions": the paper says spurious symmetries can arise, not that they are the only possible error;
   - "random": the paper says "generic".
   The modular-arithmetic part is ours and is now marked as standard.
7. **Rows versus parameters.** "Distinct parameters" is ambiguous. The 346 rows are 346 distinct model–symbol pairs, and some local parameters in different models share names (236 distinct names). The text reports both and claims no number of "distinct parameters".
8. **Location of the D10 clarification.** It is placed in a new `production/d16_2026-12-13/` folder beside the D10–D13 records, following their precedent. No existing file there was touched.

## 3. Compilation status

The build used pdfLaTeX and BibTeX with the sn-jnl class.

| | D15 | D16 |
|---|---|---|
| Main text pages | 41 | 43 |
| Supplement pages | 6 | 6 |
| Undefined references or citations | none | none |
| Overfull boxes | none | none |
| Bibliography entries | 40 | 39 (`jazmin2013` removed with Remark 3) |

The warnings are of the same kinds as D15: font-shape substitutions, one float-specifier change, breakurl under pdfLaTeX, and nine hyperref bookmark-level notes. The supplement has no warnings.

## 4. Frozen artifacts and preserved material: unchanged

Checked on the Mac after all D16 files were written.

**Production records**
- Production integrity manifest:
  - 21 files directly: OK.
  - 14 store files via the final archive: OK.
  - `B_PROD.json` via its pinned copy: OK.
- Other manifests:
  - D10: 8/8 OK.
  - D11: 8/8 OK.
  - D12: 1/1 OK.
  - D12-A1: 1/1 OK.
  - D13: 4/4 OK.
  - D1 reproduction kit: OK.

**Earlier rounds**
- D15 review folder manifest: 11/11 OK.
- D15 baseline PDFs: 3/3 OK.
- Pre-edit baseline copies: 8/8 OK.
- D15 sources preserved in `d15_sources/`: 7/7 match the D15 post-edit hashes.
- The D15 compiled PDFs remain in `review_2026-12-13_d15/revised_compiled/`.

**Git:** HEAD is 5f0123b, with the same five pre-existing tracked changes. `torus_paper/` is untracked and nothing was committed.

## 5. Hashes

`PRE_D16_HASHES.sha256` (the D15 sources) and `POST_D16_HASHES.sha256` (the D16 sources, `.bbl` and PDFs). Applying `D15_TO_D16_DIFF.patch` to `d15_sources/` reproduces the D16 sources exactly; this was checked for all seven files.

| File | D15 | D16 |
|---|---|---|
| torus_main.tex | `a6aeea60…` | `e054561c…` |
| torus_intro.tex | `3b51b761…` | `62c2e842…` |
| torus_methods.tex | `f357c9c9…` | `c26dcb7c…` |
| torus_results.tex | `7853ffa3…` | `9dedab3a…` |
| torus_discussion.tex | `9c2a3be4…` | `34926d8a…` |
| torus_supplement.tex | `89f32b6e…` | `b8e95ce4…` |
| torus_references.bib | `97479cb9…` | `3ca49da3…` |
| main PDF | `abfa7c03…` | `d8ea1a9d…` |
| supplement PDF | `63e371f2…` | `85d65ad0…` |

## 6. Open, unchanged

- The L3-F explanation remains unconfirmed.
- BIOMD 966 and 183 remain unresolved.
- 22 kinetic-law checks are inconclusive, and two rows lack a positive-base witness.
- L1-H was never formed for any model.
- The initial-assignment endpoint has no independent comparator.
- Whether BIOMD 584/608's rule-target disagreement affects any census quantity is not established.
- Final acceptance, journal choice and submission are the owner's.
