# TORUS — semantic verification specification v0.3: amendment A2

11–12 December 2026. Written after the failed fixture qualification of record (report v1.0, results
`8725b629…`) and before any fixture, expectation, control or harness change for the second qualification. It records
the owner's decisions O1–O7 of 11 December (23:24). Drafts v0.1–v0.3, amendment A1 and the v1.0 record are unchanged
and remain the record of the first qualification. Where A2 and earlier texts differ, A2 governs the second
qualification. Results obtained under A2 are labelled as obtained after this amendment (v0.2, Part V, rule 6).

## 1. Tolerance scales (O1; replaces v0.3, Section 4.2, first two bullets)

For reaction `r` at one configuration:

- `T_r`: the sum of the absolute values of the additive terms of side T's expression (as in v0.3).
- `U_r`: an **independent term scale**, computed by the harness from the SBML kinetic law with libSBML only, after
  libSBML's own expansion of function definitions. It is the absolute expansion of the law: a sum or difference
  contributes the sum of its operands' scales; a product the product; a quotient the numerator's scale over the
  absolute value of the denominator; an integer power `b^n` with `n ≥ 1` the base's scale to the power `n`; every
  other node its absolute value. Symbols take the configuration's values; assignment-rule targets take the value
  reported by R1; compartments the size held by R1. `U_r` uses no TORUS code and no value from side T. If it cannot
  be formed, the pair scale below uses the two compared values alone, and the item is listed.

Pair scales for the rate of reaction `r`:

| Pair | Scale |
| --- | --- |
| a pair that includes side T | `max(T_r, |a|, |b|)` |
| any pair of two sides other than T (R1–R2, R1–H, R2–H) | `max(U_r, |a|, |b|)` |

Agreement between R1 and R2 is therefore decided without any quantity from side T. The derivative scale `S_i`
(v0.3, 4.2) is already taken from reference rates and is unchanged. The all-zero rule is unchanged.

**Controls hashed before the run** (harness-level injections on fixture `F01_assembly_volume`):

| Control | Injection | Expected |
| --- | --- | --- |
| C-O1a | side T's rate of `r1` forced to 0; references untouched | L1-C FAIL; R1–R2 sub-verdict "agree" |
| C-O1b | R2's reported rate of `r1` multiplied by `1 + 1e-4`; `T_r` multiplied by `1e12` | L1-C UNRESOLVED; R1–R2 sub-verdict "disagree" |
| C-O1c (limitation) | side T's rate of `r1` multiplied by `1 + 1e-4`; `T_r` multiplied by `1e12` | L1-C PASS. Under the decided rule an inflated `T_r` hides a defect of side T. Recorded as a known limitation of the rule, not as a property to be relied on. |

**Invariance check.** For each of C-O1a, C-O1b and C-O1c the R1–R2 sub-verdict of L1-C is computed twice, once with
the injection on side T and once without it. The two must be identical.

## 2. Numerical band (O7; adds to v0.3, Section 4.3)

The 50-digit re-evaluation of side T applies to every numerical block with side T in the pair: rates (L1-C),
derivatives (L1-D, from the 50-digit rates) and rule targets (L1-B). Controls on `F01_assembly_volume`:

| Control | Injection | Expected |
| --- | --- | --- |
| C-B1 | side T's double-precision rate of `r1` multiplied by `1 + 5e-8`; the 50-digit evaluation untouched | L1-C and L1-D PASS, with at least one item labelled "rounding in T's double-precision evaluation" in each |
| C-B2 | side T's expression for `r1` multiplied by `1 + 5e-8` (both evaluations) | L1-C FAIL and L1-D FAIL |

## 3. Zero-size compartments (O2)

`F03c_zero_size` is kept, at both levels, with the expectation L1-A, L1-C and L1-D PARTIAL. The fixture meets its
expectation only if the harness also reports the loss of coverage: failed readbacks (12 of 12 configurations in each
reference) and the number of comparisons actually formed in L1-C and L1-D, by pair. The model-level verdict stays
PARTIAL. Nothing here supports excluding zero-size compartments from the cohort.

## 4. Block L1-G (O3)

**Scanner.** New code, libSBML only, no TORUS code. It claims to recognise exactly these constructs, which are the
exclusions of Section 2.1 of the methods text and Table 2 that are properties of the SBML file:

| Class | Construct |
| --- | --- |
| G1 | event |
| G2 | rate rule |
| G3 | algebraic rule |
| G4 | conversion factor (model or species) |
| G5 | assignment rule on a species that is neither boundary nor constant |
| G6 | variable stoichiometry (L2 `stoichiometryMath`; L3 species reference that is a rule target or not constant) |
| G7 | variable compartment (not constant, or a rule target) |
| G8–G12 | `piecewise`, `delay`, `floor`, `ceiling`, `rateOf` in a kinetic law or in an assignment rule a kinetic law uses |
| G13 | symbolic exponent without a value |
| G14 | species changed by a reaction appearing in an exponent of a kinetic law |
| G15 | reaction without a kinetic law |
| G16 | no reaction changes a species that is neither boundary nor constant |

For every construct found it records the class and the location (element and identifier).

**Engine status on a fixture.** The engine's own `analyze` is called on the fixture file; `Unsupported` gives
"skipped" with its reason, as in the census worker. A predeclared table maps each engine reason to one class (prefix
`MathML construct` maps by the construct name). Reasons outside the table are "not claimed by the scanner".

**Verdict per file.** PASS if the engine analysed the file and the scanner found nothing, or the engine skipped it
with a reason whose class the scanner found. PARTIAL if the engine's reason is not claimed by the scanner.
Otherwise the two disagree: on a fixture, FAIL if the hand-written construct list agrees with the scanner and not
with the engine, else UNRESOLVED; in the cohort, UNRESOLVED (no hand list exists).

**Qualification of the scanner.** One positive fixture per class, at every level at which the construct exists, and
one admissible control with near misses (function definition, assignment rule on a boundary species and on a
parameter, initial assignment, Hill exponent with a value). The scanner must return exactly the hand-written classes
and locations.

**Mutation 17.** Side T reads a copy of the event fixture with its events removed. Expected: L1-G FAIL.

## 5. Julia extraction (O4)

Every Julia fixture is extracted by `julia/extract_models.jl` on the owner's machine, in the environment that ran
BM3 (`julia --startup-file=no`, StructuralIdentifiability.jl 0.5.34), including the mutated sources of mutations
12–15d and the domain-flag control. Three groups of verdicts are recorded separately:

| Group | Blocks |
| --- | --- |
| extraction | L3-C: a record with status ok, the recorded package version 0.5.34, and a block hash equal to the hash of the `@ODEmodel` block of the file |
| source fidelity | L3-A (file hash against its intended source), L3-D (parser reading against the Julia model) |
| agreement with TORUS | L3-B (binding), L3-E (Julia model against TORUS's exact system), L3-F (Julia model against R1 and R2), L3-G, L3-H, manifest comparator role |

The comparator role in the manifest is taken from the Julia model when its extraction passed, otherwise from the
parser and labelled so.

## 6. Symbol binding (O5)

Every Julia file has a **declared map**, hashed with the fixtures: pairs (SBML identifier, Julia symbol) for states,
parameters and output gains. It is never inferred from the equations. Rules:

1. A Julia symbol in the file that the map does not declare: unmapped, L3-B PARTIAL, and L3-E and L3-F PARTIAL.
2. Two distinct SBML identifiers declared to one Julia symbol, or one SBML identifier to two Julia symbols: binding
   defect, L3-B FAIL.
3. A declared symbol whose SBML identifier is in TORUS's system but whose Julia symbol is not in the file, or the
   reverse: L3-B FAIL.

For the cohort the maps are generated from the naming rule before any run and hashed. New mutations: 15e (the
original source with a declared many-to-one map; expected L3-B FAIL) and 15f (the original source with one parameter
missing from the map; expected L3-B PARTIAL).

## 7. Manifest (O6; replaces the fourth label of harness v1)

The verdicts are CONFORMING, UNDOCUMENTED and INCONSISTENT only. "Absent from the analysed system" is a separate
field of the row. A symbol absent from the analysed system is CONFORMING when a provision supports its omission:

| Omission | Provision |
| --- | --- |
| a symbol that occurs only in kinetic laws of reactions removed because they change no dynamic species | K3 |
| a compartment that occurs in no kept kinetic law and divides no state's derivative | K5 (known constant that enters nowhere) |

Every other omission is UNDOCUMENTED. This includes a symbol that occurs only in initial assignments and a declared
parameter that occurs nowhere. This is the strict reading of the text; the owner may later name a provision that
supports more.

## 8. Domain flag (O7)

Control fixture `FX3_S_abs.jl` (model `F11_mm_cancel`): the source writes the Michaelis–Menten right-hand side with
an extra common factor `(x_A + 1)` in numerator and denominator. Expected: the parser reading equals TORUS's system
as rational functions and carries the flag with factor `x_A + 1`; L3-D equal with the same flag (the Julia model is
in lowest terms); L3-E equal, no flag.

## 9. Mutations and reporting (O7, reporting corrections)

Each mutation lists its required blocks with the verdict expected in each. The report gives one row per mutation and
required block, with the outcome matched, mismatched or unexecuted. A block computed on the parser's reading never
counts for a block defined on the Julia model. Flags raised outside a mutation's required blocks are listed.

For L2-C fixtures the expected record holds three separate quantities: the analytic dimension of the
constraint-preserving subspace (hand-derived), the harness interval, and any numerical observation with its
precision. A numerical evaluation at finite precision is never called an exact witness. For `FIA6_nonrational` the
analytic dimension is 0: tangency of a diagonal scaling to `p2 = exp(p1)` requires `w2 p2 = exp(p1) w1 p1`, hence
`w2 = w1 p1` for every `p1 > 0`, hence `w1 = w2 = 0`.

## 10. Order and stop

1. This amendment. 2. Fixture set v2 (v1 files unchanged, new fixtures, expected results, mutations with required
blocks, declared maps, controls) built and hashed. 3. Harness v2 written; development runs. 4. Julia extraction of
every Julia fixture by the owner. 5. Harness v2 hashed. 6. One run of record. 7. Report. Then stop: cohort execution
needs separate authorisation.

## 11. Open question recorded for the owner (not decided here)

O8. The decided pair scale for pairs that include side T, `max(T_r, |a|, |b|)`, lets a spuriously large `T_r` widen
the tolerance of side T's own comparisons (control C-O1c). Using `max(U_r, |a|, |b|)` for those pairs too would
remove that, with the 50-digit re-evaluation covering rounding in side T. Not adopted here.
