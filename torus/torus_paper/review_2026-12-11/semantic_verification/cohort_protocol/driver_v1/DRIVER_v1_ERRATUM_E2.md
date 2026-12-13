# Cohort driver v1 — erratum E2 (qualification bindings)

12 December 2026. Append-only, recorded and hashed **before any driver code exists**. While planning the comparator
code path I found that the qualification inventory (QINV) lists a runner, `fixture_runner/extract_models.jl`, whose file is
not under any directory bound in `B_QUAL.json`. The driver could not hash it.

Correction: `B_QUAL_E2.json` is `B_QUAL.json` with `dirs.runner_sources` (the harness's `julia/` folder) and the rule:
- a runner path resolves to `runner_sources/<basename>` when `runner_sources` is set;
- otherwise it resolves to `comparator_sources/<path>`, which is the production case (`bm2b_sijl/run_bm2b.jl` under
  the repository root).

The qualification uses `B_QUAL_E2.json`. `B_QUAL.json` and `B_PROD_TEMPLATE.json` are unchanged. The runner's file is
`extract_models.jl` of harness v3 (`72d3cdc5…`, in `HARNESS_v3.sha256`); its inventory hash in QINV is the same file's.
