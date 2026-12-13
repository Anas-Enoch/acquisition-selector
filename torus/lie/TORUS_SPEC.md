# TORUS-BM1 — scaling-torus selector on curated BioModels (exploratory theory validation)

Status: written before any BioModels model was analysed (2026-10-11). This is post-opening, exploratory validation of
Theorem A / Corollary A' / Proposition B (torus_selector_theory.md). It is not a preregistered confirmatory study
and must not be reported as one.

## Model set
- Primary: BIOMD0000000001–BIOMD0000000100 (curated), SBML as distributed by the sys-bio/temp-biomodels mirror
  (`final/`, raw.githubusercontent.com), because EBI is unreachable from the analysis sandbox. The same command with
  `--source ebi` reproduces it from EBI; per-file SHA-256 values are recorded in the cache's provenance.json and in
  torus_results.json.
- Extension (reported separately, if run time allows): every curated model in the mirror.

## Fixed assumptions
Compartment volumes and time units known (weight 0); every parameter, boundary species and initial state unknown;
exponent parameters fixed at their model values; λ = e^0.3; seed 20261011; 240 s timeout per model.

## Engine-validity gates (must all hold before any result is interpreted)
1. Numeric Lie algebra = symbolic algebra (dimension and subspace) in 100% of analysed models, in both modes.
2. Trajectory identity: max relative error < 1e-5 in every model with trajectory status ok.
3. Negative control (a random direction outside g): error > 1e-3 in every such model.
4. Parse check (ours vs the libsbml evaluator): max relative error < 1e-6.
Any failure is treated as a bug to diagnose and is reported, not filtered out.

## Descriptive outputs (no hypothesis test; predictions recorded in advance)
- Corollary A' prevalence, dynamic mode: share of models in which relative-only data leave a parameter-acting
  scaling symmetry. Prediction: > 50%. [Guessing]
- Share in which all absolute concentrations (equivalently, known initial states) still leave one.
  Prediction: < 30%. [Guessing]
- Steady state: share in which concentrations leave a parameter symmetry that fluxes remove.
  Prediction: > 50%. [Guessing]
- Theorem A: greedy = brute force in 100% (a mathematical certainty; checks the code).
- Proposition B: share of models with a synergy pair, and share in which myopic parameter-greedy is larger than the
  brute-force minimum. No prediction.

## Amendment v2 (2026-10-11, after the v1 run on BIOMD 1–100; checks only, analysis unchanged)
v1 (code SHA-256 6ab6a005…, kept as biomodels_torus_v1.py, output in runs/v1_biomd_1_100) failed three of the four
engine-validity gates, in four models. Each failure was diagnosed before amending:
- Gate 1 (numeric = symbolic), BIOMD0000000063. The numeric check sampled points at unit scale. The rate law
  contains `1 + 9.55e-9/h6`; at h6 ≈ 1 that constraint carries a singular value of about 1e-8, below the 1e-7 rank
  tolerance, so h6 looked free. At model scale it is resolved. The symbolic engine was correct.
- Gate 2 (trajectory), BIOMD0000000049 (94 species): error 2.1e-5. With LSODA the error falls tenfold for each
  hundredfold tightening of rtol. With Radau it is 3e-14. Cause: LSODA's Adams/BDF switching is not scale-equivariant.
  The symmetry holds.
- Gate 4 (parse check), BIOMD0000000079 and 054. libsbml's evaluator reads hasOnlySubstanceUnits species as 0, and
  054's rate is ≈ 0 at the model's values (cancellation). Our expressions were verified by hand.
Amendments: A1, sample numeric points at model scale and classify any extra numeric direction with a finite
transformation (λ = e^0.3, 5 points, residual < 1e-8 means a missed exact symmetry). Gate 1 becomes: g ⊆ numeric
null space and no missed exact symmetry. A2, Radau integrator (LSODA as fallback). A3, a self-contained parse
check: assignment rules inlined, every name replaced by a number, 3 random model-scaled points. Thresholds are
unchanged. The v1 failures are reported, not hidden.

## Amendment v3 (2026-10-11, after the v2 run on BIOMD 1–100; checks only, analysis unchanged)
v2 (code SHA-256 a37289ae…) made the numeric check worse. 17/72 models mismatched, with poor singular-value gaps
(about 1e-7 kept vs 1e-8 dropped). Some "missed exact" directions moved only parameters whose terms are negligible
at the model's own magnitudes: one-scale sampling is ill-conditioned in either direction. The substantive results
(dimensions, panels, synergy) were identical between v1 and v2.
- A1′ (replaces A1): rows from three point families (unit e^U(-1,1), model-scaled, wide e^U(-3,3)) are stacked.
  An exact symmetry satisfies the condition at every point; a near-null direction at one scale is removed by the
  others. Every basis vector of g gets a finite test, and so does every numeric extra direction, at 5 points per
  family (exact means residual < 1e-8 at all 15). On the 7 worst v2 models: subspaces match; gaps are ≥ 2.5e-4
  kept vs ≤ 4e-15 dropped; g finite residuals are ≤ 1e-12.
- A4: v2 trajectory failure BIOMD0000000085 (Radau). The maximum error sat on a species passing through about
  1e-20, an absolute difference of about 1.6e-21 against an integrator atol of 4.4e-15. The error floor is now
  100 × the solver's (equivariant) atol, in addition to 1e-8 × the species maximum.
Gate 1 for v3: g ⊆ numeric null space, the finite test of g passes, and no extra direction passes the finite test.
- Download-only fix (no effect on analysis): COMBINE manifest locations without './', master file preferred.

## v3.1 (robustness only; no change to analysis or gates)
During the extension run one model hung in the parse check's sympy evalf: arbitrary precision escalates under
cancellation, and the timeout exception was being caught by a generic `except Exception`. Fixes: Timeout now
derives from BaseException, and the parse check evaluates in double precision via lambdify. The primary set
(1–100) is rerun with v3.1 so that every reported number comes from one code hash.

## v3.2 (run time only; no change to analysis or gates)
One curated model (BIOMD0000000246) has a rate law with about 10^4 operations after its assignment rules are
inlined. Symbolic differentiation of that law in the numeric check did not finish. Fixes: rate laws over 1000
operations get complex-step Euler derivatives (step 1e-20, exact to machine precision for analytic functions),
and every lambdify call uses common-subexpression elimination. With v3.2 BIOMD0000000246 is analysed in about 25 s.

## v3.3 / v4 (run-time robustness only; no change to analysis or gates)
- v3.3: the extension run was killed by the out-of-memory killer. A full SVD built a 38,592 × 38,592 U matrix
  on genome-scale models. Fixes: tall matrices are reduced by QR before the SVD (same singular values), stacked
  numeric rows are capped at about 20,000, and results are written incrementally (`torus_results.jsonl`,
  `--resume`).
- v4: libsbml's conversion segfaults on BIOMD0000000429. Every model now runs in its own child process;
  the parent enforces the timeout and records `crash` / `timeout`. `--jobs N` runs N models in parallel.
  Primary (1–100) and extension are rerun with v4, so every reported number comes from one code hash.

## v4.1 (after the v4 run on all 1021 mirror models; one analysis change, three check fixes)
Diagnosis of the v4 extension gate failures:
- Analysis change. Reactions that change no non-boundary, non-constant species do not enter the ODE, but v4
  imposed their rate-law homogeneity. Their private parameters (e.g. `Et` in BIOMD0000000311) showed up as
  "missed" numeric symmetries. v4.1 drops such reactions (count recorded as `n_inactive_reactions`). Models
  without such reactions are unaffected; in the primary set the numeric check matched in 72/72 under v4.
- Check fix. Complex-step derivatives are wrong for rate laws containing Abs (BIOMD0000000385/386, Farquhar
  photosynthesis): at one point the complex step gave -0.0619 where the exact value is -0.00301. They are
  replaced by a 5-point log-space finite-difference stencil.
- Check fix. The parse check inlined assignment rules after substituting local parameters, so a rule's global
  `KUI` was captured by the reaction's local `KUI` (BIOMD0000000703, 0.27 discrepancy). Our parse was correct.
  Locals are now substituted first.
- Models with no active reactions or no dynamic species are now skipped ("no active reactions" /
  "no dynamic species"); v4 recorded them as errors.
Known limitation, reported rather than fixed: the symbolic engine computes the algebra of reaction-wise scaling
symmetries, where every reaction rate is covariant. That is a subalgebra of the ODE's scaling symmetries. When
contributions cancel across reactions (BIOMD0000000320/321: CL·f_A + CL·f_C + CL·(1 − f_A − f_C) = CL), the ODE
has additional exact symmetries. The numeric check detects these ("extra exact"), and the reported
non-identifiability counts are then lower bounds.

## v4.2 (2026-10-12; a numerical-tolerance bug found by the user's EBI replication)
The user reran BIOMD 1–100 with v4.1 on files downloaded from EBI. All 100 files differ byte-wise from the mirror.
Every result matched except one: BIOMD0000000042, steady state, where the parameter-selection panel was [ATP] on
the EBI files and [ADP] on the mirror files. Cause: `nullspace()` used a purely relative rank tolerance
(tol × σ_max), while `nrank()` uses tol × max(1, σ_max). When every stacked functional is numerically zero
(about 1e-16), the relative rule counted round-off rows as constraints. That made parameter-selection, synergy
and floor computations depend on round-off, and so on the platform's BLAS. Signature in v4.1: 20 dynamic and 9
steady models reported rank(concentrations) = 0 yet a parameter floor below the parameter-acting dimension. Three
dynamic models showed fluxes "helping", which the theory forbids.
Fix: `nullspace()` uses the same absolute floor. dim 𝔤, parameter-acting dimension and concentration and flux
ranks are unchanged in all 605 models, so 𝔤 and all v4.1 validity checks carry over. Changed quantities
(parameter floors, selection sizes, synergy) were recomputed for all 605 analysed models (runs/v42_subst).

- Replication (2026-10-12): user reran BIOMD 1–100 with v4.2 (8032cd1b…) on EBI files: identical to the mirror v4.2 results in 100/100 models (runs/ebi_user_v42).

## v4.3 (2026-10-12; robustness and download only, no analysis change)
- SVD falls back to LAPACK gesvd when numpy's gesdd does not converge. The user's Mac run hit `LinAlgError` on BIOMD177/579.
- The EBI downloader asks the files API for the main SBML name when `{ID}_url.xml` is absent. The user's full EBI run stopped at BIOMD706 for this reason. Untested against EBI from the sandbox.
- Verified on 7 models (including 42, 63, 91, 177): substantive results and check outcomes are identical to v4.2.

## Full EBI run (user, v4.2, 2026-10-12)
697 models were downloaded from EBI, and the provenance hash equals the analysed-file hash in 697/697. Byte-identical to the mirror: 0/697. Same status: 695/697. Substantive results identical in 372/372 models analysed on both. Exceptions are listed in bm2/EXCEPTION_REGISTER.json.

## TORUS-BM2-A (2026-10-12; exploratory)
The 12 numeric-dimension exceptions were adjudicated in 60-digit arithmetic (bm2/BM2A_REPORT.md):
- 4 have exact ODE-level symmetries the reaction-wise engine misses (320, 321, 463, 863);
- 5 are near-symmetries, i.e. not exact (217, 293, 426, 608 steady only, 1022);
- 2 are numerical artifacts of the check, with 𝔤 certified exact (246, 385);
- 1 is unresolved (1042).
No false symmetry was found. The NEAR_SYMMETRY label and the 1e-11 float floor were fixed after the first pass.

## v4.4 (2026-11-30; one scope correction, found by the exact census)
- v4.3 `fix_exponents` substituted every symbol of an exponent by its model value. In BIOMD 225 and 236 (Westermark
  2003) the dynamic species FBP appears in the Hill exponent of the PFK rate law, so FBP was frozen at its initial
  concentration in both rate laws that contain it, and the analysed ODE was not the declared one. The parse check holds
  fixed symbols at their model value and the trajectory check simulates the substituted model, so neither could see it.
- v4.4 skips a model in which a species that an active reaction changes appears in an exponent ("dynamic species in an
  exponent"). Nothing else changes. The guard fires on BIOMD 225 and 236 only (torus_paper/review_2026-11-30/
  v44_guard_scan.jsonl, all 1058 files), so for every other file v4.4 executes the v4.3 code path with the same seeds,
  and the v4.4 census results are the v4.3 results with these two records replaced
  (runs/ebi_user_full_v44_derived/).
- Exact census (torus_paper/review_2026-11-30/): the twelve integers per model were recomputed in exact rational
  arithmetic from the declared decimals and agree with v4.3 in 628/628 models.

## v4.5 (2026-12-11; corrective amendment CA-1 v1.0: steady-state measurement constraints; new fields only)
- Reason. At steady state a stoichiometrically blocked reaction has zero flux, so the absolute measurement of that flux
  imposes no constraint, yet v4.4 credits it (external review of 11 December 2026, Finding A; exploratory probes in
  torus_paper/review_2026-12-11/). The amendment text is torus_paper/review_2026-12-11/
  TORUS_CORRECTIVE_AMENDMENT_CA1_v1.0.md (4620fff1…), with erratum E1 (table references only).
- New file `biomodels_torus_v4_5.py` (7cf19f2b…) beside v4.4, which is unchanged. Built from the v4.4 source by exact
  replacements (tests_v4_5/build_v4_5.py). `load`, `fix_exponents`, the weight calculus, the algebra, the selection
  routines, the three checks, the seeds and the dynamic regime are untouched. Every v4.4 field keeps its meaning.
- Guard (CA-1 item 1b). First action of the worker: for every reaction and every species it references, the exact net
  coefficient (attribute decimals of the raw XML, summed as fractions) against the float sum of the v4.4 path. The
  parent stores the result in `torus_guard.jsonl` before it acknowledges, and merges it into the final record whatever
  the status. `guard_status` is `completed`, `incomplete` or `not_completed` on every record.
- Time limits. A 60 s preflight limit from launch to acknowledgement (new cutoff). The 240 s limit is unchanged in
  length; it charges elapsed time from launch minus the interval from the start of the comparison to the
  acknowledgement. Timeout records carry `timeout_phase`.
- Steady regime (CA-1 items 1 and 2). The set B of stoichiometrically blocked reactions is computed from the exact
  matrix in rational arithmetic (`blocked_reactions`). The concentration-plus-flux rank, parameter floor, greedy panel,
  stall flag, brute-force minimum and synergy count are recomputed on the pool without B, in new fields with the
  suffix `_excl_blocked`. The algebra, its dimensions and every concentration-only quantity are unchanged.
- Documented incompleteness (CA-1 item 5). B does not contain every flux that vanishes at every steady state: TOY_E,
  and 11 reactions in BIOMD 802, 863, 882, 914 and 924, stay in the reduced pool.
- Unit tests (tests_v4_5/test_ca1_v4_5.py): 13 of 13 pass on the cloud machine; not yet run on the Mac.
- Not yet done under this entry: the full run on all 1058 files and the acceptance checks R1 to R4 of CA-1 section 3.
  Until they pass, no v4.5 number is a result, and the census numbers remain those of the v4.4-derived records.
- Implementation readings left to the owner's review: torus_paper/review_2026-12-11/ENGINE_v4_5_IMPLEMENTATION_NOTE.md.
