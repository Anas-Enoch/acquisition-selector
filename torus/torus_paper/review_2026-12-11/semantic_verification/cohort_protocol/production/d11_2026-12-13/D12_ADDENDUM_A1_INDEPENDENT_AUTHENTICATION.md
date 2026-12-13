# TORUS D12 addendum A1: independent authentication record and author response

13 December 2026, 16:52 (Africa/El_Aaiun). Append-only. D12 (`D12_RECORD_AND_D11_ERRATUM_N1.md`, sha256 `e48e44cb92359aadddc65f4984f8d9fa86d0c4c95e7ca7cca0f60ecfd802b106`) is retained unchanged. No frozen file, D11 file, production record, engine, harness, static reader or manuscript was changed, and nothing was run.

## 1. Reviewer findings, as reported by the reviewer

| Item | Reviewer status |
|---|---|
| D11 file integrity | Verified, 8 of 8 hashes against `D11_MANIFEST.sha256` |
| D1 row-level accounting | Independently reconstructed from the row-level JSON: 407 unique rows, no duplicates; 346 flagged rows across 110 models; 61 conforming controls, all exponents; 0 conversion failures (407 return codes 0); 133 distinct SBML files; each flagged row has exactly one mechanism |
| Mechanisms (local / global / total) | namespace mismatch 153 / 0 / 153; function-definition expansion 47 / 85 / 132; assignment-rule substitution 0 / 61 / 61; total 200 / 146 / 346 |
| Three harness defects | Established by source inspection |
| The 346 semantic classifications | Supplementary; independent reproduction pending |
| Static reader | Reviewed; limitations F1 to F4 identified (below) |
| D12 erratum N1 | Accepted |
| K-IA(a) reporting | Approved with the existing qualifications |
| R1 and B2 | Failed |
| NQ1 / NQ2 / production | Closed / parked, novelty unestablished / closed |
| D12 note | sha256 independently computed as `e48e44cb…`; the separate hash file had not been received (sent with this addendum) |

Reviewer limitations of the reader: F1, it detects syntactic occurrence in MathML, not occurrence after symbolic simplification (for example x^(n-n)); F2, `has_name()` follows assignment rules by bare name and does not receive the local namespace; F3, it does not repeat the engine's initial-assignment expansion and uses its own floating-point stoichiometry test for active reactions; F4, it records but does not refuse on a failed function-expansion conversion. The reviewer states that none of these shows any of the 346 classifications to be wrong.

## 2. Author response (not reviewer-verified)

Scope. All 407 rows are parameters that the frozen engine itself fixed (`md['fixed_exponent_params']`, engine v4.3 `fix_exponents`). The reader was applied only to these engine-positive parameters. A reader false positive therefore cannot create a row; a reader false negative would appear as "not an exponent parameter by static reading", and none of the 407 did. The limitations matter for the 346 rows only through a joint error, in which the engine and the reader are wrong in the same direction.

- **F1, confirmed as a general limitation.** The engine collects exponent symbols from SymPy `Pow` atoms after SymPy's automatic evaluation (v4.3 lines 311–315), so x^(n-n) is already 1 there and n would not be fixed. A joint error needs an occurrence that survives automatic evaluation but is semantically absent. This is not ruled out. A per-row check that the derivative of the exponent with respect to the parameter is not identically zero would settle it.
- **F2, confirmed.** In the reader, `has_name()` only decides whether a power's base is non-numeric. If a local parameter shadows a global assignment-rule target whose rule is numeric, the reader can judge the base numeric and miss the exponent. That is a false negative and cannot produce a positive classification. A static scan of the 133 files for local parameter identifiers equal to global assignment-rule targets would bound it.
- **F3, partly confirmed.** The active-reaction rule is the same in both: net stoichiometry, accumulated as floating point, nonzero on a non-boundary, non-constant species (engine v4.3 lines 301–302 and 283; reader lines 63–70). The engine also runs libSBML's `expandInitialAssignments` converter (v4.3 line 202), which the reader does not. My understanding is that this converter replaces initial assignments by computed values and does not rewrite kinetic-law math, so it would not change which symbols occur in exponents; this has not been checked against libSBML's documentation or code here.
- **F4, confirmed.** No effect on the 407 rows, whose return codes are all 0.

Reproduction scope. Running the same reader on the same 133 files in another environment would establish reproducibility, not correctness. To answer F1 and F2 the bounded reproduction should add the two checks above.

## 3. Reproduction inputs

The D1 JSON was produced by recorded analysis cells, not a standalone entry point: log cells 166 to 170 (reader, classification, summary, examples, saving the reader and confirming it reproduces the classification) and 179 (saving the JSON), in `log.md` and `notebook.ipynb` of the analysis results folder in the cloud workspace.

The inputs the reviewer listed (the 133 frozen SBML files with their bound hashes, the original manifest rows, the exact invocation, the libSBML version and environment) have not been assembled. D11 F excludes packaging, so assembling them waits for the owner's decision.

## Status

Unchanged: D11 accepted; NQ1 closed; production closed; NQ2 parked; R1 and B2 failed. Open: bounded semantic reproduction of D1.
