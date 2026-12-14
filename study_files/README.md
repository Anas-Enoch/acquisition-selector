# Study files

This folder holds every protocol, script, frozen record and saved result behind the paper's numbers, at the relative paths given in S1 Table of the paper and expected by the scripts. The scripts hard-code these paths and check many inputs by SHA-256, so **do not move or rename anything in this folder**. Run every command in [`../docs/REPRODUCTION_GUIDE.md`](../docs/REPRODUCTION_GUIDE.md) from here, or let [`../reproduce.py`](../reproduce.py) do it.

The folder holds 102 study files and this index. The tables below group them by study, in the order the paper reports them. "S1 Table" marks the files the paper lists by hash; the others are inputs the scripts read or check (for example a self-test report bound by a freeze, or a hash-only input of a post hoc script). Roles and hashes are also in [`../MANIFEST.csv`](../MANIFEST.csv).

| Study | Files | Paper |
|---|---|---|
| [NOVA-D](#nova-d) | 18 | §3.1; Table 1 |
| [G1-R](#g1-r) | 14 | §3.2; Tables 1 and 2 |
| [NHANES: protocol, blocks and development runner](#nhanes-protocol-blocks-and-development-runner) | 8 | §4.2 |
| [NHANES 2011–12 development](#nhanes-201112-development) | 10 | §4.2; S1 Text |
| [NHANES stability screen](#nhanes-stability-screen) | 12 | §4.3; Table 3 |
| [NHANES 2013–14 evaluation](#nhanes-201314-evaluation) | 10 | §4.4; Table 4 |
| [Post hoc analyses](#post-hoc-analyses) | 19 | §4.5; S1 Appendix S1.5 |
| [Legacy: earlier archive analyses](#legacy-earlier-archive-analyses) | 11 | Not reported since manuscript version 1.15 |

## NOVA-D

Manuscript §3.1 and Table 1, rows 1–2. The two frozen selector modules in `nhanes_fa/frozen/` are listed here and are shared by every study.

| File | Role | S1 Table |
|---|---|---|
| [`nhanes_fa/frozen/p5_gate3a.py`](nhanes_fa/frozen/p5_gate3a.py) | Frozen | yes |
| [`nhanes_fa/frozen/p6_n2.py`](nhanes_fa/frozen/p6_n2.py) | Frozen | yes |
| [`nova_d_calib.py`](nova_d_calib.py) | Frozen | yes |
| [`nova_d_calibration_sweep.json`](nova_d_calibration_sweep.json) | Calibration sweep written by nova_d_calib.py |  |
| [`nova_d_exact_ordering.py`](nova_d_exact_ordering.py) | Exact population ordering at the shrinkage floor |  |
| [`nova_d_exact_ordering_alpha_n.py`](nova_d_exact_ordering_alpha_n.py) | Frozen | yes |
| [`NOVA_D_EXACT_ORDERING_NOTE_v1.2.md`](NOVA_D_EXACT_ORDERING_NOTE_v1.2.md) | Frozen | yes |
| [`nova_d_integrity.py`](nova_d_integrity.py) | Replicate-log integrity check |  |
| [`nova_d_out/exact_ordering.json`](nova_d_out/exact_ordering.json) | Output of nova_d_exact_ordering.py |  |
| [`nova_d_out/exact_ordering_alpha_n.json`](nova_d_out/exact_ordering_alpha_n.json) | Frozen | yes |
| [`nova_d_out/FREEZE.json`](nova_d_out/FREEZE.json) | Frozen | yes |
| [`nova_d_out/integrity.json`](nova_d_out/integrity.json) | Frozen | yes |
| [`nova_d_out/nova_d_result.json`](nova_d_out/nova_d_result.json) | Frozen | yes |
| [`nova_d_out/replicates.jsonl`](nova_d_out/replicates.jsonl) | Frozen | yes |
| [`nova_d_out/selftest.json`](nova_d_out/selftest.json) | Self-test report bound by the freeze |  |
| [`NOVA_D_PROTOCOL_v0.3.md`](NOVA_D_PROTOCOL_v0.3.md) | Frozen | yes |
| [`NOVA_D_RESULT_v1.2.md`](NOVA_D_RESULT_v1.2.md) | Frozen | yes |
| [`nova_d_run.py`](nova_d_run.py) | Frozen | yes |

## G1-R

Manuscript §3.2, Table 1, rows 3–4, and Table 2.

| File | Role | S1 Table |
|---|---|---|
| [`G1_REGULARISATION_PROTOCOL_v0.5.md`](G1_REGULARISATION_PROTOCOL_v0.5.md) | Frozen | yes |
| [`G1R_EVIDENCE_TIMING_CHECK_v0.1.json`](G1R_EVIDENCE_TIMING_CHECK_v0.1.json) | Post hoc provenance check output | yes |
| [`g1r_evidence_timing_check_v0.1.py`](g1r_evidence_timing_check_v0.1.py) | Post hoc provenance check script | yes |
| [`g1r_integrity.py`](g1r_integrity.py) | Frozen | yes |
| [`g1r_out/FREEZE.json`](g1r_out/FREEZE.json) | Frozen | yes |
| [`g1r_out/g1r_result.json`](g1r_out/g1r_result.json) | Frozen | yes |
| [`g1r_out/integrity.json`](g1r_out/integrity.json) | Frozen | yes |
| [`g1r_out/replicates.jsonl.gz`](g1r_out/replicates.jsonl.gz) | Frozen | yes |
| [`g1r_out/selftest.json`](g1r_out/selftest.json) | Frozen | yes |
| [`g1r_out/SHA256SUMS_G1R_v1.0.txt`](g1r_out/SHA256SUMS_G1R_v1.0.txt) | Frozen | yes |
| [`G1R_RESULT_v1.1.md`](G1R_RESULT_v1.1.md) | Frozen | yes |
| [`g1r_run.py`](g1r_run.py) | Frozen | yes |
| [`S6A_FROZEN_OBJECTIVE_A_v0.1.csv`](S6A_FROZEN_OBJECTIVE_A_v0.1.csv) | Frozen pre-run output export | yes |
| [`S8_PRESPECIFIED_SECONDARY_CONTRASTS_v0.1.csv`](S8_PRESPECIFIED_SECONDARY_CONTRASTS_v0.1.csv) | Prespecified secondary contrast export | yes |

## NHANES: protocol, blocks and development runner

Manuscript §4.2. Protocol v0.4, the five blocks, the analyte list and the frozen development run.

| File | Role | S1 Table |
|---|---|---|
| [`nhanes_fa_analytes.json`](nhanes_fa_analytes.json) | Analyte list (29 retained analytes, classes) |  |
| [`nhanes_fa_block.json`](nhanes_fa_block.json) | Protocol v0.3 block 1 allocation |  |
| [`nhanes_fa_blocks_v0.4.json`](nhanes_fa_blocks_v0.4.json) | Development feasibility gate | yes |
| [`NHANES_FA_FREEZE_HASHES_v0.4.txt`](NHANES_FA_FREEZE_HASHES_v0.4.txt) | Freeze hashes of the v0.4 development run |  |
| [`nhanes_fa_out/FAS_G_development_v04_result.json`](nhanes_fa_out/FAS_G_development_v04_result.json) | Development feasibility gate | yes |
| [`NHANES_FA_PROTOCOL_v0.4.md`](NHANES_FA_PROTOCOL_v0.4.md) | Development feasibility gate | yes |
| [`NHANES_FA_RESULT_v1.1.md`](NHANES_FA_RESULT_v1.1.md) | Development feasibility gate | yes |
| [`nhanes_fa_run.py`](nhanes_fa_run.py) | Development feasibility gate | yes |

## NHANES 2011–12 development

Manuscript §4.2. The redacted reading copy of the development result, and the two development-only diagnostics run before the evaluation protocol was frozen (S1 Text).

| File | Role | S1 Table |
|---|---|---|
| [`Development_only/nhanes_value_transport_affine_rank_interval.py`](Development_only/nhanes_value_transport_affine_rank_interval.py) | Exploratory diagnostic code | yes |
| [`Development_only/NHANES_VALUE_TRANSPORT_AFFINE_RANK_v0.2.json`](Development_only/NHANES_VALUE_TRANSPORT_AFFINE_RANK_v0.2.json) | Exploratory aggregate output | yes |
| [`Development_only/nhanes_value_transport_dev_gate.py`](Development_only/nhanes_value_transport_dev_gate.py) | Exploratory diagnostic code | yes |
| [`Development_only/NHANES_VALUE_TRANSPORT_DEV_GATE_v0.1.json`](Development_only/NHANES_VALUE_TRANSPORT_DEV_GATE_v0.1.json) | Exploratory aggregate output | yes |
| [`Development_only/NHANES_VALUE_TRANSPORT_DEV_GATE_v0.2.json`](Development_only/NHANES_VALUE_TRANSPORT_DEV_GATE_v0.2.json) | Exploratory aggregate output | yes |
| [`Development_only/nhanes_value_transport_dev_gate_v02.py`](Development_only/nhanes_value_transport_dev_gate_v02.py) | Exploratory diagnostic code | yes |
| [`NHANES_FA_DEVELOPMENT_RESULT_REDACTED_v1.0.json`](NHANES_FA_DEVELOPMENT_RESULT_REDACTED_v1.0.json) | Labelled redacted derivative | yes |
| [`NHANES_VALUE_TRANSPORT_DEV_GATE_v0.1.md`](NHANES_VALUE_TRANSPORT_DEV_GATE_v0.1.md) | Exploratory diagnostic | yes |
| [`NHANES_VALUE_TRANSPORT_DEV_GATE_v0.2.md`](NHANES_VALUE_TRANSPORT_DEV_GATE_v0.2.md) | Exploratory diagnostic | yes |
| [`NHANES_VALUE_TRANSPORT_E1_PLANNING_v0.1.md`](NHANES_VALUE_TRANSPORT_E1_PLANNING_v0.1.md) | Planning addendum | yes |

## NHANES stability screen

Manuscript §4.3 and Table 3.

| File | Role | S1 Table |
|---|---|---|
| [`nhanes_fa_prediction_v0.4.json`](nhanes_fa_prediction_v0.4.json) | Unfrozen development screen | yes |
| [`nhanes_fa_stab_out/dev_fit.json`](nhanes_fa_stab_out/dev_fit.json) | Unfrozen development screen | yes |
| [`nhanes_fa_stab_out/screen_v0.4.json`](nhanes_fa_stab_out/screen_v0.4.json) | Unfrozen development screen | yes |
| [`nhanes_fa_stability.py`](nhanes_fa_stability.py) | Unfrozen development screen | yes |
| [`NHANES_FA_STABILITY_CLOSEOUT_ADDENDUM_v0.4_r1.md`](NHANES_FA_STABILITY_CLOSEOUT_ADDENDUM_v0.4_r1.md) | Unfrozen development screen | yes |
| [`NHANES_FA_STABILITY_CLOSEOUT_v0.4.md`](NHANES_FA_STABILITY_CLOSEOUT_v0.4.md) | Unfrozen development screen | yes |
| [`nhanes_fa_stability_independent_check.py`](nhanes_fa_stability_independent_check.py) | Unfrozen development screen | yes |
| [`nhanes_fa_stability_independent_check_result.json`](nhanes_fa_stability_independent_check_result.json) | Unfrozen development screen | yes |
| [`nhanes_fa_stability_margin_check.py`](nhanes_fa_stability_margin_check.py) | Unfrozen development screen | yes |
| [`nhanes_fa_stability_margin_check_result.json`](nhanes_fa_stability_margin_check_result.json) | Unfrozen development screen | yes |
| [`nhanes_fa_stability_margin_check_result_local.json`](nhanes_fa_stability_margin_check_result_local.json) | Unfrozen development screen | yes |
| [`NHANES_FA_STABILITY_PREDICTION_PROTOCOL_v0.4.md`](NHANES_FA_STABILITY_PREDICTION_PROTOCOL_v0.4.md) | Unfrozen development screen | yes |

## NHANES 2013–14 evaluation

Manuscript §4.4 and Table 4: the frozen protocol and runner, the one-time evaluation records and the two RFC 3161 timestamp receipts.

| File | Role | S1 Table |
|---|---|---|
| [`nhanes_fa_adjacent_cycle.py`](nhanes_fa_adjacent_cycle.py) | Protocol and verification | yes |
| [`NHANES_FA_ADJACENT_CYCLE_DRY_RUN_v0.1.json`](NHANES_FA_ADJACENT_CYCLE_DRY_RUN_v0.1.json) | Protocol and verification | yes |
| [`NHANES_FA_ADJACENT_CYCLE_H_ATTEMPT.json`](NHANES_FA_ADJACENT_CYCLE_H_ATTEMPT.json) | Evaluation record | yes |
| [`NHANES_FA_ADJACENT_CYCLE_H_AUTHORISATION.json`](NHANES_FA_ADJACENT_CYCLE_H_AUTHORISATION.json) | Evaluation record | yes |
| [`NHANES_FA_ADJACENT_CYCLE_H_RESULT.json`](NHANES_FA_ADJACENT_CYCLE_H_RESULT.json) | Evaluation record | yes |
| [`NHANES_FA_ADJACENT_CYCLE_H_TIMESTAMP_v0.1.tsr`](NHANES_FA_ADJACENT_CYCLE_H_TIMESTAMP_v0.1.tsr) | Evaluation record | yes |
| [`NHANES_FA_ADJACENT_CYCLE_H_TIMESTAMP_v0.1.txt`](NHANES_FA_ADJACENT_CYCLE_H_TIMESTAMP_v0.1.txt) | Evaluation record | yes |
| [`NHANES_FA_ADJACENT_CYCLE_PROTOCOL_v0.1.md`](NHANES_FA_ADJACENT_CYCLE_PROTOCOL_v0.1.md) | Protocol and verification | yes |
| [`NHANES_FA_ADJACENT_CYCLE_TIMESTAMP_v0.1.tsr`](NHANES_FA_ADJACENT_CYCLE_TIMESTAMP_v0.1.tsr) | Protocol and verification | yes |
| [`NHANES_FA_ADJACENT_CYCLE_TIMESTAMP_v0.1.txt`](NHANES_FA_ADJACENT_CYCLE_TIMESTAMP_v0.1.txt) | Protocol and verification | yes |

## Post hoc analyses

Manuscript §4.5 and S1 Appendix S1.5.

| File | Role | S1 Table |
|---|---|---|
| [`CONSOLIDATED_ACQUISITION_PAPER_v1.10_bundle/S2_Table.csv`](CONSOLIDATED_ACQUISITION_PAPER_v1.10_bundle/S2_Table.csv) | Supporting Information table read by the population audit at this hard-coded path |  |
| [`CONSOLIDATED_ACQUISITION_PAPER_v1.10_bundle/S5_Table.csv`](CONSOLIDATED_ACQUISITION_PAPER_v1.10_bundle/S5_Table.csv) | Supporting Information table read by the population audit at this hard-coded path |  |
| [`CONSOLIDATED_PAPER_POSTHOC_INTEGRATION_v0.2.md`](CONSOLIDATED_PAPER_POSTHOC_INTEGRATION_v0.2.md) | Post hoc integration record | yes |
| [`enhance_e1_e2.py`](enhance_e1_e2.py) | Hash-only input of the script that wrote METHOD_ENHANCEMENT_POPULATION_AUDIT_v0.1.json; first published here |  |
| [`enhance_e3.py`](enhance_e3.py) | Hash-only input of the script that wrote METHOD_ENHANCEMENT_POPULATION_AUDIT_v0.1.json; first published here |  |
| [`enhance_e4.py`](enhance_e4.py) | Hash-only input of the script that wrote METHOD_ENHANCEMENT_POPULATION_AUDIT_v0.1.json; first published here |  |
| [`METHOD_ENHANCEMENT_FROM_REFERENCE_LIBRARY_v0.1.md`](METHOD_ENHANCEMENT_FROM_REFERENCE_LIBRARY_v0.1.md) | Hash-only input of the script that wrote METHOD_ENHANCEMENT_POPULATION_AUDIT_v0.1.json; first published here |  |
| [`METHOD_ENHANCEMENT_OPERATIVE_SUMMARY_v0.2.json`](METHOD_ENHANCEMENT_OPERATIVE_SUMMARY_v0.2.json) | Post hoc summary output | yes |
| [`method_enhancement_operative_summary_v0.2.py`](method_enhancement_operative_summary_v0.2.py) | Post hoc summary script | yes |
| [`METHOD_ENHANCEMENT_POPULATION_AUDIT_v0.1.json`](METHOD_ENHANCEMENT_POPULATION_AUDIT_v0.1.json) | Post hoc audit output | yes |
| [`METHOD_ENHANCEMENT_POPULATION_AUDIT_v0.1.md`](METHOD_ENHANCEMENT_POPULATION_AUDIT_v0.1.md) | Post hoc audit report | yes |
| [`method_enhancement_population_audit_v0.1.py`](method_enhancement_population_audit_v0.1.py) | Post hoc audit script | yes |
| [`nhanes_shrinkage_invariance.py`](nhanes_shrinkage_invariance.py) | Hash-only input of the script that wrote NHANES_SHRINKAGE_INVARIANCE_CHECK_v0.1.json; first published here |  |
| [`NHANES_SHRINKAGE_INVARIANCE_CHECK_v0.1.json`](NHANES_SHRINKAGE_INVARIANCE_CHECK_v0.1.json) | Post hoc sensitivity output | yes |
| [`nhanes_shrinkage_invariance_check_v0.1.py`](nhanes_shrinkage_invariance_check_v0.1.py) | Post hoc sensitivity script | yes |
| [`POSTHOC_E1_SENSITIVITY_v0.1.json`](POSTHOC_E1_SENSITIVITY_v0.1.json) | Post hoc aggregate reproduction output | yes |
| [`posthoc_e1_sensitivity_v0.1.py`](posthoc_e1_sensitivity_v0.1.py) | Post hoc aggregate reproduction script | yes |
| [`POSTHOC_S7_NHANES_SHRINKAGE_v0.1.csv`](POSTHOC_S7_NHANES_SHRINKAGE_v0.1.csv) | Post hoc sensitivity export | yes |
| [`S6B_POSTHOC_RECOVERY_v0.1.csv`](S6B_POSTHOC_RECOVERY_v0.1.csv) | Post hoc cross-tabulation export | yes |

## Legacy: earlier archive analyses

Manuscript versions 1.12 to 1.14 reported results recorded on an earlier archive of 186 public study records. Version 1.15 removed them, because the pipeline that built the archive is not public. These saved records are kept because S1 Table and S1 Text still list them, and `reproduce.py verify` still checks them, marked "legacy". No finding in the current manuscript depends on them.

**Paper IV**

| File | Role | S1 Table |
|---|---|---|
| [`p4e_scale_sensitivity.json`](p4e_scale_sensitivity.json) | Saved post hoc scale sensitivity output | yes |
| [`p4e_scale_sensitivity.py`](p4e_scale_sensitivity.py) | Post hoc scale sensitivity script | yes |
| [`paper4_heldout_evaluation/p4e_primary_descriptive.json`](paper4_heldout_evaluation/p4e_primary_descriptive.json) | Saved held-out benchmark summary | yes |
| [`paper4_primary_inference/p4g_structural_zero_audit/p4g_structural_zero_audit.json`](paper4_primary_inference/p4g_structural_zero_audit/p4g_structural_zero_audit.json) | Saved equal-study bootstrap and structural-zero audit | yes |

**Gate 3A**

| File | Role | S1 Table |
|---|---|---|
| [`gate3a_out/gate3a_run_manifest.json`](gate3a_out/gate3a_run_manifest.json) | Run manifest | yes |
| [`gate3a_out/gate3a_secondary.json`](gate3a_out/gate3a_secondary.json) | Saved secondary aggregate result | yes |
| [`gate3a_out/gate3a_summary.json`](gate3a_out/gate3a_summary.json) | Saved aggregate result | yes |

**N2**

| File | Role | S1 Table |
|---|---|---|
| [`N2_REPLAY_RECORD.md`](N2_REPLAY_RECORD.md) | Exploratory replay record | yes |
| [`N2_RESULT_RECORD.md`](N2_RESULT_RECORD.md) | Result record | yes |

**Paper III**

| File | Role | S1 Table |
|---|---|---|
| [`PAPER3_REML_CORRECTION.md`](PAPER3_REML_CORRECTION.md) | Implementation correction record | yes |

**Archive synthesis**

| File | Role | S1 Table |
|---|---|---|
| [`SELECTOR_CLAIM_EVIDENCE_MATRIX_v0.4.md`](SELECTOR_CLAIM_EVIDENCE_MATRIX_v0.4.md) | Claim–evidence matrix | yes |

