# TORUS — cohort semantic audit: protocol, DRAFT v0.2

Status: **draft, not frozen. No wrapper has been written. No cohort model has been loaded into an engine, a
reference simulator or Julia. No identifiability function has been called.** Written 12 December 2026 in answer to
the revision directive of 02:26 UTC. Draft v0.1 (`c4290896…`) stays as its own record. This text replaces it in full.
Work done for this revision: reading two engine files, three historical scripts and their saved records; counting
XML elements; matching symbol names. The engines, the manuscript, the census, CA-1, patches 11–13, the failed check
R1, the qualification records, amendments A1–A3 and both fixture sets are untouched. Nothing was committed to git.

Labels: **[verified]** read or computed from the records in this session; **[proved]** a proof is given here and
has been checked by its author only; **[proposed]** a choice of this draft; **[estimate]** not measured.

## 0. Change ledger against v0.1

| # | v0.1 passage | Change | Directive |
| --- | --- | --- | --- |
| 1 | §3, primary side T = v4.4 | Primary reconstruction engine is v4.3. The v4.3 → v4.4 difference was read line by line (§3.1). | C1, item 1 |
| 2 | §3, block L0 | Three evidence levels E1–E3. The basis of the 470 fingerprints was read from the code that made them (§3.3). | C1, item 2 |
| 3 | §3, L0 failure stops the model | A model that fails correspondence is reported as a historical reconstruction discrepancy, in its own stratum, and its other blocks still run. | §3 corrections |
| 4 | §2, comparator counts | 450 BM3 and 42 BM2-B source instances, 492 in all, 460 distinct files. | item 3 |
| 5 | §6.2, contract names | K-IA(a) "dependency-preserving, value-relaxed"; K-IA(b) "initial-assignment-preserving". Neither is called the original SBML experiment. | C2, item 4 |
| 6 | §6.2, K-IA(b) wording | A target assigned zero is constrained to zero. Its weight is free and it does not move (S5). | C2, item 5 |
| 7 | §6.2, classification | Assignments are classified after dependency resolution, substitution of known constants and simplification. | item 5 |
| 8 | §6.3, S2 | Domain invariance added as a second condition, with a sufficient test, the reviewer's counterexample and three further cases. | C3, item 6 |
| 9 | §6.3, S4 | Restricted to direction-exclusion evidence. Closure rule stated in §6.4. Witness bounds applied per observation-restricted algebra. Linear necessary conditions recorded as not implemented. | C4, item 7 |
| 10 | §6.1, ratio `R` | Renamed "parameter-acting scaling dimension retention ratio". Directions, movement and certificates are three separate objects (S5, S6). | C5, item 8 |
| 11 | §6.2, "no observation constraint" | Replaced by three named regimes: algebra-level diagnostic, all-relative with independent gains, all-absolute. | C5, item 9 |
| 12 | §6.6 | New limit: the constrained model can have scaling symmetries outside the detected algebra (counterexample). | own finding |
| 13 | §9, term-scaled rule with 8 points | Withdrawn. Five numerical outcomes reported separately; eight finite points is a minimum for forming a verdict and nothing more. | C6, item 11 |
| 14 | §8.2, categories | Reconstruction discrepancy, source provenance discrepancy, semantic inconsistency and execution failure are separate. Undocumented assumptions and domain flags have their own column and their own summary row. | item 12 |
| 15 | §6.5, aggregates | Four populations; missing and unresolved cases shown in every denominator; matched population for engine comparisons. | §4, item 13 |
| 16 | §4, symbol-map rule | An identifier followed by a bracket other than `(t)` is a function identifier. Script v0.3. | item 14 |
| 17 | §5 | Current extraction fidelity and historical environment fidelity are reported as two different things. | item 14 |
| 18 | §10 | Pass order fixed so that the primary endpoint is computed first. | O9 |
| 19 | §12 | Thirteen decisions replaced by the rulings received and by the points still open. | — |

## 1. Records

Folder `torus_paper/review_2026-12-11/semantic_verification/cohort_protocol/`. The v0.1 files stay.

| File | SHA-256 | Content |
| --- | --- | --- |
| `cohort_inventory_v0_3.py` | `743e9500be8e43f764244fb1e0bc1a940eb847663770d5a988697ad9ebc6036e` | inventory script, standard library only |
| `COHORT_SOURCE_INVENTORY_v0.2.tsv` | `41b0638f4ebabfcc16edd2675f3a419b1fd0d3446a95605e4956af69b9915634` | one row per source file |
| `COHORT_POPULATIONS_v0.2.json` | `7d64f424b948b73e159226206f7a209726f52f5463376aaeab5762096009c506` | counts and provenance checks |
| `SYMBOL_MAPS_DRYRUN_v0.2.json` | `09fda7872b86b8ae02f2baf4c5089aabd17072a6508e2660284b956765a42de5` | name-rule symbol maps, dry run |

The harness of record is `HARNESS_v3.sha256` (`2e05529c…`) and is frozen. The cohort wrapper does not exist.

## 2. Populations and provenance (final definitions)

| Population | Count | Source of record | Role |
| --- | --- | --- | --- |
| SBML snapshot | 1,058 files | `biomodels_cache_ebi_full/`; list digest `36276bf6…` | eligibility and exclusion accounting |
| Analysed by engine v4.3 | 628 | `lie/runs/ebi_user_full_v43/torus_results.jsonl` `2069cf2e…` | the run that computed every number |
| Census of record | 626 | `lie/runs/ebi_user_full_v44_derived/torus_results.jsonl` `7a3cfdfc…` | primary population |
| Analysed by engine v4.5 | 625 | `lie/runs/ebi_user_full_v45/torus_results.jsonl` `502374c2…` | separate diagnostic; R1 stays failed |
| BIOMD 579 | 1 | `ok` in v4.3, `timeout 240s` in v4.5 | the R1 exception |
| BM3 source instances | 450 (150 models × 3 scenarios) | `bm3_sijl/`; frozen digest `be072758…` reproduced | comparator |
| BM2-B source instances | 42 (21 models × 2 scenarios) | `bm2b_sijl/`; frozen digest `8e8dd237…` reproduced | comparator |
| Distinct model files | 460 | 32 BM2-B files are byte-identical to BM3 files of the same name | extraction input |
| Listed apart | 2 local copies for BIOMD 863; 1 runner script | `bm2b_sijl/local863/`, `bm2b_sijl/run_bm2b.jl` | hash only for the runner |

All [verified]. Further facts carried from v0.1 and unchanged: the three runs cover the same 1,058 files and every
recorded hash equals the file's hash today; the packaged archive holds the same files; 112 files have no download
record (89 of them in the census), and no redownload is planned; no Julia environment was recorded when BM3 ran;
the StrikePy model inputs are not in the repository, so that comparator's translation cannot be audited.

**Initial assignments, raw count** [verified]. This counts `initialAssignment` elements in the XML. It classifies
nothing and is not the in-scope population of any contract.

| Population | Files with at least one element | Elements |
| --- | --- | --- |
| Snapshot, 1,058 | 160 | 1,252 |
| Census of record, 626 | 76 | 471 |
| Census, parameter-acting dimension above zero in the saved record, 582 | 71 | 425 |
| Census, fingerprint available and algebras equal, 470 | 49 | 296 |
| BM3 models, 150 | 23 | 77 |
| BM2-B models, 21 | 1 | 1 |

Consequences that hold whatever the audit finds: under either K-IA contract the compatible algebra equals the
detected one in at least 550 of the 626 models, because they contain no initial assignment. The endpoint of §6 is
about at most 76 models, at most 71 of them with a parameter-acting direction to lose. In 24 of the 76 the model's
right-hand side is non-rational by the item-3 record; that says nothing yet about the assignments themselves.

## 3. Side T: historical reconstruction

### 3.1 The engines [verified by reading both files]

`diff` of engine v4.3 (`f50f5049…`, 960 lines) against v4.4 (`21131e7b…`, 966 lines) shows four changes: the version
line, two docstring passages, and three added lines in `fix_exponents`:

    changing = {md['sym'][sid] for sid in md['dyn'] if any(abs(r['stoich'].get(sid, 0)) > 0 for r in md['rxns'])}
    if ex & changing:
        raise Unsupported("dynamic species in an exponent")

The added lines read `md` and write nothing to it. Where the guard does not fire, v4.4 executes the statements of
v4.3 in the same order. The saved scan `v44_guard_scan.jsonl` (`028ad6ee…`, all 1,058 files) records the guard
firing on three files: BIOMD 225 and 236 (analysed by v4.3) and BIOMD 633 (already skipped by v4.3 as "non-linear
weight constraint"). It fires on none of the 626, and all 626 pass v4.4's `load` and `fix_exponents` in that record.
The 626 records of the census of record are byte-for-byte the v4.3 records.

One inconsistency in a historical record, reported and not corrected: the v4.4 entry of `TORUS_SPEC.md` says the
guard fires "on BIOMD 225 and 236 only". The scan it cites shows three files. The count of analysed models is not
affected. The tally of exclusion reasons is: BIOMD 633 moves from "non-linear weight constraint" (v4.3) to "dynamic
species in an exponent" (v4.4-derived).

**Decision applied (C1).** The primary reconstruction uses the v4.3 file itself on the 626 models. Engine v4.4 is not
run a second time on them: for these 626 files it is the same sequence of statements, which is a statement about the
code and not about numerical reproducibility on another machine. Engine v4.5 is run on its 625 models as a separate
diagnostic. For the comparator, side T is the engine that generated each file: v4.4 for BM3, v4.3 for BM2-B.

What the harness calls in an engine: `load`, `fix_exponents`, `weight`, `analyze`, `Unsupported`, `TIME`. All exist
in v4.3 with the same signatures, so the adapter is a file path and a hash check.

### 3.2 What is reconstructed

No historical symbolic system was saved. Two different objects are rebuilt and they must not be confused:

- the **floating-point analysis** of the engine (`analyze`), which produced the saved integers and panels in
  October on the owner's Mac. Its basis of the algebra was never saved;
- the **exact algebra** used by block L2-C: the exact census v0.1 (`857983e2…`) applied to the engine's `load`,
  `fix_exponents` and `weight`, with a rational nullspace. This is the algebra the endpoint of §6 is computed in.
  The same construction was used by the ODE-level comparison of 1 December.

A reconstructed system is called reconstructed in every table.

### 3.3 Evidence levels (block L0)

| Level | Check | What it establishes |
| --- | --- | --- |
| E1 input | SBML hash equals the hash in the census record | the same input file |
| E2a summary, integers | `dim_g`, `param_acting_dim`, `n_constraints` and the rank fields of the rerun `analyze`, both regimes, equal the saved record | the same integers; two different subspaces can share them |
| E2b summary, panels | `greedy_set` and `abs_panel_theoremA` equal the saved names | the same panels; a tie broken differently on another machine would show here |
| E3 algebra | the exact algebra of §3.2, as a saturated integer lattice in Hermite normal form, has the hash saved on 1 December | the same subspace in the same ordered coordinates |

**Basis of E3** [verified by reading `ode_scaling.py`, `94003284…`, and its records].

- *Was "equal" a subspace result?* Yes. The record's `equal` is `inclusion and dim_F == dim_T`. `inclusion` is an
  exact test that every constraint row of the ODE-level algebra annihilates every basis vector of the reaction-wise
  algebra. Inclusion with equal dimension is equality of subspaces over the rationals. `inclusion` is true in all
  474 models with a fingerprint; `equal` in 470; the other four are BIOMD 320, 321, 463 and 863.
- *What is hashed?* `hnf_sha256` is the SHA-256 of the JSON text of the row Hermite normal form of an integer basis
  of the full integer kernel of the ODE-level constraint matrix. The basis comes from the unimodular transform of
  the Hermite form of the transposed matrix, so the lattice is saturated. The Hermite form of a saturated lattice
  of given rank is unique under one convention.
- *Convention.* The item-3 freeze records python-flint 0.9.0 and FLINT 3.6.0. The cloud workspace has the same two
  versions today.
- *Coordinate order.* The unknowns are ordered by `unknown_symbols`: used symbols by index, compartments removed,
  then states not yet listed. The exact census builds its unknowns with the same four lines. The hash covers the
  integer matrix. It does not cover the names of the coordinates.
- *Which engine?* Item 3 loaded engine v4.4 by hash. On the 626 files that is the v4.3 path (§3.1).
- *Link to the census.* In all 470 models the item-3 dimensions equal the saved census integers (`dim_T = dim_g`,
  `pdim_T = param_acting_dim`).

**Limits of E3.**
1. It is correspondence with the exact recomputation of 1 December. The October floating-point basis cannot be
   compared with anything; the link from it to the exact algebra is E2a only.
2. A hash match shows the same integer matrix. That the coordinates carry the same names rests on E1 and on the same
   ordering code, not on the hash.
3. A match shows the same algebra. It does not show the same symbolic ODE system: different rate laws can have the
   same scaling algebra.
4. A mismatch can come from a convention and is therefore a reconstruction discrepancy to be examined, not proof of
   a different algebra.
5. In 24 of the 470 models the algebra has dimension zero, where E3 says nothing beyond E2a. E3 is informative in 446.
6. It applies to 470 of the 626 models, and to 49 of the 76 models with an initial assignment. For the others the
   reconstruction is supported by E1 and E2 only. Every endpoint table shows the evidence level reached.

**Procedure for E3** [proposed; to be written with the wrapper]. Take the exact basis of §3.2, compute an integer
basis of its orthogonal complement, pass it to the `kernel` function of `ode_scaling.py` unchanged, hash the result
as item 3 did. On the rational fixtures the wrapper's acceptance test compares this with item 3's own output.

A model that fails a level is a **historical reconstruction discrepancy** at that level. Its other blocks still run
and are reported in a separate stratum. It stays in every denominator.

## 4. Declared symbol maps

Rule as in v0.1 §4.1: built from names alone, never from an equation; every candidate listed; a symbol is bound,
missing, ambiguous, many-to-one or unrecognised; nothing is bound by hand; no initial-condition quantity exists in
the historical sources.

**Correction.** An identifier followed by an opening bracket is a model variable only when the bracket holds exactly
`t` (`x_C(t)`, `x_C'(t)`). Otherwise it is a **function identifier**. It is recorded per file and is not a model
symbol. The historical sources are not changed.

Dry run with script v0.3 [verified]:

| | BM3 | BM2-B |
| --- | --- | --- |
| source instances | 450 | 42 |
| model symbols | 7,936 | 793 |
| bound | 7,936 | 793 |
| missing, ambiguous, many-to-one, unrecognised | 0 | 0 |
| files with a function identifier | 0 | 2 (`log`, in the two BIOMD 12 files) |

The bindings of all 492 files are identical to the v0.1 dry run. The two BIOMD 12 files contain `log(2)` nine times
each. The historical BM2-B result file records both as errors raised by the tool ("does not seem to have rational …
right-hand side"). Expected outcome of the extraction for these two files, written here before it runs: the model is
not constructed. That is reported as "not constructible, historical error reproduced", not as an extraction failure.

The dry run shows that names resolve. It shows nothing about equations.

## 5. Julia extraction (prepared, not run)

Unchanged from v0.1 §5: extraction script v3 (`72d3cdc5…`), which evaluates only the `@ODEmodel` block and calls no
identifiability function; the two commands; the read-only commands for the environment's modification time.

Two findings are reported separately and never merged:

- **Current extraction fidelity**: what Julia 1.13.1 with StructuralIdentifiability.jl 0.5.34 constructs today from
  each file, in the environment whose manifest hash is recorded on the day of extraction.
- **Historical environment fidelity**: unverified. BM2-B has a package log from October. BM3 has a declared version
  and no record. A manifest older than the BM3 run would be supporting evidence and not proof.

Per source instance the report keeps apart: source provenance (L3-A, hash against the frozen digest); model
construction (L3-C); interpreter consistency (L3-D); symbol binding (L3-B); equation equality with side T as rational
functions (L3-E); numerical agreement with the two reference simulators (L3-F, which does not involve TORUS); domain
equality (flag); observation model (L3-G); call contract (L3-H). Layer 3 says nothing about initial assignments: the
Julia sources leave every initial condition free. By the raw count of §2, 23 of the 150 BM3 models and 1 of the 21
BM2-B models contain initial assignments that their Julia sources do not encode.

## 6. Endpoint: survival of detected scaling directions under initial assignments

Block L2-C is a **TORUS-side diagnostic**. It is computed inside TORUS's algebra with TORUS's weight calculus and has
no independent comparator. Every table that shows it carries that label.

### 6.1 Setting

`Z` are TORUS's coordinates: initial states and unknown parameters. `g ⊂ R^Z` is the exact detected algebra of §3.2.
For `w ∈ R^Z` and `λ > 0`, `T_λ^w(z)_i = λ^{w_i} z_i`. `Ω` is an open set of configurations that every such scaling
maps to itself: all real configurations, the open positive orthant, or a union of open orthants. Every statement
below holds for each such `Ω`, and no test used by the audit depends on which one is meant.

A **contract** fixes a set `C ⊆ Ω` of admissible configurations. The compatible algebra is

    h(C) = { w ∈ g : T_λ^w(C) = C for every λ > 0 }.

The audit computes subspaces `L ⊆ h ⊆ U ⊆ g`. When `L = U` the compatible algebra is known exactly.

### 6.2 Contracts and observation regimes, fixed before any run

Initial assignments are constraints on admissible initial configurations. They are not imposed along the trajectory.

**Classification** of each assignment is made on its expression after three steps, in this order: dependent
auxiliary targets are substituted (A1, rule 1); known quantities are replaced by their exact model values (compartment
sizes, fixed exponents, numbers); the result is simplified to lowest terms. Class by content: dependency (an unknown
remains); value-setting with nonzero value; value-setting with value zero. An expression that simplifies to zero is
value-setting with value zero. Class by form: explicit rational in free unknowns (S2 applies); non-rational; an
auxiliary free quantity remains. The expression as written is kept as well, for the domain test of S2.

| Contract | Name | Constraint set `C` |
| --- | --- | --- |
| K-relaxed | historical TORUS experiment | `Ω` |
| K-IA(a), primary | dependency-preserving, value-relaxed | every dependency assignment holds at time zero; value-setting targets are free |
| K-IA(b), secondary | initial-assignment-preserving | every initial assignment holds at time zero, including `p = c` and `p = 0` |

Neither K-IA contract is the complete original SBML experiment. Every other modelling choice of the manuscript stays
in force: all remaining parameters and initial states unknown, compartment sizes and time known, exponents fixed,
assignment rules substituted into the rate laws. Numerical initial values treated as known are a different
experiment and are not computed.

A value-setting assignment `p = c` constrains the configuration. For `c ≠ 0` invariance forces `w_p = 0`. For
`c = 0` it forces nothing on the weight, and the coordinate `p` is identically zero on `C`, so no scaling moves it.
The two statements `p = 0` and `w_p = 0` are kept apart (S5).

| Regime | Observations | Use |
| --- | --- | --- |
| O-alg | none | algebra-level diagnostic only; no claim about identifiability is attached to it |
| O-rel | every dynamic species observed as `y_i = c_i x_i` | certificate claims, under the gain assumptions below |
| O-abs | every dynamic species observed as `y_i = x_i` | certificate claims; the algebra is restricted to `w_x = 0` for every dynamic species |

Gain assumptions of O-rel: each `c_i` is an unknown constant, occurs in one output and nowhere else, is not the
target or an argument of any assignment, and is scaled with weight `−w_{x_i}`. These are the assumptions of
scenario `S_rel` in the manuscript (K9). O-alg and O-rel give the same subspace of `g`; they differ in what may be
said about it. Measurement panels are not part of this endpoint.

Steady state is reported separately, with only the assignments free of species initial values. It keeps the status
given in A1: a convention of the formal covariance analysis, not an analysis of identifiability at equilibrium.

### 6.3 Statements

**S1. `h(C)` is a linear subspace of `g`.** [proved] `T_λ^{w+w'} = T_λ^w ∘ T_λ^{w'}` and `T_λ^{cw} = T_{λ^c}^w`, so
the set of `w` that map `C` onto itself for every `λ` is closed under sums and real multiples and contains `0`.
*Assumptions:* the scaling is defined on every quantity that occurs in `C`; `Ω` is scaling-invariant.
*Weak point:* a `C` that involves a symbol outside `Z`. That is where elimination and diagonal extension differ, and
why A1 reports them separately.

**S2. Explicit rational assignments: two conditions, both needed.** [proved under the assumptions]
*Assumptions.* After elimination the constraints are `y_j = E_j(z)`, `j = 1..k`; every symbol of `z` is a free
coordinate; no `y_j` occurs in any `E_i`; each `E_j` is rational with reduced form `P_j / Q_j`, coprime. `D` is the
set of `z ∈ Ω` at which every `E_j` as written is defined, that is, no denominator of the written expression
vanishes. `D` is not empty. `C = {(z, E(z)) : z ∈ D}`.
*Claim.* `w ∈ h(C)` if and only if
- **(G) graph equivariance:** for each `j` with `P_j ≢ 0`, all monomials of `P_j` have one weight, all monomials of
  `Q_j` have one weight, and their difference is `w_{y_j}`; for `P_j ≡ 0` there is no condition on `w_{y_j}`; and
- **(Dm) domain invariance:** `T_λ^w(D) = D` for every `λ`.

*Proof.* If `T_λ^w(C) = C` for all `λ`, then for `z ∈ D` the image `(λ^w z, λ^{w_y} E(z))` lies in `C`, so
`λ^w z ∈ D` and `E(λ^w z) = λ^{w_y} E(z)`. The first gives `T_λ^w(D) ⊆ D` for all `λ`, hence equality by applying
`λ^{-1}`. The second holds on the non-empty open set `D`, hence as an identity of polynomials
`P(λ^w z) Q(z) = λ^{w_y} P(z) Q(λ^w z)`; with `P`, `Q` coprime and `P ≢ 0`, `P` divides `P(λ^w z)`, the degrees are
equal, so `P(λ^w z) = c(λ) P(z)`, which forces one weight for all monomials of `P`, and likewise for `Q`. Conversely
(Dm) and (G) send `(z, E(z))` with `z ∈ D` to `(z', E(z'))` with `z' ∈ D`, and the inverse scaling gives equality.

*Sufficient test for (Dm).* If every denominator of the written expressions is weighted-homogeneous under `w`, its
zero set is mapped to itself and (Dm) holds. Under (G) every irreducible factor of `Q_j` is homogeneous, because a
factor of a homogeneous polynomial is homogeneous for a grading by real weights. So only the **cancelled factors**
need a test: the irreducible factors of written denominators that do not divide the reduced denominator.

    U = { w ∈ g : (G) },      L = { w ∈ U : every cancelled factor is homogeneous under w },      L ⊆ h ⊆ U.

Without a cancelled factor `L = U = h`: the reduction is exact. With one, the model is "unresolved (domain)" unless
`L = U` anyway.

*Counterexamples and special cases.*
1. *(G) alone is not enough* (the reviewer's example). `y = x(x−1)/(x−1)` on `x > 0`. Reduced: `y = x`, and
   `w = (1, 1)` satisfies (G). The point `(2, 2)` with `λ = 1/2` goes to `(1, 1)`, where the written expression is
   undefined. The cancelled factor `x − 1` is homogeneous only for `w_x = 0`, so `L = {0}`, `U = span(1, 1)`. Here
   the true answer is `h = {0} = L`.
2. *The test for (Dm) is sufficient, not necessary.* `y = x(x² + 1)/(x² + 1)` on the reals: the cancelled factor is
   not homogeneous for `w_x ≠ 0`, yet it has no real zero, `D = Ω`, and `h = span(1, 1) = U`. The audit reports
   `L ⊊ U` and does not decide. It does not use sign arguments to show a zero set empty, because that depends on `Ω`.
3. *Empty admissible set.* A written denominator that is identically zero gives `D = ∅`. Every scaling preserves the
   empty set and the statement is void. Such a model is reported as "no admissible configuration" under missing
   evidence, and no endpoint is computed for it.
4. *Identically zero expression.* `y = k − k`: (G) puts no condition on `w_y`; `y` is identically zero on `C` and
   does not move (S5). By the classification rule this is a value-setting assignment with value zero.
5. *Not in lowest terms, implicit relations, non-free symbols, non-rational expressions.* As in v0.1: only
   sufficiency is claimed. `(x − y)(x + y + 1) = 0` on positive values is the line `x = y`, preserved by `(1, 1)`,
   while the polynomial is not homogeneous. Rationality alone is never taken as necessity.

**S3. Dimension inequalities.** [proved] For a coordinate projection `ρ` and subspaces `h ⊆ g`:
`dim ρ(V) = dim V − dim(V ∩ ker ρ)` and `h ∩ ker ρ ⊆ g ∩ ker ρ`, hence
`0 ≤ dim ρ(g) − dim ρ(h) ≤ dim g − dim h`. A constraint can remove a direction that moves only states and leave the
parameter-acting dimension unchanged. The audit checks the inequality on every model as a consistency test.

**S4. What bounds decide.** [proved] Let `L ⊆ h ⊆ U ⊆ g` be subspaces.
- (a) Parameter `j` is **retained** if some vector of `L` has a nonzero `j` coordinate. It is **lost within the
  detected scaling** if every vector of `U` has a zero `j` coordinate and some vector of `g` does not. Otherwise it
  is **unresolved**.
- (b) A bound on `dim h` without a subspace proves no loss: `span(1, 0)` and `span(1, 1)` have equal dimension and
  different support.
- (c) **Direction-exclusion evidence.** Vectors `v_1, …, v_k ∈ U` each shown to lie outside `h` give
  `dim h ≤ dim U − 1` and, as exclusion evidence alone, nothing more. *Proof.* None of the `v_i` lies in `L`. In
  `U / L` their images are nonzero, and a finite set of nonzero vectors misses some hyperplane; its preimage is a
  subspace of dimension `dim U − 1` that contains `L` and none of the `v_i`. *Example:* in `R²`, `(1, 0)` and
  `(0, 1)` are both outside `span(1, 1)`.
- (d) **Scope of (c).** It concerns evidence of the form "this direction is excluded". Linear conditions that every
  compatible direction must satisfy are a different kind of evidence and can establish any codimension. *Example,
  checked:* for `p_2 = exp(p_1)`, differentiating `λ^{w_2} exp(p_1) = exp(λ^{w_1} p_1)` in `log λ` at `λ = 1` gives
  `w_2 − p_1 w_1 = 0` for every admissible `p_1`; at `p_1 = 1` and `p_1 = 2` the two conditions have rank two, so
  `w_1 = w_2 = 0`. No such method is implemented or authorised here. It is recorded in §12 as parked.
- (e) **Closure.** If the cap from a witness equals `dim L`, then `h = L`, and `U` is set to `L`.
- (f) **Observation-restricted algebras.** For O-abs put `g_O = g ∩ {w_x = 0}`, `L_O = L ∩ g_O`, `U_O = U ∩ g_O`;
  then `L_O ⊆ h ∩ g_O ⊆ U_O`. A witness `v` lowers the cap of the restricted algebra only if `v ∈ U_O`. A witness
  outside `g_O` says nothing about it.

**S5. Movement is not weight support.** [proved] Let `N_0(C)` be the coordinates that are identically zero on `C`,
and `ρ_C` the projection on the other coordinates. At a point of `C` whose coordinates outside `N_0` are all
nonzero, the orbit of a subspace `h` has dimension `dim ρ_C(h)`: the tangent map is `w ↦ (w_i z_i)_i`, whose kernel
is `{w ∈ h : w_i = 0 for i ∉ N_0}`. Parameter `j` **moves** under `h` on `C` if `j ∉ N_0` and some `w ∈ h` has
`w_j ≠ 0`. Under K-relaxed and K-IA(a), `N_0` is empty and movement equals weight support. Under K-IA(b), `N_0`
holds the targets assigned zero: such a target can carry a nonzero weight and still not move.
Consequence: `dim π_mov(h) ≤ dim π(h) ≤ dim π(g)`, with `π_mov` the projection on the parameters outside `N_0`.

**S6. When a compatible direction is a non-identifiability certificate.** [proved, conditional]
*Assumptions.* (i) every `w ∈ g` is a symmetry of the dynamics, which is the manuscript's proposition and is not
re-proved by this audit; (ii) `w ∈ h(C)`; (iii) the regime's outputs are unchanged by the scaling: `w_x = 0` for
every observed species under O-abs, or the gain assumptions of O-rel; (iv) parameter `j` moves under `w` on `C`.
*Claim.* For every admissible configuration with nonzero `j` coordinate, the configurations `T_λ^w(c)`, `λ > 0`,
are admissible, give the same outputs for all time, and differ in parameter `j`. Parameter `j` is not identifiable,
locally or globally, under that contract and regime.
*What it does not give.* Nothing for O-alg. Nothing for a parameter that is lost: a lost certificate is one fewer
proof of non-identifiability, not a proof of identifiability. A dependent target `p = E(z)` with `w_p ≠ 0` changes
along the orbit, so removing it from the independent unknowns does not make its value identifiable.

**Verdicts under the owner's verification rules.** S1, S3, S4, S5: proven within their assumptions. S2:
conditionally valid (explicit form, free symbols, lowest terms, non-empty domain); exact only when no cancelled
factor exists or `L = U`. S6: conditionally valid on (i)–(iv). The proofs are elementary and were checked by their
author only. Novelty not established and not claimed: S2 is weighted homogeneity of rational maps, S5 and S6 are the
standard orbit argument.

### 6.4 Computed per model, regime, contract and observation regime

- `L` and `U` as in S2 for explicit rational assignments. For an assignment that is non-rational or keeps an
  auxiliary quantity, `L` is the certified subspace of the frozen `sv_contract.l2c` and `U = g`, with the cap `dim U − 1` if an exact
  witness exists (algebra membership, admissible starting point and exact violation, as in A3), and with `U := L`
  when the cap equals `dim L` (S4e).
- Status: certified compatible (`L = g`); demonstrated reduction (`L = U ⊊ g`); unresolved (`L ⊊ U`), with the
  reason: non-rational, auxiliary symbol, or domain.
- Dimensions: `dim g`, `dim L`, `dim U`, cap; `dim π(·)` for `g`, `L`, `U` in the **common historical coordinates**
  (all parameter coordinates of `Z`); the same in the **independent unknowns of the contract** (parameters that are
  not targets of an in-scope assignment); `dim π_mov(·)`.
- **Parameter-acting scaling dimension retention ratio** `R = dim π(h) / dim π(g)`, as an interval from `L` and `U`,
  defined only when `dim π(g) > 0`.
- Parameter lists by S4a, in both coordinate systems: retained, lost, unresolved. Separately: dependent targets,
  with whether they change along a retained direction; targets fixed at zero under K-IA(b); certificates by S6 under
  O-rel and O-abs.
- Every assignment with its written expression, its reduced expression, its class and its cancelled factors.
- Checks: change-of-basis invariance; S3; `L ⊆ U`.

Where the status is unresolved, the lower bound is never printed as the dimension.

### 6.5 Aggregates, fixed in advance

For each contract and observation regime, dynamic regime, with the v4.3 reconstruction, four populations:

| Population | Definition | Known before the run |
| --- | --- | --- |
| P1 | the 626 models | 626 |
| P2 | models with at least one in-scope assignment under the contract | at most 76 |
| P3 | models with `dim π(g) > 0` in the reconstruction | 582 in the saved records |
| P4 | P2 ∩ P3 | at most 71 |

In each population: models by status (certified compatible, demonstrated reduction, unresolved by reason, missing or
not computed); the distribution of the two dimension reductions with interval ends; models with `R = 1` certain,
`R < 1` certain, undecided; the pooled ratio as an interval; parameter counts retained, lost, unresolved, dependent,
fixed at zero; the same split by evidence level E1–E3. Missing and unresolved models are shown as their own counts
in every denominator. A percentage over P1 is never shown without the same percentage over P2 and P4 beside it.

Comparisons between the v4.3 reconstruction and the v4.5 diagnostic are made on the matched population (models
evaluable under both), in addition to the two separate tables.

No threshold, no pass criterion and no scenario label.

### 6.6 Limits of the endpoint

- `h(C)` is the part of the **detected** algebra that survives. The constrained model can have scaling symmetries
  that are not in `g`. *Example:* `dx/dt = −k·u·x + p·(x² + 1)` with time known. The term `x² + 1` forces `w_x = 0`,
  so `g = {w_k = −w_u, w_x = w_p = 0}`, dimension one. Under K-IA(b) with the assignment `p = 0` the model is
  `dx/dt = −k·u·x`, with the further symmetry `x ↦ λx`. Under K-IA(a): `dx/dt = p_1 x − p_2 x` with `p_2 = p_1` has
  `w_{p_1} = w_{p_2} = 0` in `g`, while the constrained model `dx/dt = 0` is unchanged by a common scaling of both.
  So `R ≤ 1` by construction, and `R` does not measure how much scaling ambiguity the constrained model has.
- No independent comparator exists for this endpoint (§5).
- An auxiliary free quantity that occurs in one assignment only may impose nothing once it is projected out. Such
  models are reported as unresolved; deciding them is method development.
- The quantities of S2 (cancelled factors), S5 and S6, the two coordinate systems and the restricted algebra of
  O-abs are not outputs of the frozen harness. They need new code in the wrapper (§12, point 1).
- The hand-derived expectations that qualified L2-C cover 18 fixtures and have the same author as the harness.

## 7. Blocks per population

| Population | Blocks | Side T |
| --- | --- | --- |
| 1,058 snapshot | L1-G scanner against the eligibility record | statuses of the census of record (primary); v4.3's own statuses and v4.5's statuses in separate tables |
| 626 census of record | L0 (E1–E3), L1-A…L1-F, L1-H, manifest, L2-C | v4.3, reconstructed |
| 625 diagnostic | the same | v4.5, reconstructed |
| 450 BM3 instances | L3-A…L3-H | v4.4 export |
| 42 BM2-B instances; 2 local copies; 1 runner | L3-A…L3-H; hash only for the runner | v4.3 export |

L1-G: a scanner–engine disagreement is UNRESOLVED and stays in the denominator; both verdicts, the construct, its
location and the engine version are kept. Statuses the frozen reason table does not claim are PARTIAL: 12 files in
the census of record (2 "unknown function LOWER_BOUND", 1 "symbolic exponent", 7 timeouts, 2 crashes) and 13 under
v4.3's own statuses (the same, and "non-linear weight constraint"). The table is not extended. Known in advance:
under v4.3's own statuses BIOMD 225 and 236 are analysed files, so a scanner that finds a dynamic species in an
exponent there disagrees with the engine. That is the defect v4.4 corrected, and it is reported as such.

## 8. Reporting

### 8.1 Six columns per model, never merged

| Column | Values |
| --- | --- |
| A. Execution | completed; time limit; crash; not run (budget) |
| B. Historical evidence and reconstruction | evidence level reached (E1, E2a, E2b, E3); **historical reconstruction discrepancy** at a named level; missing historical evidence |
| C. Dynamical semantics (Layer 1) | block verdicts and the numerical profile of §9 |
| D. Modelling contract (Layer 2 manifest) | rows CONFORMING, UNDOCUMENTED, INCONSISTENT, with the symbols; domain flags |
| E. Constraint compatibility (L2-C, TORUS-side diagnostic) | §6.4 |
| F. Comparator, per source instance | **source provenance** (hash matches the frozen digest, or not) and **mathematical status** (not constructible; binding, equations, observation or call inconsistent; equal as rational functions; domain flag), in two separate fields |

A file whose hash differs from the frozen digest is a source provenance discrepancy. Whether it encodes the same
model is answered by the mathematical field. Numerical agreement and exact symbolic equality are separate columns.

### 8.2 One summary row per model [proposed], first row that applies

| Order | Summary | Condition |
| --- | --- | --- |
| 1 | Execution failure | column A not completed |
| 2 | Missing historical evidence | a required record or file is absent |
| 3 | Historical reconstruction discrepancy | E1, E2a or E3 fails where it applies (an E2b difference alone is shown in column B and does not put a model here) |
| 4 | Confirmed semantic discrepancy | a Layer 1 block FAIL with the two references agreeing, or a manifest row INCONSISTENT |
| 5 | Unresolved | a block UNRESOLVED |
| 6 | Partial or conditional | a block PARTIAL; a comparison not formed; term-scaled-only agreement; outside the qualified numerical regime |
| 7 | Agreement at every tested configuration, with undocumented assumptions or domain flags | every required block PASS, all comparisons formed and value-scaled, and column D has an UNDOCUMENTED row or a domain flag |
| 8 | Agreement at every tested configuration, contract documented | as 7 with no UNDOCUMENTED row and no domain flag |

No row is called complete verification. Rows 7 and 8 describe the configurations that were tested.

### 8.3 Denominators

Full population and evaluable models side by side in every table. PARTIAL, UNRESOLVED and unexecuted models are
never counted as agreement. No model is removed because of its result.

## 9. Numerical outcomes

The tolerance of A3 is unchanged: `s_r = max(U_r, |a|, |b|)`, pass at `1e-9 · s_r`, band to `1e-6 · s_r` with one
50-digit re-evaluation of side T, `U_r` from the SBML file alone, TORUS's term scale for diagnosis only. Nothing is
changed after the run starts.

Each comparison is recorded with one outcome:

| Outcome | Condition | Reported as |
| --- | --- | --- |
| Value-scaled agreement | `|a − b| ≤ 1e-9 · max(|a|, |b|)`, or both exactly zero | agreement at the tested configuration |
| Band, rounding | passes after the 50-digit re-evaluation | agreement at the tested configuration, labelled rounding in T |
| Term-scaled agreement only | passes under `s_r`, not under the value scale | conditional numerical agreement |
| Outside the qualified regime | term-scaled only, with `κ` above the largest value in the fixtures (3.0 for rates, 2,874.9 for derivatives) | outside qualified numerical regime |
| Not formed | non-finite value, failed readback, `U_r` unavailable | missing or partial comparison |
| Reference disagreement | R1 and R2 differ | UNRESOLVED |
| Discrepancy | T differs, references agree | FAIL |

Per model the report gives the count of each outcome per block, the largest `κ`, the number of configurations tested
and the number at which nothing could be formed. Eight finite points is the minimum for a block to receive a
verdict; it is no statement of coverage. A model reaches rows 7–8 of §8.2 only if every comparison at every tested
configuration was formed and is value-scaled or band-rounding.

One point where this draft departs from the review [proposed]: a value-scaled agreement is not downgraded for a
large `κ`. It passes a stricter test than the frozen one, and `κ` enters neither side of that test. The largest `κ`
is still printed beside it.

Limits that stay: no fixture had a strongly cancelled rate; the 50-digit path was triggered by an injected control
only; the exact-witness search has one positive fixture and no negative one; all numerical sides read SBML through
libSBML; one author wrote the hand values and the harness.

## 10. Execution and stop rules

Approved: cloud execution with the transfer it needs; 24 hours of machine time; primary census first; no threshold;
no redownload; no identifiability solver. The TORUS reconstruction that the audit requires (engine `load`,
`fix_exponents`, `weight`, `analyze`, and the exact census) is not an identifiability benchmark.

**Pass order** [proposed], each pass in file-name order, one result line per model:

1. Wrapper acceptance on the existing fixtures (§12, point 1).
2. Pass A, 626 models, v4.3: L0, manifest, L2-C. Exact algebra; this is the endpoint.
3. Pass B, 626 models, v4.3: Layer 1 numerical blocks.
4. Pass C: L1-G on the 1,058 files; Layer 3 on the 492 source instances.
5. Pass D, 625 models, v4.5: the diagnostic.

If the budget ends, the run stops where it is and coverage is reported. Other rules as in v0.1 §10: configurations
and seed as qualified; engine analysis limit 240 s; 900 s per model [proposed]; one retry only after a lost process;
a defect of the wrapper stops the run and goes to the owner; nothing is corrected silently; no result-dependent
exclusion.

## 11. Cost [estimate]

Unchanged in substance. Measured: 1,986 s for the 626 models in the saved v4.3 run on the Mac; 17 s for the 45
fixture files. Not measured: the harness on a cohort model. Guess: Pass A under one hour; Pass B 3 to 8 hours;
Pass C under two hours; Pass D as A and B together. Transfer from the Mac: about 12 to 15 MB.

## 12. Open points

**Implementation blockers.**

1. **New endpoint code has no expected values.** The cancelled-factor test (S2), movement (S5), certificates (S6),
   the two coordinate systems and the O-abs restriction are not computed by the frozen harness, and fixture set v3
   holds no expectation for them. The ruling "existing fixtures for wrapper acceptance" does not cover them.
   Proposal: a separate file of hand-derived expectations for these quantities on the 18 existing L2-C fixtures and
   on four small cases taken from this text (S2 cases 1, 2 and 4, and the example of §6.6), versioned and hashed
   before any wrapper code is written. It would be an acceptance test of new code. Fixture set v3 and its
   expectations are not changed and the harness is not requalified. Without it the new quantities come from
   untested code and would have to be labelled so.
2. **Wrapper acceptance with the v4.3 adapter cannot equal `results_v3.json` everywhere.** Engine v4.3 analyses the
   two fixture files `FG14_dynamic_species_in_exponent` (L2V4 and L3V1) that v4.4 and v4.5 exclude. By the frozen
   verdict rule their L1-G verdict is then FAIL. Expected outcome for the v4.3 adapter, written here before it
   exists: identical to `results_v3.json` except L1-G FAIL on those two files.
3. **E3 procedure** (§3.3) is specified and not yet coded. If it cannot reproduce item 3's hash on the fixtures, E3
   is dropped before the run and all 626 reconstructions rest on E1 and E2.
4. **No domain witness search.** Models with a cancelled, non-homogeneous factor stay "unresolved (domain)".

**Decisions still the owner's.**

5. Point 1: expectations file, or untested code with a label.
6. §3.1: engine v4.4 not run separately on the 626, on the strength of the line-by-line comparison.
7. §3.3 and §8.2: a panel difference alone (E2b) does not make a model a reconstruction discrepancy.
8. §9: value-scaled agreement not downgraded for `κ`.
9. §10: the pass order and the 900 s limit.
10. §3.1: whether the wording of the v4.4 specification entry about BIOMD 633, and the manuscript's exclusion
    tally, are checked. No record has been changed.
11. Freezing, after review of this draft: inventory, maps and protocol first; then expectations (if approved),
    wrapper and Julia extraction; the cohort run needs its own authorisation.

**Parked, not authorised.** Linear necessary conditions from infinitesimal invariance (S4d) as a structured upper
subspace for non-rational assignments. The principle is established mathematics; its value here depends on how many
of the at most 76 models end unresolved for that reason.

Nothing above is frozen or executed.
