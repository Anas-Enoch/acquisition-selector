# TORUS — semantic verification: corrective fixture qualification report, v2.0

12 December 2026. The single corrective qualification authorised by the owner on 12 December (01:16), under
specification v0.3 with amendments A1, A2 (with erratum 1) and A3. No census, BM3 or BM2-B model was loaded and no
identifiability function was called, in Python or in Julia. The production engines, the manuscript, the census, CA-1,
patches 11–13 and the failed R1 status were not touched. The failed v1.0 record and erratum E1 stand unchanged.

## 1. Verdict

**Qualification passed**, under the criteria of A3, on fixture set v3: every fixture result as expected in every block;
66 of 66 rows of mutations and controls by required block matched, 0 mismatched, 0 unexecuted; the Julia extraction
complete (12 of 12 records of record); the quotation check passed.

Harness of record: `HARNESS_v3.sha256`, SHA-256 `2e05529cc835c4dfae20bb65447241c1aff05cfe93d9b4a99b946cb5b69e0267`.
Results: `results/results_v3.json`, `9254103a1da9be12e29c1ac7dce5b53c1cbf29dd252b68993f29bbcd0b7c49e7`.

Section 9 says what this does not establish. It says nothing about any census model.

## 2. Order of events

| Step | Time (UTC) | Record |
| --- | --- | --- |
| Amendment A3 | 01:20:57 | `3b6be05d22e6d9931433efd2c3cc6daec7084495384ce2f25cb9e4afab8c5dae` |
| Fixture set v3 hashed (v2 files byte for byte, `expected_v3.json`, `mutations_v3.json`); no harness v3 code yet | 01:21:09 | `8833c8cc72168627c9b66eface844121a7b9b4e8f45933b6ce0bc7baae492fc5` |
| Harness v3 written; development runs without an extraction and with an emulated one | 01:21–01:26 | development only |
| Package verified on the owner's Mac (`fixtures-ok`) | 01:35 | — |
| Julia extraction on the owner's Mac | 01:40 | `c6b61d3dc569fba2d75a9559904ee0d011a588b475b450f5c1ef8ecdece361c3` |
| Reader checked against the real extraction (reader only; the harness was not run on it) — no correction | 01:43 | `extraction/EXTRACTION_RECEIPT.md` |
| Owner's decision: A3 §1.2 kept | before the hash | — |
| Harness, extraction script, extraction and receipt hashed | 01:45:05 | `2e05529c…` |
| Run of record | 01:45:12–01:45:29 | exit 0 |

## 3. Julia extraction

Julia 1.13.1; active project `/Users/nour/.julia/environments/v1.13/Project.toml` (`8051cf63…`), Manifest.toml
`e6f3fd8b…`; StructuralIdentifiability 0.5.34, AbstractAlgebra 0.50.3, Nemo 0.56.2; script `72d3cdc5…` (extraction
script v3). 12 of 12 records with status ok; each record's file hash equals the fixture file's hash, and each block
hash equals the hash of the file's `@ODEmodel` block. These versions match the BM2-B environment recorded in
`lie/bm2/sijl_user_run1`.

## 4. Fixtures: 23 fixtures, 45 SBML files, 631 configurations

| Fixture | Levels | Points per file | L1-A | L1-B | L1-C | L1-D | L1-E | L1-F | P2 | P3 copies | L1-H | Expected manifest rows | L2-C | Hand disagreements | All as expected |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `F01_assembly_volume` | L2V4, L3V1 | 13 | P | n/a | P | P | P | P | – | 8/8 | – | 0 (0 differ) | – | 0 | yes |
| `F02_amount_species` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | 4/4 | – | 0 (0 differ) | – | 0 | yes |
| `F03a_unset_size` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | not perturbed | – | 2 (0 differ) | – | 0 | yes |
| `F03b_zero_dimensional` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | not perturbed | – | 2 (0 differ) | – | 0 | yes |
| `F03c_zero_size` | L2V4, L3V1 | 12 | PARTIAL | n/a | PARTIAL | PARTIAL | P | P | – | not perturbed | – | 0 (0 differ) | – | 0 | yes |
| `F04_unchanged_species` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | 4/4 | – | 2 (0 differ) | – | 0 | yes |
| `F05_boundary_constant` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | 4/4 | – | 0 (0 differ) | – | 0 | yes |
| `F06_assignment_rules` | L2V4, L3V1 | 12 | P | P | P | P | P | P | – | 4/4 | – | 0 (0 differ) | – | 0 | yes |
| `F08_local_shadow` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | PASS | 4/4 | – | 0 (0 differ) | – | 0 | yes |
| `F09_time` | L2V4, L3V1 | 48 | P | n/a | P | P | P | P | – | 4/4 | – | 0 (0 differ) | – | 0 | yes |
| `F10_inactive_exponent` | L2V4, L3V1 | 13 | P | n/a | P | P | P | P | – | 4/4 | – | 6 (0 differ) | – | 0 | yes |
| `F11_mm_cancel` | L2V4, L3V1 | 13 | P | n/a | P | P | P | P | – | 4/4 | – | 0 (0 differ) | – | 0 | yes |
| `FBD_basis` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | 4/4 | PASS | 2 (0 differ) | as expected | 0 | yes |
| `FBRa_abs` | L2V4, L3V1 | 17 | P | n/a | P | P | P | P | – | 4/4 | – | 0 (0 differ) | – | 0 | yes |
| `FBRb_max_min` | L3V2 | 15 | P | n/a | P | P | P | P | – | 2/2 | – | 0 (0 differ) | – | 0 | yes |
| `FIA1_sum` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | 4/4 | PASS | 2 (0 differ) | as expected | 0 | yes |
| `FIA2_certificate` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | 4/4 | PASS | 2 (0 differ) | as expected | 0 | yes |
| `FIA3_state` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | 4/4 | PASS | 2 (0 differ) | as expected | 0 | yes |
| `FIA4_chain_mixed` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | 4/4 | PASS | 4 (0 differ) | as expected | 0 | yes |
| `FIA5_value_setting` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | 4/4 | PASS | 2 (0 differ) | as expected | 0 | yes |
| `FIA5z_value_zero` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | 4/4 | PASS | 2 (0 differ) | as expected | 0 | yes |
| `FIA6_nonrational` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | 4/4 | PASS | 2 (0 differ) | as expected | 0 | yes |
| `FIA7_chain_elimination` | L2V4, L3V1 | 12 | P | n/a | P | P | P | P | – | 4/4 | PASS | 4 (0 differ) | as expected | 0 | yes |

Coverage of the zero-size compartment, reported as A3 requires:

| File | Failed readbacks | Comparisons formed | Coverage reported as expected |
| --- | --- | --- | --- |
| `F03c_zero_size_L2V4` | {'R1': 12, 'R2': 12} | {'L1-B': {}, 'L1-C': {'T~H': 12}, 'L1-D': {}} | True |
| `F03c_zero_size_L3V1` | {'R1': 12, 'R2': 12} | {'L1-B': {}, 'L1-C': {'T~H': 12}, 'L1-D': {}} | True |

Counts, run of record:

| Block | Comparisons that passed (each pair of sides) | Not passed |
| --- | --- | --- |
| L1-A readback | 607 of 631 configurations in each reference | 24 in each: the 12 configurations of each `F03c_zero_size` file |
| L1-B rule targets | 72 per pair, all six pairs | 0 |
| L1-C rates | 1346 per pair with a reference; 1370 for T against hand | 0 |
| L1-D derivatives | 861 per pair | 0; 24 not formed, all in `F03c` |
| L1-E, L1-F (reader X) | 45 of 45 files; reader X equals the libSBML reader in 45 of 45 | 0 |
| loaders v4.4 and v4.5 | same symbolic model in 45 of 45 files | 0 |
| P2 local parameters | 96 comparisons per file, 2 files | 0 |
| P3 compartment x 0.5 and x 3 | 82 of 82 copies | — |
| L1-H constrained configurations | 132 target values, 288 rates | 0; the value before the change was rejected in 120 of 120 cases where the target moved |

Tolerance (A3 §1): one scale, `max(U_r, |a|, |b|)`, for every pair. `U_r` was defined for every reaction of every
fixture. Largest `T_r / U_r` without injection: 1.0. Cancellation: largest `kappa` 3.0 for rates and 2.9e3 for
derivatives; no comparison agreed only under the term scale. The 50-digit re-evaluation was triggered in no fixture;
it was exercised only by control C-B1.

Manifest: 244 rows over 45 files, 216 CONFORMING, 28 UNDOCUMENTED, 0 INCONSISTENT; 34 expected rows, all matched.
12 rows are absent from the analysed system (A3 §1.2 does not change this; A2 §7 with erratum 1 governs): 8 CONFORMING
under K3 or K5, 4 UNDOCUMENTED (`q` in `FIA4` and `FIA7`, at two levels, which occurs only in initial assignments).

## 5. Block L1-G

| File | Scanner found | Engine | Engine class | Verdict | As expected |
| --- | --- | --- | --- | --- | --- |
| `FG00_admissible_control_L2V4` | nothing | ok | None | PASS | yes |
| `FG00_admissible_control_L3V1` | nothing | ok | None | PASS | yes |
| `FG01_event_L2V4` | G1 (event e1) | skipped: events | G1 | PASS | yes |
| `FG01_event_L3V1` | G1 (event e1) | skipped: events | G1 | PASS | yes |
| `FG02_rate_rule_L2V4` | G2 (rate rule for kr) | skipped: rate/algebraic rules | G2|G3 | PASS | yes |
| `FG02_rate_rule_L3V1` | G2 (rate rule for kr) | skipped: rate/algebraic rules | G2|G3 | PASS | yes |
| `FG03_algebraic_rule_L2V4` | G3 (algebraic rule 1) | skipped: rate/algebraic rules | G2|G3 | PASS | yes |
| `FG03_algebraic_rule_L3V1` | G3 (algebraic rule 1) | skipped: rate/algebraic rules | G2|G3 | PASS | yes |
| `FG04a_conversion_factor_model_L3V1` | G4 (model conversionFactor cf) | skipped: conversion factors | G4 | PASS | yes |
| `FG04b_conversion_factor_species_L3V1` | G4 (species A conversionFactor cf) | skipped: conversion factors | G4 | PASS | yes |
| `FG05_rule_on_dynamic_species_L2V4` | G5 (assignment rule for B) | skipped: assignment rule on a dynamic species | G5 | PASS | yes |
| `FG05_rule_on_dynamic_species_L3V1` | G5 (assignment rule for B) | skipped: assignment rule on a dynamic species | G5 | PASS | yes |
| `FG06_variable_stoichiometry_L2V4` | G6 (reaction r1 reactant A) | skipped: variable stoichiometry | G6 | PASS | yes |
| `FG06_variable_stoichiometry_L3V1` | G6 (reaction r1 reactant A) | skipped: variable stoichiometry | G6 | PASS | yes |
| `FG07_variable_compartment_L2V4` | G7 (compartment c1) | skipped: variable compartment | G7 | PASS | yes |
| `FG07_variable_compartment_L3V1` | G7 (compartment c1) | skipped: variable compartment | G7 | PASS | yes |
| `FG08_piecewise_L2V4` | G8 (reaction r1 kinetic law) | skipped: MathML construct piecewise | G8 | PASS | yes |
| `FG08_piecewise_L3V1` | G8 (reaction r1 kinetic law) | skipped: MathML construct piecewise | G8 | PASS | yes |
| `FG08b_piecewise_in_rule_L2V4` | G8 (assignment rule for kp (used by r1)) | skipped: MathML construct piecewise | G8 | PASS | yes |
| `FG08b_piecewise_in_rule_L3V1` | G8 (assignment rule for kp (used by r1)) | skipped: MathML construct piecewise | G8 | PASS | yes |
| `FG09_delay_L2V4` | G9 (reaction r1 kinetic law) | skipped: MathML construct delay | G9 | PASS | yes |
| `FG09_delay_L3V1` | G9 (reaction r1 kinetic law) | skipped: MathML construct delay | G9 | PASS | yes |
| `FG10_floor_L2V4` | G10 (reaction r1 kinetic law) | skipped: MathML construct floor | G10 | PASS | yes |
| `FG10_floor_L3V1` | G10 (reaction r1 kinetic law) | skipped: MathML construct floor | G10 | PASS | yes |
| `FG11_ceiling_L2V4` | G11 (reaction r1 kinetic law) | skipped: MathML construct ceiling | G11 | PASS | yes |
| `FG11_ceiling_L3V1` | G11 (reaction r1 kinetic law) | skipped: MathML construct ceiling | G11 | PASS | yes |
| `FG12_rateOf_L3V2` | G12 (reaction r1 kinetic law) | skipped: MathML construct rateOf | G12 | PASS | yes |
| `FG13_symbolic_exponent_L2V4` | G13 (reaction r1 exponent n) | skipped: symbolic exponent without value | G13 | PASS | yes |
| `FG13_symbolic_exponent_L3V1` | G13 (reaction r1 exponent n) | skipped: symbolic exponent without value | G13 | PASS | yes |
| `FG14_dynamic_species_in_exponent_L2V4` | G14 (reaction r1 exponent B) | skipped: dynamic species in an exponent | G14 | PASS | yes |
| `FG14_dynamic_species_in_exponent_L3V1` | G14 (reaction r1 exponent B) | skipped: dynamic species in an exponent | G14 | PASS | yes |
| `FG15_reaction_without_law_L2V4` | G15 (reaction r2) | skipped: reaction without kinetic law | G15 | PASS | yes |
| `FG15_reaction_without_law_L3V1` | G15 (reaction r2) | skipped: reaction without kinetic law | G15 | PASS | yes |
| `FG16_no_active_reaction_L2V4` | G16 (model) | skipped: no active reactions | G16 | PASS | yes |
| `FG16_no_active_reaction_L3V1` | G16 (model) | skipped: no active reactions | G16 | PASS | yes |

## 6. Block L2-C

Results are identical at both SBML levels. This block uses the engine's weight calculus and is a TORUS-side
diagnostic, not an independent check.

| Fixture | d | certified | interval from weight conditions | exact witness | interval of record | analytic (expectation) | status | diagonal extension | steady: d, compatible, not applied |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `FBD_basis` | 2 | 1 | [1, 1] | none | [1, 1] | 1 | demonstrated reduction | 1 | 4, 3, [] |
| `FIA1_sum` | 1 | 1 | [1, 1] | none | [1, 1] | 1 | certified compatible | 1 | 2, 2, [] |
| `FIA2_certificate` | 1 | 0 | [0, 0] | none | [0, 0] | 0 | demonstrated reduction | 0 | 2, 1, [] |
| `FIA3_state` | 1 | 0 | [0, 0] | none | [0, 0] | 0 | demonstrated reduction | 0 | 2, 2, ['p'] |
| `FIA4_chain_mixed` | 2 | 1 | [1, 1] | none | [1, 1] | 1 | demonstrated reduction | 1 | 4, 3, [] |
| `FIA5_value_setting` | 1 | 1 | [1, 1] | none | [1, 1] | 1 | certified compatible | 1 | 2, 2, [] |
| `FIA5z_value_zero` | 1 | 1 | [1, 1] | none | [1, 1] | 1 | certified compatible | 1 | 2, 2, [] |
| `FIA6_nonrational` | 2 | 0 | [0, 2] | direction {'p2': '1', 'x2': '1'}, point {'p1': '1', 'p2': 'E'}, image {'p2': '2*E', 'p1': '1'}, relation requires {'p2': 'E'} | [0, 1] | 0 | unresolved | 0 | 4, 2, [] |
| `FIA7_chain_elimination` | 2 | 1 | [1, 1] | none | [1, 1] | 1 | demonstrated reduction | 0 | 4, 3, [] |

`FIA6_nonrational`: the 50-digit evaluation (relative difference 0.60 along the first basis direction) is reported as a
numerical observation and does not enter the interval. The interval `[0, 1]` rests on the exact witness alone.

## 7. Layer 3

Three groups, kept apart: extraction (L3-C), source fidelity (L3-A file hash against the intended source; L3-D the
parser's reading against the model Julia built), agreement with TORUS (L3-B binding, L3-E Julia model against TORUS's
exact system, L3-F Julia model against R1 and R2, L3-G outputs, L3-H call line). The manifest's comparator role is taken
from the Julia model.

| Case | Extraction: L3-C | Source fidelity: L3-A | Source fidelity: L3-D | Agreement: L3-B | L3-E | L3-F | L3-G | L3-H | Domain flags (parser / Julia vs parser / Julia vs TORUS) | Manifest INCONSISTENT | Expected row outcomes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FX1_S_abs | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | {} / {} / {} | none | L3-A: matched, L3-B: matched, L3-C: matched, L3-D: matched, L3-E: matched, L3-F: matched, L3-G: matched, L3-H: matched |
| FX1_S_panel | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | {} / {} / {} | none | L3-A: matched, L3-B: matched, L3-C: matched, L3-D: matched, L3-E: matched, L3-F: matched, L3-G: matched, L3-H: matched |
| FX1_S_rel | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | {} / {} / {} | none | L3-A: matched, L3-B: matched, L3-C: matched, L3-D: matched, L3-E: matched, L3-F: matched, L3-G: matched, L3-H: matched |
| FX2_S_abs | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | {} / {} / {} | none | L3-A: matched, L3-B: matched, L3-C: matched, L3-D: matched, L3-E: matched, L3-F: matched, L3-G: matched, L3-H: matched |
| FX3_S_abs | PASS | PASS | PASS | PASS | PASS | PASS | PASS | PASS | {'x_A': 'x_A + 1'} / {'x_A': 'x_A + 1'} / {} | none | L3-A: matched, L3-B: matched, L3-C: matched, L3-D: matched, L3-E: matched, L3-F: matched, L3-G: matched, L3-H: matched |
| m12 | PASS | FAIL | PASS | PASS | PASS | PASS | PASS | FAIL | {} / {} / {} | none | (mutation; see the matrix) |
| m13 | PASS | FAIL | PASS | PASS | PASS | PASS | FAIL | PASS | {} / {} / {} | none | (mutation; see the matrix) |
| m14 | PASS | FAIL | PASS | PARTIAL | PARTIAL | PARTIAL | FAIL | PASS | None / {} / None | none | (mutation; see the matrix) |
| m15a | PASS | FAIL | PASS | PASS | FAIL | FAIL | PASS | PASS | {} / {} / {} | none | (mutation; see the matrix) |
| m15b | PASS | FAIL | PASS | FAIL | FAIL | FAIL | PASS | PASS | {} / {} / {} | ['k2'] | (mutation; see the matrix) |
| m15c | PASS | FAIL | PASS | FAIL | FAIL | FAIL | PASS | PASS | {} / {} / {} | ['k3'] | (mutation; see the matrix) |
| m15d | PASS | FAIL | PASS | PASS | PASS | PASS | PASS | PASS | {} / {} / {} | none | (mutation; see the matrix) |
| m15e | PASS | PASS | PASS | FAIL | PARTIAL | PARTIAL | PASS | PASS | None / {} / None | none | (mutation; see the matrix) |
| m15f | PASS | PASS | PASS | PARTIAL | PARTIAL | PARTIAL | PASS | PASS | None / {} / None | ['k3'] | (mutation; see the matrix) |

## 8. Mutations and controls, by required block

| # | What | Required block | Expected | Observed | Outcome |
| --- | --- | --- | --- | --- | --- |
| 1 | volume factor dropped on side T | L1-D | FAIL | FAIL | matched |
| 2 | hasOnlySubstanceUnits flipped on side T | L1-D | FAIL | FAIL | matched |
| 3 | boundary species made dynamic on side T | L1-E | FAIL | FAIL | matched |
| 4 | assignment rule left unsubstituted on side T | L1-B | FAIL | FAIL | matched |
| 4 | assignment rule left unsubstituted on side T | L1-C | FAIL | FAIL | matched |
| 5 | local and global parameter swapped on side T | L1-C | FAIL | FAIL | matched |
| 6 | stoichiometric sign flipped on side T | L1-D | FAIL | FAIL | matched |
| 7 | time frozen at 0 on side T | L1-C | FAIL | FAIL | matched |
| 8 | stale assignment-rule value after a dependency changes, side T | L1-B | FAIL | FAIL | matched |
| 9 | known compartment size made an unknown on side T | manifest:c1 | INCONSISTENT | INCONSISTENT | matched |
| 10 | unknown parameter fixed at its value on side T | manifest:k1 | INCONSISTENT | INCONSISTENT | matched |
| 11 | initial-assignment dependency removed from the SBML-side record | manifest:p2 | differs from the expected row | differs from the expected row | matched |
| 12 | initial condition declared known in the call line | L3-C | PASS | PASS | matched |
| 12 | initial condition declared known in the call line | L3-H | FAIL | FAIL | matched |
| 13 | two independent output gains shared | L3-C | PASS | PASS | matched |
| 13 | two independent output gains shared | L3-G | FAIL | FAIL | matched |
| 14 | absolute output made relative | L3-C | PASS | PASS | matched |
| 14 | absolute output made relative | L3-G | FAIL | FAIL | matched |
| 15a | two parameters exchanged in one equation of the Julia source | L3-A | FAIL | FAIL | matched |
| 15a | two parameters exchanged in one equation of the Julia source | L3-C | PASS | PASS | matched |
| 15a | two parameters exchanged in one equation of the Julia source | L3-D | PASS | PASS | matched |
| 15a | two parameters exchanged in one equation of the Julia source | L3-E | FAIL | FAIL | matched |
| 15a | two parameters exchanged in one equation of the Julia source | L3-F | FAIL | FAIL | matched |
| 15b | two SBML identifiers written as one Julia symbol in the source | L3-B | FAIL | FAIL | matched |
| 15b | two SBML identifiers written as one Julia symbol in the source | L3-C | PASS | PASS | matched |
| 15b | two SBML identifiers written as one Julia symbol in the source | L3-D | PASS | PASS | matched |
| 15b | two SBML identifiers written as one Julia symbol in the source | L3-E | FAIL | FAIL | matched |
| 15b | two SBML identifiers written as one Julia symbol in the source | manifest:k2 | INCONSISTENT | INCONSISTENT | matched |
| 15c | a parameter replaced by its numerical value in the Julia source | L3-B | FAIL | FAIL | matched |
| 15c | a parameter replaced by its numerical value in the Julia source | L3-C | PASS | PASS | matched |
| 15c | a parameter replaced by its numerical value in the Julia source | L3-D | PASS | PASS | matched |
| 15c | a parameter replaced by its numerical value in the Julia source | L3-E | FAIL | FAIL | matched |
| 15c | a parameter replaced by its numerical value in the Julia source | manifest:k3 | INCONSISTENT | INCONSISTENT | matched |
| 15d | control: every symbol renamed one to one, with a declared map | L3-A | FAIL | FAIL | matched |
| 15d | control: every symbol renamed one to one, with a declared map | L3-B | PASS | PASS | matched |
| 15d | control: every symbol renamed one to one, with a declared map | L3-C | PASS | PASS | matched |
| 15d | control: every symbol renamed one to one, with a declared map | L3-D | PASS | PASS | matched |
| 15d | control: every symbol renamed one to one, with a declared map | L3-E | PASS | PASS | matched |
| 15d | control: every symbol renamed one to one, with a declared map | L3-F | PASS | PASS | matched |
| 15d | control: every symbol renamed one to one, with a declared map | L3-G | PASS | PASS | matched |
| 15d | control: every symbol renamed one to one, with a declared map | L3-H | PASS | PASS | matched |
| 15d | control: every symbol renamed one to one, with a declared map | manifest:any | no INCONSISTENT | no INCONSISTENT | matched |
| 15e | declared map sends two SBML parameters to one Julia symbol | L3-B | FAIL | FAIL | matched |
| 15f | a Julia symbol of the source missing from the declared map | L3-B | PARTIAL | PARTIAL | matched |
| 15f | a Julia symbol of the source missing from the declared map | L3-E | PARTIAL | PARTIAL | matched |
| 15f | a Julia symbol of the source missing from the declared map | L3-F | PARTIAL | PARTIAL | matched |
| 16 | L2-C computed vector by vector | L2-C invariance | invariance check fails | invariance check fails | matched |
| 17 | side T reads the event fixture with its events removed | L1-G | FAIL | FAIL | matched |
| C-O1a | side T's rate of r1 forced to 0; references agree | L1-C | FAIL | FAIL | matched |
| C-O1a | side T's rate of r1 forced to 0; references agree | R1-R2 (L1-C) | agree | agree | matched |
| C-O1a | side T's rate of r1 forced to 0; references agree | invariance of R1-R2 | unchanged | unchanged | matched |
| C-O1b | R2's rate of r1 x (1 + 1e-4); T_r x 1e12 | L1-C | UNRESOLVED | UNRESOLVED | matched |
| C-O1b | R2's rate of r1 x (1 + 1e-4); T_r x 1e12 | R1-R2 (L1-C) | disagree | disagree | matched |
| C-O1b | R2's rate of r1 x (1 + 1e-4); T_r x 1e12 | invariance of R1-R2 | unchanged | unchanged | matched |
| C-O1c | side T's rate of r1 x (1 + 1e-4); T_r x 1e12 (A3: T_r enters no acceptance decision) | L1-C | FAIL | FAIL | matched |
| C-O1c | side T's rate of r1 x (1 + 1e-4); T_r x 1e12 (A3: T_r enters no acceptance decision) | invariance of R1-R2 | unchanged | unchanged | matched |
| C-O1c | side T's rate of r1 x (1 + 1e-4); T_r x 1e12 (A3: T_r enters no acceptance decision) | block verdicts without the T_r inflation | unchanged | unchanged | matched |
| C-B1 | side T's double-precision rate of r1 x (1 + 5e-8); 50-digit evaluation untouched | L1-C | PASS | PASS | matched |
| C-B1 | side T's double-precision rate of r1 x (1 + 5e-8); 50-digit evaluation untouched | L1-D | PASS | PASS | matched |
| C-B1 | side T's double-precision rate of r1 x (1 + 5e-8); 50-digit evaluation untouched | rounding labels in L1-C | >= 1 | 24 | matched |
| C-B1 | side T's double-precision rate of r1 x (1 + 5e-8); 50-digit evaluation untouched | rounding labels in L1-D | >= 1 | 44 | matched |
| C-B2 | side T's expression for r1 x (1 + 5e-8) | L1-C | FAIL | FAIL | matched |
| C-B2 | side T's expression for r1 x (1 + 5e-8) | L1-D | FAIL | FAIL | matched |
| C-D1 | cancelled common factor in the Julia source | E-parser flag | x_A + 1 | x_A + 1 | matched |
| C-D1 | cancelled common factor in the Julia source | L3-D flag | x_A + 1 | x_A + 1 | matched |
| C-D1 | cancelled common factor in the Julia source | L3-E flag | none | none | matched |

66 rows: 66 matched, 0 mismatched, 0 unexecuted.

Verdicts raised outside the required blocks, for the layer-3 mutations:

| # | Blocks outside the required ones |
| --- | --- |
| 12 | {"L3-A": "FAIL", "L3-B": "PASS", "L3-D": "PASS", "L3-E": "PASS", "L3-F": "PASS", "L3-G": "PASS", "E-parser": "PASS", "manifest INCONSISTENT": []} |
| 13 | {"L3-A": "FAIL", "L3-B": "PASS", "L3-D": "PASS", "L3-E": "PASS", "L3-F": "PASS", "L3-H": "PASS", "E-parser": "PASS", "manifest INCONSISTENT": []} |
| 14 | {"L3-A": "FAIL", "L3-B": "PARTIAL", "L3-D": "PASS", "L3-E": "PARTIAL", "L3-F": "PARTIAL", "L3-H": "PASS", "E-parser": "PARTIAL", "manifest INCONSISTENT": []} |
| 15a | {"L3-B": "PASS", "L3-G": "PASS", "L3-H": "PASS", "E-parser": "FAIL", "manifest INCONSISTENT": []} |
| 15b | {"L3-A": "FAIL", "L3-F": "FAIL", "L3-G": "PASS", "L3-H": "PASS", "E-parser": "FAIL", "manifest INCONSISTENT": ["k2"]} |
| 15c | {"L3-A": "FAIL", "L3-F": "FAIL", "L3-G": "PASS", "L3-H": "PASS", "E-parser": "FAIL", "manifest INCONSISTENT": ["k3"]} |
| 15d | {"E-parser": "PASS", "manifest INCONSISTENT": []} |
| 15e | {"L3-A": "PASS", "L3-C": "PASS", "L3-D": "PASS", "L3-E": "PARTIAL", "L3-F": "PARTIAL", "L3-G": "PASS", "L3-H": "PASS", "E-parser": "PARTIAL", "manifest INCONSISTENT": []} |
| 15f | {"L3-A": "PASS", "L3-C": "PASS", "L3-D": "PASS", "L3-G": "PASS", "L3-H": "PASS", "E-parser": "PARTIAL", "manifest INCONSISTENT": ["k3"]} |

Notes. L3-A is FAIL for every mutated source, because the hash of a changed file differs from its intended source.
In 15a Julia agreed with the altered source (L3-D PASS) while the comparison with TORUS detected the swapped
parameters (L3-E and L3-F FAIL), which is the behaviour A1 and the owner's decision required. In 15d, with the
declared map, every semantic check passed although the source hash changed.

## 9. What this qualification does and does not establish

- The fixtures were hashed before the harness code, but the harness was developed against them in several
  development runs (v2 and v3), including runs with an extraction emulated from the harness's own parser. The fixtures
  were not unseen. The real extraction was read by the reader only, not by the harness, before the hash.
- An expected PARTIAL (`F03c_zero_size`; the binding cases 14, 15e, 15f) qualifies the harness's handling of that
  case. It does not establish semantic verification of that fixture.
- No fixture has a strongly cancelled rate (largest `kappa` 3.0). Term-scaled agreement is not qualified for such
  rates, and the 50-digit path was exercised only by an injected control.
- The exact-witness search has one positive fixture (`FIA6`) and no negative fixture; its rejection of compatible
  directions was checked only in development.
- The three numerical sides read SBML through libSBML (5.21.2, 5.22.0, 5.22.0); reader X covers species flags and
  stoichiometry only. The hand-derived values and the harness have one author.
- L2-C and the symbolic export comparison use the same computer-algebra family as TORUS.
- The fixtures are small. They show how the harness behaves on the transformations they encode, not how often those
  transformations occur in BioModels. How many TORUS certificates survive under the original SBML constraints is
  unanswered.

## 10. Blockers before any cohort audit (owner decisions; nothing here is authorised)

1. Separate authorisation, and a cohort protocol frozen before any cohort run: which records are side T (the census of
   record is v4.3 with the v4.4 exclusion; v4.5 failed R1 on BIOMD 579), sampling, and the reporting categories for
   undocumented assumptions, relaxed initial assignments, dimension reductions and certificates no longer established
   under the constrained contract. Losing a certificate does not show that a parameter becomes identifiable.
2. A declared symbol map for every cohort `.jl` file, generated from the naming rule and hashed before any run (A2 §6).
3. The Julia extraction of the cohort `.jl` files (450 BM3, 45 BM2-B) on the owner's Mac with extraction script v3. It
   calls no identifiability function.
4. In the cohort a scanner–engine disagreement in L1-G is UNRESOLVED (no hand list exists); the protocol must say how
   such models are reported.

## 11. Status

What changed: the corrective qualification passed, 66 of 66 rows matched, harness of record `2e05529c…`.
What remains open: the four blockers of Section 10, all owner decisions.
The next check: none is authorised; the next step is the owner's decision on a cohort protocol.
