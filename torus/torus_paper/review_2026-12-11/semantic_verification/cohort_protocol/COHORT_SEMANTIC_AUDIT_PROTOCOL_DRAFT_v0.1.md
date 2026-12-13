# TORUS — cohort semantic audit: protocol, DRAFT v0.1

Status: **draft, not frozen. No cohort model has been loaded into an engine, a reference simulator or Julia. No
identifiability function has been called.** Written 12 December 2026 in answer to the protocol-development directive
of 01:59 UTC. What was done to write it: a read-only inventory of the historical records (files hashed, counts taken,
symbol names matched against SBML identifiers by a naming rule). The engines, the manuscript, the census, CA-1,
patches 11–13, the failed check R1, the v1.0 qualification record, erratum E1, amendments A1–A3 and both fixture sets
are untouched. Nothing was committed to git.

Certainty labels used below: **[verified]** read or computed from the records in this session; **[proved]** a short
proof is given here and has been checked by its author only; **[proposed]** a choice of this draft that the owner
has not approved; **[estimate]** not measured.

## 0. Records made for this draft

Folder `torus_paper/review_2026-12-11/semantic_verification/cohort_protocol/`.

| File | SHA-256 | Content |
| --- | --- | --- |
| `cohort_inventory.py` (v0.2) | `53ec0d2461af6199278606e3be7d848b511fe41608556b772107c24a5b716910` | inventory script, standard library only |
| `COHORT_SOURCE_INVENTORY_v0.1.tsv` | `240799339d449c713667a6f0e9b8b56d1c4376f7f28cde1486fb09a1af4e45e4` | one row per source file, with hash |
| `COHORT_POPULATIONS_v0.1.json` | `13554a4accbf2b6e4e104663d5c94292fa647ac16a54e107e3c1f1e4d221b44c` | counts and provenance checks |
| `SYMBOL_MAPS_DRYRUN_v0.1.json` | `d72960c646f908dd134b195a8a3cef3cedcd59422ee5f4a71aafa3147ebfe6d9` | name-rule symbol maps, dry run |

The script was run twice on the Mac (once in the analysis kernel, once in the repository folder); the three outputs
are byte-identical. Version 0.1 of the script reported a missing provenance entry as a hash difference; v0.2 corrects
that and adds the check of the packaged snapshot. Only v0.2 outputs are kept.

## 1. Qualification and the frozen harness

The corrective fixture qualification v2.0 is accepted under A3. The harness of record is `HARNESS_v3.sha256`
(`2e05529cc835c4dfae20bb65447241c1aff05cfe93d9b4a99b946cb5b69e0267`): `run_qualification_v3.py` `0d01b8b4…`,
`sv_core.py` `9fdf534f…`, `sv_contract.py` `f6c7bc0f…`, `sv_export.py` `4e27d98b…`, `sv_scan.py` `cf33d8a6…`,
extraction script v3 `72d3cdc5…`. These files are frozen. No further fixture qualification is planned.

The six files written after the run of record were verified on the Mac on 12 December (report `7853f522…`, harness
hash list `2e05529c…`, receipt `c7393ce6…`, results `9254103a…`, log `cf34be59…`, run times `8e93a601…`). One layout
difference: the hash list names `extraction/julia_extraction_v3.jsonl`; on the Mac that file sits one level up, with
the recorded hash `c6b61d3d…`.

The cohort needs code the harness does not contain: a driver that walks cohort files instead of fixtures, builds side
T from a named engine file, reads the historical records, and writes one result line per model. This **cohort wrapper**
imports the five frozen modules unchanged, gets its own version number and hash, and is written only after this
protocol is approved. [proposed] Before the cohort it is run once on the 45 fixture SBML files and the 12 fixture
Julia files, and every block verdict must equal `results_v3.json`. That is an acceptance test of the wrapper with a
yes-or-no outcome. It is not a requalification of the harness and changes no fixture expectation.

## 2. Populations and provenance

### 2.1 What the records show [verified]

| Population | Count | Source of record | Role |
| --- | --- | --- | --- |
| SBML snapshot | 1,058 files | `biomodels_cache_ebi_full/`; digest of the `sha256  name` list `36276bf6…` | eligibility and exclusion accounting |
| Analysed by engine v4.3 | 628 | `lie/runs/ebi_user_full_v43/torus_results.jsonl` `2069cf2e…` | the run that computed the numbers |
| Census of record | 626 | `lie/runs/ebi_user_full_v44_derived/torus_results.jsonl` `7a3cfdfc…` | primary |
| Analysed by engine v4.5 | 625 | `lie/runs/ebi_user_full_v45/torus_results.jsonl` `502374c2…` | separate diagnostic |
| BIOMD 579 | 1 | `ok` in v4.3 and v4.4-derived, `timeout 240s` in v4.5 | the R1 exception; R1 stays failed |
| BM3 Julia sources | 450 files, 150 models × {S_abs, S_panel, S_rel} | `bm3_sijl/`; frozen digest `be072758…` reproduced | comparator fidelity |
| BM2-B Julia sources | 42 files, 21 models × {S_abs, S_rel} | `bm2b_sijl/`; frozen digest `8e8dd237…` reproduced | comparator fidelity |

- 628 − 626: BIOMD 225 and 236, `ok` under v4.3 and `skipped: dynamic species in an exponent` under v4.4-derived and
  v4.5. 626 − 625: BIOMD 579 only. No model is analysed by a later version and not by an earlier one.
- Not analysed in the census of record: 432 files (423 skipped, 7 timeouts, 2 crashes).
- All three runs cover the same 1,058 file names, and every hash recorded in a run equals the file's hash today.
- The packaged copy `torus/biomodels_cache_ebi_full.tar.xz` (`f683b137…`) holds the same 1,058 files, byte for byte.
- All 150 BM3 models are in the 626 and in the 625. All 21 BM2-B models are in the 626. Sixteen BM2-B models are also
  BM3 models, and the 32 files with the same name are byte-identical in the two folders. **460 distinct model files.**
- The second copies (`torus/bm3_sijl`, `torus/bm2b_sijl`, `lie/bm2/bm2b_sijl`, `local863`) are byte-identical to the
  first. Every frozen hash checked (engines, generators, manifests, export records, Part A results, item-3 results)
  matches its freeze file.

### 2.2 Corrections to the premises of the directive

1. **No census-of-record system was saved.** A census record holds dimensions, ranks, panel names and check results.
   It holds no kinetic expressions, no weight matrix and no basis of the algebra. Side T is therefore a
   reconstruction in every one of the 626 models, and is labelled so everywhere. Section 3 says what a
   reconstruction can be checked against.
2. **The 626 numbers were computed by engine v4.3** (`f50f5049…`). Engine v4.4 (`21131e7b…`) contributed the
   exclusion of two models; the v4.4-derived file was derived from the v4.3 run without a rerun. Engine v4.3 has
   never been loaded by the harness; the qualification compared loaders v4.4 and v4.5 on fixtures only.
3. **"45 BM2-B Julia sources" is a count of `.jl` files, and it was mine** (blocker 3 of the qualification report).
   The folder holds 42 model files, one runner script (`run_bm2b.jl`, no model in it) and two local-identifiability
   copies for BIOMD 863 whose model blocks are identical to the frozen files. The comparator population is 42.
4. **The two generators differ.** BM2-B was generated by engine v4.3 through `bm2b_strikepy.translate`, which turns
   floating-point values into rationals with `nsimplify`. BM3 was generated by engine v4.4 through the
   declared-literal loader of the ODE-level comparison (`ode_scaling.py`, `94003284…`) with exact rationals.
5. **112 of the 1,058 SBML files have no entry in the cache's `provenance.json`** (946 entries, each with URL, hash
   and size; no entry disagrees with its file). 89 of the 112 are in the census of record. For these files the
   earliest record of content is the hash written by the v4.3 run. The download URL and time are not on record.
6. **No Julia environment was recorded when BM3 ran.** The BM3 specification states StructuralIdentifiability.jl
   v0.5.34 "as BM2-B". BM2-B has a package log (`lie/bm2/sijl_user_run1/sijl_version.txt`: Julia 1.13 default
   environment, v0.5.34). The first hash of that environment's `Manifest.toml` is the one taken on 12 December
   (`e6f3fd8b…`). Whether the environment changed between October, 2 December and 12 December is not on record.
7. **StrikePy inputs are not in the repository.** Only `bm2b_strikepy_runs/bm2b_results.jsonl` is. Decision E5 of
   v0.3 then applies: the StrikePy comparator is reported as missing historical evidence.

## 3. Side T: reconstruction and what it can be checked against

**Primary side T** [proposed]: engine v4.4 (`21131e7b…`), functions `load`, `fix_exponents`, `analyze`, on the 626
models. **Diagnostic side T**: engine v4.5 (`7cf19f2b…`) on its 625 models, in separate tables. A model-by-model
difference table between the two is reported; no number is merged.

**Correspondence block L0** (new, in the wrapper), run before any other block on a model:

| Check | Against | Strength |
| --- | --- | --- |
| L0-a file hash | hash in the census record | identity of the input |
| L0-b scalars: `dim_g`, `param_acting_dim`, `n_constraints`, the rank fields, both regimes | the saved v4.4-derived record | necessary, not sufficient: two different subspaces can have the same dimensions |
| L0-c panel names | saved `greedy_set`, `abs_panel_theoremA` | necessary, not sufficient |
| L0-d lattice fingerprint: side T's algebra as an integer lattice, brought to the normal form of `ode_scaling.py` and hashed | `hnf_sha256` saved by item 3 | equality of lattices, hence of subspaces, where it applies |

The saved fingerprint is the hash of the ODE-level algebra's basis in item 3's normal form. 474 of the 626 models
have one (139 are non-rational and 13 further rational models have none). In 470 of the 474 the item-3 record states
that TORUS's algebra equals the ODE-level one, so there the fingerprint also identifies TORUS's algebra and L0-d
applies. For the other 156 models the reconstruction is checked on scalars only. This number is reported next to
every result of the audit. [verified counts; proposed block] Whether the wrapper can reproduce item 3's normal form
exactly from side T's algebra is to be confirmed on the fixtures when the wrapper is written. If it cannot, L0-d is
dropped before the run, the protocol says so, and all 626 reconstructions are checked on scalars only.

A failed L0 check stops the other blocks for that model in that table. The model is reported as "reconstruction does
not correspond to the saved record" and stays in the denominator.

**Engine v4.3** [proposed]: loaded only to compare its `load` output with v4.4's on the 626 models (symbols, kinetic
expressions, stoichiometry, values), as a provenance block L0-e. Its `analyze` is not rerun. A difference is reported
and is not repaired.

## 4. Declared symbol maps

### 4.1 Rule [proposed]

The map is built from names alone. It never reads an equation and never searches for an assignment that makes two
systems agree. Inputs: the identifiers in the SBML file, read with the standard XML parser; the symbol lists of the
export record (`predictions.json`: `all_states`, `all_params`); the identifiers in the `@ODEmodel` block.

| Julia symbol | Bound to | Role |
| --- | --- | --- |
| `x_<id>` | species `<id>` | state |
| `c_<id>` | species `<id>` | observation gain of that species; no SBML object |
| `p_<id>` | global parameter `<id>` | kinetic parameter |
| `p_<id>` | species `<id>` | species value used as a parameter; the attribute found (`boundaryCondition`, `constant`, neither) is recorded |
| `p_<rid>__<lid>` | local parameter `<lid>` of reaction `<rid>` | kinetic parameter |
| `p_<id>` | compartment `<id>` | recorded as a candidate so that it is seen; the manuscript treats compartment sizes as known |
| `y<k>` | output `k` | matched by its expression in block L3-G, not by name |

Every candidate the rule allows is listed. Exactly one candidate: **bound**. None: **missing**. More than one:
**ambiguous**. Two symbols bound to one object in the same role: **many-to-one**. A token that fits no prefix:
**unrecognised**. A symbol in the source and not in the export record, or the reverse: listed. A symbol that is not
bound is never bound by hand. In the audit an unbound symbol makes the affected blocks PARTIAL (decision O5); a
many-to-one binding is a binding defect.

Initial-condition quantities: the historical sources declare none. Every initial state is a free unknown of
StructuralIdentifiability.jl. The map has no row for them and says so.

### 4.2 Dry run [verified]

| | BM3 | BM2-B |
| --- | --- | --- |
| files | 450 | 42 |
| symbol occurrences | 7,936 | 795 |
| bound | 7,936 | 793 |
| of which species value used as a parameter | 165 (135 boundary, 30 constant) | 16 (2 boundary, 14 constant) |
| missing, ambiguous, many-to-one | 0, 0, 0 | 0, 0, 0 |
| unrecognised | 0 | 2 |
| files fully bound | 450 | 40 |

The two unrecognised tokens are the identifier `log` in `BIOMD0000000012_S_rel.jl` and `BIOMD0000000012_S_abs.jl`.
It is a function name, not a symbol. BM3 excluded BIOMD 12 for a non-rational constant. Nothing further was
examined; what those two files compute is a question for block L3, not for the map.

This dry run shows that names resolve. It shows nothing about whether the equations agree.

### 4.3 Freezing

The maps are regenerated by the frozen script, hashed, and frozen together with the source inventory before the
Julia extraction is run. The dry-run file is not the frozen file.

## 5. Julia extraction (prepared, not run)

Script: extraction script v3 (`72d3cdc5…`), unchanged. It evaluates only the `ode = @ODEmodel(...)` block and calls
no identifiability function. Inputs: the 450 BM3 files and the 42 BM2-B files, each read from its original folder,
plus the two `local863` copies. `run_bm2b.jl` is not passed to it; block L3-A records its hash only.

Commands for the owner, to be run only after the inventory and maps are frozen:

```
cd /Users/nour/Desktop/Springer/Pathway_Identifiability/github.pathway
~/.juliaup/bin/julia --startup-file=no torus_paper/review_2026-12-11/semantic_verification/fixture_qualification_v3/julia/extract_models.jl torus_paper/review_2026-12-11/semantic_verification/cohort_protocol/julia_extraction_bm3.jsonl bm3_sijl/BIOMD*.jl
~/.juliaup/bin/julia --startup-file=no torus_paper/review_2026-12-11/semantic_verification/fixture_qualification_v3/julia/extract_models.jl torus_paper/review_2026-12-11/semantic_verification/cohort_protocol/julia_extraction_bm2b.jsonl bm2b_sijl/BIOMD*.jl bm2b_sijl/local863/BIOMD*.jl
```

Environment evidence [proposed], read-only, at any time:

```
stat -f "%Sm %N" -t "%Y-%m-%d %H:%M:%S" ~/.julia/environments/v1.13/Manifest.toml ~/.julia/environments/v1.13/Project.toml
shasum -a 256 ~/.julia/environments/v1.13/Manifest.toml
```

If the manifest was last modified before 2 December 01:57 UTC, the environment hashed on 12 December is the one in
place when BM3 ran. That would be evidence, not proof. Without it the environment is reported as "package version
matched by declaration; manifest not recorded at run time", separately for BM3 and BM2-B.

Kept apart for every source file, as the directive asks: source fidelity (L3-A, the hash against the frozen
digest; L3-D, the parser's reading against the model Julia built); Julia model construction (L3-C); symbol binding
(L3-B); equation equivalence with side T as rational functions (L3-E); numerical agreement of the Julia model with
the two reference simulators, which does not involve TORUS (L3-F); domain equivalence (the flag of v0.3, 4.4);
observation-model equivalence (L3-G); call-contract equivalence (L3-H: the function called and its arguments, in
particular that no initial condition is declared known).

Side T for L3-E is the engine that generated the file: v4.4 for BM3, v4.3 for BM2-B, each through the frozen harness
function. A difference in a numerical constant is reported with both exact values; it is not reclassified as
rounding.

## 6. Primary endpoint: survival of scaling certificates under initial assignments

### 6.1 Objects

For a model `m`, let `Z` be TORUS's coordinates (dynamic species and unknown parameters) and `g ⊂ R^Z` the detected
algebra, reconstructed as in Section 3. For `w ∈ R^Z` the scaling is `T_λ^w(z)_i = λ^{w_i} z_i`, `λ > 0`. A scaling
of a species acts on its whole trajectory, hence on its initial value.

`C` is a set of admissible configurations (initial states and parameters) fixed by a **contract**. The
constraint-compatible algebra is

    h(C) = { w ∈ g : T_λ^w(C) = C for every λ > 0 }.

`π` is the projection on the parameter coordinates of `Z`. The endpoints are

    Δd   = dim g − dim h,
    Δd_π = dim π(g) − dim π(h),
    R    = dim π(h) / dim π(g)      (defined only when dim π(g) > 0).

### 6.2 The contracts, fixed before any run

**In scope:** the `initialAssignment` elements of the SBML file, read as constraints on admissible initial
configurations (v0.3, Section 3.1). They are not imposed along the trajectory.

| Contract | Constraint set | Label |
| --- | --- | --- |
| K-relaxed | none; every parameter and initial state free | the historical contract; `h = g` by definition |
| K-IA(a) | initial assignments whose expression contains an unknown; a value-setting target stays free | [proposed] **primary**; it matches "Every parameter, boundary-species value and initial state is unknown" |
| K-IA(b) | as (a), and a value-setting target with a nonzero determined value gets weight zero | secondary, the strict reading |

For each contract two observation settings are reported in the same coordinates: no observation constraint (the
algebra `g` itself, which is the setting of the census's parameter-acting dimension), and all concentrations
absolute (`g ∩ {w_x = 0}`, `h ∩ {w_x = 0}`). Panels are not part of the endpoint. [proposed]

**Out of scope, with the reason written here:**

- *Numerical initial values treated as known.* That is a different experiment. A known nonzero initial value of
  species `x` forces `w_x = 0`, exactly as an absolute measurement of `x` at time zero would; a known value of zero
  forces nothing, because zero is preserved by every scaling. It is not what an initial assignment says, and it
  contradicts the declared contract. It is not computed.
- *Assignment rules.* They are substituted into the kinetic laws and are part of the dynamics checked in Layer 1.
- *Steady state.* Reported separately, with only the assignments free of species initial values (A1). It is a
  convention of the formal covariance analysis, not an analysis of identifiability at equilibrium.

Auxiliary symbols (a quantity that occurs only in initial assignments) are handled by rule A1: dependent ones are
eliminated first; the diagonal-extension subspace is reported as a certified subspace and never as the exact one.

### 6.3 Four statements the endpoint rests on

**S1. `h(C)` is a linear subspace of `g`.** [proved] `T_λ^{w+w'} = T_λ^w ∘ T_λ^{w'}` and `T_λ^{cw} = T_{λ^c}^w`.
If both `w` and `w'` map `C` onto itself for every `λ`, so do `w + w'` and `cw`; `0` does. *Assumption on which it
depends:* the scaling must be defined on every quantity that occurs in `C`. This is exactly the point where the
diagonal extension and the elimination differ, and why they are reported separately. *Most vulnerable step:* none in
the algebra; the risk is in applying it to a `C` whose symbols are not all in `Z`.

**S2. Exactness for explicit rational assignments.** [proved, under the stated assumptions] Let the relations left
after elimination be `y_j = E_j(z)`, `j = 1..k`, with every `E_j = P_j / Q_j` a rational function in lowest terms,
every symbol of `z` a free unknown of the contract, no `y_j` occurring in any `E_i`, and `C` the graph over an open
set. Then `w` preserves `C` for every `λ` if and only if, for each `j`, all monomials of `P_j` have one weight `a_j`,
all monomials of `Q_j` have one weight `b_j`, and `a_j − b_j = w_{y_j}`.
*Proof.* Invariance of a graph is equivariance of the map, component by component:
`P(λ^w z) Q(z) = λ^{w_y} P(z) Q(λ^w z)` on an open set, hence as polynomials. `P` and `Q` are coprime, so `P`
divides `P(λ^w z)`; the degrees are equal, so `P(λ^w z) = c(λ) P(z)`, which forces `λ^{w·α}` to be the same for
every monomial `z^α` of `P`. The same holds for `Q`. The converse is direct.
*Where it fails, by example:* (i) not in lowest terms: `y = x(x+1)/(x+1)` is homogeneous as a function and not
monomial by monomial as written; (ii) an implicit relation: on positive values `(x − y)(x + y + 1) = 0` is the line
`x = y`, preserved by `w = (1,1)`, while the polynomial is not homogeneous; (iii) a symbol that is not free, or a
non-rational `E`. In all three the harness claims sufficiency only. Rationality alone is never taken as necessity.

**S3. `0 ≤ Δd_π ≤ Δd`.** [proved] `dim π(V) = dim V − dim(V ∩ ker π)` for `V = g` and `V = h`, and
`h ∩ ker π ⊆ g ∩ ker π`. A constraint can remove a direction that moves only states and leave `Δd_π = 0`. The audit
checks this inequality on every model as an internal consistency test.

**S4. What bounds do and do not decide.** [proved] Suppose `L ⊆ h ⊆ U ⊆ g` with `L`, `U` subspaces.
- Parameter `j` is **retained** if some vector of `L` has a nonzero `j` coordinate.
- Parameter `j` is **lost within the detected scaling** if every vector of `U` has a zero `j` coordinate and some
  vector of `g` does not.
- Otherwise it is **unresolved**.
- A bound on `dim h` without a subspace `U` proves no loss: `span(1,0)` and `span(1,1)` have the same dimension and
  different support.
- An exact witness shows one direction outside `h`. Any number of witnesses gives at most `dim h ≤ dim g − 1`: in
  `g = R²`, the witnesses `(1,0)` and `(0,1)` are both consistent with `h = span(1,1)`. So an unresolved interval is
  closed by witnesses only when `dim L = dim g − 1`; then `h = L`. In every other unresolved model the interval
  stays open, whatever the number of witnesses.

Verdicts under the owner's verification rules: S1, S3, S4 proven within their assumptions; S2 conditionally valid
(explicit form, lowest terms, free symbols, open domain). Confidence limit: the proofs are elementary and were
checked by their author only.

### 6.4 What is computed per model, regime, contract and observation setting

`L` is the certified compatible subspace of the frozen `sv_contract.l2c`. `U = L` when the status is "certified
compatible" (then `L = g`) or "demonstrated reduction" (S2 applies). Otherwise the status is "unresolved": `U = g`,
with the dimension cap `dim g − 1` if an exact witness exists.

Reported: `dim g`; `dim L`; the upper bound on `dim h`; `dim π(g)`; `dim π(L)`; the upper bound on `dim π(h)`,
which is `min(dim π(U), cap)`; `Δd` and `Δd_π` as intervals; `R` as an interval; the parameter support of `g`; the
retained, lost and unresolved parameters by S4; the parameters that are targets of an in-scope assignment
(**removed from the independent target set** under that contract, reported as their own list and also kept in the
common coordinates); the class of every assignment (v0.3, 3.2); the witness, if any, with algebra membership,
starting point and exact violation; the change-of-basis invariance check; the check of S3.

Where the status is unresolved the certified lower bound is never printed as the dimension.

### 6.5 Aggregates, fixed in advance

Over the 626 (and separately the 625), per contract and observation setting, dynamic regime:

1. Number of models with at least one initial assignment in scope; number with none (`h = g` trivially).
2. Number of models by status: certified compatible, demonstrated reduction, unresolved.
3. Distribution of `Δd` and `Δd_π`, with interval ends.
4. Among models with `dim π(g) > 0` (582 in the saved records, to be recomputed): models with `R = 1` certain,
   `R < 1` certain, `R` undecided; the pooled ratio `Σ dim π(h) / Σ dim π(g)` as an interval.
5. Parameter counts: retained, lost, unresolved, removed from the target set.
6. The same for the 156 models whose reconstruction is checked on scalars only, shown apart.

There is no pass criterion and no threshold. "High retention", "structured loss" and "extensive inconsistency" have
no cut-off in this protocol and are not used as result labels. [proposed] If the owner wants them as labels, the
cut-offs are written here before the run.

### 6.6 What the endpoint does not establish

- It is computed inside TORUS's algebra with TORUS's weight calculus (v0.3, Section 2, "Standing"). It has no
  independent comparator: the Julia sources leave every initial condition free, so Layer 3 cannot test it.
- A retained certificate is a scaling symmetry of the constrained model. It shows non-identifiability of the moved
  parameters under that contract only together with an observation setting that the scaling leaves unchanged.
- A lost certificate does not make a parameter identifiable. It removes one certificate of non-identifiability.
- "Unresolved" can over-count: a free quantity that occurs in one assignment only may impose nothing at all once it
  is projected out. Deciding that is method development and is not done here.
- The hand-derived expectations that qualified block L2-C cover 18 fixtures and have the same author as the harness.

## 7. Blocks per population

| Population | Blocks | Side T |
| --- | --- | --- |
| 1,058 snapshot | L1-G scanner against the historical eligibility record | v4.4-derived statuses (primary table); v4.5 statuses (separate table) |
| 626 census of record | L0, L1-A…L1-F, L1-H, Layer 2 manifest, L2-C | v4.4, reconstructed |
| 625 diagnostic | the same | v4.5, reconstructed |
| 450 BM3 files | L3-A…L3-H | v4.4 export |
| 42 BM2-B files, 2 local copies, 1 runner | L3-A…L3-H; hash only for the runner | v4.3 export |

L1-G: a scanner–engine disagreement is UNRESOLVED and the file stays in the denominator (owner's decision). Both
verdicts, the construct, its location and the engine version are kept. Known before any run, from the records and
the frozen reason table: 12 of the 432 non-analysed files carry a status the table does not claim (2 "unknown
function LOWER_BOUND", 1 "symbolic exponent", 7 timeouts, 2 crashes). By the frozen rule they are PARTIAL. The table
is not extended. Agreement between scanner and engine is not proof of SBML compliance.

## 8. Reporting

### 8.1 Block level

Every block verdict (PASS, FAIL, PARTIAL, UNRESOLVED, NOT APPLICABLE), every count of comparisons formed and not
formed, every flag and every example is kept per model in the result file. Nothing is summarised away.

### 8.2 Model-level categories [proposed]

One exclusive summary per model and table, taken as the first row that applies:

| Order | Category | Condition |
| --- | --- | --- |
| 1 | Execution failure or missing historical evidence | a required block did not run to a verdict (time limit, crash, missing file or record), or L0 failed |
| 2 | Confirmed semantic discrepancy | a Layer 1 block FAIL with the two references agreeing with each other, or a manifest row INCONSISTENT |
| 3 | Comparator export inconsistency | FAIL in L3-A, L3-B, L3-D, L3-E, L3-F, L3-G or L3-H |
| 4 | Unresolved discrepancy | a block UNRESOLVED |
| 5 | Partial verification | a block PARTIAL, or agreement that is term-scaled only (Section 9) |
| 6 | Complete semantic agreement | every required block PASS at full coverage |

Flags, not exclusive, shown beside the summary: undocumented modelling assumption (a manifest row UNDOCUMENTED);
domain mismatch; unsupported or excluded construct; constraint-induced scaling reduction (demonstrated, with the
contract); unresolved constraint compatibility.

Numerical agreement (Layer 1) and exact symbolic equality (Layer 3) are in separate columns and are never added.

### 8.3 Denominators

Every table gives the count over the full population and over the evaluable models, side by side. PARTIAL,
UNRESOLVED and unexecuted models are never counted as agreement. No model is removed because of its result.

## 9. Numerical limits and adjudication

The tolerance of A3 is kept without change: `s_r = max(U_r, |a|, |b|)`, pass at `1e-9 · s_r`, band to `1e-6 · s_r`
with one 50-digit re-evaluation of side T, `U_r` from the SBML file alone, TORUS's own term scale for diagnosis only.
No constant is changed after the cohort run starts.

| Situation | Treatment, fixed here |
| --- | --- |
| Strong cancellation | `κ` recorded per comparison. A comparison that passes under `s_r` and would not pass relative to `max(|a|, |b|)` is counted as **term-scaled agreement**. [proposed] A quantity needs value-scaled agreement at 8 or more of its points (the existing minimum of finite points) for its block to count toward category 6; otherwise the model is category 5 with the flag "term-scaled only". The fixtures reached `κ = 3.0` for rates and `2,874.9` for derivatives; agreement beyond those values is outside the qualified range and is labelled so. |
| `U_r` not available | L1-C PARTIAL for that model |
| Non-finite values | the point is skipped and counted; fewer than 8 finite points makes the block PARTIAL |
| Failed readback | comparisons at that configuration are not formed; the blocks that need them are PARTIAL |
| Band evaluations | counted and listed; PASS only with the label "rounding in T's double-precision evaluation" |
| References disagree with each other | UNRESOLVED; no third opinion is sought after the fact |
| Exact witness | accepted only with algebra membership, admissibility of the starting point and exact violation, as in A3; a numerical observation never tightens an interval |

Limits that stay: no fixture had a strongly cancelled rate; the 50-digit path was triggered by an injected control
only; the exact-witness search has one positive fixture and no negative one; all numerical sides read SBML through
libSBML; one author wrote the hand values and the harness.

## 10. Execution and stop rules [proposed]

- **Configurations.** As qualified: 12 positive points per file in three families (unit, model, wide) plus the
  targeted points, deterministic in the file name and the frozen seed `20261212`; relaxed and constrained
  configurations as in A1, part C.
- **Order.** File name order. One result line per model, written when the model ends, so that a run can resume.
- **Time limits.** Side T's analysis keeps the engine's 240 s rule. [proposed] The whole pass on one model has a
  wall-clock limit of 900 s. A model that exceeds a limit is category 1 and is not retried.
- **Retries.** One retry, only when the process was ended by the host (a lost kernel), never after a time limit or
  an error of the code. Each retry is logged.
- **Defects.** A defect of the wrapper found during the run stops the run. It is recorded, and the owner decides.
  No fix is applied silently and no completed result is discarded.
- **Frozen before the run:** this protocol, the wrapper and its hash, the source inventory, the symbol maps, the
  Julia extraction, the table-building script. The results are reported whichever way they come out.
- **Not done:** no identifiability function; no engine, manuscript, census, CA-1 or R1 change; no correction of a
  historical record; no new benchmark; no constraint-aware extension of the method.
- **Compute budget.** [proposed] 24 hours of machine time in total. If it is used up, the run stops and coverage is
  reported.

## 11. Cost [estimate]

Measured: the saved census run took 1,986 s for the 626 analysed models on the Mac (median 1.3 s, 90th percentile
5.5 s, maximum 189 s) and 3,855 s for all 1,058 files; the v4.5 run took 2,727 s for 625. The fixture run of record
took 17 s for 45 small files. The 626 models have a median of 11 reactions (90th percentile 51, maximum 576).

Not measured: the harness on a cohort model. A guess, from the two references, 12 points and the exact comparison:
3 to 8 hours for the 626, as much again for the 625, minutes for the 1,058-file scan, under an hour for the 492
Julia comparisons, 5 to 20 minutes for the extraction on the Mac. Timing a few cohort models first would be cohort
execution and has not been done.

Where it runs: the two reference engines are installed in the cloud workspace, not on the Mac. Running there needs
the snapshot (the 10.4 MB archive), the Julia sources and the records (under 5 MB, less when compressed) uploaded
from the Mac, about 12 to 15 MB of the Mac's data allowance. Long jobs run in the background and are reported when they
end.

## 12. Decisions that remain the owner's

1. Side T: engine v4.4 as the primary reconstruction, v4.5 as a separate diagnostic, v4.3 loaded for a
   loader comparison only (Section 3).
2. Block L0 and the rule that a model whose reconstruction fails correspondence stops there and stays in the
   denominator.
3. The BM2-B population: 42 model files, with the two local copies and the runner listed apart (Section 2.2).
4. The primary contract K-IA(a), with K-IA(b) secondary; numerical initial values treated as known left out; the two
   observation settings; panels left out (Section 6.2).
5. No cut-offs and no scenario labels in the results, or cut-offs written before the run (Section 6.5).
6. The wrapper acceptance test on the existing fixtures (Section 1).
7. The model-level categories and their order (Section 8.2).
8. The term-scaled agreement rule (Section 9).
9. Time limits, the retry rule and the 24-hour budget (Section 10).
10. Running in the cloud workspace, with the upload it needs (Section 11).
11. The environment evidence commands, and how BM3's environment is described if the manifest is newer than the run
    (Section 5).
12. The 112 files without a provenance entry: reported as a limitation of the snapshot, or re-downloaded and
    compared by hash, which would use network data and is not proposed here.
13. Freezing: the inventory, the maps and this protocol are frozen by the owner; the Julia extraction and the wrapper
    come after that; the cohort run needs its own authorisation.

Nothing above is frozen or executed.
