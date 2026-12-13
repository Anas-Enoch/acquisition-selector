# TORUS — review check of 11 Dec 2026, addendum A1: second-round review

Status: **exploratory**, as the note it amends (`TORUS_REVIEW_CHECK_2026-12-11.md`, SHA-256 d7ed7ace08395578…). No
engine, spec, record, manuscript or package file was changed. The note itself is left as delivered.

## A1.1 Correction to the note

Sections 1 and 3 of the note head a column "Counting only fluxes that can be nonzero" (and "corrected"). That label is
wrong. The recount removes only the fluxes that stoichiometry forces to zero (v_r = 0 for every v in ker N). A flux can
also be zero at every steady state because of the rate laws, as the second-round review shows. The figures are bounds:

- a parameter-acting symmetry survives every concentration and flux in **at least** 323 models (published: 264);
- fluxes lower the parameter floor in **at most** 554 models (published: 600).

## A1.2 Why the two kinds of figure behave differently

Let M be the set of steady states, g a detected algebra (every w in g maps M to M), and S a set of absolute
measurements h_mu, weighted-homogeneous with weight l_mu(w). The symmetries that really survive S are

    { w in g : l_mu(w) = 0 for every mu in S whose h_mu is not identically zero on M }.

The engine computes { w in g : l_mu(w) = 0 for every mu in S }, which is contained in it. Therefore:

1. every computed residual dimension is a lower bound, and "a symmetry survives" is sound whichever measurements vanish;
2. "eliminates", "lowers the floor" and "the panel attains the floor" are upper bounds on what the measurements do;
3. removing measurements proven to vanish on M tightens the lower bound (this is what the stoichiometric exclusion does);
4. a figure is exact only if every credited measurement is nonzero somewhere on M. One positive steady state at which
   every credited flux is nonzero settles a model.

All of this presupposes that M is not empty. In the dynamic regime, with unknown generic initial states, no
concentration and no rate law that is not the zero function vanishes identically along a trajectory, so the dynamic
figures are not affected. One rate law in the cohort is the zero function (`DSB_Formation` in BIOMD 863); no recorded
dynamic panel contains a flux, so no dynamic panel relies on it.

## A1.3 The second-round review's counterexample, run

`TOY_E`: two reactions X -> Y with the same net rate law kf X - kb Y. N = [[-1,-1],[1,1]], ker N = {(a,-a)}.

| Check | Result |
| --- | --- |
| Engine v4.4, steady | floor 1 after all concentrations, 0 after fluxes; greedy panel `[X], [Y], v(R1)` |
| Stoichiometric test (probe 1) | no reaction blocked |
| With the relation v[R1] - v[R2] = 0 imposed (probe 2) | both reactions have zero flux; recount: floor stays 1 |
| Exact (SymPy) | rate 0 at every steady state, before and after (kf, kb) -> lambda (kf, kb); X, Y unchanged |

The counterexample is valid, and the stoichiometric exclusion alone would still credit `v(R1)`.

## A1.4 How much of this class is in the census (linear part only)

Probe 2 looks for exact linear relations among the rate laws of each model (compartment sizes at their known values)
and recomputes which fluxes are zero for every v in ker N that also satisfies them.

| Quantity | Count |
| --- | --- |
| Models examined / not evaluable | 625 / 1 (BIOMD 411) |
| Stoichiometrically blocked sets identical to probe 1 | 625 of 625 |
| Models with at least one confirmed linear relation among rate laws | 43 (271 relations) |
| Models where the relations force further fluxes to zero | 5 (BIOMD 802, 863, 882, 914, 924; 11 reactions) |
| Models whose floor after concentrations and credited fluxes changes again | 2 (BIOMD 914: 0 -> 1; BIOMD 924: 2 -> 3) |
| Survives every concentration and credited flux | 264 published -> 323 -> 324 (51.8%) |
| Fluxes lower the floor | 600 published -> 554 -> 554 (88.5%) |
| Models with a numerical null direction that was not confirmed | 4 (BIOMD 705, 716, 717, 952) |

In the five affected models every relation is identically zero symbolically (SymPy) and the zero-flux sets agree with
an independent integer kernel computation. Nonlinear constraints among rate laws, and irreversibility, were **not**
examined; no steady state was computed for any model. So 324 is still a lower bound and 554 still an upper bound.

## A1.5 BIOMD 150 in full (the second review asked for the matrix and the rate laws)

File `BIOMD0000000150.xml`, SHA-256 1181843b229313a7f65adbd7e38d950104eb87bba906bf499659ca80bb4c211e (as in the
package's `checksums/sbml_sha256.txt`). As engine v4.4 reads it:

    species            Binding  Activation
    CDK2cycA              1        -1
    CyclinA              -1         0
    Cdk2                 -1         0
    CDK2cycA_star_        0         1

    v[Binding]    = geometry * (Binding.kf * Cdk2 * CyclinA - Binding.kb * CDK2cycA)
    v[Activation] = geometry * (Activation.kf * CDK2cycA - Activation.kb * CDK2cycA_star_)

rank N = 2 = number of reactions, so ker N = {0}: both net fluxes are zero at every steady state. The direction that
multiplies the four rate constants by lambda multiplies both rates by lambda, hence keeps them at zero, and moves no
species. Engine, steady regime: parameter floor 1 after all concentrations, 0 after all fluxes (published).

## A1.6 Further published steady-state figures computed on a pool that contains blocked fluxes

Not recomputed here; listed so that an amendment covers them.

| Published figure (steady state) | Pools containing a stoichiometrically blocked flux |
| --- | --- |
| Synergy pairs in 104 of 515 models (10 568 pairs); Discussion "20%" | 151 of the 515; 66 of the 104 |
| Myopic greedy stalled in 139 of 622 models with fluxes as candidates | 225 of the 622; 94 of the 139 |
| Brute-force minimum with fluxes, greedy larger in 1 of 277 | 62 of the 277 |
| BM3 Part A, steady flux-pool panels (622) | 147 panels contain such a flux (note, section 1) |

## A1.7 Abstract length

The abstract has 242 words. The BM3 sentence proposed in the second-round review has 49.

## A1.8 Method and limits of probe 2

- Relations: numerical null space of the rate vector at m + 8 random points (float64, relative threshold 1e-10),
  basis normalised by QR with column pivoting, coefficients rationalised (denominators up to 10^6), each relation
  confirmed at 4 fresh random points in 50-digit arithmetic (relative residual below 1e-25).
- Version 1 of the probe used an unpivoted float echelon step and left 8 models unconfirmed; version 2 leaves 4. The
  five affected models and their newly zero fluxes are the same in both versions.
- The four unconfirmed models and BIOMD 411 are unresolved.
- Written and run after the second-round review was read. Not frozen.

## A1.9 Reproduce

```
python toy_e.py biomodels_torus.py TOYCACHE
python kinetic_linear_probe.py biomodels_torus.py CACHE torus_results.jsonl kinetic_linear_probe.jsonl
python check_relations_symbolic.py biomodels_torus.py CACHE
python biomd150_matrix.py biomodels_torus.py CACHE/BIOMD0000000150.xml
```

The scripts import `steady_probe.py` from this folder (edit the `PROBE` path at the top). Same environment as the note;
the census run takes about 40 seconds on 2 cores.
