# TORUS — semantic verification: fixture qualification report, v1.0

11 December 2026. Work done under the fixture-qualification authorisation of 22:36, specification drafts v0.2 and
v0.3 with amendment A1. No census, BM3 or BM2-B model was loaded. No identifiability analysis was run. The production
engines, the manuscript, the census, CA-1 and patches 11 to 13 were not touched. The R1 acceptance failure of engine
v4.5 stands as recorded.

## 1. Result

**Qualification did not pass.** The criterion of v0.3, Section 7, is that every fixture gives its expected result in
every block, every mutation gives its expected verdict, and the quotation check succeeds. Three things stand against
it.

| # | What | Detail |
| --- | --- | --- |
| 1 | One mutation did not give its expected verdict | Mutation 4 (assignment rule left unsubstituted on side T): block L1-C returned UNRESOLVED, expected FAIL. Cause: the rate scale of v0.3, Section 4.2, is taken from side T's own expression. The mutated side T evaluates the rate to zero, so the scale is zero, and the zero-scale rule then counts the two reference engines as disagreeing with each other although they agree. This is a defect of the criterion as approved, not of the harness. Under a corrected scale rule, run as a labelled variant, the mutation gives FAIL. |
| 2 | One fixture gave results for which no expectation had been written | `F03c_zero_size` (both levels): L1-A and L1-C are PARTIAL. The hashed expectation states only that L1-D is PARTIAL. Neither reference engine can hold a concentration in a compartment of size zero: all 12 configurations fail readback in both, so nothing is compared with them. |
| 3 | Five blocks were not run as specified | L1-G (no fixture, no scanner). L3-C, L3-D, L3-E and L3-F need the model that Julia constructs; Julia was not run. |

Everything else gave its expected result: 254 of 258 layer-1 block results, all 78 perturbed-compartment copies, both
local-parameter passes, all 18 constrained-configuration files, all 24 expected manifest rows, all 18 L2-C results,
the four Julia source fixtures in the parser-based comparisons, 18 of 19 mutations, and the quotation check. No side
disagreed with a hand-derived value anywhere.

A harness that has not passed qualification is not to be used on cohort models (v0.2, Part VI). Nothing in this
report is evidence about any census model.

## 2. What was run, and in what order

| Step | Time (UTC) | Record |
| --- | --- | --- |
| Amendment A1 written | before the fixtures | `TORUS_SEMANTIC_VERIFICATION_SPEC_v0.3_AMENDMENT_A1.md` |
| Environment built and recorded | 22:38 | `env/` |
| Fixtures and expected results built and hashed; harness folder empty | 22:42:20 | `fixtures/FIXTURES.sha256`, SHA-256 `a89a379153722197cafcb293c265b714f480989432464e5064f33fb692d1d316` |
| Harness written; several development runs on the fixtures | 22:43 to 23:00 | Section 9 lists every defect found and what was changed |
| Harness hashed | 23:01:44 | `HARNESS.sha256`, SHA-256 `2c1e18b36a71aba81764d3a1d55793e6531f840cc30496a58293989bb6a088c5` |
| Run of record (scale rule of v0.3 as approved) | finished 23:01 | `results/results.json`, `8725b629ac287162f4ee858153b57b7fe9232036496be81b4dd48657890f10bb` |
| Variant run (proposed scale rule, not adopted) | finished 23:02:11 | `results/results_variant_A2_proposed.json`, `c655ae6ddeaf2b2b0d7e252bc0f69402e84d01efbb77384317822b9bfeb9f251` |

The fixtures and their expected values were not changed after 22:42:20; the harness verifies every fixture file
against the manifest before it runs. The harness was developed against the hashed fixtures, so the fixtures were not
unseen by the harness. The two logs differ only in the lines for mutation 4.

## 3. Environment

Python 3.13.18; sympy 1.14.0; python-libsbml 5.21.2; python-flint 0.9.0; numpy 2.4.4; mpmath 1.3.0;
libRoadRunner 2.12.0; python-copasi 4.49.313. Full record with the SHA-256 of each engine binary: `env/`.

| File used | SHA-256 |
| --- | --- |
| side T, engine v4.5 | `7cf19f2ba50176bb09c607c7789d6442ae082936eaa29b1ce7cb468249950f52` |
| engine v4.4 (loader comparison only) | `21131e7bd5b1992cab84339efd63c21a0bb51803bf19be136821df1e668f8170` |
| exact census v0.1 (weight constraints for L2-C) | `857983e2a783af9d1a21395d263496a04200d05a44ae7850b167072621a8e470` |
| exact census v0.2 R3 (reader X) | `b556a3dfd7ac7723943497f9e4142f80ff0cef375dd5101c80aabff194ce1e68` |
| `torus_methods.tex` (quotations) | `77bf5c17400885fef5e5a031f7e20208ac045992465d143e9afa76efdccc1ed3` |

Engines v4.4 and v4.5 gave the same symbolic model (states, kept reactions, rate expressions, stoichiometry) on all
43 fixture files.

## 4. Quotation check

PASS. Each of the 11 quoted passages that bind provisions K1 to K9 occurs exactly once in `torus_methods.tex` at the
hash above.

## 5. Fixtures: 22 fixtures, 43 SBML files, 605 configurations

P = PASS, n/a = NOT APPLICABLE (the file has no assignment rule). † = a result for which no expectation was written.
"Hand" is the number of disagreements between any side and the hand-derived value.

| Fixture | Levels | Points per file | L1-A | L1-B | L1-C | L1-D | L1-E | L1-F | P2 | P3 copies | L1-H | Manifest rows checked | L2-C | Hand |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `F01_assembly_volume` | L2V4, L3V1 | 13 | P | n/a | P | P | P | P | – | 8/8 | – | 0 | – | 0 |
| `F02_amount_species` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | 4/4 | – | 0 | – | 0 |
| `F03a_unset_size` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | not perturbed | – | 2, 0 differ | – | 0 |
| `F03b_zero_dimensional` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | not perturbed | – | 0 | – | 0 |
| `F03c_zero_size` | L2V4, L3V1 | 12 | **PARTIAL** † | n/a | **PARTIAL** † | **PARTIAL** | P | P | – | not perturbed | – | 0 | – | 0 |
| `F04_unchanged_species` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | 4/4 | – | 2, 0 differ | – | 0 |
| `F05_boundary_constant` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | 4/4 | – | 0 | – | 0 |
| `F06_assignment_rules` | L2V4, L3V1 | 12 | P | P | P | P | P | P | – | 4/4 | – | 0 | – | 0 |
| `F08_local_shadow` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | PASS | 4/4 | – | 0 | – | 0 |
| `F09_time` | L2V4, L3V1 | 48 | P | n/a | P | P | P | P | – | 4/4 | – | 0 | – | 0 |
| `F10_inactive_exponent` | L2V4, L3V1 | 13 | P | n/a | P | P | P | P | – | 4/4 | – | 0 | – | 0 |
| `FBD_basis` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | 4/4 | PASS | 2, 0 differ | as expected | 0 |
| `FBRa_abs` | L2V4, L3V1 | 17 | P | n/a | P | P | P | P | – | 4/4 | – | 0 | – | 0 |
| `FBRb_max_min` | L3V2 | 15 | P | n/a | P | P | P | P | – | 2/2 | – | 0 | – | 0 |
| `FIA1_sum` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | 4/4 | PASS | 2, 0 differ | as expected | 0 |
| `FIA2_certificate` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | 4/4 | PASS | 2, 0 differ | as expected | 0 |
| `FIA3_state` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | 4/4 | PASS | 2, 0 differ | as expected | 0 |
| `FIA4_chain_mixed` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | 4/4 | PASS | 4, 0 differ | as expected | 0 |
| `FIA5_value_setting` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | 4/4 | PASS | 2, 0 differ | as expected | 0 |
| `FIA5z_value_zero` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | 4/4 | PASS | 2, 0 differ | as expected | 0 |
| `FIA6_nonrational` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | 4/4 | PASS | 2, 0 differ | as expected | 0 |
| `FIA7_chain_elimination` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | 4/4 | PASS | 2, 0 differ | as expected | 0 |

Counts behind the table, run of record:

| Block | Comparisons that passed | Not passed |
| --- | --- | --- |
| L1-A readback (species, parameters, compartment sizes, time) | 581 of 605 configurations in each reference engine | 24 in each: the 12 configurations of each `F03c_zero_size` file |
| L1-B rule targets | 72 per pair, all six pairs of T, R1, R2, hand | 0 |
| L1-C rates | 1294 per pair with a reference; 1318 for T against hand | 0 |
| L1-D derivatives | 835 per pair | 0; 24 not formed (`F03c`, as expected) |
| L1-E sets, L1-F removed reactions (reader X) | 43 of 43 files | 0. Reader X and the libSBML reader agree on species flags and net stoichiometry in 43 of 43. One reaction is removed, in `F10_inactive_exponent`. |
| P2 local parameters, promoted copy after the equivalence check | 96 comparisons per file, 2 files | 0 |
| P3 compartment size x 0.5 and x 3 | 78 of 78 copies | 6 files not perturbed (`F03a`, `F03b`, `F03c`: unset, zero-dimensional and zero size), as the rule prescribes |
| L1-H constrained configurations, dependencies written into the file | 132 target values, 288 rates, 18 files | 0 |

No difference fell in the numerical band, so the 50-digit re-evaluation of Section 4.3 was never triggered. That
path is therefore untested.

**Manifest.** 234 rows over the 43 files: 198 CONFORMING, 24 UNDOCUMENTED, 0 INCONSISTENT, and 12 rows that the
harness labels "not in the analysed system" (Section 9, item K2). The 24 expected rows all match. The 24
UNDOCUMENTED rows are the four treatments the specification predicted from reading the code: an initial assignment
evaluated and then relaxed (18), an unset compartment size taken as 1.0 (2), a floating species that no kept reaction
changes, kept as a state (2), a constant non-boundary species treated as a parameter (2).

## 6. Block L2-C

Results are identical at both SBML levels and all match the hashed expectations. This block uses the engine's own
weight calculus. It is a TORUS-side diagnostic and not an independent check.

| Fixture | d | compatible dimension | parameter-acting dimension | parameter support | status | interval | diagonal extension | steady: d, compatible, not applied |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `FBD_basis` | 2 | 1 | 2 → 1 | {p1, p2} → {p1, p2} | demonstrated reduction | 1 to 1 | 1 | 4, 3, {} |
| `FIA1_sum` | 1 | 1 | 0 → 0 | {} → {} | certified compatible | 1 to 1 | 1 | 2, 2, {} |
| `FIA2_certificate` | 1 | 0 | 1 → 0 | {p1} → {} | demonstrated reduction | 0 to 0 | 0 | 2, 1, {} |
| `FIA3_state` | 1 | 0 | 0 → 0 | {} → {} | demonstrated reduction | 0 to 0 | 0 | 2, 2, {p} |
| `FIA4_chain_mixed` | 2 | 1 | 2 → 1 | {p1, p2} → {p1, p2} | demonstrated reduction | 1 to 1 | 1 | 4, 3, {} |
| `FIA5_value_setting` | 1 | 1 | 1 → 1 | {p1} → {p1} | certified compatible | 1 to 1 | 1 | 2, 2, {} |
| `FIA5z_value_zero` | 1 | 1 | 1 → 1 | {p1} → {p1} | certified compatible | 1 to 1 | 1 | 2, 2, {} |
| `FIA6_nonrational` | 2 | 0 | 2 → 0 | {p1, p2} → {} | unresolved | 0 to 1 | 0 | 4, 2, {} |
| `FIA7_chain_elimination` | 2 | 1 | 2 → 1 | {p1, p2} → {p1, p2} | demonstrated reduction | 1 to 1 | 0 | 4, 3, {} |

- `FIA7_chain_elimination` separates the two notions of amendment A1: compatible dimension 1 after eliminating `q`,
  0 under the diagonal extension.
- `FIA6_nonrational`: certified compatible dimension 0; one exact witness (50 digits, relative difference 0.60) shows
  a direction that breaks `p2 = exp(p1)`, so the true dimension is at most 1. Status "unresolved". By hand the true
  dimension is 0; the method does not establish that, and the harness does not claim it.
- `FIA5_value_setting`, variant (b): compatible dimension 0. `FIA5z_value_zero`: 1 under both variants.
- Change of basis by the upper-triangular matrix of ones leaves every reported quantity unchanged in all 18 files.

## 7. Layer 3

Blocks L3-C, L3-D, L3-E and L3-F are defined on the model Julia constructs. Without it they are PARTIAL for all four
files. The comparisons below were made on the source text as read by an independent parser, and are reported under
that label only. They are not L3-E and L3-F.

| File | L3-A hash | L3-B symbols | Parser text against TORUS exact right-hand side | Parser text against R1 and R2 | L3-G outputs | L3-H call line | Hand-derived system |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `FX1_S_abs.jl` | PASS | PASS | equal as rational functions | 48 of 48 | PASS | PASS | equals both |
| `FX1_S_rel.jl` | PASS | PASS | equal | 48 of 48 | PASS | PASS | equals both |
| `FX1_S_panel.jl` | PASS | PASS | equal | 48 of 48 | PASS | PASS | equals both |
| `FX2_S_abs.jl` | PASS | PASS | equal | 48 of 48 | PASS | PASS | equals both |

No denominators occur in these fixtures, so the domain flag of Section 4.4 was never raised and is untested.

## 8. Mutations

| # | Mutation | Fixture | Expected (hashed list) | Run of record (§4.2 as approved) | Variant (proposed scale rule) |
| --- | --- | --- | --- | --- | --- |
| 1 | volume factor dropped on side T | `F01_assembly_volume` | L1-D: FAIL | FAIL | same |
| 2 | hasOnlySubstanceUnits flipped on side T | `F02_amount_species` | L1-D: FAIL | FAIL | same |
| 3 | boundary species made dynamic on side T | `F05_boundary_constant` | L1-E: FAIL | FAIL | same |
| 4 | assignment rule left unsubstituted on side T | `F06_assignment_rules` | L1-C: FAIL | **not as expected:** UNRESOLVED; L1-B FAIL | FAIL; L1-B FAIL |
| 5 | local and global parameter swapped on side T | `F08_local_shadow` | L1-C: FAIL | FAIL | same |
| 6 | stoichiometric sign flipped on side T | `F01_assembly_volume` | L1-D: FAIL | FAIL | same |
| 7 | time frozen at 0 on side T | `F09_time` | L1-C: FAIL | FAIL | same |
| 8 | stale assignment-rule value after a dependency changes, side T | `F06_assignment_rules` | L1-B: FAIL | FAIL | same |
| 9 | known compartment size made an unknown on side T | `F01_assembly_volume` | manifest: INCONSISTENT | INCONSISTENT | same |
| 10 | unknown parameter fixed at its value on side T | `F01_assembly_volume` | manifest: INCONSISTENT | INCONSISTENT | same |
| 11 | initial-assignment dependency removed from the SBML-side record | `FIA2_certificate` | manifest: differs from the expected manifest | differs from the expected manifest | same |
| 12 | initial condition declared known in the call line | `FX1_S_abs.jl` | L3-H: FAIL | L3-A FAIL, L3-B PASS, E-parser PASS, L3-G PASS, L3-H FAIL | same |
| 13 | two independent output gains shared | `FX1_S_rel.jl` | L3-G: FAIL | L3-A FAIL, L3-B PASS, E-parser PASS, L3-G FAIL, L3-H PASS | same |
| 14 | absolute output made relative | `FX1_S_abs.jl` | L3-G: FAIL | L3-A FAIL, L3-B PASS, E-parser PASS, L3-G FAIL, L3-H PASS | same |
| 15a | two parameters exchanged in one equation of the Julia source | `FX1_S_abs.jl` | L3-A / L3-D / L3-E: L3-A FAIL; L3-D PASS (needs Julia); L3-E FAIL | L3-A FAIL, L3-B PASS, E-parser FAIL, L3-G PASS, L3-H PASS | same |
| 15b | two SBML identifiers mapped to one Julia symbol | `FX1_S_abs.jl` | L3-B / manifest: FAIL | L3-A FAIL, L3-B FAIL, E-parser FAIL, L3-G PASS, L3-H PASS; manifest INCONSISTENT for k2 | same |
| 15c | a parameter replaced by its numerical value in the Julia source | `FX1_S_abs.jl` | L3-E / manifest: FAIL | L3-A FAIL, L3-B FAIL, E-parser FAIL, L3-G PASS, L3-H PASS; manifest INCONSISTENT for k3 | same |
| 15d | control: consistent one-to-one renaming of every symbol | `FX1_S_abs.jl` | L3-E: PASS | L3-A FAIL, L3-B FAIL, E-parser PASS, L3-G PARTIAL, L3-H PASS; manifest INCONSISTENT for A, B, k1, k2, k3 | same |
| 16 | L2-C computed vector by vector | `FBD_basis` | L2-C invariance: invariance check fails | invariance check fails (vector count 0 in one basis, 1 in the other; subspace result unchanged: True) | same |

Notes.

- **Mutation 4.** The specification (v0.2, Part VI) names L1-B and L1-C. The hashed list named L1-C only; that was an
  omission in the list. L1-B gives FAIL under both rules. L1-C is the failure described in Section 1.
- **Mutations 12 to 15.** L3-A is FAIL for every one of them, because any change to the text changes its hash. This
  shows nothing about the other blocks.
- **Mutation 15a.** Source integrity FAIL and export FAIL as amendment A1 expects, on the parser's reading. The
  expected L3-D PASS cannot be shown without Julia.
- **Mutation 15d (control).** The export comparison passes up to a one-to-one renaming, as expected. The same file is
  flagged in L3-B, in L3-G and in the manifest, because the harness maps Julia symbols to SBML identifiers by the
  naming rule and a renamed file breaks that rule. Section 6 of v0.3 says a consistent renaming "should not be
  flagged". It is flagged, outside the one block the hashed list names (Section 9, item K1).
- **Mutation 16.** The vector-by-vector count is 0 in one basis and 1 in the other, so its invariance check fails;
  the subspace computation is unchanged.

Blocks with no mutation in the hashed list: L1-A, L1-F, L1-H, the parser-based numerical comparison, and the status
logic of L2-C other than basis dependence. For L1-H a supplementary control was added to the harness and is not part
of the hashed list: in 120 of 120 cases where the modified dependency moves the target, the value the target had
before the modification is rejected. In `FIA5z_value_zero` the target is zero whatever the dependency, so the control
says nothing there.

## 9. Failures, unresolved items, incomplete blocks, defects

**Not as expected (run of record).**

1. Mutation 4, L1-C: UNRESOLVED, expected FAIL.
2. `F03c_zero_size_L2V4` and `_L3V1`: L1-A PARTIAL and L1-C PARTIAL, no expectation written.

**Unresolved discrepancies between evaluators.** None. No pair of sides differed beyond tolerance at any
configuration that passed readback.

**Blocks not run as specified.**

| Block | Why | What exists |
| --- | --- | --- |
| L1-G | It is defined over the cohort files. The hashed fixture set contains no file with an excluded construct, and no scanner was written. | Nothing. |
| L3-C | Julia was not run. | `julia/extract_models.jl`, written against the source of StructuralIdentifiability.jl v0.5.34, **not executed anywhere**. |
| L3-D | Needs L3-C. The comparator for the Julia output is not written; it will be written against real output, not against a guess of its format. | Nothing. |
| L3-E, L3-F | Defined on L3-C. | The parser-based comparisons of Section 7. |

**Defects found in the harness during development, before its hash.** Each was corrected in the harness. No expected
value was changed.

| # | Defect | Found by |
| --- | --- | --- |
| D1 | COPASI species values set through `setInitialConcentration` did not take effect; values are now set as particle numbers | readback, L1-A |
| D2 | derivative scale was not a number where the file sets no compartment size | `F03a_unset_size` |
| D3 | the local/global swap of mutation 5 looked up the wrong table | inspection while writing the mutation |
| D4 | the manifest gave a compartment no role when it occurs in no kinetic law, although it enters through the volume division | expected row of `F03a_unset_size` |
| D5 | L1-A did not read back compartment sizes | re-reading v0.2, Part II |
| D6 | L1-F used the libSBML reader; it now uses reader X as specified | re-reading v0.2, Part II |
| D7 | L1-B could not report a rule target that side T holds as a plain symbol | mutation 4 |
| D8 | layer-3 comparisons on the parser's reading were labelled L3-E and L3-F | re-reading v0.3, Section 4.1 |

**Known deviations of harness v1 from the specification, found after its hash and left in place.**

| # | Deviation |
| --- | --- |
| K1 | L3-B returns FAIL for a symbol that does not follow the naming rule. Part V of v0.2 prescribes PARTIAL for an unmapped symbol. It affects mutation 15d only. |
| K2 | Symbols absent from the analysed system get a fourth manifest label. The rule of v0.2, Part III, has three verdicts and would make a dropped symbol with no provision UNDOCUMENTED. 12 rows; none is among the expected rows. |
| K3 | The manifest's comparator role comes from the parser, not from the Julia extraction. |
| K4 | L2-C reads assignment formulas with a parser that covers the constructs in the fixtures (arithmetic, `exp`). Other constructs would raise an error, not a wrong result. |
| K5 | The domain flag of Section 4.4 names the cancelled factor but was never exercised. |

## 10. Answers to the open API questions (v0.2, Part VIII)

| Question | libRoadRunner 2.12.0 | COPASI 4.49.313 |
| --- | --- | --- |
| set and read a species as concentration, as amount | `setValue("[A]", v)`, `setValue("A", v)`; same keys to read | initial particle number = amount x quantity-to-number factor, then `updateInitialValues` on the changed objects and `applyInitialValues`; read `getConcentration()` or particle number over the factor |
| rates | reaction: `getValue(id)`; `getValue("[A]'")` concentration rate, `getValue("A'")` amount rate | `getFlux()`; `getConcentrationRate()`; `getRate()` over the factor for amounts |
| time | `model.setTime(t)` | `setInitialTime(t)` before applying initial values |
| local parameters by identifier | not addressable | renamed when mass action is recognised |
| consequence | promoted copy (`r1_k`), used after the equivalence check, which passed | same |
| rule targets after a value is set | recomputed (72 of 72) | recomputed (72 of 72) |
| initial assignments | applied at load | become initial expressions; must be cleared for a relaxed configuration (18 files) and are evaluated at load for a constrained one |
| unset compartment size | file accepted, size held as 1.0 | file accepted, size held as 1.0 |
| zero compartment size | file accepted; a concentration cannot be held | same |
| embedded libSBML | 5.22.0, by its own report | the string 5.22.0 is in the binary; the Python interface offers no call that reports it |

Side T's loader and the harness's reader use python-libsbml 5.21.2.

StructuralIdentifiability.jl 0.5.34, read from its source and not executed: the object `@ODEmodel` returns has the
fields `poly_ring`, `x_vars`, `y_vars`, `u_vars`, `parameters`, `x_equations`, `y_equations`; an equation is a
polynomial or a fraction of two. Whether the script works as written is not known until it is run.

## 11. What this qualification does and does not show

- All three numerical sides read SBML through libSBML (5.21.2, 5.22.0, 5.22.0). An error common to those versions in
  reading a file would not be seen. Reader X is free of libSBML and covers species flags and stoichiometry only.
- The hand-derived values and the harness have one author. Agreement of side H with the others rules out slips of
  implementation, not a shared misreading of SBML semantics by that author.
- The fixtures are small and were chosen for known transformations. They say how the harness behaves on those
  transformations. They say nothing about how often any of them occurs in the census; nothing was counted.
- L2-C and the symbolic export comparison use the same computer-algebra family as TORUS.
- Blocks without a mutation (Section 8) have not been shown to detect a defect.

## 12. Decisions that remain with the owner

| # | Decision | Options | Evidence here |
| --- | --- | --- | --- |
| O1 | Amend the rate scale of v0.3, Section 4.2 | Proposed text: "the scale of a compared pair is the larger of `T_r` and the two values compared". For a pair that includes side T this can change the outcome only when the other side's value exceeds `T_r` by less than the tolerance itself. Or keep the rule and accept UNRESOLVED as the verdict for a defect that zeroes a rate on side T. | variant run: mutation 4 FAIL, nothing else changes |
| O2 | Zero-size compartments | Write PARTIAL in L1-A and L1-C into the expectation of `F03c` (a new fixture hash), or declare a zero size outside the contract with a written reason (NOT APPLICABLE). How many census models have one is not known. | both references fail readback at 12 of 12 configurations |
| O3 | L1-G | Add fixtures with excluded constructs and a scanner, then qualify the block; or define it in the cohort protocol without fixture qualification. | none |
| O4 | Julia | Run `julia/extract_models.jl` on the four fixture files (command below). That settles whether the script works and gives the real output format, against which the L3-C and L3-D comparator is then written and qualified, including mutations 15a and 15d. | script unexecuted |
| O5 | Symbol mapping in L3-B and the manifest | Keep the naming rule, and state that a file not following it is PARTIAL (correcting K1); or map up to a one-to-one renaming. | mutation 15d |
| O6 | Fourth manifest label (K2) | Keep it, or fold those rows into UNDOCUMENTED as the three-verdict rule reads. | 12 rows |
| O7 | Whether to re-run qualification after O1 to O6 | A second qualification needs amended criteria written and logged before it runs, new hashes for whatever changes, and results labelled as obtained after the amendment (v0.2, Part V, rule 6). | — |

Command for O4, from the folder of this report, in the Julia environment that ran BM3:

```
julia julia/extract_models.jl results/julia_extraction_fixtures.jsonl fixtures/files/FX1_S_abs.jl fixtures/files/FX1_S_rel.jl fixtures/files/FX1_S_panel.jl fixtures/files/FX2_S_abs.jl
```

It reads the `@ODEmodel` block of each file, builds the model, writes it out, and calls no identifiability function.
The first line of its output records the Julia and package versions it found.

## 13. Files

`fixture_qualification/`: this report; `HASHES_QUALIFICATION.txt` (SHA-256 of every file below);
`env/` (4 files); `fixtures/build_fixtures.py`, `fixtures/FIXTURES.sha256`, `fixtures/files/` (43 SBML files, 4
Julia files, `expected.json`, `mutations.json`); `harness/` (`sv_core.py`, `sv_contract.py`, `sv_export.py`,
`run_qualification.py`); `julia/extract_models.jl`; `HARNESS.sha256`; `results/` (two result files, two logs).
Amendment A1 is one level up, beside the three drafts.

## 14. Status

What changed: the harness exists and is hashed; the fixtures were run once as the run of record; qualification did
not pass, for the three reasons of Section 1.

What remains open: decisions O1 to O7; the Julia-side blocks; block L1-G.

The next check: the owner's decision on O1 and O2, and the Julia run of O4 on the four fixture files.
