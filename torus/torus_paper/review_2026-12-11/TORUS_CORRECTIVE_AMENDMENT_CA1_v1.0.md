# TORUS — corrective amendment CA-1 (steady-state measurement constraints) — DRAFT v0.8

Status: **CA-1 v1.0, frozen by SHA-256 on 11 December 2026.** This freeze covers the amendment text only.
Written 11 December 2026 from the owner's four decisions of that day. No code, record, manuscript or package file has
been changed. Inputs already known when this was written, and inspected: the exploratory probes in
`torus_paper/review_2026-12-11/` (note, addendum A1). The rerun below is therefore a **corrective recomputation, not a
prospective test**; freezing this text does not make those findings prospective.

Draft v0.2 audits Section 4 against the post-patch-10 TeX sources. The engineering specification and owner choices remain those of draft v0.1.

Draft v0.3 changes Section 2 item 1 (exact coefficients before summing), adds item 1b and check R4, states in item 5 that the
11 rate-law-proven zero fluxes stay in the reduced pool, adds one unit test, and records the owner's choices O1–O5 of
11 December 2026, 13:01, in Section 8. Sections 0, 1, 4, 5, 6 and 7 are the text of draft v0.2 (9610d06b…), unchanged.

Draft v0.4 applies the owner's three changes of 11 December 2026, 13:27, to Section 2 items 1 and 1b and to R4: the
guard runs before any filtering and before any support check; N_exact has rows only for species whose balance enters
the ODE; a species reference set by an initial assignment is unsupported for the exact check, with no decimal
fallback. It also adds the guard fields to item 3 and a second guard test (`TOY_G`). The owner chose the legacy float
path with a guard over a single exact matrix. Everything else is the text of draft v0.3 (ec49671d…).

Draft v0.5 applies the owner's clarification of 11 December 2026, 13:37: the parent process receives and stores the
guard result before the worker starts the legacy analysis and merges it into the final record whatever the status;
every file gets an explicit guard outcome; R4 separates a completed comparison with two empty lists from one that
did not complete and states how the two known libSBML crashes are handled. The evidence record under R4 now reports
both denominators. Item 1 is the owner-approved text of draft v0.4 (1391347d…), unchanged.

Draft v0.6 applies the owner's two clarifications of 11 December 2026, 13:44: item 1b defines the time limits (a
bounded preflight for the guard; the legacy 240 s budget does not pay for the guard or the acknowledgement) and what
an `incomplete` record keeps; R4 applies the mismatch rule to partial results and limits `not_completed` to BIOMD 429
and 499. One point differed from the owner's wording in v0.6; the owner adopted it (see v0.7 below). The acknowledgement
design of draft v0.5 (769eb2e6…) is otherwise unchanged.

Draft v0.7 records the owner's decisions of 11 December 2026, 13:48: the launch-based clock and the 60 s preflight
limit of draft v0.6 (f258610c…) are kept, all three timestamps use one monotonic clock, a guard result already stored
by the parent is kept when preflight expires, and R4(d) requires `completed` for the seven legacy timeout files.

Draft v0.8 records the owner's approval of 11 December 2026, 13:51, of item 1b's time limits and of R4(d). It names
the clock (`time.monotonic_ns()`), replaces the third persistence test with the owner's version (the parent withholds
the acknowledgement after storing the guard result; v0.7's wording, a worker that hangs after the result is stored,
ends in an analysis timeout because the parent acknowledges at once), and corrects "Two persistence tests" to three.
Nothing else differs from draft v0.7 (5d30f12d…).

Governing versions: engine v4.4 (21131e7b…), `TORUS_SPEC.md` (164c3a48…), census records `ebi_user_full_v44_derived`
(7a3cfdfc…), `EXACT_CENSUS_SPEC_v0.1.md` (799148f6…), `BM3_SPEC_v1.0.md` (57b7f8e6…), manuscript post patch 10.

## 0. Statement that replaces addendum A1, section A1.2, items 2 and 4

Let g be the detected algebra, M the set of admissible steady states, E(S) the engine's residual for a measurement set
S (every functional imposed) and R(S) the residual that the measurements really leave within g (only functionals of
quantities that are not identically zero on M). Then E(S) ⊆ R(S) ⊆ g, hence dim πE(S) ≤ dim πR(S).

| Quantity | What follows |
| --- | --- |
| Residual parameter-acting dimension | The computed value is a lower bound. |
| A surviving parameter-acting direction | A valid certificate, if an admissible steady state exists. |
| Reduction from a baseline that is exact | The computed reduction is an upper bound. |
| "Fluxes lower the concentration-only floor" (count of models) | An upper bound within g only where the concentration-only baseline is exact, e.g. on strictly positive steady states. The unconditional "at most 554" of addendum A1 is withdrawn. |
| A panel attains the floor of its pool | No bound follows from the inclusion. |
| Synergy pairs, greedy stalls, greedy versus minimum panel size | No one-sided bound. Recompute as formal quantities, or withdraw their observational reading. |

Nonvanishing witnesses establish the validity of measurement constraints within g. They do not establish completeness
of g, and they do not by themselves give a single-experiment statement across distinct components of M.

## 1. Definitions

- **Formal constraint.** The functional l(w) of Table 1, imposed whatever the measured value.
- **Observational constraint.** The same functional, imposed only if the measured quantity is not identically zero on
  the observed solution set.
- **Stoichiometrically blocked reaction.** Reaction r with v_r = 0 for every v in ker N, N being the stoichiometric
  matrix over the species that active reactions change. Equivalently rank(N without column r) = rank(N) − 1.
- **Regimes.** Dynamic: with unknown generic initial states, formal and observational constraints coincide for every
  concentration and every rate law that is not the zero function. Steady: they can differ.

## 2. Engine change (v4.5) — specification only

1. Steady regime: compute the set B of stoichiometrically blocked reactions from exact coefficients.
   - **Coefficient.** For every species reference, the decimal written in the SBML `stoichiometry` attribute, read as
     an exact fraction. Level 2: an absent attribute is 1. `stoichiometryMath`, an unset Level 3 value and a reference
     set by a rule keep their v4.4 treatment (unsupported).
   - **Initial assignment on a species reference.** The assignment takes precedence over the attribute (SBML Level 3
     Core, section 3.4.8), so the attribute is not the coefficient, and no rounded value is converted to a fraction.
     Such a file is flagged `exact_stoichiometry_unsupported`: B and the `_excl_blocked` fields are not computed for
     it, and its v4.4 fields are unchanged. It is reported before the run is accepted (R4).
   - **Sum.** Reactant and product coefficients are summed per reaction and species as fractions, before any
     conversion to floating point and before any reaction or species is filtered.
   - **Rows of N_exact.** Only species whose balance enters the ODE: species that are neither boundary nor constant and
     that have a nonzero exact net coefficient in at least one reaction. A boundary or constant species gets no row,
     whatever its coefficients; a row for it would impose a balance the model does not contain and could mark a flux
     as blocked that is not. Rows are not scaled by compartment volume (scaling a row does not change ker N).
   - **Columns of N_exact.** The reactions with a nonzero exact net coefficient on at least one such species.
   - B is computed from N_exact in exact rational arithmetic (SymPy rationals, no new dependency).
   - Converting the engine's float sums to rationals afterwards is not permitted: 0.1 + 0.2 − 0.3 is 5.6e-17 in floating
     point, and the engine's exponent rule turns it into a nonzero rational.

   1b. Guard.
   - **Comparison.** For every reaction and every species it references (boundary and constant species included),
     the exact net coefficient (item 1: attribute decimals summed as fractions) is compared with the float sum of the
     v4.4 path (libSBML's values, summed in the legacy order). Both directions are recorded separately:
     `exact_zero_float_nonzero` and `float_zero_exact_nonzero`. The comparison draws no random numbers.
   - **Order.** It is the worker's first action on a file: before any support check, before the dynamic species are
     determined and before `fix_exponents` removes inactive reactions.
   - **Persistence.** In v4.4 the worker sends one record, when the analysis returns, and the parent builds the timeout
     and crash records itself; a guard kept only in the worker would be lost when the parent kills it. In v4.5 the
     worker sends the guard result to the parent as a separate first message and waits for the parent's
     acknowledgement. The parent appends the result to `torus_guard.jsonl` in the output folder, flushes it, and only
     then acknowledges; the worker starts the support checks and the legacy analysis after that. When the parent
     writes the final record, whether it comes from the worker or is the parent's own timeout or crash record, it
     merges the stored guard result into it.
   - **Time limits.** Three timestamps are taken with `time.monotonic_ns()`: process launch (parent), start of the
     comparison (worker, sent in its message) and acknowledgement (parent). The Python documentation states that the
     `time.monotonic()` clock is the same for all processes, on macOS since Python 3.10; the package requires Python
     3.11 or later. `time.monotonic_ns()` is documented as similar to `time.monotonic()`, returning nanoseconds. Preflight is the time from launch to
     acknowledgement and is limited to 60 s. This is a new cutoff: if it changes the status of a file relative to v4.4,
     that is reported under R1. The legacy 240 s limit is unchanged in length. It charges elapsed time from launch, as
     in v4.4, minus only the interval from the start of the comparison to the acknowledgement. Starting it at the
     acknowledgement would refund process start-up and imports, which v4.4 charges, and is not adopted.
     A preflight that exceeds 60 s ends the worker, and the final record has status `timeout` and
     `timeout_phase: preflight`. Its guard outcome depends on what the parent holds: `not_completed` only if the parent
     has stored no guard result; if the result was already stored when preflight expired, the record keeps it, with
     its `guard_status` and both mismatch lists, and R4(a) applies. A timeout after the acknowledgement has
     `timeout_phase: analysis`.
   - **Pairs.** The unit of comparison is a (reaction, species) pair, with every species reference of that species in
     that reaction. If any of these references cannot be resolved to an exact decimal (set by an initial assignment,
     set by a rule, `stoichiometryMath`, or unset in Level 3), the whole pair is uncomparable.
   - **Outcome.** Every final record carries `guard_status`:
     `completed` (every pair compared; both lists present, possibly empty);
     `incomplete` (a result reached the parent and at least one pair is uncomparable: the record keeps both mismatch
     lists for all fully compared pairs, and lists each uncomparable pair with its reason);
     `not_completed` (no guard result reached the parent; the reason and the phase are recorded: worker died with its
     exit code, preflight time limit reached with no stored result, or an error with its type).
   - The v4.4 code path, which uses the float sums for the changed species, the active reactions and the linking
     constraints, is otherwise unchanged, so that R1 stays a like-for-like comparison. A non-empty list means the
     v4.4 analysis was built on an incidence pattern that differs from the declared model.
2. Steady regime: the flux candidates are the reactions not in B. The algebra, its dimensions, and every
   concentration-only quantity are unchanged.
3. Records: every v4.4 field keeps its v4.4 meaning (formal). New fields: `guard_status`, with its two lists, its
   uncomparable pairs or its reason (every one of the 1058 files, whatever its status); `timeout_phase` on timeout
   records; and the flag `exact_stoichiometry_unsupported`;
   `blocked_reactions`, and the steady
   concentration-plus-flux quantities on the reduced pool (rank, parameter floor, greedy panel, stall flag, brute-force
   minimum, synergy count), named with the suffix `_excl_blocked`.
4. Dynamic regime, validity gates and seeds: unchanged. The 240 s limit is unchanged in length and in what it charges
   (item 1b, time limits).
5. **Documented incompleteness.** B does not contain every flux that is zero at every steady state. Known instances
   left in the pool: `TOY_E`; 11 reactions in BIOMD 802, 863, 882, 914 and 924 (linear relations among rate laws,
   verified symbolically); nonlinear constraints and irreversibility were not examined. These 11 fluxes remain in the
   reduced formal pool (O1).
6. New version number, SHA-256, entry in the amendment log of `TORUS_SPEC.md`, `TORUS_FREEZE_v4_5.sha256`.

Unit tests fixed with the engine: `TOY_A`–`TOY_E` and BIOMD 60, 113, 150 with the values recorded in the review folder;
and two guard tests, each with a second reaction so that the model is analysed. `TOY_F`: one species on both sides
with decimal coefficients that cancel exactly but not in floating point (reactants 0.1 X and 0.2 X, product 0.3 X);
expected exact net coefficient 0 and one entry in `exact_zero_float_nonzero`. `TOY_G`: the reverse (reactant 1 X,
products 1e-17 X then 1 X, so that the float sum is 0 and the exact sum is not); expected one entry in
`float_zero_exact_nonzero`, present in the final record although the float path has dropped the reaction. Both tests
assert that the guard entry survives filtering. Three persistence tests on `TOY_F`: the worker is stopped after the
acknowledgement and before the analysis returns, and the parent's timeout record must carry `guard_status: completed`
with the `TOY_F` entry and `timeout_phase: analysis`; the worker hangs before it sends the guard result, and the
record must carry status `timeout`, `timeout_phase: preflight` and `guard_status: not_completed`; the parent stores
the guard result and then withholds the acknowledgement (a test hook) until the 60 s preflight limit expires, and the
record must carry status `timeout`, `timeout_phase: preflight`, the stored result with `guard_status: completed` and
the `TOY_F` entry in `exact_zero_float_nonzero`, so that R4(a) rejects it. The tests also assert launch ≤ comparison start ≤
acknowledgement on the monotonic clock. One partial-result
test: `TOY_F` with a further reaction whose species reference is set by an initial assignment; the record must be
`incomplete`, list that pair as uncomparable, and still carry the `TOY_F` entry in `exact_zero_float_nonzero`.

## 3. Reruns and acceptance checks (fixed before the run)

- **Full cohort, v4.5**, all 1058 files, seed 20261011, 240 s limit. This is also the first full run of the final
  engine (v4.4 was derived from the v4.3 run).
- **R1.** Status and every v4.4-defined substantive field identical to the v4.4-derived records in every file, apart
  from run time and the platform-dependent gate outcomes already listed in the manuscript.
- **R2.** The `_excl_blocked` quantities equal the formal ones in every model with no blocked reaction.
- **R3.** `blocked_reactions` equals the set recomputed by the exact census (FLINT) from the same definition: the
  attribute decimals summed exactly. The two implementations share no code.
- **R4.** Guard. Every one of the 1058 final records carries `guard_status`. The run is accepted only if all of the
  following hold; anything else blocks acceptance until it has been reported and the owner has decided how it is handled.
  - (a) No file, whatever its status and whatever its `guard_status`, has an entry in either guard list. This includes
    the lists of fully compared pairs in an `incomplete` record: a known mismatch is rejected even when the rest of
    the file could not be compared.
  - (b) Every analysed file has `guard_status: completed` with both lists empty, and none is flagged
    `exact_stoichiometry_unsupported`. Two empty lists from a completed comparison are a result; a comparison that did
    not complete, or that is incomplete, is not, and is never read as "no mismatch".
  - (c) `incomplete` occurs only on files the engine skips. Each is listed with its uncomparable pairs and reasons.
  - (d) `not_completed` is accepted for BIOMD 429 and BIOMD 499 only, the two files on which libSBML crashes, and only
    with final status `crash`. They are not analysed under v4.4 and stay unanalysed. If the comparison completes on
    either of them before the crash, (a) applies to it as to any file. A `not_completed` outcome on any other file,
    crash or timeout included, blocks acceptance. If any of the seven files recorded as timeouts under v4.4 times out
    again, its record must carry `guard_status: completed`.
  Exploratory evidence, not a substitute for the check (`stoich_prefilter_probe.py`, two comparisons with different
  purposes):
  - Raw XML, no libSBML, all 1058 files, before any filtering: exact and float sums agree in both directions and in
    value in all 162 828 reaction–species pairs (53 443 reactions). This includes the two crash files (BIOMD 429: 16
    reactions, 29 species references; BIOMD 499: no reactions in the file). No initial assignment or rule targets a
    species reference in any file.
  - Engine `load()`, before `fix_exponents`: 648 files parsed, with the engine's own sums equal to the exact sums in
    all 40 151 pairs; 408 files rejected by `load()` (the probe does not record where in `load()` each exit occurred;
    its counter name `engine_unsupported_before_reactions` is a misnomer); 2 files not attempted (the libSBML crashes).
  - The earlier 32 515-pair check covered only reactions kept after filtering.
- **Exact census v0.2.** Recompute, per model, B and the steady rank and floor on the reduced pool; compare with the engine.
- **BM3 Part A, steady panels.** Recompute A1 and A2 for the reduced pool as a post hoc amendment to BM3, reported
  beside the frozen result, not in place of it. Part B is untouched.
- A failure of R1–R4 is reported before anything else. Any changed verdict is reported before the manuscript is edited.

## 4. Audit of the manuscript: every steady-state result that uses measurements

Preserve the dynamic results and original frozen BM3 verdicts. For steady state, distinguish the original formal pool, the formal pool with stoichiometrically blocked fluxes excluded, and observational constraints. For a claim about one experiment, condition on existence and nonvanishing on its observed component or design. A witness on another component cannot justify imposing a row in that experiment. Residual dimensions and counts of surviving parameter-acting directions on the reduced pool are still lower bounds within the detected algebra. Pool attainment, synergy, stalls and minimum panel sizes are formal statistics.

| # | Item (post patch 10) | Status | Action |
| --- | --- | --- | --- |
| 1 | Abstract: "at steady state fluxes lowered the residual in 96%" | observational claim, unsupported | Delete. Do not replace with the probe's 88.5% or with a reduced-pool formal percentage. |
| 2 | Abstract: BM3 absent | — | Add the owner's sentence with 447 completed analyses, zero contradictions, and the failed primary endpoint (124/149, 97 additional parameters in the other 25). Rebalance within the present length (242 words). |
| 3 | Abstract and Introduction: four models with symmetries outside the reaction-wise algebra | comparator-dependent | Attribute the four exact gaps to the time-course comparison in short summaries. If the steady result is also given, name the equation-wise comparator explicitly. Apply the same qualification to the prior-work paragraph in Sect. 7.2. |
| 4 | Sect. 3.1 and Table 1 | missing measurement condition | State the nonzero-observable condition and require a defined ratio, including a nonzero denominator where used. A defined ratio with zero numerator throughout the observed set adds no row. In the footnote say known **nonzero** initial state. Distinguish a formal row from an observational row throughout the section. |
| 5 | Remark 2 (fluxes), steady sentence; Remark 3 (tracers), steady statements | conditional | Limit the flux claim to observably nonzero fluxes. For the tracer statement retain the zero-weight argument for defined ratios of fluxes into a common pool. Condition the time-course constraints on defined pool sizes and nonvanishing flux-to-pool ratios to which the observable is sensitive. Qualify the upstream-pool claim by that same condition. |
| 6 | Table 2, steady, rows 1–2 (622; 608), and Sect. 5.3 prevalence | algebraic counts with conditional certificate interpretation | Keep both counts. The existence condition applies when interpreting them as steady-experiment certificates. Describe 608 as a lower bound because imposed concentration rows can be vacuous. Label the steady column in the caption so its reading is clear without the body text. |
| 7 | Table 2, steady, row 3 (264) | lower bound on survival | Replace the steady entry with the verified reduced-pool survival count, identifying the candidate filter and wording it "at least" subject to the existence qualification. Keep the dynamic entry 264 unchanged. |
| 8 | Table 2, steady, row 4 (600, 95.8%) and row 5 (18, 2.9%); Sect. 5.5 repetitions | formal only | Remove these steady percentages from the main observational conclusions and retain the historical values under the formal label. Apply O4 to placement. Report any revised row 4 statistic as formal and identify the pool. Concentration-only row 5 is unaffected by blocked-flux exclusion. |
| 9 | Sect. 5.5: "the same 264 models … follows from the constraints" | identity for the original formal pool | Withdraw the observational reading. If the identity and its derivation are retained, attach them only to the original formal pool. Do not carry the equality over to the reduced pool. |
| 10 | Sect. 5.6 synergy (104 of 515; 10 568 pairs), Discussion "20%" and relative frequency statement | formal, with a pool-size eligibility limit | Recompute on the reduced pool with its own denominator. Relabel the rate, the rarity/commonness comparison, and the claim about how often synergy changes the minimum as formal descriptions, or remove those generalisations from the main text. |
| 11 | Sect. 5.6 stalls 139 of 622 and brute force 1 of 277 (flux pool); Sect. 7.1 corresponding narrative | formal | Recompute on the reduced pool with its own eligible/completed denominators. Keep any comparisons with greedy or brute force under the formal label and apply O4 to placement. |
| 12 | Sect. 5.6 concentration-pool figures (120 of 605; 2 of 441; 613 models, 1937 budgets) | formal implementation checks | Keep as formal checks. Explicitly distinguish the maximum-rank check from the myopic parameter-acting selection result. |
| 13 | Sect. 4.8 Methods and Sect. 6.4 Results: BM3 A1/A2 steady panels and 2337-panel total | frozen formal result | Preserve the original panel count and verdicts. Label the original steady A1/A2 rows as formal and the steady A2 comparator as equation-wise. Report the reduced-pool repeat separately as post hoc, with its own eligibility, panel count, and unresolved cases. Retain BM3 Part B. |
| 14 | Discussion "Third, the value of fluxes …"; Conclusion "… unless fluxes are measured" | observational claims | Remove the steady elimination claim and the flux exception. Keep the time-course result and explain that an observably nonzero steady flux can supply an independent constraint. |
| 15 | Sects. 4.6, 6.2 and 7.3 "Incompleteness" | equation-wise at steady state | Name the equation-wise comparator and the claim it supports in all three places, including the 482 agreements, four gaps and one unresolved case. Add the owner's 253-of-626 sentence with exploratory status and supplementary provenance. |
| 16 | Sect. 5.1 and steady cohort interpretation | existence unverified | State that the 28 explicitly time-dependent models enter the equation-wise analysis. Specify what persistent equilibrium would require for those models and state that existence of admissible steady states was not established for the cohort. |
| 17 | Sect. 7.3 "Validation scope" | outdated | Add BM3 Part B with its dynamic scope and distinguish independent identifiability testing from steady equation-wise scaling comparisons. |
| 18 | Sect. 5.3 and Sect. 7.3 "Units": steady units comparison (566 of 625) | algebraic comparison | Keep the algebraic count. Condition only its interpretation as an observation-level certificate on existence. |
| 19 | Table 2, last row (5; IQR 3–12), and Sect. 5.5 median concentration count | formal maximum-rank panel size | Retain only as a formal concentration-pool statistic. The five-concentration median is not an observational panel-size guarantee. |
| 20 | Sect. 7.3 "Status": BIOMD 1–100, "Two held" and "72 of 72" | original formal result | Preserve the recorded direction of the expectation. Label 72/72 as historical formal evidence if retained, and withdraw any claim that this tested the observational expectation. Leave the two dynamic comparisons and their denominators as reported. |
| 21 | Sects. 4.1, 4.2 and 5 opening paragraph | provenance would become incorrect | Explain which numbers retain the v4.3/v4.4 provenance and which come from the v4.5 corrective recomputation. Label CA-1 post-probe and corrective. Date-limit "There was no amendment" to the original BM3 run. Update the manuscript source comments and numeric trace to use the correct record for each result. |
| 22 | Sect. 4.3 observation scenarios, Table 2 caption, Sect. 7.3 "Measurement model" | pools and observation assumptions underspecified | Define which pool each endpoint uses. Explain that the reduced pool drops stoichiometrically blocked fluxes and that retained quantities need not all be nonzero. Distinguish formal constraints from constraints supported by the measurement in the idealised single experiment. |
| 23 | Title (O5), Introduction contribution 2, abstract and Conclusion greedy exactness | generic wording can conflate the two objectives | Apply O5 to the title. Everywhere else scope greedy optimality to maximum rank on the specified functionals and budget. Describe the parameter-acting residual as computed exactly and the parameter-acting greedy selection as myopic. |
| 24 | Declarations, Data and Code availability; supplement and reproduction references | release must match the revised claims | Cite CA-1, the versioned records, code and reproduction checks under the appropriate provenance once available. Keep original formal counts traceable. Resolve the repository-link placeholder only against a verified public artifact. |
| 25 | Sect. 5.2 platform comparison and Sect. 7.2 run-time sentence | historical comparability and timing | Attribute the 595-model cross-source agreement and the 1.3 s median to the original census where retained. Do not extend the agreement to the new fields or report that timing as a measurement of v4.5. |

The owner's sentence for item 15: "An exploratory extension of the steady-state construction produced a strictly
larger algebra in 253 of 626 models. Thus, agreement with the equation-wise covariance comparator does not establish
completeness for equilibrium-preserving scalings. The extension was not adopted in the reported method."

## 5. Exploratory probes

Reported separately from the corrective rerun, as exploratory and written after the external reviews were read:
`TORUS_REVIEW_CHECK_2026-12-11.md`, its addendum A1 and their scripts and outputs. Their figures (226, 109, 323, 324,
253, 193, 149, 172) are not quoted as results of the rerun. Erratum: where the note of 11 December cites
"Section 5.4" for the 264-model identity, the subsection is 5.5 (steady-state data).

## 6. Out of scope

No steady-state witness campaign. No adoption of the extended algebra. No new benchmark. No change to dynamic results,
BM2-B or BM3 Part B. No commit, push, release or DOI.

## 7. Order of work

1. Owner edits this text and freezes it (CA-1 v1.0).
2. Engine v4.5 with its unit tests; hash; spec amendment entry; freeze record.
3. Full run; R1–R4; three-line report.
4. Exact census v0.2; BM3 Part A post hoc recomputation.
5. Manuscript patch 11 (hash-gated, from the post-patch-10 files) following section 4; number-trace scripts; adversarial read.
6. Reproduction package with a new version number, local only.

## 8. Owner's choices (recorded 11 December 2026, 13:01; they bind when this text is frozen)

- **O1.** Stoichiometric exclusion only. The 11 fluxes proven zero through rate-law relations in BIOMD 802, 863, 882,
  914 and 924 remain in the reduced formal pool and are documented under 2.5.
- **O2.** The full run is made on the owner's Mac, as the census.
- **O3.** Every v4.4 field keeps its formal meaning. Corrected quantities go into new fields.
- **O4.** Formal steady-state counts go into the supplementary material.
- **O5.** Title: "TORUS: reaction-wise scaling symmetries and measurement selection in SBML models". In the text, exact
  greedy optimality is reserved for the maximum-rank objective, and the parameter-acting residual is described as
  computed exactly (audit row 23).
