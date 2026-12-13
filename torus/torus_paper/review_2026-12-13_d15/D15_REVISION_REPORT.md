# TORUS manuscript revision under D15: revision evidence for independent review

13 December 2026. Written under the owner's D15 decision as adopted with the two D1 wording changes ("with your two changes?"). Scope: revision of the manuscript sources only. Production stays closed. No engine or harness was changed and nothing was rerun. No package was released and nothing was submitted, committed or pushed. NQ1 stays closed and NQ2 parked; R1 and B2 remain failed. This report is not manuscript acceptance. Work stops here for independent review.

Folder: `torus_paper/review_2026-12-13_d15/`.

| File | What it is |
|---|---|
| `pre_edit_baseline/` | byte-identical copies of the nine pre-edit files (made before any edit; `cmp` identical) |
| `PRE_EDIT_HASHES.sha256`, `PRE_EDIT_GIT_STATUS.txt` | pre-edit hashes; git HEAD 5f0123b, `torus_paper/` untracked |
| `baseline_compiled/` | the pre-edit sources compiled in a separate copy on 13 December (no compiled PDF of the 11 December sources existed; the newest earlier PDF, `review_2026-12-01/torus_full_2026-12-02_patch10.pdf`, predates them) |
| `revised_compiled/` | the revised main text and supplement, compiled |
| `D15_MANUSCRIPT_DIFF.patch` | complete unified diff, baseline to revised, of the seven changed sources (applying it to `pre_edit_baseline/` reproduces the revised files exactly) |
| `D15_MANUSCRIPT_WORD_DIFF.txt` | the same diff word by word, easier to read for prose |
| `CLAIM_EVIDENCE_LEDGER.md` | every added or relabelled number, traced to its record, denominator, contract and evidence level |
| `verify_d15_numbers.py` | read-only script that recomputes those numbers from the records (83 checks, 0 mismatches) |
| `POST_EDIT_HASHES.sha256` | hashes of the revised sources and PDFs |
| `D15_MANIFEST.sha256` | hashes of the files in this folder |

## 1. Ten-row claim-revision traceability (D11 packet Sect. 8, as qualified by D12, D13 and the D1 closure record)

| Row | Requirement | Where it is applied | Evidence (ledger ids) |
|---|---|---|---|
| 1 | Keep 582/626 and 264/626 with explicit modelling-contract labels | Abstract ("with initial assignments ignored"); Sect. 2.1 (relaxed contract stated); Sect. 5 opening sentence; Table 3 caption; Sect. 5.4; Sect. 7.1 opening; Conclusion; Table 6 row label; Supplement Sect. S1 (one sentence: every count except Sect. S8 is under the relaxed contract) | N01, N02 |
| 2 | Add K-IA(a) certain survival 562/626 and 254/626 | Abstract; Sect. 5.3 (562, 89.8%; 16 undecided; 3 eliminated); Sect. 5.4 (254, 40.6%; 7; 3); Sect. 6.5; Table 6; Sect. 7.1; Conclusion | N-a-*-P1-*, N-pct-* |
| 3 | Distinguish certain survival, full retention, elimination, undecided survival, undefined baseline and missing evidence | Sect. 4.9 (definitions); Table 6 rows (full retention separate, below a rule); Table S4; Sect. 6.5 (BIOMD 784) | N-a-*, N-b-*, F-784 |
| 4 | Report IA effects in P4; membership versus evaluability | Sect. 6.5 "Initial assignments" (P4: 50/16/3 of 69, full 37; 27/7/3 of 37, full 18; 784 and 608); Table 6 P4 columns and footnote; Table S4 caption; Sect. 4.9 (how a non-evaluable member is counted); Sect. 7.1 ("in the 69 models ... certain in only 50") | N-a-*-P4-*, F-784, F-608 |
| 5 | IA analysis is a modelling-contract robustness audit, not central mathematical novelty | Introduction, contribution 3 ("a robustness check ... not a methodological contribution"); Sect. 4.9 ("standard weighted-homogeneity and orbit arguments"); Conclusion, last sentence | text |
| 6 | Disclose the absence of independent L2-C validation and of L1-H verification for P4 | Abstract ("computed inside TORUS's algebra, without independent validation"); Sect. 4.9 ("no independent comparator", "checked only by their author"); Table 6 caption; Sect. 6.5 (L1-H partial in all 75; "neither an independent comparator nor a check of the underlying reading"); Sect. 7.3 bullet "Semantic fidelity and modelling contract" | N-L1H, T07 |
| 7 | Stratify the historical comparator results by input fidelity; keep the historical endpoints and the B2 failure | Sect. 6.3 and 6.4, new "Input fidelity (post hoc)" paragraphs (frozen results first, unchanged); Abstract (441 of 447; the 25 failing models all had equal inputs); Sect. 7.3 "Selection objective"; Conclusion (B2 failure stated) | N-BM2B, N-BM3, N-B2, F-716-717 |
| 8 | Use the revised D1 statement; keep the original manifest classifications | Sect. 6.5 "Modelling contract" (32 999 / 1475 / 346 kept as recorded; mechanisms 153/132/61; the reviewer's statement with the owner's two changes); Sect. 7.3 bullet | N-man, N-mech, N-rev, T08 |
| 9 | Report the 44 L3-F failures, the unconfirmed fixed-exponent explanation for 41 and unresolved BIOMD 966 | Sect. 6.5 "Comparator inputs"; Sect. 6.3 (BIOMD 98); Sect. 6.4 (42 analyses in 14 models); Sect. 4.9 (how L3-F differs from Layer 1); Sect. 7.3 "Validation scope" | N-L3F, N-L3F-41, T04, T05 |
| 10 | Item 3 stays an empirical diagonal-scaling completeness check credited to existing methods | Sect. 4.6: the exact comparator is Hubert and Labahn's (already credited) with desr as cross-check; new sentences credit the modular upper bound to Hubert and Sedoglavic 2006 and state that no new method is claimed | T09 |
| Attribution | Credit Anguelova; present H1 and H2 together | Anguelova credited in the abstract, introduction, methods and discussion (unchanged). Abstract now gives H1 and H2 with their denominator ("In 37 of 42 planned runs ... no prediction was contradicted, and TORUS recovered 98% ... and 69% ...; BIOMD 863 was inconclusive"); Sect. 6.3 says H1 and H2 were not re-verified by the audit | text |

Positioning (D15 D). The introduction states that the mathematical tools are standard and lists what is not claimed: a new elimination criterion, complete identifiability, first reaction-level method, faithful reading of every SBML model, correct or complete exponent fixing in general, optimal panels. Proposition 3 is labelled as rank-nullity used as a tool. The conclusion ends: "The contribution is computational and empirical: the mathematical tools are standard". Neither NQ1 nor NQ2 appears. No claim of independent L2-C validation or of methodological superiority was found or added.

## 2. Claims removed, weakened, retained and added

**Removed**
- Conclusion: "parameter-acting scaling symmetries are nearly universal under relative time-course data". Replaced by "in about nine of ten models", under the relaxed contract.
- Abstract: "In 37 completed runs" without the denominator. Replaced by "37 of 42 planned runs", with BIOMD 863 inconclusive.

**Weakened or scoped**
- Census headline figures (93%, 42%, 582, 264): now carry "initial assignments ignored" or "relaxed modelling contract" wherever they appear in the abstract, results, discussion, conclusion, Table 3 caption and the supplement.
- Abstract, exception audit: "An exact-arithmetic audit found no false symmetry" now reads "An exact-arithmetic audit of the 12 models in which a numerical check disagreed found no false symmetry in the equations TORUS analyses".
- Abstract and conclusion, certificates: "sufficient non-identifiability certificates" now reads "for the equations it reads from SBML".
- Abstract, panel benchmark: "447 completed analyses gave no contradiction" now adds "(441 on inputs a later audit found equal to TORUS's system)".
- Introduction: the non-claims sentence is extended (faithful reading of every SBML model; correct or complete exponent fixing; optimal panels), and a sentence says the tools are standard.
- Methods: Proposition 3 (the parameter-acting residual) is described as rank-nullity, used as a tool and not claimed as a new result. The ODE-level certified bound is credited to Hubert and Sedoglavic, and the comparison is stated to be no new method.

**Retained unchanged** (frozen endpoints): the census counts of Tables 2 to 5 (Table 3 caption relabelled only); BM2-A (12 models, no false symmetry, four models with symmetries outside the algebra); BM2-B H1 and H2 as recorded (37 of 42 runs completed, BIOMD 863 inconclusive); BM3 B1 (447 analyses, no contradiction) and the failed B2 (124 of 149; 97 instances in 25 models); the R1 failure of engine v4.5; all reduced-pool figures.

**Added** (all labelled post hoc; supplementary derivations labelled as such): Sect. 4.9 (audit design); Sect. 6.5 (audit results with Table 6); the input-fidelity paragraphs of Sect. 6.3 and 6.4; the "Semantic fidelity and modelling contract" bullet of Sect. 7.3; Supplement Sect. S8 (Table S4, K-IA(b); Table S5, 18 records with SHA-256 values); a data-availability sentence; three references (libRoadRunner 2.0, COPASI, Hubert and Sedoglavic 2006).

## 3. Corrections made while verifying numbers against records

The first revised draft contained these errors. Each was found by checking against the records in this session and corrected before delivery:
1. Sect. 6.4: "42 analyses in 13 models" changed to **14 models**. D3 has 14 BM3 models with L3-F failures, all among the 441 equal-input analyses; 13 is the count of models with the fixed-exponent explanation.
2. Sect. 6.3: BIOMD 98's L3-F failure was called "not explained". D2 places BIOMD 98 among the 41 failures with the unconfirmed fixed-exponent explanation, and the text now says so.
3. Sect. 4.9: L3-F was described as a comparison with TORUS's system. The frozen block definition is a comparison of the rebuilt comparator system with the two simulators, without TORUS. Corrected.
4. Sect. 4.9: the Layer 1 configurations were described as "unit values, model values and four wide random draws". The frozen generator draws four random configurations in each of three families. Corrected.
5. Sect. 4.1: the operational amendment was described as "to the launcher". Amendment A1 changes how the chunk launcher charges computing time. Corrected, keeping the recorded statement that it changed neither task order, task content nor results.
6. Abstract: "four models have symmetries outside the reaction-wise algebra" had lost its scope. Restored to "the time-course comparison found four models ...".
7. The bibliography comment on Hubert and Sedoglavic claimed a full-text reading. It now says the method is taken from the NQ1 record, which read the paper through an automatic summary. The DOI was checked against DataCite, and remark numbers are not cited.

## 4. Discrepancies between records (recorded, not resolved)

See the ledger, section "Recorded discrepancies". The substantive one: the D10 packet says the census figures of BIOMD 393, 584 and 608 describe an ODE that differs from SBML semantics. The Layer 1 records support this for 393 only. For 584 and 608 the rates and right-hand sides pass at every tested configuration, and only the rule targets fail. The manuscript says whether this affects their census figures is not established. The D10 packet is unchanged. The simulator versions in Sect. 4.9 come from qualification and test environment records, not from production records.

## 5. Compilation status and warnings

Compiled with pdfLaTeX and BibTeX, sn-jnl class, in a copy (TeX Live 2022 in the cloud workspace).

| Document | Baseline | Revised |
|---|---|---|
| Main text | 33 pages | 41 pages |
| Supplement | 5 pages | 6 pages |
| Undefined references or citations | none | none |
| Overfull boxes | none | none |

Warnings remaining in the revised main text:
- font-shape substitutions (14 lines and one size-substitution summary);
- one `h` float specifier changed to `ht` (baseline: two);
- breakurl under pdfLaTeX (1);
- hyperref bookmark-level differences (9; baseline: 7).

The supplement has no warnings. All of these warnings are of the kinds already present in the baseline. The extra bookmark warnings come from the new `\paragraph` headings.

The abstract is now 307 words (baseline 242), which may exceed a target journal's limit. It was not cut further because the added clauses carry the required contract and validation qualifiers.

## 6. Frozen production artifacts: unchanged

Checked on the Mac in this session with `shasum -a 256`:
- **Production integrity manifest (`5420cac4…`), 36 entries.**
  - 21 files in `production/`: OK.
  - 14 `store/` files: OK, checked by extracting them from `archive_final_after_aggregation_2026-12-13.tar.gz`. That archive's own hash is one of the 21.
  - `store/B_PROD.json`: absent from the archive. Its pinned value `11e9abfb…` equals both `driver_v1/preflight/B_PROD.json` and the D1 kit copy.
- **Other manifests:**
  - D10 manifest: 8/8 OK.
  - D11 manifest: 8/8 OK.
  - D12 manifest: 1/1 OK.
  - D12-A1 manifest: 1/1 OK.
  - D13 manifest: 4/4 OK.
  - D1 reproduction kit: OK.
- **Supplementary Table S5:** all 18 hashes match the files.

No file under `review_2026-12-11/` was written in this revision. The only files changed outside this folder are the seven manuscript sources in `torus_paper/`.

## 7. Substantive editorial decisions not explicitly authorised by D15

1. **New sections.** The pre-edit manuscript had no initial-assignment, semantic-audit or modelling-contract content. Items 2 to 9 were applied by adding three new sections, Sect. 4.9, Sect. 6.5 (with a new Table 6) and Supplement Sect. S8 (Tables S4 and S5), rather than by editing existing text.
2. **K-IA(b) placement.** K-IA(b) is reported in the supplement only (Table S4); the main text reports K-IA(a), the primary contract.
3. **New references.** Three references were added: Welsh et al. 2023 (libRoadRunner), Hoops et al. 2006 (COPASI) and Hubert and Sedoglavic 2006 (arXiv preprint; no published version linked in DataCite).
4. **Credit beyond row 10.** The modular upper bound in Sect. 4.6 is now credited to Hubert and Sedoglavic. This goes beyond row 10's general wording and follows the NQ1 record.
5. **Proposition 3.** It is labelled as rank–nullity applied to π, used as a computational tool.
6. **Abstract.**
   - Lengthened to 307 words (see Sect. 5 of this report).
   - The semantic-audit agreement sentence (609 of 624) was left out of the abstract and kept in the conclusion.
   - The exception-audit and certificate claims were scoped to "the equations TORUS analyses / reads from SBML".
7. **Conclusion.** It now states the B2 failure, the audit agreement and the computational-and-empirical positioning.
8. **D1 statement.** It keeps the reviewer's word "Genuine" and gives the mechanism counts in a separate sentence before it.
9. **Supplement.** One sentence was added to Sect. S1 to label every count outside Sect. S8 with the relaxed contract.
10. **Records left out of the manuscript.** Table S5 lists 18 records, including the D12 erratum N1 and the static reconciliation JSON. The D11 adjudication text itself, the NQ1 kill test and the reproduction kit are not cited.
11. **Generated bibliography file.** `torus_main.bbl` in `torus_paper/` was left untouched. It dates from 14 October 2026 (59 entries) and was already stale relative to the 11 December sources before this revision; any build regenerates it. The `.bbl` produced by the revised build is in `revised_compiled/` for reference.
12. **Baseline compilation.** The baseline was compiled in a separate copy to give a comparable PDF. This is an addition to "preserve the existing compiled manuscript, if available", because none existed for these sources.

## 8. What remains open

- These items stay as recorded: L3-F's explanation unconfirmed; BIOMD 966 unresolved; BIOMD 183 unresolved; the 22 inconclusive kinetic-law checks; L1-H never formed for a cohort model; no independent comparator for the endpoint. Each is stated as open in the manuscript.
- The D10 packet's statement on BIOMD 584 and 608 is recorded as a discrepancy and not corrected.
- Final manuscript acceptance, journal choice, abstract length and any submission are the owner's.

## 9. Pre-edit and post-edit hashes

The pre-edit values equal `PRE_EDIT_HASHES.sha256`, written before the first edit. The compiled PDFs embed a build time, so their hashes identify the delivered files only.

| File | Pre-edit SHA-256 | Post-edit SHA-256 |
|---|---|---|
| `torus_main.tex` | `4ed49cfb46a6b46ee4646e7c2a4624157297946b051fb917bd812bcd7446f0c9` | `a6aeea606a7ccccb5d8d66ec5e3c03d90fad40bb2ac3d39b3f50e547ee854653` |
| `torus_intro.tex` | `d867c5fe601504302a5b3b17b642222972c6c790faa4e4380950dc2ba90f0418` | `3b51b7613b9feeb8a626a887acce9914552aebbb49281bf18b7b0463d6f730f2` |
| `torus_methods.tex` | `77bf5c17400885fef5e5a031f7e20208ac045992465d143e9afa76efdccc1ed3` | `f357c9c9b751573b8e025783d9d12ae82b843902cb7b8aefd19437670cd48f51` |
| `torus_results.tex` | `3323feb5278793b594d3cf31935f8aadca0e5aecb0ac78e2d9c83a5a289ad37d` | `7853ffa36db025b3e45fc4cb635887173abfe208aabf39b2712e7111712995cc` |
| `torus_discussion.tex` | `fe4696de9b197c8f161c84864fd25b0226be3128270891ebdef098a6d06fea65` | `9c2a3be41dfa81c9aa96f4b1ea394f2b5251406c0a979c991526fc8188bcf0d2` |
| `torus_supplement.tex` | `f759c1ff5676427497f6ffbac51d31736d4457ac9c47fc11e333ce64fbfb48f4` | `89f32b6e0dfec5659a2232ecad61840a58855cb93c87f194e1e81b77e033cd70` |
| `torus_references.bib` | `dd8a1c3cf746d4f16782026fca27d3399c96ba5662c08ee1b3046584fd2302e4` | `97479cb905ed864573853af9dd09049acdca0e2858c97fbacffe80112b9fa617` |
| `torus_main.bbl` | not edited; `torus_paper/` copy unchanged (`e7ac633b…`, 14 Oct 2026) | revised build's copy in `revised_compiled/` (see `POST_EDIT_HASHES.sha256`) |
| `torus_main.pdf` (compiled; pre-edit = `baseline_compiled/`) | `c281a1c78beaad417fd9e60b434c1103630d22da23001925f224cea49662b580` | `abfa7c0328679e7bfdbaa7be13c3295e114c217edeb6931beb76a064addac4f3` |
| `torus_supplement.pdf` (compiled; pre-edit = `baseline_compiled/`) | `36fc7a8884ea6de49a64e354605e2faa5c26ef2fbcfa81672f30f0ecf3b5bdb4` | `63e371f2dcf9fd3e35880c2398c45322f34785abad5523842a4863ecbf4d3017` |
| `latexmk.out` | unchanged, not edited | unchanged |
