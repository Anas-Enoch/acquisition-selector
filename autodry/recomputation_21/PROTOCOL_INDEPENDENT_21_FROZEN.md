# Independent recomputation of the 21 optimisation-dependent losses in Paper III — frozen protocol

Frozen 7 December 2026, before any objective value, descriptor or call was computed by me.

## What I had already seen (disclosed)
- Paper III v0.9 (clean), including Table 2 with the claimed likelihoods, scores and decisions for the 21 wells.
- The audit records A1-A3, the strengthening and downstream records.
- The authors' deposited R scripts 0.3, 1.0, 2.1, 8.0 and the sicegar 0.2.4 source.
- Sheet names, headers, row counts, parameter names and weights of Data_File_S2.xlsx.
I have NOT read any Paper III analysis script or output table (steps 01-23, verify19_*, bidir_*), and will not.

## Inputs
- Data_File_S2.xlsx, SHA-256 a016f8b3...b240, 52,670,822 bytes, copied from the owner's Mac (same byte size as the Dryad listing).
- sicegar 0.2.4 from github.com/cran/sicegar tag 0.2.4; minpack.lm 1.2-4; R 4.3.3.
- The authors' deposited scripts, used only to learn the published procedure.

## Units
The 21 wells of Table 2 (primary) and the two improved non-hits named in the text (DAmP 12 / B06, DAmP 10 / B01; secondary).
No other well is searched. This is a verification of named cases, not a screen-wide audit, and yields no frequency.

## Published procedure, as read from the authors' scripts
time = TimeR, plus 12 h in the replenishment phase; response = P1_30; sicegar normalizeData; multipleFitFunction(model =
"doublesigmoidal", n_runs_min = 20, n_runs_max = 500); parameterCalculation; fitted curve = doublesigmoidalFitFormula at
0, 0.5, ..., 20 h with the renormalised estimates. Eighteen descriptors: 15 from parameterCalculation and the curve, and three
perturbation means taken from the fitted curve minus the plate-median fitted curve. Descriptor perturbation = value minus the
plate median. Two-sided p from the authors' null; HMP = sum(w) / sum(w / p); hit if HMP < 0.01.

## Steps
S1. Deposited fit. Recover the six raw parameters by fitting the authors' formula to the deposited curve (41 grid values);
    convert to the normalised scale; evaluate the normalised residual sum of squares on the S2 observations and
    l = -(n/2)[log(2 pi) + 1 + log(RSS/n)].
S2. Alternative fits, same data, model, bounds and objective:
    (a) sicegar's own optimiser (doublesigmoidalFitFunction, tryCounter = 1) started from the recovered deposited vector;
    (b) the authors' exact call, multipleFitFunction(n_runs_min = 20, n_runs_max = 500), under set.seed(1) ... set.seed(5);
    (c) my own Python implementation of the model with bounded least squares from 60 random starts (seed 20261207) plus
        the recovered deposited vector; each end point is then passed through (a)'s optimiser so that descriptors come from
        the authors' code.
    Improved fit = the admissible candidate with the highest l.
S3. Scoring, for the recovered deposited fit and for the improved fit, with my own code:
    all 18 descriptors recomputed; plate medians recomputed with the changed well when the deposited medians can be
    reproduced from the deposit, otherwise held at the deposited value; weights and the null held fixed; the p-value of a new
    perturbation bracketed between the two neighbouring deposited (perturbation, p) points of that descriptor, with 1/10002
    and 10001/10002 as outer bounds; HMP interval from the bracket.
    Secondary scoring ("Paper III rule"): the three perturbation-mean descriptors held at their deposited p-values.

## Global validations of my scoring code (must pass before any well is scored)
G1. HMP recomputed from deposited p_value_2t and w equals the deposited HMP for every library well (relative error < 1e-6).
G2. Deposited p_value_2t = 2 min(p, 1-p) and p non-increasing in Perturbation within each descriptor.

## Per-well checks and frozen rules
C1. Deposited objective reproduced: |l(S1) - recorded log_likelihood| <= 0.01.
C2. Better admissible fit: l(improved) - recorded log_likelihood > 0.01, all six normalised parameters inside the sicegar
    0.2.4 bounds (tolerance 1e-9).
C3. Deposited call reproduced: descriptors of the recovered deposited fit match the deposited Values (15 fitted descriptors:
    relative difference <= 1e-3 or absolute <= 1e-3; three perturbation means: absolute <= 0.02 percentage points), and the
    recomputed HMP interval lies within 5% of the deposited HMP and below 0.01.
C4. Call under the improved fit: lower end of the HMP interval >= 0.01 -> LOSS; upper end < 0.01 -> STILL HIT;
    otherwise UNRESOLVED.
A well is CONFIRMED only if C1, C2 and C3 pass and C4 = LOSS under the primary (18-descriptor) scoring. If C3 fails for the
perturbation means only, the well is scored under the secondary rule and labelled so. Every other outcome is reported as it
falls, with no re-scoring.

## Descriptive, no rule attached
- Agreement of my l values and HMP values with Table 2.
- For (b): in how many of the five reruns of the authors' own call the result beats the recorded likelihood, and the call
  each rerun yields.
- For the two non-hits: the same table.

## What this can and cannot show
It can show that, for named wells, a better admissible fit exists under the published objective and that the published
decision rule then gives a different call, by an implementation that shares no code with Paper III.
It is AI-run. It is not the independent human sign-off. It certifies no global optimum and estimates no frequency.
