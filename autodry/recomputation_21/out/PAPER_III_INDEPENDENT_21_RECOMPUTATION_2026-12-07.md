# Independent recomputation of the 21 optimisation-dependent losses in Paper III

7 December 2026. AI-run (Claude), from `Data_File_S2.xlsx` and the authors' deposited scripts only. It is not the independent human sign-off.

## Result

Under the protocol frozen before any value was computed (SHA-256 `945792566b0f162b6c5d3a5173018e56270a8a3f6e8318863d42e5211538ee99`), all 21 wells are CONFIRMED: the deposited objective is reproduced, a better admissible fit exists under the published model and bounds, the deposited call is reproduced, and the reconstructed decision rule puts the improved fit at HMP ≥ 0.01. Both published non-hits stay non-hits.

Three statements in the Paper III records do not come through unchanged. They are listed under "What did not reproduce".

## Inputs and independence

- `Data_File_S2.xlsx`, 52,670,822 bytes, SHA-256 `a016f8b36468dba0a737fcf7e485a63918338d4dad49a0ef2481419a37dfb240`.
- sicegar 0.2.4 (github.com/cran/sicegar, tag 0.2.4), minpack.lm 1.2-4, R 4.3.3 on Linux; Python 3.13 with SciPy for my own model.
- The authors' deposited R scripts were read to learn the published procedure.
- I had seen v0.9 Table 2 and the audit records before starting. I did not read any Paper III analysis script or output table, before or after.

## Checks that had to pass first

- G1. HMP recomputed as Σw / Σ(w/p) from the deposited two-sided p-values and weights equals the deposited HMP in all 5,759 library wells; largest relative error 4.4 × 10⁻¹³.
- G2. Deposited two-sided p equals 2·min(p, 1−p); p is non-increasing in the perturbation within every descriptor, with no violations; p·10002 − 1 is an integer to 5.5 × 10⁻¹².

## Per-well evidence

| Well | Mutant | ℓ recorded → improved | Δℓ | HMP deposited | HMP improved, all 18 recomputed | HMP improved, Paper III rule | Authors' call, 5 reruns: non-hit | sicegar from exact deposited start |
|---|---|---|---|---|---|---|---|---|
| KO 70 / C12 | GCN2 | 43.03 → 51.39 | 8.36 | 0.00132 | 0.01666–0.01675 | 0.01667–0.01676 | 5 of 5 | stays |
| DAmP 1 / E03 | PRP43 | 45.11 → 47.90 | 2.79 | 0.00379 | 0.01650–0.01703 | 0.01648–0.01665 | 3 of 5 | moves |
| KO Mix 1 / H02 | VPS21 | 24.56 → 48.88 | 24.32 | 0.00045 | 0.01256–0.01260 | 0.01608–0.01612 | 5 of 5 | stays |
| KO 37 / F02 | ACS1 | 42.96 → 44.98 | 2.02 | 0.00106 | 0.02013–0.02082 | 0.02002–0.02070 | 5 of 5 | stays |
| KO 16 / F02 | CIT2 | 33.18 → 41.08 | 7.90 | 0.00099 | 0.02690–0.02840 | 0.02528–0.02591 | 5 of 5 | stays |
| DAmP 8 / E07 | TRZ1 | 52.12 → 70.70 | 18.58 | 0.00305 | 0.03170–0.03177 | 0.03136–0.03143 | 4 of 5 | moves |
| DAmP 9 / B05 | HSP60 | 44.61 → 59.81 | 15.20 | 0.00139 | 0.03987–0.04023 | 0.04041–0.04068 | 5 of 5 | stays |
| DAmP 3 / F02 | PGK1 | 40.70 → 54.33 | 13.63 | 0.00095 | 0.04328–0.04396 | 0.04254–0.04318 | 5 of 5 | stays |
| DAmP 2 / B09 | PRE8 | 37.22 → 48.10 | 10.88 | 0.00116 | 0.04353–0.04372 | 0.04347–0.04366 | 5 of 5 | stays |
| DAmP 1 / B12 | POL5 | 32.26 → 58.48 | 26.22 | 0.00125 | 0.06422–0.06453 | 0.06008–0.06018 | 5 of 5 | stays |
| KO 36 / B09 | RRT13 | 38.61 → 45.41 | 6.80 | 0.00107 | 0.06025–0.06247 | 0.06011–0.06232 | 5 of 5 | stays |
| KO 72 / H06 | YJR151W-A | 36.60 → 49.97 | 13.37 | 0.00151 | 0.07342–0.07372 | 0.07661–0.07693 | 5 of 5 | stays |
| DAmP 1 / D09 | HSF1 | 27.41 → 46.88 | 19.46 | 0.00660 | 0.10220–0.10227 | 0.09081–0.09085 | 5 of 5 | moves |
| KO 25 / B09 | ISM1 | 37.47 → 49.88 | 12.42 | 0.00122 | 0.11894–0.11948 | 0.11179–0.11221 | 5 of 5 | stays |
| KO 36 / E01 | ENB1 | 41.74 → 48.33 | 6.59 | 0.00110 | 0.21412–0.21636 | 0.20364–0.20563 | 5 of 5 | stays |
| KO 20 / B01 | YRR1 | 14.59 → 55.15 | 40.56 | 0.00223 | 0.48242–0.48337 | 0.19826–0.19839 | 5 of 5 | moves |
| KO 26 / C09 | YCR101C | 34.37 → 45.59 | 11.22 | 0.00129 | 0.28602–0.28752 | 0.27427–0.27561 | 5 of 5 | stays |
| KO 36 / G02 | MET5 | 34.20 → 45.66 | 11.45 | 0.00110 | 0.46656–0.46736 | 0.40286–0.40330 | 5 of 5 | stays |
| KO 50 / D04 | RPL31A | 26.52 → 55.54 | 29.01 | 0.00037 | 0.58445–0.58621 | 0.55762–0.55913 | 5 of 5 | stays |
| DAmP 3 / C01 | ALG1 | 39.32 → 47.75 | 8.43 | 0.00052 | 0.01305–0.01308 | 0.01260–0.01261 | 5 of 5 | moves |
| DAmP 10 / D03 | CSL4 | 41.86 → 53.21 | 11.34 | 0.00124 | 0.01281–0.01347 | 0.01284–0.01350 | 5 of 5 | stays |
| DAmP 12 / B06 | published non-hit | 36.45 → 53.56 | 17.11 | 0.01718 | 0.03852–0.03890 | 0.03014–0.03034 | 5 of 5 | moves |
| DAmP 10 / B01 | published non-hit | 44.24 → 51.29 | 7.04 | 0.09238 | 0.25785–0.25896 | 0.24555–0.24651 | 5 of 5 | moves |

Full table with every likelihood, check and interval: `evidence_table_full.csv`. Per-descriptor values and p-brackets: `descriptor_detail.csv`. Figure: `per_well_audit_figure.png`.

### How each check came out

- **C1, deposited objective.** The deposited parameter vector was recovered from the deposited curve and the likelihood evaluated on the S2 observations. Largest difference from the recorded value: 5.4 × 10⁻¹⁰ in 22 wells, and 1.4 × 10⁻³ in HSF1, whose curve I recovered only to 1.9 × 10⁻³ percentage points. The limit was 0.01.
- **C2, better admissible fit.** Δℓ runs from 2.02 to 40.56 and equals Table 2 to two decimals in all 21 wells. Every improved vector is inside the sicegar 0.2.4 bounds.
- **Three routes to the same fit.** My SciPy model from 61 starts, the authors' own `multipleFitFunction` call under five seeds, and sicegar's optimiser applied to my end points agree on the best likelihood to four decimals in all 23 wells. All 149 admissible candidates that beat the recorded likelihood by more than 0.01 score as non-hits. Across numerically equivalent best candidates the HMP lower end varies by less than 5 × 10⁻⁶ in relative terms.
- **C3, deposited call.** The 15 fitted descriptors of the recovered deposited fit match the deposit to 3.3 × 10⁻¹¹ relative (7 × 10⁻⁹ in YRR1, 2.1 × 10⁻⁴ in HSF1). The recomputed HMP of the deposited fit equals the deposited HMP in every well (HSF1: 0.0065965–0.0065974 against 0.0065972).
- **C4, call under the improved fit.** With all 18 descriptors recomputed, every lower end is above 0.0125. The three smallest are VPS21 0.01256, CSL4 0.01281 and ALG1 0.01305.
- **Agreement with Table 2.** Holding deposited medians and the three perturbation means at their deposited p-values, as Paper III does, my fixed intervals equal Table 2's in all 21 wells to the printed precision. ℓ deposit and HMP deposit also agree in all 21.

### Two things the protocol added to Paper III's scoring

- **The three held descriptors depend on the fit.** In the authors' script the starvation, replenishment and overall perturbation means are averages of the fitted curve minus the plate-median fitted curve. Paper III holds them at their deposited p-values. Recomputing them changes the lower HMP end by a factor between 0.78 (VPS21, 0.0161 → 0.0126) and 2.43 (YRR1, 0.198 → 0.482). No call changes.
- **Plate medians.** The deposited medians are reproduced exactly from the deposited wells on 13 of the 17 plates involved. On DAmP 1, KO 50, KO 70 and KO 72 they are not, so for GCN2, PRP43, POL5, HSF1, YJR151W-A and RPL31A the medians were held at their deposited values, as the protocol prescribes. For those six wells the check on the three perturbation means passes by construction and carries no information.

## What did not reproduce

1. **"The published fits are not resting points of the published optimiser" (Addendum A3) and "All 42 R solver fits exceeded the deposited likelihood" (v0.9).** Started from my recovered deposited vector, sicegar's optimiser returns that same vector in 16 of the 21 wells. In those 16 the deposited fit has a slope parameter on its upper bound of 180; with that parameter held there, the other parameters cannot be improved (gain below 10⁻⁸), and moving the slope inward by 1% of its range changes ℓ by less than 0.002. The optimiser leaves only when the start is displaced: at a displacement of 10⁻⁶ of the box it improved in 18 of 48 trials (13 of 16 wells), at 10⁻² in 27 of 48 (all 16 wells, with 15 trials ending worse than the deposit). The other five wells (PRP43, TRZ1, HSF1, YRR1, ALG1) do move from the exact start. The manuscript reports recovery to 6.5 × 10⁻⁵ ℓ-units; mine is 5 × 10⁻¹⁰, HSF1 apart. The difference in start precision is the likely reason for the different outcome. This part is post hoc.
2. **The expanded intervals and the 19/2 split.** I implemented the expanded interval from the Methods text alone. It reproduces Table 2's expanded endpoints to printed precision in 11 wells and not in the other 10. The 11 are exactly the wells whose deposited plate median is not itself one of the plate's values; the 10 are exactly those where it is. So the difference is in how a plate value equal to the median is treated when taking "the second observed value on either side". Excluding the tied value on both sides gives PRP43 an expanded interval of 0.0096–0.0229, which straddles 0.01, against 0.0113–0.0228 in Table 2. Comparing without a tolerance, so that rounding decides the side, gives a lower end of 0.01135 and comes closer to Table 2 without matching it. ALG1 and CSL4 are borderline under every reading; no other well crosses. Post hoc; I have not seen the code that produced Table 2.
3. **"Optimisation dependence" as the description of all 21.** Rerunning the authors' own call, with sicegar 0.2.4 and the settings in their script, gives the better fit in 5 of 5 seeds for 19 wells, in 3 of 5 for PRP43 and in 4 of 5 for TRZ1. Scored, 102 of the 105 reruns are non-hits. Seed-to-seed dependence is therefore shown directly for two wells. For the other 19 the deposited fit was not regenerated by the deposited call in any of five reruns on my platform. Why the deposit holds those fits I cannot determine from the deposit.

A smaller point: a better admissible fit does not always move the call. Displaced starts found intermediate fits for RPL31A (Δℓ +1.15, HMP 0.00048) and TRZ1 (Δℓ +0.017, HMP 0.0030) that remain hits. The losses in the table rest on the best fit found, which has the highest likelihood by a wide margin in both wells.

## Departures from the frozen protocol

- S1 was strengthened after its first run left YRR1 at a curve error of 3.4 × 10⁻² pp (likelihood off by 0.0139, which would have failed C1). The second version starts from the four parameters that the deposit gives directly and recovers YRR1 to 7 × 10⁻⁹. This was done before any scoring. The first script and log are kept (`a02_fits_v1_asrun.R`, `a02_fits_R_log.txt`).
- The null bracket treats a perturbation within 10⁻⁹ relative of a deposited point as equal to it. The protocol did not state a tolerance.
- A sensitivity in which all named wells on a plate change together was added; no call changes.
- Everything in "What did not reproduce" beyond the five reruns of the authors' call is post hoc (scripts `a07`–`a11`).

## Verification report

- **Claim.** For each of 21 named wells: under the published model, bounds and objective there is a parameter vector with a higher likelihood than the deposited one, and the reconstructed AutoDRY rule assigns it HMP ≥ 0.01 where the deposited fit had HMP < 0.01.
- **Assumptions.** The null is known only at the deposited (perturbation, p) points and is used as a bracket; weights are the deposited ones; plate medians as described above; the deposited curve determines the deposited fit.
- **Audit.** Verified numerically by an implementation that shares no code with Paper III, with three optimisers agreeing. Unresolved: HSF1's deposited vector is recovered less exactly than the rest.
- **Falsification attempts.** Every admissible better candidate produced by the protocol was scored (149, none a hit); all 18 descriptors were recomputed instead of 15; medians were recomputed where possible; the authors' own call was rerun. None overturned a call.
- **What it establishes.** A statement about computed calls on 21 wells of this dataset.
- **What it does not establish.** That the improved fits are global optima; how often this happens elsewhere in the screen (no other well was searched, so the counts 72/73, 1,644 and 3,878 are untouched); the robust/borderline classification; the 23-well downstream partition and the enrichment results; any biological conclusion.
- **Novelty.** Not assessed here.
- **Verdict.** CONDITIONALLY VALID: the 21 fixed-input losses hold, conditional on the reconstructed scoring rule. The claim is numerical, so it is verified, not proven.

## Files

`independent_21_code_logs_2026-12-07.zip` contains the frozen protocol, all scripts (`a01`–`a13`), logs, the 23 well extracts, every fitted candidate with its likelihood and call, and `MANIFEST.txt` with SHA-256 hashes.
