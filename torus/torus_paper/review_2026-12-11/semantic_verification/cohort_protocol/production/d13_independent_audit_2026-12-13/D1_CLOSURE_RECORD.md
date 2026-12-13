# TORUS D1 closure record (D13 independent audit)

13 December 2026, 19:06 (Africa/El_Aaiun). Append-only. D1 is closed under the owner's D13 instruction ("After the reviewer returns the bounded audit findings, close the D1 investigation and proceed towards manuscript revision, reporting any remaining limitations"). No frozen file, production record, manifest classification, engine, harness, manuscript or earlier D-record was changed; nothing was rerun.

## Reviewer artifacts retained as separate supplementary files

Copied byte for byte from the files the owner supplied; these are reviewer-side artifacts, not frozen production results. The checker retains the reviewer's scratch paths.

| File | sha256 |
|---|---|
| `D13_INDEPENDENT_REPRODUCTION_AUDIT.txt` (the reviewer's audit report) | `781ac656de7c613fd06f7b78ace7a97d98eb9985e08afb01c5ee70a8c3bbe26d` |
| `D13_INDEPENDENT_XML_CHECK.py` (reviewer's checker; no TORUS or libSBML imports) | `4dcfb6e0280b7538ca90fd2fc17ee1b6de97f6419da9868eba25e3be73b23bb0` |
| `D13_INDEPENDENT_XML_RESULTS.json` (407 row-level records) | `74af99330e64f7635ab9760b73ed13147dd90fd10b3aee6553dc9b71a7038a18` |

## Findings recorded (as reported by the reviewer)

| Item | Result |
|---|---|
| Archive and kit integrity | PASS; archive sha256 `ebd89c80…`; 170/170 files |
| Original SBML bindings | PASS, 133/133 |
| Production file integrity | PASS, 4/4 |
| Independent production-row reconstruction from `A.jsonl` | PASS, 407/407, identical to the supplied extract |
| Independent reconstruction of defect mechanisms | 346/346 (local 153, function expansion 132, assignment rule 61), no disagreements |
| Exponent dependence | 346/346 (342 with the parameter itself as exponent; BIOMD 426 `reaction_28::y` as 1/y, BIOMD 731 `m` as m−1 and `n` as 1−n, BIOMD 749 `B` as B−1) |
| Nonconstant positive base witnesses | 344/346 (none found for BIOMD 51 `vPFK::nPFK` and BIOMD 246 `n_ex1`) |
| Complete kinetic-law dependence witnesses | 324/346; 22 unresolved (BIOMD 246: 6; 703: 3; 51, 411, 719, 731: 2 each; 426, 506, 529, 835, 931: 1 each) |
| Controls (61 CONFORMING rows) | exponent dependence 61/61; base witness 51/61; kinetic-law witness 55/61 |
| Namespace collision | one: BIOMD 703, local `KUI` in `U_syn` shadows a global assignment-rule target; `U_syn::n` has exponent and kinetic-law witnesses (v = 4608/611 at n = 1, 13824/1645 at n = 2) |
| Initial assignments | 24/133 models, 242 elements, 53 flagged rows in them; 7 flagged parameters are assignment targets (BIOMD 507, 779, 784, 843, 913, 1047 ×2), all 7 with kinetic-law witnesses |
| Strongest stratum | both witnesses in 280/293 flagged rows of models without initial assignments; 44/53 in models with them |
| Original libSBML reader replay | Not executed (no libSBML in the reviewer's environment) |
| libSBML initial-assignment conversion and return codes | Not independently reproduced |
| Gate ruling | Not an unconditional PASS; completed with qualifications |

## Author-side reconciliation of the reviewer's report against the reviewer's JSON (read-only)

Every count above was recomputed from `D13_INDEPENDENT_XML_RESULTS.json` and matches the report: 407 rows (346 INCONSISTENT, 61 CONFORMING); exponent occurrence and exponent-only witness 346 and 61; base witness 344 and 51; kinetic-law witness 324 and 55; both 324 and 51; parameter as exponent 342 (flagged); 0 timeouts; 0 parser errors; 0 mechanism differences; one collision; 24 models and 242 initial-assignment elements; 7 assignment targets; strata 280/293 and 44/53. This checks the report against its own records; it does not re-run or re-verify the reviewer's method or witnesses.

## Closure

Accepted as supplementary evidence: zero exponent-fixing contract violations were demonstrated among the investigated rows, subject to the limitations below. Not claimed: universal correctness or completeness of exponent fixing, structural identifiability, or correctness of the values substituted after initial-assignment expansion. All frozen manifest classifications and production records are preserved. No further qualification campaign is opened for the unresolved cases.

Residual limitations to report: 22 kinetic-law dependence checks inconclusive; 2 flagged rows without a base witness; the original reader was not replayed; libSBML preprocessing (initial-assignment expansion, conversion return codes) was not independently reproduced; the reviewer's parser is newly written and not qualified on SBML in general, and its witness search skips expressions it cannot evaluate exactly.

Manuscript statement approved by the reviewer (recorded verbatim; not yet placed in the manuscript):

> The original manifest checker classified 346 fixed exponent-parameter rows as inconsistent. Independent inspection of the frozen SBML inputs reproduced the attribution of these classifications to namespace handling, function-definition expansion and assignment-rule substitution. Genuine exponent dependence was established for all 346 parameters, while exact witnesses of dependence in the complete kinetic law were obtained for 324. The remaining 22 kinetic-law checks were inconclusive. No exponent-fixing contract violation was demonstrated among the investigated rows. Exact reproduction of the original libSBML preprocessing was unavailable in the independent review environment. These findings do not establish universal correctness or completeness of exponent fixing.

Status: D1 closed. R1 and B2 failed; L3-F and BIOMD 966 unresolved; NQ1 closed; NQ2 parked; production closed. No engine or harness modification, production rerun, package release, commit or push.
