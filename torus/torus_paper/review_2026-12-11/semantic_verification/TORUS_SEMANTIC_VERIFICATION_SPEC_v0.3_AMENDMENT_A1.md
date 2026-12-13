# TORUS — semantic verification specification v0.3: amendment A1

11 December 2026, written before any fixture was built. It records the corrections of the fixture-qualification
authorisation of 22:36. Drafts v0.1, v0.2 and v0.3 (`ee7c7ec0…`) are unchanged. Where A1 and v0.3 differ, A1 governs.

## A. Chained assignments and exactness (replaces the exactness statement of v0.3, Section 2)

Two different questions were merged in v0.3.

- **Diagonal extension.** Every auxiliary symbol is required to transform by its own scaling weight. The rank formula
  `rank([C_g G | C_u]) − rank(C_u)` computes the codimension of this subspace. It is a subspace of the
  constraint-preserving part of `g`, possibly a proper one.
- **Constraint preservation after elimination.** Only the symbols of the dynamical and observation problem are
  required to transform diagonally; auxiliary symbols are eliminated first.

Example (fixture `F-IA7`): `q = p1 + 1`, `p2 = q − 1`, with `q` in no kinetic law and no observation. The diagonal
extension forces `w_q = w_p1 = w_p2 = 0`, compatible dimension 0 within the directions that move `p1` or `p2`. After
eliminating `q` the relation is `p2 = p1`, which a common nonzero weight preserves.

Rule adopted:

1. Dependent auxiliary targets are substituted recursively into the expressions that use them.
2. Known quantities are replaced by their model values as exact rationals before any condition is derived. A known
   value of zero therefore drops out and imposes nothing; a term with a nonzero known value is a constant.
3. **Exact** conditions are claimed only if, after step 1, every remaining relation expresses a target as a rational
   function of symbols that are TORUS unknowns, with no auxiliary symbol left. Then homogeneity of numerator and
   denominator in lowest terms, with the weight of the target, is necessary and sufficient, and the status can be
   "demonstrated reduction".
4. If an auxiliary symbol remains (a free parameter that appears only in initial assignments), or an expression is
   not rational, the diagonal-extension subspace is reported as a certified compatible subspace only, and any
   reduction has status "unresolved", with the dimension interval.
5. Rationality alone is never taken as proof of necessity.

Value-setting assignments (v0.3, 3.3): the two variants are alternative inference contracts, not statements about
which is biologically right. In variant (b) a target whose determined value is nonzero gets weight zero; a target
whose determined value is zero gets no condition, because `p = 0` is preserved by every scaling.

Steady-state regime (v0.3, 3.4): applying only state-free assignments is a convention of the formal covariance
analysis. It is not an analysis of identifiability at equilibrium.

## B. Mutation expectations (replaces rows 15a and 16 of v0.3, Section 6)

Three kinds of check are kept apart: source integrity (L3-A, the file against its recorded hash), interpreter
consistency (L3-D, the parser against the model Julia constructs from the same file), mathematical export (L3-E, the
model in the file against TORUS's model).

| # | Mutation | L3-A | L3-D | L3-E |
| --- | --- | --- | --- | --- |
| 15a | two parameters exchanged in one equation of the Julia source | FAIL against the original hash | PASS: both interpreters read the same corrupted text | FAIL |

Mutation 16 (L2-C computed vector by vector on `F-BD`): the change-of-basis matrix is the upper-triangular matrix of
ones. On `F-BD` the vector-by-vector count of compatible basis vectors is 0 in the original basis and 1 in the
changed basis, so the invariance check must fail for that implementation and pass for the subspace implementation.

## C. Constrained configurations (adds to v0.3, 3.4)

For a constrained configuration the modified dependency values are written into a copy of the SBML file, and each
reference engine loads that copy, so that the engine evaluates the initial assignments from the modified values at
initialisation. Changing a dependency after the model has been initialised is not accepted as a constrained
configuration.

## D. What the qualification covers and where it stops

Authorised and to be done: install the two reference engines in the cloud workspace; record and hash the
environment; verify the manuscript quotations; build the fixtures with hand-derived expected results and hash them
before the harness exists; write and hash the harness; run fixtures and mutations; prepare the Mac-side Julia
extraction script; report. No census, BM3 or BM2-B model is loaded. No identifiability analysis is run. The cohort
protocol is not frozen. Work stops after the qualification report.
