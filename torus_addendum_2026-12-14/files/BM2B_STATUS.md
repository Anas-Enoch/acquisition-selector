# TORUS-BM2-B — results (2026-10-13; frozen criteria, BM2B_SPEC.md with amendments 1–3)

**Status: closed on 2026-10-14.** No further runs are planned. Exploratory validation; the criteria were frozen before the
runs, with three logged amendments.

## StructuralIdentifiability.jl (user, v0.5.34, Julia 1.13, macOS)
- **Planned.** 42 runs on 21 rational models.
- **Completed.** 37 runs on 19 models (19 relative-data runs, 18 absolute-data runs).
- **Not completed.**
  - BIOMD12, both runs: translation error from a constant `log(...)`.
  - BIOMD863: absolute data timed out at 900 s; relative data timed out at 900 s and again at 10800 s (amendment 3a,
    logged after that run, which produced no verdict).
  - BIOMD76, absolute data: timeout at 900 s.

### H1, soundness gate: passed (0 contradictions)
SI.jl classified every TORUS prediction as non-identifiable:
- 212 model-parameter instances;
- 75 initial conditions;
- 75 relative-output scale factors c_i. These are partly trivial: a state that scales takes its output scale with it.

### H2, completeness
TORUS predicted **212 of the 234** non-identifiable model-parameter instances SI.jl found (**90.6%**). The 22 not predicted:
- **4 are the BM2-A-certified exact symmetries outside TORUS's reaction-wise algebra**, all in BIOMD321: f_AADC, F_G
  and f_COMT with relative data, and f_AADC with absolute data.
- **18 are non-scaling non-identifiabilities, all with absolute data:**
  - Km3–5 in BIOMD27 and 31 (6);
  - Km1, 3 and 5–8 in BIOMD29 (6);
  - v0 in BIOMD43, 44, 45 and 98 (4);
  - Km8 in BIOMD84 (1);
  - F_G in BIOMD321 (1).

  No diagonal scaling direction covers any of them once absolute data are imposed. In BIOMD27–98 the numeric check
  finds no scaling symmetry beyond 𝔤. In BIOMD321, both certified directions that involve F_G also move a measured
  state (A_dopa or C_dopa). These 18 therefore lie outside TORUS's scope by design.

By scenario:
- **Relative data:** 169 of 172 (98.3%).
- **Absolute data:** 43 of 62 (69.4%).

All 18 non-scaling misses fall in runs where TORUS already reports a residual symmetry. None falls in a run where
TORUS says absolute data leave no symmetry.

### Agreement in the negative direction (descriptive)
In 8 runs TORUS predicts no parameter symmetry and SI.jl finds every model parameter identifiable.

### H3: expectations written before the runs (amendment 2)
- **BIOMD321, all four expectations met.**
  - With relative data, f_AADC, F_G and f_COMT are non-identifiable.
  - With absolute data, f_AADC is non-identifiable.
  - f_COMT becomes globally identifiable with absolute data, consistent with absolute measurement breaking its certified direction.
  - Not anticipated: F_G stays non-identifiable with absolute data, through a non-scaling mechanism (above).
- **BIOMD863: inconclusive.** SI.jl gave no verdict in either mode:
  - Global algorithm: absolute data timed out at 900 s; relative data timed out at 900 s and again at 10800 s.
  - Local check (amendment 3b, frozen before running; file checksums verified on the user's Mac): both runs
    were stopped by the 3600 s limit after the model summary, with no output
    (`sijl_user_local863/terminal_2026-10-13.txt`).
  - The symmetry in question is certified exactly in BM2-A (`SYMMETRY_CERTIFICATES.json`), but it has no
    independent-tool confirmation. Report it as certified, not as independently confirmed.
  - A hand-derived certificate (U ↦ λU, δ ↦ λδ, c_U ↦ c_U/λ) is the sum of the BM2-A direction and TORUS's own
    α–δ direction. It is not a separate result.

## StrikePy (this sandbox)
1 of 12 runs completed: BIOMD1022 with absolute data, no contradiction. 9 timed out at 600 s and 2 hit a StrikePy
error. The non-rational models (36, 54, 68, 385, 1022) remain essentially unvalidated by an independent tool.

## EBI source audit (user's cache, 1058 SBML files)
- 1005 of the 1005 parseable overlapping models are semantically identical to the mirror copies; 0 differ.
- 2 models (429, 499) crash libsbml on both sources.
- 112 files lack a provenance record.

## Record-keeping note
The per-run Julia logs from the user's second batch (`bm2b_sijl/logs/`) were deleted on the user's machine. The
result lines in `sijl_results.tsv` and the summary log `sijl_run2.log` are intact, and the comparison uses only
these. The error lines still point to the deleted log files.
