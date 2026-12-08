"""Supporting information tables from the output tables of the separate implementation. python3 -I make_si.py"""
import pandas as pd, numpy as np
O, OB = "/home/claude/p3/out", "/home/claude/p3/outB"
E = pd.read_csv(f"{O}/evidence_table_full.csv"); D = pd.read_csv(f"{O}/domains_summary.csv"); T = pd.read_csv(f"{O}/posthoc_tie_conventions.csv")
E["mutant"] = np.where(E.hmp_deposited < 0.01, E.name, "published non-hit (" + E.well + ")")
s1 = E.merge(D[["name", "n_plate", "k", "anchor", "R15plus3point_lo", "R18_lo", "R18_hi", "J_subsets", "J_fixedw_min_lo", "J_fixedw_S", "J_fixedw_n_lo_below", "J_box_min_lo", "J_box_S", "J_box_n_below", "classification"]], on="name", how="left").merge(T[["name", "ties_excluded_lo", "ties_excluded_hi"]], on="name", how="left")
cols = {"well": "well", "mutant": "mutant", "n_obs": "n_observations", "ll_recorded": "loglik_recorded", "ll_recovered": "loglik_deposited_fit_recomputed", "ll_improved": "loglik_improved", "d_ll": "delta_loglik",
        "improved_from": "improved_fit_source", "active": "bounds_active_in_deposited_fit", "sicegar_exact": "delta_loglik_sicegar_from_exact_deposited_start", "authors_improved": "original_call_reruns_improved_of_5",
        "authors_nonhit": "original_call_reruns_nonhit_of_5", "hmp_deposited": "hmp_deposited", "hmp_dep_recomputed_lo": "hmp_deposited_fit_recomputed_lo", "hmp_dep_recomputed_hi": "hmp_deposited_fit_recomputed_hi",
        "table2like_lo": "hmp_fixed_input_lo", "table2like_hi": "hmp_fixed_input_hi", "primary_lo": "hmp_18_recomputed_lo", "primary_hi": "hmp_18_recomputed_hi", "secondary_lo": "hmp_15_recomputed_3_held_lo",
        "secondary_hi": "hmp_15_recomputed_3_held_hi", "plate_medians": "plate_medians_in_recomputed_scoring", "ties_excluded_lo": "hmp_expanded_15_medians_ties_excluded_lo", "ties_excluded_hi": "hmp_expanded_15_medians_ties_excluded_hi",
        "R18_lo": "hmp_extended_lo", "R18_hi": "hmp_extended_hi", "n_plate": "plate_wells", "k": "max_wells_deleted", "J_subsets": "deletion_sets_evaluated", "J_fixedw_min_lo": "hmp_joint_deletion_deposited_weights_min_lo",
        "J_fixedw_S": "deletion_set_at_that_minimum", "J_fixedw_n_lo_below": "deletion_sets_below_cutoff_deposited_weights", "J_box_min_lo": "hmp_joint_deletion_weights_box_min_lo", "J_box_S": "deletion_set_at_weights_box_minimum",
        "J_box_n_below": "deletion_sets_below_cutoff_weights_box", "classification": "extended_domain_class", "anchor": "median_anchor", "C1": "check_deposited_objective", "C2": "check_better_admissible_fit",
        "C3": "check_deposited_call", "C4": "call_under_improved_fit", "verdict": "protocol_verdict"}
s1 = s1[list(cols)].rename(columns=cols); s1.loc[s1.hmp_deposited >= 0.01, ["call_under_improved_fit", "protocol_verdict"]] = ["stays non-hit", "not applicable (published non-hit)"]
s1.to_csv("si/S1_Table.csv", index=False)
d = pd.read_csv(f"{O}/descriptor_detail.csv"); nm = E.set_index("wid").mutant; d["mutant"] = d.wid.map(nm); d["well"] = d.wid.map(E.set_index("wid").well)
d = d[["well", "mutant", "Parameter", "w", "dep_value", "rec_value", "dep_pert", "rec_pert", "dep_q", "rec_q_lo", "rec_q_hi", "imp_value", "imp_pert", "imp_q_lo", "imp_q_hi"]].rename(columns={"Parameter": "descriptor", "w": "weight",
     "dep_value": "value_deposited", "rec_value": "value_deposited_fit_recomputed", "dep_pert": "perturbation_deposited", "rec_pert": "perturbation_deposited_fit_recomputed", "dep_q": "p_two_sided_deposited",
     "rec_q_lo": "p_two_sided_deposited_fit_recomputed_lo", "rec_q_hi": "p_two_sided_deposited_fit_recomputed_hi", "imp_value": "value_improved", "imp_pert": "perturbation_improved", "imp_q_lo": "p_two_sided_improved_lo", "imp_q_hi": "p_two_sided_improved_hi"})
d.to_csv("si/S2_Table.csv", index=False)
b = pd.concat([pd.read_csv(f"{OB}/bootstrap_70.77_all.csv"), pd.read_csv(f"{OB}/bootstrap_82.1_all.csv")])
b = b[["plate", "pos", "name", "n", "b0", "stat_deep", "stat_proc", "p_asym", "rec", "k_ge", "p_boot", "ci_lo", "ci_hi", "q_bh", "cls", "sim_q95", "p3_lo", "p3_hi", "p3_call", "primary_lo", "primary_call"]].rename(columns={"pos": "position", "name": "mutant",
     "n": "n_observations", "b0": "threshold_b0", "stat_deep": "lr_statistic_deep_search", "stat_proc": "lr_statistic_bootstrap_procedure", "p_asym": "p_asymptotic", "rec": "p_bootstrap_recorded_run", "k_ge": "simulated_statistics_ge_observed_of_999",
     "p_boot": "p_bootstrap_second_run", "ci_lo": "wilson95_lo_second_run", "ci_hi": "wilson95_hi_second_run", "q_bh": "bh_q_second_run", "cls": "monte_carlo_class_second_run", "sim_q95": "simulated_95th_percentile",
     "p3_lo": "constrained_fit_hmp_fixed_input_lo", "p3_hi": "constrained_fit_hmp_fixed_input_hi", "p3_call": "constrained_fit_call_fixed_input", "primary_lo": "constrained_fit_hmp_18_recomputed_lo", "primary_call": "constrained_fit_call_18_recomputed"})
b.to_csv("si/S3_Table.csv", index=False)
t = T.rename(columns={"name": "mutant", "T2_lo": "archived_exact_float_lo", "T2_hi": "archived_exact_float_hi"}); t.to_csv("si/S4_Table.csv", index=False)
print({f: pd.read_csv(f"si/{f}").shape for f in ("S1_Table.csv", "S2_Table.csv", "S3_Table.csv", "S4_Table.csv")})
open("si/S1_File.txt", "w").write("""Column descriptions for S1-S4 Tables
All tables come from the separate, AI-assisted implementation described in the Methods (Use of artificial intelligence tools; Table 4).
HMP = weighted harmonic mean p-value. "lo" and "hi" are the lower and upper ends of an interval. Intervals quantify sensitivity to scoring inputs; they are not confidence intervals.

S1 Table (23 rows: 21 affected wells, 2 improved published non-hits)
well, mutant                         plate / position and mutant name
loglik_recorded                      log-likelihood in the deposited goodness-of-fit table
loglik_deposited_fit_recomputed      log-likelihood of the deposited fit, recovered from the deposited curve and evaluated on the Data File S2 observations
loglik_improved, delta_loglik        best admissible fit found, and its gain over the recorded value
improved_fit_source                  which search returned the improved fit
bounds_active_in_deposited_fit       parameters of the deposited fit that lie on a fitting bound
delta_loglik_sicegar_from_exact_deposited_start   gain when sicegar's optimiser is started from the recovered deposited vector (0 = stays at the start)
original_call_reruns_improved_of_5 / _nonhit_of_5 five seeded reruns of the original AutoDRY fitting call: runs with the better fit, and runs scored as non-hits
hmp_deposited                        deposited HMP
hmp_deposited_fit_recomputed_*       HMP of the deposited fit, recomputed with the reconstructed scoring rule
hmp_fixed_input_*                    improved fit, deposited medians and weights, three perturbation means held at deposited p (Table 2, fixed interval)
hmp_18_recomputed_*                  improved fit, all 18 descriptors recomputed, no scoring input varied
hmp_15_recomputed_3_held_*           improved fit, 15 descriptors recomputed with recomputed medians, three perturbation means held
plate_medians_in_recomputed_scoring  recomputed, or deposited (held) on plates whose deposited medians are not reproducible from the deposit
hmp_expanded_15_medians_ties_excluded_*  expanded analysis of the 15 medians and the weights, ties excluded (18 robust / 3 borderline)
hmp_extended_*                       extended 18-descriptor domain, rectangular bound (Table 2, expanded interval)
plate_wells, max_wells_deleted, deletion_sets_evaluated   joint-deletion check: plate size, largest deletion, number of sets enumerated
hmp_joint_deletion_deposited_weights_min_lo, deletion_set_at_that_minimum, deletion_sets_below_cutoff_deposited_weights
hmp_joint_deletion_weights_box_min_lo, deletion_set_at_weights_box_minimum, deletion_sets_below_cutoff_weights_box
extended_domain_class                robust or borderline under the extended domain
median_anchor                        exact, or approximate where deposited medians are not reproducible
check_*, call_under_improved_fit, protocol_verdict   outcomes of the frozen checks of the recomputation protocol

S2 Table (414 rows: 23 wells x 18 descriptors)
weight                               deposited descriptor weight
value_*, perturbation_*              descriptor value and value minus plate reference, for the deposited table, the recomputed deposited fit and the improved fit
p_two_sided_*                        two-sided p-value: deposited, or the bracket obtained from the deposited empirical-null points

S3 Table (104 rows: 52 cohort wells x 2 thresholds)
threshold_b0                         70.77 or 82.1
lr_statistic_deep_search             likelihood-ratio statistic from the 40-start search
lr_statistic_bootstrap_procedure     statistic from the procedure applied to observed and simulated trajectories
p_asymptotic                         half the chi-square(1) upper tail
p_bootstrap_recorded_run             bootstrap p-value of the first (recorded) run, for the 42 wells listed in its record; blank otherwise
simulated_statistics_ge_observed_of_999, p_bootstrap_second_run, wilson95_*, bh_q_second_run, monte_carlo_class_second_run   second run
simulated_95th_percentile            95th percentile of the simulated statistics
constrained_fit_*                    HMP interval and call of the constrained fit under the two scoring rules

S4 Table (21 rows)
archived_exact_float_*               expanded interval of the archived replay (rounding-dependent comparison with the median)
ties_excluded_*                      plate values within 1e-9 x max(1, |median|) of the median excluded on both sides
ties_included_*                      a tied value counted as the first value on each side
abs0_*, abs1e-14_*, abs1e-12_*, abs1e-10_*   absolute tolerance bands, median reconstructed from the scored well's own row
*_class                              robust if the lower end is at least 0.01, borderline otherwise
""")
