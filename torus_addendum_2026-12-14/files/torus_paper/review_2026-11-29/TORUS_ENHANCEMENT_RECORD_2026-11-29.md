# TORUS enhancement record, 2026-11-29

## Classification (on the author's instruction, 29 Nov 2026, 23:19)
TORUS is a structural-identifiability methods paper on mechanistic kinetic (SBML) models. It sits **outside** the acquisition closure of 29 Nov 2026, under that closure's own exemptions:
- preparation of an already-authorised manuscript (TORUS completion was authorised on 15 Oct 2026);
- computational biology unrelated to the closed programme.

**Boundary.** TORUS receives no acquisition value, decision risk, G1 or RRT content, data-driven selector or measurement-cost objective. Its selection results stay structural statements about the detected algebra. This classification does not reopen the acquisition direction.

## Changes made (patch 3, `apply_fixes_3.py`, sha256 `caf2aae0733ffd95f910faa4377298079d8b3132def957a4bb891d09514e9917`)
The patch requires the post-patch-2 files as its starting point, and writes nothing otherwise.

| Tag | File | Change |
|---|---|---|
| INTRO-greedy | `torus_intro.tex` | "we show that … greedy selection is exact" becomes "… so the classical greedy theorem makes greedy selection exact" |
| PROP2-attrib | `torus_methods.tex` | Proposition 2(b) is credited as the unit-weight case of the matroid greedy theorem (Edmonds 1971) |
| REM-tracer | `torus_methods.tex` | New Remark 3 (Isotope tracers) |
| BIB-new | `torus_references.bib` | Adds `edmonds1971` and `jazmin2013` |

Expected hashes (first 16 hex characters):

| File | Before (post-patch-2) | After |
|---|---|---|
| intro | `439b8c502b677083` | `883225b0745544f6` |
| methods | `a40727413474406c` | `3bf82e1d8a8f3e98` |
| bib | `ecc2a0735d9fbeb0` | `9f5bc0c75857a0d4` |

**Build check** (TeX Live 2023, introduction and methods only; Results and Discussion are untouched by this patch):
- 0 errors and 0 overfull boxes;
- 0 BibTeX warnings;
- the set of undefined references is identical to the pre-patch build (only labels in the omitted sections);
- rendered pages 6, 7 and 15 were inspected.

## Remark 3: evidence
- **Argument.**
  - Enrichment obeys de_i/dt = Σ_in (v_r/x_i)(e_src − e_i).
  - In the time-course regime, v_r/x_i has weight c_r − w_{x_i} = 0.
  - In the steady-state regime it has weight s_i − w_{x_i}.
  - Isotopic-steady-state enrichment depends only on ratios of inflows into one pool, which have weight 0.
- **Numerical check** (exploratory, not certified; `iso_check.py`, `iso_check2.py`). The toy network has Michaelis–Menten and bimolecular label-merging steps and an unlabelled feeder.
  - Time-course regime: enrichment is invariant to 3.6e-12 along g; a control direction outside g changes it by 0.047.
  - Steady-state regime, all turnover functionals zero: enrichment is invariant to 3e-12.
  - Steady-state regime, only B's turnover changed: e_A and e_D are unchanged and e_B changes by 0.089.
  - Steady-state regime, A's turnover changed: e_D, downstream of A, changes as well.
  - An unlabelled feeder imposes nothing.
- **Literature.** Jazmin & Young (2013) state that "nonstationary labeling measurements are sensitive to metabolite pool sizes, whereas steady-state measurements are not", and that fluxes "can be normalized to a fixed 'reference' flux". The Remark claims consistency with this, not novelty.

## Units comparison (E1): `units_vs_g.py`, sha256 `7085b666a0c2e331b9c44768dfdc480ab1e98bfd94c52073fa2b1dea6d6c7e7f`
- **Purpose.** It answers the expected objection "g is just dimensional analysis". It reads SBML unit declarations and the v4.3 results file, and no numerical data.
- **Two tests.**
  1. dim g against d_u, the number of free base dimensions in the declared units. This is rigorous only for fully declared models.
  2. rank_abs_conc (the rank of g on species coordinates) against d_s, the number of free base dimensions in species units. This is rigorous whatever the parameter units, because a change of units rescales all species that share the same dimensions by one factor.
- **Test run.** 12 mirror SBML files with a synthetic results file. Most models have undeclared parameter units, which is why test 2 is the one that can carry the paper's statement.
- **Status.** To be run on the Mac against the EBI files and `torus_results.jsonl` (sha256 `2069cf2e…`). The manuscript text follows its output.

## Open items
1. Confirm that patch 2 was applied: patch 3 refuses to run otherwise.
2. Run the units comparison, then write the Methods §2.4 and Limitations update from its output (patch 4).
3. Identifiable combinations and a worked biological example (E3). These need `biomodels_torus.py` v4.3 (sha256 `f50f5049…`), because the invariant monomials come from the engine's basis G.
4. BM2-C protocol: draft v0.1 is for review; nothing is selected or run.
5. Coverage extension to rate rules, events and piecewise laws (v5): deferred until after 1–4; it would be reported separately from v4.3.

## Storage note
The claude.ai project's knowledge store is full (1,998,994 of 2,000,000 bytes), so this record and its files are delivered for `torus_paper/review_2026-11-29/` in the repository, not written to the project.
