# TORUS manuscript — items held for patch 11

Recorded 11 December 2026 on the author's instruction: hold both for patch 11; do not edit now. **No manuscript
file was changed.** These two items are independent of CA-1 (they concern the dynamic regime and BM3) and are not
part of the frozen CA-1 v1.0 audit; they travel with patch 11 only because that is the next hash-gated edit.

## Baseline (post patch 10)

| File | SHA-256 |
|---|---|
| `torus_paper/torus_methods.tex` | `8ab5f9728089b70cb776339b63b5d17ef4c02347171f7e7a322c43088902404a` |
| `torus_paper/torus_discussion.tex` | `305a84492897aa12e54b883948d0551280366e7d99a9f57da40b9c71b66cf7d2` |

Apply only if both hashes match at patch time, or after re-checking each anchor string below. Each anchor occurs
exactly once in its file at this baseline.

## Item H1 — Methods, Section 3.1, remark "Relative data" (`rem:relative`)

**H1a. Replace the opening sentence.**

Old:
> Relative-intensity data cannot break any scaling symmetry, however many species are measured.

New:
> Relative-intensity data cannot break any scaling symmetry, however many species are measured, when each relative output has its own unknown gain that varies freely.

**H1b. Insert after the sentence ending "…are standard in identifiability analysis~\cite{raue2014}." and before "The contribution here is".**

> A gain shared by two outputs that are not identically zero forces their scaling weights to agree and removes every direction in which they differ; shared gains are outside the measurement model used here.

Placement note: the shared-gain sentence must not sit directly after the opening sentence. The next sentence of
the remark begins "This follows directly from treating an unknown output gain as a parameter" and has to keep the
opening sentence as its antecedent.

Evidence: counterexample 7 of the advancement study (`x1' = -a x1`, `x2' = k x1 - b x2`; with one shared gain
`k` is identifiable, with separate gains it is not), checked by the rank oracle and by the ODE-level scaling
reference. No census or benchmark number depends on this sentence: every relative scenario in the manuscript uses
one gain per output.

## Item H2 — Discussion, Section 7.3, item "Selection objective"

**Insert after "…remained non-identifiable with the panel." and before "BIOMD 271 shows one concrete mechanism."**

> In these 25 models the ODE-level scaling algebra equals the reaction-wise algebra (Section~\ref{subsec:odelevelresults}), and both are restricted by the same measurement constraints, so no diagonal scaling of the observed system accounts for the parameters that only full calibration identified. BIOMD 863 is not among the 25: its three BM3 runs timed out, and it is one of the four models with a documented scaling gap.

Scope, as the author set it: the 25 completed B2 failures only; the diagonal scaling algebra of the observed
system only; for BIOMD 863 nothing beyond the timeout and the documented gap.

Evidence, from recorded files only: `bm3_sijl/bm3_comparison.json` lists the 25 models;
`torus_paper/review_2026-12-01/ode_scaling_results.jsonl` has `dynamic.equal = true` for all 25 and `false` for
BIOMD 320, 321, 463 and 863. Both facts about BIOMD 863 are already in the Results (the table of exact missed
symmetries and the BM3 paragraph); the new clause only keeps it out of the count of 25.

**Not for the manuscript:** the exploratory oracle's verdict on BIOMD 863, the statement that no same-size panel
would have passed B2, and every other figure of the advancement study.
