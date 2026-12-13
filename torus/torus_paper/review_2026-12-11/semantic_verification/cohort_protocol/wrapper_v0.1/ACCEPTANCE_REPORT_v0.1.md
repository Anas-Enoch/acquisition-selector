# TORUS cohort wrapper v0.1 — acceptance report

Run started 2026-12-12T03:44:18Z. Fixtures and acceptance cases only: no cohort model, no Julia, no identifiability solver. Written by `cw_report.py` from `acceptance_results.json`; every number below is read from that file.

**Decision: FAIL.** E3 qualification: qualified.

| Component | Result |
| --- | --- |
| Frozen fixture suite, qualified engine (control) | reproduces the results of record exactly |
| Frozen fixture suite, engine v4.3 as side T | only the expected differences |
| Endpoint against expectations v2, engine v4.3 | 4676 of 4688 compared values as expected, over 44 SBML instances |
| Endpoint against expectations v2, engine v4.5 | 4676 of 4688 compared values as expected, over 44 SBML instances |
| E3 qualification | 64 of 64 hashes equal to item 3; saturation 69/69; coordinate order 67/67 |

## 1. Integrity and environment

- Freeze manifest `328dc489…`: 57 of 57 entries verified on the copies used in this workspace; entries without a copy here: 0. After the run the manifest hash is `328dc489…` and 0 verified entries had changed.
- `FIXTURES_v3.sha256` (`8833c8cc…`): 106 of 106 entries verified.
- `HARNESS_v3.sha256` (`2e05529c…`): 8 of 8 entries verified.
- `ACCEPTANCE_v1.sha256` (`3e05dbe2…`): 29 of 29 entries verified.
- `ACCEPTANCE_v2.sha256` (`15a5ef24…`): 34 of 34 entries verified.
- Fixture manifest is v3 of record: True. Harness manifest is the one of record: True.
- Environment: python 3.13.18, platform Linux-6.18.44-fc-v1607-x86_64-with-glibc2.39, cpu_count 2, sympy 1.14.0, numpy 2.4.4, scipy 1.18.1, python_flint 0.9.0, flint 3.6.0, mpmath 1.3.0, libsbml 5.21.2, libroadrunner 2.12.0, copasi 4.49.313 (Source).
- Wrapper files: `cw_accept.py` `2f8068ac62ae…`, `cw_endpoint.py` `e5960806633c…`, `cw_report.py` `d1c94bf5c8be…`.

## 2. Frozen fixture suite

**Control.** The frozen runner, unchanged, with engine v4.5: exit 0, harness verdict "PASSED", 0 differences from `results_v3.json`.

**Engine v4.3 as side T.** One constant replaced in memory (`H45 = "7cf19f2ba50176b…` by the v4.3 hash); no file written. Exit 0.
Differences from the results of record: 15; outside the expected ones: 0.

| File | Scanner | Engine status | L1-G verdict | Expected verdict | As expected |
| --- | --- | --- | --- | --- | --- |
| FG14_dynamic_species_in_exponent_L2V4 | [['G14', 'reaction r1 exponent B']] | ok | FAIL | FAIL | yes |
| FG14_dynamic_species_in_exponent_L3V1 | [['G14', 'reaction r1 exponent B']] | ok | FAIL | FAIL | yes |

An expected FAIL verdict is a match. The harness's own summary line under v4.3 reads "NOT PASSED", because its fixture expectations were written for the qualified engine; that line is not the acceptance criterion. Mutation and control rows under v4.3: {'matched': 66, 'mismatched': 0, 'unexecuted': 0}.

All differences from the record (path: record -> v4.3):

- `/inputs/engine45`: 7cf19f2ba50176bb09c607c7789d6442ae082936eaa29b1ce7cb468249950f52  ->  f50f50498d4c3fc65f45007380c59e56c5b348d5e5203077a9d360c26497ad35
- `/l1g/FG14_dynamic_species_in_exponent_L2V4/as_expected`: True  ->  False
- `/l1g/FG14_dynamic_species_in_exponent_L2V4/engine_as_expected`: True  ->  False
- `/l1g/FG14_dynamic_species_in_exponent_L2V4/engine_class`: G14  ->  None
- `/l1g/FG14_dynamic_species_in_exponent_L2V4/engine_reason`: dynamic species in an exponent  ->  None
- `/l1g/FG14_dynamic_species_in_exponent_L2V4/engine_status`: skipped  ->  ok
- `/l1g/FG14_dynamic_species_in_exponent_L2V4/verdict`: PASS  ->  FAIL
- `/l1g/FG14_dynamic_species_in_exponent_L3V1/as_expected`: True  ->  False
- `/l1g/FG14_dynamic_species_in_exponent_L3V1/engine_as_expected`: True  ->  False
- `/l1g/FG14_dynamic_species_in_exponent_L3V1/engine_class`: G14  ->  None
- `/l1g/FG14_dynamic_species_in_exponent_L3V1/engine_reason`: dynamic species in an exponent  ->  None
- `/l1g/FG14_dynamic_species_in_exponent_L3V1/engine_status`: skipped  ->  ok
- `/l1g/FG14_dynamic_species_in_exponent_L3V1/verdict`: PASS  ->  FAIL
- `/verdict/fixture_results_not_as_expected`: []  ->  ["L1-G FG14_dynamic_species_in_exponent_L2V4: scanner [['G14', 'reaction r1 exponent B']] engine ok None verdict FAIL", "L1-G FG14_dynamic_species_in_exponent_L
- `/verdict/qualification`: PASSED  ->  NOT PASSED

## 3. Endpoint against expectations v2

- Engine v4.3: 4688 values compared, 12 not as expected; change-of-basis invariance holds in every block: True; inequality S3 holds in every regime: True.
- Engine v4.5: 4688 values compared, 12 not as expected; change-of-basis invariance holds in every block: True; inequality S3 holds in every regime: True.
- Execution errors: 0.

### Values not as expected

| Engine | Model | Level | Contract | Field | Expected | Actual |
| --- | --- | --- | --- | --- | --- | --- |
| v4.3 | FIA6_nonrational | L2V4 | a | O-abs.cap | `None` | `1` |
| v4.3 | FIA6_nonrational | L2V4 | b | O-abs.cap | `None` | `1` |
| v4.3 | FIA6_nonrational | L3V1 | a | O-abs.cap | `None` | `1` |
| v4.3 | FIA6_nonrational | L3V1 | b | O-abs.cap | `None` | `1` |
| v4.3 | NC08_witness_closure | L2V4 | a | O-abs.cap | `None` | `0` |
| v4.3 | NC08_witness_closure | L2V4 | b | O-abs.cap | `None` | `0` |
| v4.3 | NC08_witness_closure | L3V1 | a | O-abs.cap | `None` | `0` |
| v4.3 | NC08_witness_closure | L3V1 | b | O-abs.cap | `None` | `0` |
| v4.3 | NC11_mixed_rational_nonrational | L2V4 | a | O-abs.cap | `None` | `1` |
| v4.3 | NC11_mixed_rational_nonrational | L2V4 | b | O-abs.cap | `None` | `1` |
| v4.3 | NC11_mixed_rational_nonrational | L3V1 | a | O-abs.cap | `None` | `1` |
| v4.3 | NC11_mixed_rational_nonrational | L3V1 | b | O-abs.cap | `None` | `1` |
| v4.5 | FIA6_nonrational | L2V4 | a | O-abs.cap | `None` | `1` |
| v4.5 | FIA6_nonrational | L2V4 | b | O-abs.cap | `None` | `1` |
| v4.5 | FIA6_nonrational | L3V1 | a | O-abs.cap | `None` | `1` |
| v4.5 | FIA6_nonrational | L3V1 | b | O-abs.cap | `None` | `1` |
| v4.5 | NC08_witness_closure | L2V4 | a | O-abs.cap | `None` | `0` |
| v4.5 | NC08_witness_closure | L2V4 | b | O-abs.cap | `None` | `0` |
| v4.5 | NC08_witness_closure | L3V1 | a | O-abs.cap | `None` | `0` |
| v4.5 | NC08_witness_closure | L3V1 | b | O-abs.cap | `None` | `0` |
| v4.5 | NC11_mixed_rational_nonrational | L2V4 | a | O-abs.cap | `None` | `1` |
| v4.5 | NC11_mixed_rational_nonrational | L2V4 | b | O-abs.cap | `None` | `1` |
| v4.5 | NC11_mixed_rational_nonrational | L3V1 | a | O-abs.cap | `None` | `1` |
| v4.5 | NC11_mixed_rational_nonrational | L3V1 | b | O-abs.cap | `None` | `1` |

### Per model (engine v4.3, Level 3 Version 1; contract a | contract b)

| Model | Joint domain | dim g | dim L | dim U | Cap | Status | R, relative | R, absolute | Values as expected (both levels, both contracts) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FBD_basis | established | 2 | 1 | 1 | None | demonstrated reduction | [1, 1]/2 | undefined | 208 of 208 |
| FIA1_sum | established | 1 | 1 | 1 | None | certified compatible | undefined | undefined | 208 of 208 |
| FIA2_certificate | established | 1 | 0 | 0 | None | demonstrated reduction | [0, 0]/1 | undefined | 208 of 208 |
| FIA3_state | established | 1 | 0 | 0 | None | demonstrated reduction | undefined | undefined | 208 of 208 |
| FIA4_chain_mixed | established | 2 | 1 | 1 | None | demonstrated reduction | [1, 1]/2 | undefined | 236 of 236 |
| FIA5_value_setting | established | 1 | 1 \| 0 | 1 \| 0 | None | certified compatible (no assignment in scope) \| demonstrated reduction | [1, 1]/1 \| [0, 0]/1 | undefined | 208 of 208 |
| FIA5z_value_zero | established | 1 | 1 | 1 | None | certified compatible (no assignment in scope) \| certified compatible | [1, 1]/1 | undefined | 208 of 208 |
| FIA6_nonrational | established | 2 | 0 | 2 | 1 | unresolved (non-rational) | [0, 1]/2 | undefined | 204 of 208 |
| FIA7_chain_elimination | established | 2 | 1 | 1 | None | demonstrated reduction | [1, 1]/2 | undefined | 236 of 236 |
| NC01_cancelled_factor_restricting | established | 2 | 0 | 1 | None | unresolved (domain) | [0, 1]/2 | undefined | 208 of 208 |
| NC02_cancelled_factor_no_real_zero | established | 2 | 0 | 1 | None | unresolved (domain) | [0, 1]/2 | undefined | 208 of 208 |
| NC03_nested_denominator_harmless | established | 2 | 1 | 1 | None | demonstrated reduction | [1, 1]/2 | undefined | 208 of 208 |
| NC04_nested_denominator_restricting | established | 2 | 0 | 1 | None | unresolved (domain) | [0, 1]/2 | undefined | 208 of 208 |
| NC05_identically_zero_expression | established | 2 | 2 | 2 | None | certified compatible (no assignment in scope) \| certified compatible | [2, 2]/2 | undefined | 208 of 208 |
| NC06_target_from_initial_state | established | 1 | 1 | 1 | None | certified compatible | [1, 1]/1 | undefined | 208 of 208 |
| NC07_observation_restricted | established | 2 | 1 | 1 | None | demonstrated reduction | [1, 1]/1 | [0, 0]/1 | 208 of 208 |
| NC08_witness_closure | established | 1 | 0 | 0 | 0 | demonstrated reduction (witness closure) | [0, 0]/1 | undefined | 204 of 208 |
| NC09_new_symmetry_zero_target | established | 1 | 1 | 1 | None | certified compatible (no assignment in scope) \| certified compatible | [1, 1]/1 | [1, 1]/1 | 208 of 208 |
| NC10_new_symmetry_dependency | established | 1 | 1 | 1 | None | certified compatible | undefined | undefined | 208 of 208 |
| NC11_mixed_rational_nonrational | established | 3 | 0 | 2 | 1 | unresolved (non-rational) | [0, 1]/3 | undefined | 232 of 236 |
| NC12_value_setting_with_restriction | established | 2 | 2 \| 0 | 2 \| 1 | None | certified compatible (no assignment in scope) \| unresolved (domain) | [2, 2]/2 \| [0, 1]/2 | undefined | 208 of 208 |
| NC13_mixed_domain_collapse | not established | 1 | 0 | 1 | None | unresolved (non-rational; joint domain not established) | [0, 1]/1 | undefined | 236 of 236 |

### Wrapper against the frozen `l2c` of the harness

Blocks where the wrapper's lower dimension or interval differs from the frozen harness output (expected where A1 and A2 add the domain test, the unread-node rule or the joint-domain safeguard):

| Block | Wrapper dim L | Frozen compatible | Wrapper interval | Frozen interval | Wrapper status | Frozen status |
| --- | --- | --- | --- | --- | --- | --- |
| v4.3|NC01_cancelled_factor_restricting_L2V4|a | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.3|NC01_cancelled_factor_restricting_L2V4|b | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.3|NC01_cancelled_factor_restricting_L3V1|a | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.3|NC01_cancelled_factor_restricting_L3V1|b | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.3|NC02_cancelled_factor_no_real_zero_L2V4|a | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.3|NC02_cancelled_factor_no_real_zero_L2V4|b | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.3|NC02_cancelled_factor_no_real_zero_L3V1|a | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.3|NC02_cancelled_factor_no_real_zero_L3V1|b | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.3|NC04_nested_denominator_restricting_L2V4|a | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.3|NC04_nested_denominator_restricting_L2V4|b | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.3|NC04_nested_denominator_restricting_L3V1|a | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.3|NC04_nested_denominator_restricting_L3V1|b | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.3|NC12_value_setting_with_restriction_L2V4|a | 2 | 1 | [2, 2] | [1, 1] | certified compatible | demonstrated reduction |
| v4.3|NC12_value_setting_with_restriction_L2V4|b | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.3|NC12_value_setting_with_restriction_L3V1|a | 2 | 1 | [2, 2] | [1, 1] | certified compatible | demonstrated reduction |
| v4.3|NC12_value_setting_with_restriction_L3V1|b | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.3|NC13_mixed_domain_collapse_L2V4|a | 0 | 0 | [0, 1] | [0, 0] | unresolved | demonstrated reduction |
| v4.3|NC13_mixed_domain_collapse_L2V4|b | 0 | 0 | [0, 1] | [0, 0] | unresolved | demonstrated reduction |
| v4.3|NC13_mixed_domain_collapse_L3V1|a | 0 | 0 | [0, 1] | [0, 0] | unresolved | demonstrated reduction |
| v4.3|NC13_mixed_domain_collapse_L3V1|b | 0 | 0 | [0, 1] | [0, 0] | unresolved | demonstrated reduction |
| v4.5|NC01_cancelled_factor_restricting_L2V4|a | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.5|NC01_cancelled_factor_restricting_L2V4|b | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.5|NC01_cancelled_factor_restricting_L3V1|a | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.5|NC01_cancelled_factor_restricting_L3V1|b | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.5|NC02_cancelled_factor_no_real_zero_L2V4|a | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.5|NC02_cancelled_factor_no_real_zero_L2V4|b | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.5|NC02_cancelled_factor_no_real_zero_L3V1|a | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.5|NC02_cancelled_factor_no_real_zero_L3V1|b | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.5|NC04_nested_denominator_restricting_L2V4|a | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.5|NC04_nested_denominator_restricting_L2V4|b | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.5|NC04_nested_denominator_restricting_L3V1|a | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.5|NC04_nested_denominator_restricting_L3V1|b | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.5|NC12_value_setting_with_restriction_L2V4|a | 2 | 1 | [2, 2] | [1, 1] | certified compatible | demonstrated reduction |
| v4.5|NC12_value_setting_with_restriction_L2V4|b | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.5|NC12_value_setting_with_restriction_L3V1|a | 2 | 1 | [2, 2] | [1, 1] | certified compatible | demonstrated reduction |
| v4.5|NC12_value_setting_with_restriction_L3V1|b | 0 | 1 | [0, 1] | [1, 1] | unresolved | demonstrated reduction |
| v4.5|NC13_mixed_domain_collapse_L2V4|a | 0 | 0 | [0, 1] | [0, 0] | unresolved | demonstrated reduction |
| v4.5|NC13_mixed_domain_collapse_L2V4|b | 0 | 0 | [0, 1] | [0, 0] | unresolved | demonstrated reduction |
| v4.5|NC13_mixed_domain_collapse_L3V1|a | 0 | 0 | [0, 1] | [0, 0] | unresolved | demonstrated reduction |
| v4.5|NC13_mixed_domain_collapse_L3V1|b | 0 | 0 | [0, 1] | [0, 0] | unresolved | demonstrated reduction |

## 4. E3 qualification (amendment A1, section 8)

- Files examined: 71 (fixture set v3 without the L1-G files, and the 26 acceptance case files). Item 3 completed its exact computation on 64.
- Step 1, hash equal to item 3's own hash where item 3 finds the algebras equal: 64 of 64.
- Step 2, saturation control (a basis vector doubled, same hash): 69 of 69.
- Step 3, coordinate-order control (two coordinates exchanged where the algebra is not symmetric in them, hash changes): 67 of 67.
- Step 4, dimension zero gives the hash of the empty list: True; models of dimension zero among the files: 2.
- Item 3 finds the algebras not equal in: none. Other item-3 outcomes: ['nonrational / None']. Wrapper errors: none.
- **E3 qualified.**

## 5. Runtime and resources

| Stage | Seconds |
| --- | --- |
| integrity | 0.29 |
| suite_control_v45 | 15.03 |
| suite_adapter_v43 | 15.6 |
| endpoint_acceptance | 3.37 |
| e3_qualification | 1.85 |
| total | 36.35 |

Peak resident memory: driver 211.1 MB; largest child process 602.6 MB. 2 CPU cores.
Endpoint module: 176 blocks, median 0.015 s, maximum 0.103 s per block.

## 6. Limitations

- Acceptance tests the wrapper on 22 small models. It says nothing about any cohort model.
- The expectations, the protocol and the wrapper have one author. The owner's reviewer re-derived the 22 models from their descriptions, not from the SBML files or the JSON.
- Branches of the wrapper that no acceptance case exercises: an auxiliary free quantity that remains after elimination; a symbol defined by a rule or a call to a function definition inside an assignment ("dependencies not enumerated"); an identically zero restriction ("no admissible configuration"); an `exp` term inside a denominator; local parameters; under contract b, a fixed target that occurs in another assignment; a witness that lies in the restricted algebra of O-abs.
- A value-setting assignment of an auxiliary target is substituted under both contracts, as the frozen harness does.
- The frozen harness block `l2c` and the wrapper disagree where amendments A1 and A2 add the domain test and the joint-domain safeguard (table in section 3). In the cohort the endpoint is the wrapper's output; the frozen block is kept as a cross-check only.
- The wrapper and the frozen L2-C block use the same computer algebra system. E3 uses item 3's own normal-form function.
- New endpoint quantities exist for the dynamic regime only.
- Run times were measured on models with at most 9 unknowns.

