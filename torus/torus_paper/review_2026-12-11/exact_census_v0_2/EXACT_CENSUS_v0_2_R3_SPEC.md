# TORUS exact census v0.2, part R3 — specification

Written 11 December 2026, before any census code was written or run. Saved to the owner's repository and hashed before
the script exists. No result of this procedure has been seen.

## Purpose and scope

Acceptance check R3 of CA-1 v1.0 (section 3), and nothing else: "`blocked_reactions` equals the set recomputed by the
exact census (FLINT) from the same definition: the attribute decimals summed exactly. The two implementations share no
code."

Out of scope, not computed: the reduced-pool steady rank and floor of census v0.2, BM3 Part A, patch 11, any change to
the engine, the records, CA-1 or the manuscript. BIOMD 579 has no `blocked_reactions` in the v4.5 run (analysis
timeout) and is not among the 625 records evaluated here.

## Inputs (read-only)

| Input | Identification |
|---|---|
| v4.5 records | `lie/runs/ebi_user_full_v45/torus_results.jsonl`, SHA-256 `502374c295f14b15f7b67dc5aa863d618fe3a2c6a0f99c3e7f7ae35e6ceb96be`; the records with `status: "ok"` (625) |
| Definition | `TORUS_CORRECTIVE_AMENDMENT_CA1_v1.0.md`, SHA-256 `4620fff1e70fc4115becec4a0c54694d8ce35c931660f4a6643a91d441c7ea9b`, section 1 (blocked reaction) and section 2 item 1 (coefficient, sum, rows, columns) |
| SBML files | the file named in each record. The census hashes the bytes it reads and requires equality with the record's `sha256` field. |
| Engine v4.5 | `7cf19f2ba50176bb09c607c7789d6442ae082936eaa29b1ce7cb468249950f52`, named for identification only; not imported, not read by the census |

## Definition implemented

All of it is read from the SBML file's XML; no SBML library is used.

1. **Level.** The `level` attribute of the root `sbml` element. Levels 2 and 3 are evaluated; any other level makes the
   model unevaluable (none of the 625 records reports another level).
2. **Elements.** Only elements in an SBML core namespace (`http://www.sbml.org/sbml/level2...` or
   `http://www.sbml.org/sbml/level3/version1/core` / `.../version2/core`), in the structure
   `sbml > model > listOfSpecies > species` and `sbml > model > listOfReactions > reaction >
   listOfReactants|listOfProducts > speciesReference`. Modifiers are not species references here. Elements in other
   namespaces (annotations, packages) are ignored.
3. **Species.** Declared in `listOfSpecies`. `boundaryCondition` and `constant` are XML Schema booleans (`true`, `1`,
   `false`, `0`, surrounding white space removed). Absent: false in Level 2; unevaluable in Level 3, where both are
   required.
4. **Coefficient of a species reference.** The `stoichiometry` attribute as written, read as a finite decimal
   (Python `decimal.Decimal`, finite values only) and converted exactly to a fraction. Absent: 1 in Level 2,
   unevaluable in Level 3. Unevaluable when the reference has a `stoichiometryMath` child, when its `id` is the
   `symbol` of an `initialAssignment` or the `variable` of any rule, or when the text is not a finite decimal.
5. **Net coefficient.** Per reaction and species, reactant coefficients with sign −1 and product coefficients with sign +1,
   summed exactly, over every reaction in the file before any filtering.
6. **Columns of N.** Reactions, in document order, with a nonzero net coefficient on at least one species that is
   declared, not boundary and not constant.
7. **Rows of N.** Those species, in document order, with a nonzero net coefficient in at least one column.
8. **Blocked set B.** Reaction r is blocked iff rank(N without column r) = rank(N) − 1 (CA-1 section 1, second form).
   Ranks are exact, computed with FLINT on N with each row multiplied by the least common multiple of its
   denominators (row scaling changes no rank). A second method is computed for internal consistency: an integer basis
   of ker N (FLINT `fmpz_mat.nullspace`); r is blocked iff every basis vector has a zero r-component. The two must
   give the same set. An empty N (no column) gives B empty.

## How the census differs from the engine

Shared with the engine: the definition text, the expat XML parser under Python's standard library, Python itself, and
the author (Claude wrote both). The census therefore does not protect against a misreading of the definition common
to both.

Not shared: no code of the engine, of the 11 December probe or of census v0.1 (which used the engine's loader) is
imported or copied. The census uses `xml.dom.minidom` (the engine uses `xml.etree.ElementTree`), `decimal.Decimal`
(the engine uses `Fraction(text)`), species attributes from the XML (the engine uses libSBML for them), FLINT integer
ranks and nullspaces (the engine uses SymPy `rref`), and the rank-deletion criterion (the engine uses pivot rows with
a single nonzero entry).

## Unevaluable models (each listed with its reason; never counted as a match)

- **U1** file missing, or its SHA-256 differs from the record's `sha256`.
- **U2** XML not parseable; root not `sbml`; no `model`; level not 2 or 3; a reaction without `id`; a repeated reaction
  or species id; a species reference that names an undeclared species.
- **U3** a coefficient that rule 4 cannot read exactly (reason recorded).
- **U4** a `boundaryCondition` or `constant` value that is not a boolean, or is absent in Level 3.
- **U5** the two internal methods disagree; an exception; more than 600 s for the model.
- **U6** the record's `blocked_reactions` is missing, is not a list of strings, or repeats an id.

## Comparison and verdict

- **Match:** evaluable, and the census set equals the record's `blocked_reactions` as sets of reaction id strings.
- **Mismatch:** evaluable, and the sets differ. Listed with the ids found only by the census, the ids found only by
  the engine, the size and rank of N.
- **R3 passes** only if all 625 records are evaluable and all 625 match.
  **R3 fails** if any mismatch exists. **R3 is not established** if there is no mismatch but at least one model is
  unevaluable. Counts and every non-matching model are reported, whatever the verdict.
- **Secondary, reported, not part of the verdict:** the number of columns of N against the record's `n_reactions`
  (the engine's active reactions, from its float path). Every difference is listed.

## Execution

1. This specification is saved to the owner's repository and its SHA-256 recorded before the script is written.
2. The script is written and run on the fixtures `TOY_A` to `TOY_E` (`tests_v4_5/fixtures`), whose blocked sets are
   recorded in `tests_v4_5/test_ca1_v4_5.py`: `TOY_A` {R1}, `TOY_B` {R3}, `TOY_C` {R3}, `TOY_D` {}, `TOY_E` {}. A toy
   failure is a code error, fixed before the freeze. The toy check is not part of R3.
3. The script's SHA-256 is written into a freeze file beside this specification before the cohort run. Any code change
   after the cohort run starts gets a new version; both results are then reported.
4. Cohort run: the 625 records in one pass, with the same frozen script, on a cloud machine whose SBML copies are
   checked file by file against the record hashes (U1). Environment: Python 3.13.18, python-flint 0.9.0, expat 2.9.0.
5. Outputs: one line per model (`exact_census_v0_2_r3_results.jsonl`: file, status, reason, census set, record set,
   rows, columns, rank, verdict), a summary, a result note and a hash list. No output is edited after the run. A
   mismatch is diagnosed in the result note after the comparison is complete; the diagnosis does not change the
   verdict.
