# TORUS — cohort semantic audit: protocol draft v0.2, amendment A1

12 December 2026, in answer to the conditional approval of 02:55 UTC. Draft v0.2 (`bdb18bd4…`) is unchanged and
stays in force except where this amendment says otherwise. Where they differ, A1 governs. **Nothing is frozen. No
wrapper code exists. No engine, reference simulator, harness or Julia was run.** Work done: three passages of two
engine files and the manuscript read; twelve small SBML case files written with libSBML; expectations derived by
hand. No git commit.

## 1. Change ledger

| # | v0.2 passage | Change | Directive |
| --- | --- | --- | --- |
| 1 | §6.1 ambient domain | Coordinates are split by the contract; fixed-zero coordinates are allowed; openness is required in the free coordinates only | M1 |
| 2 | §6.3 S5, "N₀ is empty under K-IA(a)" | Withdrawn. Three movement statuses | M2 |
| 3 | §6.4 intervals | The cap enters every interval, per regime and per projection | M3 |
| 4 | §6.5 population P3 | Recomputed for each observation regime | M3 |
| 5 | §6.3 S2, cancelled factors | Replaced by restriction polynomials collected before simplification, through nesting and substitution; treatment under relaxation stated | M4 |
| 6 | §6.3 S6 | Assumptions on the dynamics written out | M5 |
| 7 | §4, BIOMD 12 expectation | Withdrawn. The stage of any error is recorded | reporting |
| 8 | §9, band outcome | A 50-digit re-evaluation is itself classed value-scaled or term-scaled | reporting |
| 9 | §3.3, §8.2, E2b | Separate discrepancy count; E2 is not called matched where E2b differs | A.3 |
| 10 | §12 points 1–3 | Expectations v1 written; v4.3 adapter consequences derived; E3 qualification steps fixed | A.1, A.7, C |
| 11 | §6.4 witness search | Run inside `U`, and inside each restricted `U_O` | follows from M3 |
| 12 | §6.2 steady state | New endpoint quantities are computed for the dynamic regime only | own proposal |
| 13 | §3.1 BIOMD 633 | Read-only finding recorded | A.6 |
| 14 | §6, interpretation | The endpoint is a modelling-contract robustness audit | D |

## 2. Rulings recorded

Expectations file mandatory. Engine v4.3 primary; no second v4.4 census. E2b panel differences counted apart. A
value-scaled agreement is not downgraded for a large cancellation indicator, which is still printed with the
fixture-coverage limit. Pass order A to D, 900 s per model, 24 hours in total. E3 approved subject to §8. R1 stays
failed. The infinitesimal compatibility conditions stay parked. No freezing and no cohort run.

## 3. Mathematical amendments

### 3.1 Ambient domain (replaces the definition of `Ω` in §6.1) — M1

Under a contract the coordinates of `Z` fall into four classes: **free** (`F`: independent unknowns), **dependent
targets** (`Y`), **fixed at a nonzero value** (`V`, contract b only) and **fixed at zero** (`N`, contract b only).
`Ω_F` is a non-empty open set of values of the free coordinates that every positive diagonal scaling maps to
itself. Fixed coordinates are replaced by their values in every expression before anything else. Then

    C = { (z, E(z), c_V, 0_N) : z ∈ D },      D = { z ∈ Ω_F : no restriction polynomial vanishes at z }.

`C` need not be open in the full space, and a coordinate fixed at zero does not empty it. S2 needs `D` to be
non-empty; `D` is then `Ω_F` minus a proper algebraic set and has non-empty interior in the free coordinates, which
is what the polynomial identity in the proof uses. If a restriction polynomial is identically zero, `D` is empty and
the model is reported as "no admissible configuration".

### 3.2 Domain restrictions (replaces "cancelled factors" in S2) — M4

Restrictions are collected from the expression **as written in the SBML file**, before any simplification, by
recursion on the expression tree: a symbol or number has none; a sum, product or positive integer power has those
of its parts; a quotient `a/b` has those of `a` and of `b`, and the numerator of `b` in lowest terms; a negative
integer power is a quotient. Constants are dropped.

*Why this is enough* [proved]. By induction, the reduced denominator of an expression divides a product of its
restriction polynomials, and on the set where they are all nonzero the written expression is defined and equals its
reduced form. For `a/b`: on the common domain `b` equals its reduced form, so `b ≠ 0` exactly where the numerator
of `b` is nonzero, and the reduced denominator of `a/b` divides the product of the denominator of `a` and the
numerator of `b`.
*Example.* `1/(1/(x − 1))` reduces to `x − 1` and has the restriction `x − 1` from the inner quotient.

Further rules:
- **Substitution.** When an auxiliary target is eliminated, its expression is inserted as written, so its
  restrictions are collected with those of the expression that uses it. The restrictions of every assignment in
  scope belong to `D`, whether or not its target is used elsewhere.
- **Test.** `U` is defined by graph equivariance (G) as in v0.2. `L` is the part of `U` under which every
  irreducible factor of every restriction polynomial is weighted-homogeneous. Factors of the reduced denominators
  pass automatically.
- **What the walker does not read.** It reads sums, products, quotients, integer powers, numbers and symbols. Any
  other node (a function, a non-integer power, a piecewise expression, a call to a function definition, a symbol
  defined by a rule) is treated as one atom of weight zero, and in `L` every unknown below that node is given weight
  zero. This is sufficient and can be too strict. If even that cannot be applied, domain compatibility is
  unresolved and `L` gives weight zero to every unknown of the assignment.
- **Relaxation.** Under K-IA(a) a value-setting assignment is removed as a whole: its target is free and the
  restrictions that come only from it are not imposed. Under K-IA(b) they are imposed.
- No witness is searched for a domain. A model with `L ⊊ U` for this reason is "unresolved (domain)".

### 3.3 Movement (replaces the last three sentences of S5) — M2

The statement about orbits stands. The claim that no coordinate is identically zero under K-relaxed and K-IA(a) is
withdrawn: it assumed a classifier that recognises every identically zero expression, which is not available for
non-rational expressions (`y = |x| − x` on `x > 0`). Each parameter coordinate has one status under a contract:

| Status | When | Consequence |
| --- | --- | --- |
| Movement certified | free coordinate; target of an explicit rational assignment whose reduced numerator is not the zero polynomial; target fixed at a nonzero value | a nonzero weight moves it at every configuration where it is nonzero |
| Identically zero | target assigned zero; target of an explicit rational assignment that reduces to zero | no scaling moves it |
| Unresolved | target of a non-rational assignment, or of one that keeps an auxiliary quantity | movement is not assumed |

`pi_moving`: the lower end uses the parameters with certified movement, the upper end those not identically zero.

### 3.4 The cap in every interval (adds to §6.4) — M3

If `L ⊆ h ⊆ U` and `dim h ≤ c`, then for every coordinate projection `ρ`

    dim ρ(L) ≤ dim ρ(h) ≤ min{ dim ρ(U), c },

because `dim ρ(h) ≤ dim h`. This is applied to the common projection, the independent-target projection and the
movement projection, in each observation regime. For O-abs: `c_O = min(c, dim U_O − 1)` if the witness lies in
`U_O`, and `c_O = c` otherwise, since `h ∩ g_O ⊆ h`. The ratio is
`R ∈ [dim π(L_O), min{dim π(U_O), c_O}] / dim π(g_O)`.

The witness search of the frozen harness is run on a basis of `U`, not of `g`, and again on `U_O`. A witness outside
`U` says nothing about `U`.

Population P3 (§6.5) is defined per regime as `dim π(g_O) > 0` in the reconstruction. The saved count of 582
belongs to the unrestricted algebra and is not reused for O-abs.

### 3.5 S6, assumptions written out — M5

A compatible direction `w` gives a non-identifiability certificate for parameter `j` at an admissible configuration
`c` under a regime only if all of the following hold. The audit establishes (b) and (e); it takes the others from
the manuscript or from the regime's definition and does not prove them.

- (a) `w` is a symmetry of the differential equations: the scaled trajectory solves the system with the scaled
  parameters. This is the manuscript's proposition.
- (b) `w ∈ L`, so the scaled configuration is admissible under the contract.
- (c) The scaled trajectory stays in the domain of the right-hand side, and solutions through the configurations
  concerned exist and are unique on the time interval considered.
- (d) The outputs are unchanged: `w_x = 0` for every observed species (O-abs), or each gain is a free unknown used
  in one output only and scaled with weight `−w_x` (O-rel).
- (e) `w_j ≠ 0` and the `j` coordinate of `c` is nonzero.

A statement about generic configurations additionally needs the `j` coordinate to be nonzero on a dense open subset
of the admissible set, which is the "movement certified" status of §3.3. Invariance of the initial-assignment graph
alone proves none of (a), (c), (d).

## 4. Reporting amendments

- **Julia, BIOMD 12.** The expectation of v0.2 is withdrawn. The historical file records an error text for both
  files and does not record whether it arose while the model was constructed or in the later call. The extraction
  constructs models only. It records, for every file, whether construction succeeded and, if not, the error text.
  Construction failing with the historical text is reported as "same error text at construction; historical stage
  not on record". Construction succeeding is reported as "constructed; the historical error arose downstream", and
  the file then goes through blocks L3-D to L3-H like any other.
- **High-precision re-evaluation.** After the 50-digit re-evaluation of side T the comparison is classed again with
  the re-evaluated value: value-scaled agreement if it holds relative to `max(|a|, |b|)`, otherwise term-scaled
  agreement only. Both keep the label "rounding in T". The frozen harness already counts this way; the tolerance is
  unchanged.
- **E2b.** A model whose integers match (E2a) and whose panels differ is counted under "panel discrepancy", is not
  described as E2 matched, and is not an algebra discrepancy.
- **Steady state** [proposed]. The quantities introduced by v0.2 and A1 are computed for the dynamic regime. For the
  steady-state regime the report gives what the frozen harness outputs (dimension, certified compatible dimension,
  assignments not applied, status). No acceptance expectation exists for more.

## 5. Scientific interpretation — D

The initial-assignment endpoint is a robustness audit of the modelling contract. By the raw inventory it concerns at
most 76 of the 626 models, at most 71 of them with a parameter-acting direction in the saved records; these are
counts of XML elements, not measured reductions. Results are stated first for the affected population and its
intersection with positive parameter-acting dimension. Automatic compatibility in the other 550 models is a
consequence of their having no initial assignment and is not presented as a merit of the method. The audit measures
which detected directions survive. It does not compute the scaling algebra of the constrained model: retention is
not rediscovery (v0.2 §6.6, cases NC09 and NC10).

## 6. BIOMD 633: read-only finding

| Record | What it says about the v4.4 guard |
| --- | --- |
| `v44_guard_scan.jsonl` (`028ad6ee…`) | fires on BIOMD 225, 236 and 633 |
| v4.3 run | BIOMD 633 skipped, "non-linear weight constraint" |
| v4.4-derived and v4.5 records | BIOMD 633 skipped, "dynamic species in an exponent" |
| `PATCH5_RECORD_2026-11-30.md`; `torus/README.md` | three files, with BIOMD 633 named as already skipped by v4.3 |
| `torus_methods.tex` (`77bf5c17…`), Sect. on the cohort | "Its guard fires on these two models and on BIOMD 633, which v4.3 had skipped for another reason, and on no other file" |
| `torus_methods.tex`, exclusion table | "Dynamic species in an exponent (v4.4): 3"; the rows sum to 432 |
| `lie/TORUS_SPEC.md` (`6ba777ab…`), v4.4 entry | "The guard fires on BIOMD 225 and 236 only … with these two records replaced" |

The manuscript text and its exclusion table are consistent with the records. No manuscript tally is affected. One
record is inaccurate: the v4.4 entry of `TORUS_SPEC.md`. Three records were replaced in the derived file, two that
changed status and one whose reason changed. That file is listed in the v4.5 freeze. It has not been edited; a
correction would be an erratum beside it, on the owner's word.

## 7. Acceptance expectations v1

Folder `cohort_protocol/acceptance_v1/`.

| File | Content |
| --- | --- |
| `ACCEPTANCE_EXPECTATIONS_v1.json` | expected values: 21 models (9 existing L2-C fixture models, 12 new cases), two contracts, two regimes |
| `ACCEPTANCE_EXPECTATIONS_v1.md` | conventions, derivations, coverage table, comparison rules, engine v4.3 consequences |
| `write_expectations_v1.py` | the hand-typed values and an arithmetic check of them |
| `build_acceptance_cases_v1.py`, `cases/` | the 12 new cases as 24 SBML files (Level 2 Version 4 and Level 3 Version 1), written with libSBML alone; no libSBML error |
| `ACCEPTANCE_v1.sha256` | hashes of all of the above |

The arithmetic check recomputes ranks, projections, the restriction to `w_x = 0` and the parameter lists from the
hand-typed bases. It found no discrepancy, and it reports three kinds of deliberately inserted error. It does not
test whether `L` and `U` were derived correctly from the assignments; that rests on the written derivations.

The directive mentioned four small cases; twelve were needed to cover the eight items it lists (table in the
expectations file, §5).

**Engine v4.3 on fixture set v3.** Expected: identical to `results_v3.json` except block L1-G on the two
`FG14_dynamic_species_in_exponent` files, where v4.3 analyses a model that the scanner and the hand list exclude:
verdict FAIL. No other block is defined on those files. Basis and confidence are in the expectations file, §6.

## 8. E3 qualification (fixes §12 point 3 of v0.2)

On the rational fixture models, before the cohort:
1. the normal form of the exact algebra, computed as in v0.2 §3.3, has the same hash as the output of item 3's own
   function on the same model, wherever item 3 finds the two algebras equal;
2. **saturation control:** multiplying a basis vector by 2 leaves the hash unchanged;
3. **coordinate-order control:** exchanging two coordinates changes the hash on a model where the algebra is not
   symmetric in them;
4. a model of dimension zero gives the hash of the empty list.

If any step fails, the failure is recorded with its output, and only then is E3 dropped; all reconstructions then
rest on E1 and E2.

## 9. Remaining blockers and decisions

1. **Review of the expectations.** They have one author. A wrong derivation shared by the expectations and the
   wrapper would pass acceptance.
2. **The v4.3 expectation on the two FG14 files is likely, not certain** (expectations file, §6).
3. **Steady-state scope** (§4, last point): owner's word.
4. **`TORUS_SPEC.md`, v4.4 entry** (§6): erratum or not, owner's word.
5. **Freezing order**, once this amendment and the expectations are reviewed: inventory and symbol maps; protocol
   v0.2 with A1; expectations v1. Then, each on its own authorisation: wrapper and its acceptance run; Julia
   extraction on the Mac; cohort passes A to D.

Nothing above is frozen or executed.
