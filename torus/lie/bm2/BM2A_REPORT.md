# TORUS-BM2-A — exception adjudication, and the full EBI run audit (2026-10-12)

Exploratory. The label set and thresholds were fixed during the work, not preregistered. NEAR_SYMMETRY was
added after the first pass, when residuals of order 1e-9 appeared. The exactness threshold (1e-40 in 60-digit
arithmetic) is principled; the 1e-11 float-direction floor was set after the first pass.

## 1. Full EBI run (user, Mac, engine v4.2 `8032cd1b…`) against the mirror run (Linux)

| Check | Result |
|---|---|
| Models downloaded from EBI | 697. All came from `www.ebi.ac.uk/biomodels/model/download/{ID}?filename={ID}_url.xml`, and the last ID is BIOMD706. |
| Provenance hash = analysed-file hash | 697/697 |
| Byte-identical to the mirror copy | 0/697. Every file differs. |
| Same status (analysed or skipped, with the same reason) | 695/697. BIOMD177: ok on Linux, LAPACK `LinAlgError` on the Mac. BIOMD579: timeout on Linux, `LinAlgError` on the Mac. |
| Substantive results (dimensions, floors, panels, selection, synergy), analysed on both | **372/372 identical** |
| Validity-check outcomes | Identical except BIOMD385 steady (numeric dimension 5 on Linux, 4 on the Mac) and BIOMD704 (trajectory check fails on Linux at 1.0e-5 and passes on the Mac). Both are platform-level numerics; see the register. |
| Mirror-analysed models not covered by the EBI run | 232. They have IDs above 706 or a main file not named `{ID}_url.xml`, plus BIOMD177. |

**Why coverage stopped at BIOMD706.** The v4.2 downloader requested only `{ID}_url.xml` from EBI, and later curated models use other file names. v4.3 asks EBI's files API for the main SBML file name. That fix is untested here, because this sandbox cannot reach EBI.

**What is not established.** That the EBI and mirror files are semantically equivalent; this needs the EBI files themselves (`ebi_source_audit.py`). The evidence so far:
- the files are byte-different in all 697 cases;
- every analysed quantity is identical in 372/372 models;
- skip reasons are identical.

This is strong evidence of equivalence for the analysed content. It is not a proof.

## 2. Numeric-dimension exceptions (12 models, both regimes)

Method:
- **𝔤_rxn** is the engine's reaction-wise algebra, rebuilt in exact rational arithmetic.
- **𝔤_sum** is the summed-term algebra. Each f_i is expanded, so identical terms from different reactions cancel, and every remaining term must carry the same weight. 𝔤_rxn ⊆ 𝔤_sum ⊆ the true ODE algebra.
- Every candidate direction gets a finite test f_i(λ^w x) = λ^{s_i} f_i(x), with λ = e^0.3, at 3 random points in 60-digit arithmetic. SBML decimals are treated as exact rationals.

| Model | Dynamic | Steady | Evidence |
|---|---|---|---|
| 320 (Grange 2001, L-dopa PK) | EXACT_MISSED ×3 | EXACT_MISSED ×3 | Rational directions hold to ≤ 4e-61. Example: A_dopa ↔ F_G (dose × bioavailability). |
| 321 (Grange 2001, L-dopa PK) | EXACT_MISSED ×3 | EXACT_MISSED ×3 | f_AADC alone, because the clearance fractions sum to 1 and it cancels out of the ODE; also A_dopa ↔ F_G. |
| 463 (Heldt 2012, influenza) | EXACT_MISSED ×1 | EXACT_MISSED ×1 | A 12-symbol direction across six species and their parameters, holding to 2e-61. |
| 863 (Kosinsky 2018) | EXACT_MISSED ×1 | EXACT_MISSED ×1 | U ↦ λU with alpha ↦ λ^−2·alpha (U·alpha² invariant), holding to 8e-62. |
| 293 (Proctor 2010) | NEAR_SYMMETRY | NEAR_SYMMETRY | The exact rational direction fails at 4.9e-20, so it is not a symmetry. The double-precision check could not tell the difference. |
| 217 (Bruggeman 2005) | NEAR_SYMMETRY | NEAR_SYMMETRY | Fails at 4e-9 (dynamic) and 2.6e-8 (steady). |
| 426 (Mosca 2012) | NEAR_SYMMETRY | NEAR_SYMMETRY | Fails at 4.1e-8 and 3.5e-9. The steady regime was checked with the light method only. |
| 608 (Palsson 2013) | consistent | NEAR_SYMMETRY | Two directions fail at 9.4e-10 and 6.7e-10. |
| 1022 (Creemers 2021) | NEAR_SYMMETRY | NEAR_SYMMETRY | Fails at about 2e-8. |
| 385 (Arnold 2011, RuBisCO) | NUMERICAL_ARTIFACT (check) | NUMERICAL_ARTIFACT (check) | Every 𝔤_rxn basis direction holds to ≤ 4e-60. The double-precision null space misses them because of a cancelling non-rectangular hyperbola. |
| 246 (Vasalou 2010) | NUMERICAL_ARTIFACT (check) | NUMERICAL_ARTIFACT (check) | 𝔤_rxn (17 and 25 directions) holds to ≤ 7e-60. The rate law has about 10^4 operations, which defeats the double-precision check. |
| 1042 (Makhlouf 2020) | UNRESOLVED | UNRESOLVED | The best rational candidate fails at 8.9e-12, but the float direction is fixed only to 2.6e-10. This is consistent with a near-symmetry; it is not certified. |

### Consequences for TORUS-BM1
- **Exact ODE-level symmetries missed by the reaction-wise engine: 4 certified models** (320, 321, 463, 863), plus 1042 unresolved. The engine's own double-precision test had reported 7 models; 293 and 608 are near-symmetries, not exact ones. Non-identifiability counts for the 4 certified models are lower bounds.
- **No false symmetry anywhere.** Every reaction-wise direction tested holds to ≤ 3.1e-58 in 60-digit arithmetic, including 385 and 246, where the double-precision check failed.
- **Lesson.** The engine's double-precision finite test (threshold 1e-8) cannot separate exact symmetries from near-symmetries. Exactness claims need high-precision or exact verification.
- **Near-symmetries are a finding of their own.** A near-symmetry is a direction that is structurally identifiable but whose violation is 1e-20 to 1e-8 of the right-hand side. That signals practical non-identifiability, which structural tools will call identifiable.

## 3. Other exceptions (full register: `EXCEPTION_REGISTER.json`)

- **Trajectory: 182, 704, 985.** The integrator limits precision in sensitive models. Identity errors are 1e-6 to 1e-4 and not monotone in solver tolerance, and control errors are ≥ 0.08. BIOMD704 passes on the Mac.
- **Controls.** BIOMD72 is weak (1e-4 against an identity error of 3e-9). 7 checks are vacuous because the trajectories are identically zero.
- **Processing.**
  - LAPACK non-convergence on the Mac (177, 579). Fixed in v4.3 with a gesvd fallback. 177 analyses normally on Linux, and v4.3 reproduces v4.2 on it.
  - Timeouts.
  - libsbml segfaults (429, 499), isolated by the per-model worker.
