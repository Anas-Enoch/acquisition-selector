# TORUS cohort wrapper v0.2 — read-only inspection: precedence of known quantities

12 December 2026. Required by owner-decision supplement D1, section 3. Wrapper v0.2 inspected as hashed
(`cw_endpoint.py` `5f84cd53…`, `WRAPPER_v0.2.sha256` `7d7120b4…`). **The wrapper was not modified.** No cohort model was
read or run.

## 1. The question asked

Can a quantity that is known under the experimental contract (a compartment size, a parameter fixed by the exponent
policy) be classed as a free global parameter and receive an auxiliary scaling weight?

## 2. Answer to the question asked: no

By order of operations, not by an explicit guard.

| Step | Source | What it does |
| --- | --- | --- |
| Engine, `fix_exponents` (v4.3 lines 316–327; same body in v4.4 and v4.5) | `r['expr'] = r['expr'].xreplace(subs)` | an exponent parameter is replaced by its value in every rate expression, wherever it occurs, so it is never an unknown of the exact system |
| Wrapper line 196 | `known = {sym[c]: Rational(size)}` | every compartment with a size is known |
| Wrapper line 197 | `known.update({sym[p]: nsimplify(md["values"][p], rational=True) for p in fixed_exponent_params})` | every fixed exponent is known, with the engine's own rationalisation |
| Wrapper line 209 | `sub = {t: e.xreplace(known)}` | the first operation on every assignment expression, before elimination and classification |
| Wrapper line 238 | `.xreplace(known).xreplace(rep)` | the same in every written denominator |
| Wrapper line 309 | `elif nme in fixed or sym[nme] in known: pass` | a known symbol below an unread node gets no weight row |
| Wrapper lines 286–292, `column` | free / unresolved classification | reached only by a symbol still present after the substitutions above |

A known quantity is substituted before any symbol can reach the classifier, so it cannot be classed free. A
compartment without a size is not known and is classed unresolved (fallback). The classifier itself does not test
`known`; if the order of these lines were changed, nothing else would stop the misclassification. No acceptance case
has a fixed exponent or a compartment inside an initial assignment.

## 3. Discrepancy found by this inspection (demonstrated on one probe)

**A known quantity that is itself the target of an initial assignment with dependencies.** The wrapper replaces the
known target by its value everywhere and then treats its own assignment as that of an auxiliary target: line 340,
`if t not in unknown: continue`, adds no row. The dependency is dropped. Holding the quantity at its value pins the
expression that defines it; the wrapper imposes nothing.

Probe (one file, not a fixture, no expectation frozen beforehand; built with the frozen case builder):

```
dx1/dt = p1 − k1·x1^n          n := p1        values p1 = 2, k1 = 0.5, n = 2
```

- Engine v4.3: `fixed_exponent_params = ['n']`; `g = span({p1: 1, x1: 1, k1: −1})`, dimension 1.
- Analysis: scaling `p1` changes `n` through the assignment, and the scaled trajectory does not solve the model with
  the new exponent; if instead `n` is held at 2, the assignment pins `p1 = 2`. Either way `h = 0`.
- Wrapper v0.2, both contracts: **"certified compatible", `dim h = [1, 1]`, retained `k1`, `p1`, movement certificates
  for both**; `in_scope = []`, `auxiliary_in_scope = ['n']`; no branch tag.
- Frozen L2-C: the same, "certified compatible", [1, 1].

This is a false retention certificate with movement certificates. By the same code path it is expected for a
compartment with a size that is the target of a dependency assignment; that variant was not probed. How often either
structure occurs among the census models is not known and was not examined.

File `PROBE_known_exponent_is_assignment_target_L3V1.xml` (`92184eae…`), output `probe_output.json`.

## 4. Second finding: numeric literals are read as floating-point numbers

Not part of the question asked; found while checking the boundary of rule W2 in supplement D1 ("rationality must hold
after exact evaluation; no approximate rationalisation").

- Wrapper line 199: `to_sp = lambda text: sp.sympify(text.replace("^", "**"), locals=loc)`. A decimal literal of an
  SBML formula (`0.5`, `1e-3`) becomes a sympy `Float`. The frozen harness reads formulas the same way
  (`sv_contract.py` line 304).
- Function-level probes of `_proved_nonzero` (rule W2), wrapper unchanged: `exp(0.5) − 1.6` → True;
  `E − 2.718281828459045` → True; `0.1 − 0.3` → True. With a `Float` in the expression the "proof" is a floating-point
  evaluation converted to a rational, which the ruling excludes.
- The same holds wherever the wrapper tests exact equality on assignment expressions: an identically zero denominator,
  a value-setting assignment equal to zero, cancellation to lowest terms.
- Evidence of coverage: of 100 initial assignments in the 136 readable files tested so far (fixture set v3,
  acceptance v1 and v2, branch cases), **none contains a decimal literal**. The path has never been run.
- No wrong result is demonstrated. For rule W2 a false witness looks hard to construct, because scaling by `λ = 2`
  is exact on binary floating-point numbers; that is an argument, not a proof.
- `sp.sympify(text, rational=True)` reads `0.5*p1` as `p1/2` and `1e-3*p1` as `p1/1000`. Not applied: the wrapper is
  not to be modified.

## 5. Consequence

Neither finding affects the historical Julia extraction, which does not use the wrapper. Both bear on the cohort
endpoint and need an owner ruling before cohort execution: the first is a demonstrated false certificate on a
specific structure; the second is an untested path through the exactness claims.
