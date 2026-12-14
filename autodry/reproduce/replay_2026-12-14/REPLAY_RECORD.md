# Replay of 14 December 2026

What was run: `reproduce/run_pipeline.py` on a fresh clone of commit `9024443` of branch `autodry`, with new Python and R
environments built from PyPI and conda-forge, and `Data_File_S2.xlsx` checked against its SHA-256. Every step ran except
the second bootstrap (`b02`), whose archived results were copied in as inputs of the later steps. `environment.txt` gives the
machine and the software. Run by Claude (Opus 5.5) under the author's direction; this is not independent human replication.

Before the replay, `verify_integrity.py` passed on two fresh clones, one with `core.autocrlf=true`: 231 of 231 files.

## Result

| | Count |
|---|---|
| Outputs byte-identical to the archived file | 89 |
| Outputs that differ | 17 (12 tables and 5 figure files) |
| Logs identical | 15 |
| Logs identical apart from elapsed-time lines | 7 |
| Logs that differ | 3 |

`comparison.csv` lists every comparison; `SUMMARY.txt` is the runner's summary; `diagnosis.txt` is the output of
`diagnose_differences.py`; `logs/` holds the replay's logs; `staging.csv` lists every staged script with its hash before
and after the path replacement.

Byte-identical include: the 23 exported wells; the recovered deposited fits and all sicegar refits and reruns of the
authors' call (`fits_R.csv`, `curves_R.csv`); the median probes; the expanded intervals and both tie conventions; the
domain evidence, the extended-domain results for all 21 wells (`domains_all.csv`, `domains_summary.csv`), and so the
17 robust and 4 borderline classifications; the constrained rescoring; both bootstrap comparisons; the protocol 2 report;
S1, S3 and S4 Tables and the S1 File.

## What differs, and why

1. **Multistart candidates (`candidates.csv`).** The best candidate of each well agrees to 7.2 × 10⁻⁸ (relative) in every
   parameter and to 4.3 × 10⁻¹⁴ in log-likelihood. The second and third candidates have the same log-likelihoods
   (to 7.8 × 10⁻¹⁴) but different parameter vectors: they lie on flat directions of the likelihood, where floating-point
   differences of the platform decide where the optimiser stops.
2. **sicegar polishing of the candidates (`fits_R_with_python.csv`, `curves_R_with_python.csv`, `all_candidates_scored.csv`).**
   The 368 rows that do not come from Python candidates are identical. The 46 rows from best candidates agree to
   1.2 × 10⁻⁷. Rows from second and third candidates differ, and sicegar's polishing failed for four third candidates
   (w01, w12, w16, w18), so those four rows are absent.
3. **Scoring (`evidence_table.csv`, `descriptor_detail.csv`, S2 Table).** For POL5 the two best candidates, raw and polished,
   have the same log-likelihood to ten decimals (58.4760477276) and differ by 6.5 × 10⁻⁸; the replay takes the polished one,
   the archive the raw one. Every interval, call and class in the evidence table is unchanged; its numbers agree to
   1.1 × 10⁻¹³. Descriptors agree to 8.6 × 10⁻⁶ (relative).
4. **Solver check (`posthoc_stationarity.csv`, a07 log).** Projected gradients of order 10⁻¹² to 10⁻¹¹ differ in the third or
   fourth significant digit; the table differs by at most 1.1 × 10⁻¹³.
5. **Cohort test (`lr_asymptotic.csv`, the cohort export and constrained descriptors).** Likelihoods, statistics and
   asymptotic p-values agree to 9 × 10⁻¹³ (relative). The same wells are rejected: 31 at b₀ = 70.77 and 15 at 82.1. The
   unbounded slope of the alternative fit (`B2_alt`) differs by up to 83 %: it is not identified, as the flat likelihood
   in that direction shows. The null fits passed to the constrained rescoring differ by at most 2 × 10⁻³ (relative), and
   the constrained scores are identical.
6. **Compiled-model check (b00 log).** A random-start diagnostic reports 0.56 of 200 starts within 0.01 of the best, against
   0.55; the best values agree.
7. **Figures.** Figs 1–4 differ in 1.9–4.8 % of pixels. Marking the differing pixels shows text glyphs and the legend
   symbols placed beside them; every plotted data mark is unchanged. The fonts are Liberation Sans 2.1.5 here; the version used on 8 December was not recorded. The per-well audit
   figure (`per_well_audit_figure.png`) differs in 11 % of pixels, including along the curves; its plotted content looks the
   same, and the cause was not established.

## Not covered

- The second bootstrap was not rerun (about 35 minutes per threshold on two cores; `--with-bootstrap`).
- `evidence_table_full.csv`, `evidence_table.md` and the a12 summary have no script in the package.
- The machine is of the same kind as the one that produced the archive (a Linux cloud container). A different
  operating system or processor was not tested.
- The analyses of supplements v0.7 and v0.8, the compute release v0.6 and the archived primary analysis are outside this
  runner.
