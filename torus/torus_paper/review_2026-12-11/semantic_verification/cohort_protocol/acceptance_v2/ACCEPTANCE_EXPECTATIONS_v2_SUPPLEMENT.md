# TORUS cohort audit — wrapper acceptance expectations v2: supplement to v1

12 December 2026. Hand-derived, hashed before any wrapper code. Expectations v1 (`ACCEPTANCE_EXPECTATIONS_v1.json`
`5b317e8b…`, `ACCEPTANCE_EXPECTATIONS_v1.md` `8ca27b12…`) are kept unchanged. The values of record for acceptance are
those of `ACCEPTANCE_EXPECTATIONS_v2.json`. The conventions, comparison rules and derivations of the v1 document
apply to v2; this supplement gives only what v2 adds.

## 1. What v2 changes

1. Every value of the 21 models of v1 is unchanged (checked field by field when v2 was written).
2. A new expected output per contract: `joint_domain`, "established" or "not established" (amendment A2, section 2).
   It is "established" in all 21 models of v1: their assignments are rational, or their only non-rational function
   is `exp`, or nothing is in scope.
3. One case added: NC13, the control for the safeguard on mixed constraints.
4. One sentence added to the engine v4.3 entry: an expected FAIL verdict is a match (section 3).

Case files: the 24 files of v1 are not rebuilt. NC13 adds 2 files (`acceptance_v2/cases/`), written with libSBML
alone by the same writer functions; libSBML reports no error.

## 2. NC13, mixed domain collapse

Base PQ: `-> x` at `c1*p1`; `-> x` at `c1*p2`; `x ->` at `c1*p3*x`; `x ->` at `c1*p4*x`. Stored values
`p1 = p2 = 0.5`, `p3 = p4 = 1`, which satisfy both assignments.
Algebra: `w_p1 = w_x`, `w_p2 = w_x`, `w_p3 = 0`, `w_p4 = 0`: `g = span({p1: 1, p2: 1, x: 1})`, dimension 1,
parameter-acting dimension 1.

Assignments: `p3 = 1 + sqrt(-(p1 - p2)^2)` (non-rational; the walker does not read `sqrt`) and
`p4 = p1 - p2 + 1` (explicit rational). Both are dependencies, so contracts a and b agree.

- **Joint domain: not established.** A non-rational function other than `exp` occurs. (In fact the square root is
  real only for `p1 = p2`, so the admissible set is `p1 = p2`, `p3 = p4 = 1`, which has empty interior in the free
  coordinates. The wrapper does not find this out; it only declines to assume the contrary.)
- **`U = g`.** The graph condition of `p4`, which would need `w_p1 = w_p2 = 0`, is not imposed as necessary.
- **`L = 0`.** The sufficient conditions give weight zero to the unknowns below the unread node, `p1` and `p2`.
- **No witness.** The construction of A3 needs a direction of `U` with zero weight on the symbols inside the
  non-rational term; the only direction of `U` moves `p1` and `p2`.
- `dim h ∈ [0, 1]`, unresolved, reason "non-rational; joint domain not established".
- `pi_common(h) ∈ [0, 1]`, `R ∈ [0, 1/1]`; independent parameters `{p1, p2}`: `[0, 1]`.
- Movement of all four parameters: unresolved. No parameter is retained, none is lost; `p1` and `p2` are unresolved.
- O-abs: the algebra is zero.

Analytic truth, never an output: `h = g`, dimension 1. **What the control catches:** an implementation that imposes
the graph condition of `p4` as necessary reports `U = 0`, `R = 0/1` and `p1`, `p2` lost, which excludes a direction
that is in fact compatible.

## 3. Engine v4.3 on fixture set v3: reading of the two FAIL verdicts

The expected block verdict of L1-G on the two `FG14_dynamic_species_in_exponent` files is FAIL. In the acceptance
report each block has two columns, "verdict" and "as expected". Acceptance passes only if every verdict is as
expected. A FAIL on those two files is as expected; a PASS there would be the mismatch.

## 4. What has and has not been independently checked

The owner's reviewer re-derived FBD, FIA5z, NC01, NC02, NC03 and NC06 to NC12 from the v1 document and found them
correct. Not independently re-derived: FIA1, FIA2, FIA3, FIA4, FIA5, FIA6, FIA7, NC04, NC05, and NC13 in the form
given here (the counterexample is the reviewer's; the base model, the values and the expected outputs are this
author's). The review concerned the mathematical models as described, not the SBML files.
