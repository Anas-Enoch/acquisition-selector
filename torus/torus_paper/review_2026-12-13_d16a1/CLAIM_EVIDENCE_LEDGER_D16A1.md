# D16-A1 claim-to-evidence ledger

13 December 2026, under owner decision D16-A1. This ledger supersedes the D16 ledger. D16-A1 adds no number and changes no recorded value. It corrects stale locations and marks superseded entries. `verify_d16_numbers.py` was rerun against the same frozen records on 13 December 2026: 93 checks, 0 mismatches.

How to read the entries:
- **SUPERSEDED**: the entry describes method or manuscript text that a later round replaced. The later entry governs.
- **AMENDED**: the entry still stands, with the stated addition.
- **Location** columns name where a value appears in the D16-A1 manuscript.

## Part 0. D16-A1 changes (statements; no new numbers)

| Id | Where | Change | Frozen source | Status |
|---|---|---|---|---|
| A1-1 | Sect. 4.9 | A witness caps $\dim\mathfrak h(C)$, not its projection: $c=\dim U-1$ if a witness lies in $U$, else $c=\dim U$; several witnesses give one reduction only; closure $\mathfrak h=L$, $U:=L$ when $c=\dim L$; $c_O=\min(c,\dim U_O-1)$ if a witness lies in $U_O$, else $c$; $\dim\pi(L_O)\le\dim\pi(\mathfrak h\cap\mathfrak g_O)\le\min\{\dim\pi(U_O),c_O\}$; a state-only witness need not lower the projected bound | v0.2 S4(c), S4(e), Sect. 6.4; A1 Sect. 3.4 | matches |
| A1-2 | Sect. 3.2 (C3) | Solutions exist **and are unique** on the observed interval and stay in the domain | A1 Sect. 3.5(c) | matches |
| A1-3 | Sect. 4.9 | Restrictions collected from the written expression, exponential arguments included. An identically zero restriction gives an empty admissible set ("no admissible configuration", no endpoint). Unread constructs: every unknown they depend on, transitively, gets weight zero in $L$; if the dependencies cannot be enumerated, $L=\{0\}$ and the model is unresolved. Joint domain established only under the four A2 conditions; if it is not, $U=\mathfrak g$, no movement is certified and the model is unresolved, with precedence over the status rule. | A2 Sect. 2 (rules 1–4), Sect. 3; A1 Sect. 3.2 | matches |
| A1-4 | Sect. 4.4, gate 1 | "a candidate missed symmetry; a finite numerical test cannot establish that it is exact". The frozen gate is unchanged. | gate definition as frozen | wording only |
| A1-5 | Sect. 4.9 (Layer 3), 6.3, 6.4, 7.3 | Present reconstructed input fidelity (frozen hash L3-A, rebuilt system, L3-E/F/D) is kept apart from historical execution fidelity, which was not established because the historical construction was not reproduced. BIOMD 716/717 "cannot be counted as validated tests" (L3-E and L3-D both fail). The 25 B2 exceptions: "no reconstructed input mismatch explains the failure"; historical outcomes not reproduced. | D10 Layer 3 supplement (`block_definitions_from_frozen_harness`, `failing_models`); D3 | matches; historical verdicts unchanged |
| A1-6 | this ledger | Stale locations corrected: N-L1-609 (now in the abstract) and N-BM3 (no longer in the abstract). Superseded D15 and D16 entries marked: T02, T03, T08, T09, S02, S09 superseded; S01, S03 amended; T04, T10 extended. | — | done |


Parts 1 and 2 reproduce the D16 ledger (its D16 additions and the D15 ledger), with the D16-A1 location corrections and status marks applied in place.

## Part 1. D16 additions and changes

### Recomputed values

| Check | Manuscript | Recomputed | Result | Source | Where in the manuscript |
|---|---|---|---|---|---|
| flagged rows, distinct model-symbol pairs, distinct names, models | 346,346,236,110 | 346,346,236,110 | match | REV: rows with verdict INCONSISTENT | Sect. 6.5 Modelling contract |
| rows without positive-base witness | 51 vPFK::nPFK; 246 n_ex1 | 51 vPFK::nPFK; 246 n_ex1 | match | REV: basew empty | Sect. 6.5; Sect. 7.3 |
| rows without kinetic-law witness | 22 | 22 | match | REV: ratew empty | Sect. 6.5; Sect. 7.3 |
| rows with the parameter itself as exponent | 342 | 342 | match | REV:  | Sect. 6.5 |
| E3 applies / E2 only | 470,154 | 470,154 | match | AGG: evidence_level; discrepancy at E3 = 0 | Sect. 4.9; Sect. 6.5 Reconstruction |
| 183 unresolved by reference disagreement | True | True | match | BREC: L1-C, L1-D outcomes | Sect. 6.5 Reading of SBML |
| 966 unresolved by reference disagreement | True | True | match | BREC: L1-C, L1-D outcomes | Sect. 6.5 Reading of SBML |
| 584 rates and RHS: all 12 configurations formed and value-scaled; L1-B FAIL | True | True | match | BREC:  | Sect. 6.5; D10 clarification C1 |
| 608 rates and RHS: all 12 configurations formed and value-scaled; L1-B FAIL | True | True | match | BREC:  | Sect. 6.5; D10 clarification C1 |
| PASS rate/RHS blocks with any term-scaled-only or outside-regime outcome | 0 | 0 | match | BREC:  | Sect. 6.5 ("every comparison formed and value-scaled") |

### Statements changed in D16 and checked against records or the frozen protocol

| Id | Where | Statement (D16) | Source | Status |
|---|---|---|---|---|
| S01 | Sect. 3.2 | Certificate conditions (C1)–(C5): dynamics symmetry, admissibility, domain invariance and existence, observation invariance, movement ($w_{p_k}\neq0$ and $p_k\neq0$) | protocol v0.2 S5–S6; A1 Sect. 3.3, 3.5; A2 Sect. 3 (pointwise vs generic movement) | matches A1 (a)–(e) — **AMENDED in D16-A1 (A1-2): uniqueness of solutions added to (C3).** |
| S02 | Sect. 4.9 | $L\subseteq\mathfrak h(C)\subseteq U$; $L$ sufficient (graph equivariance and homogeneous restriction factors from the written expression; unread constructs at weight zero); $U$ uses the rational graph condition only when the joint domain is established, else $U=\mathfrak g$; witness lowers the cap by one; status certified compatible / demonstrated reduction / unresolved | v0.2 S2, S4; A1 Sect. 3.2, 3.4; A2 Sect. 2–3 | matches — **SUPERSEDED in D16-A1 (A1-3): A2 safeguards and the precedence of the unresolved status added. The D16 text wrongly gave "certified compatible if L = g" without the joint-domain condition.** |
| S03 | Sect. 4.9 | Regime algebras: O-rel uses $\mathfrak g$; O-abs uses $\mathfrak g_O=\mathfrak g\cap\{w_x=0\}$ with $L_O=L\cap\mathfrak g_O$, $U_O=U\cap\mathfrak g_O$; $\pi$ onto all parameter coordinates; classes and retained fraction relative to $\dim\pi(\mathfrak g_O)$; P3 per regime | v0.2 Sect. 6.2, S4(f), 6.4; A1 Sect. 3.4; D11 D4 definitions | matches — **AMENDED in D16-A1 (A1-1): the cap of A1 Sect. 3.4 with closure replaces "lowered by any witness".** |
| S04 | Sect. 4.9, 6.5, 7.3, Table 6, Table S4 | Survival is about weights, not certificates; under K-IA(b) a zero-assigned parameter does not move | v0.2 S5; A1 Sect. 3.3 | matches |
| S05 | Sect. 4.9, 6.5 | E1/E2 compare with the October census record; E3 compares the exactly rebuilt lattice with the 1 December exact comparison's fingerprint and applies to 470 models | v0.2 Sect. 3.3 (Basis and Limits of E3); A2 Sect. 3 (E3) | matches |
| S06 | Sect. 4.9 | Layer 1 rule: scales per quantity; agreement at $10^{-9}s$, band to $10^{-6}s$ with 50-digit re-evaluation of TORUS; block FAIL / UNRESOLVED / PARTIAL / PASS; at least eight finite configurations per simulator | frozen harness `sv_core.py` (SHA-256 `9fdf534f…`, the hash recorded in B.jsonl), lines 11, 28–36, 600–680; protocol v0.2 Sect. 9; A1 Sect. 4 | matches the frozen code |
| S07 | Sect. 4.9 | Simulator versions from qualification and test environments; not recorded in production records | `wrapper_v0.2/…/acceptance_results.json`; `ops_d9/tests/A1_final/T11_SYNTHETIC/environment.json`; B.jsonl `components` (hashes only) | as stated |
| S08 | Sect. 4.5, 6.1, 6.2, abstract, intro, discussion | BM2-A is a 60-digit numerical audit; exactness of the four missed symmetries comes from the exact ODE-level comparison (all four among the 474 computed exactly, unequal) | protocol v0.2 Sect. 3.3 (474 with fingerprint; equal in 470; the others 320, 321, 463, 863) | matches |
| S09 | Sect. 6.3, 6.4, 7.3, abstract | Rebuilt input equality, numerical input fidelity and historical outcomes kept separate; historical outcomes not recomputed | D10 Layer 3 supplement; D3 historical join | matches — **SUPERSEDED in D16-A1 (A1-5): present reconstructed input fidelity vs historical execution fidelity; 716/717 "cannot be counted as validated tests".** |
| S10 | Sect. 4.6 | Hubert–Sedoglavic attribution (Sect. 4.1, Remarks 9 and 10) | paper text (REFERENCE_CHECK_D16.md) | supported |
| S11 | Sect. 6.5 | D1 limitations: 22 kinetic-law checks inconclusive; 2 rows without base witness; original reader not replayed; libSBML preprocessing not reproduced; reviewer parser not qualified and skips non-exact expressions | D1 closure record (`365d9a7d…`), "Residual limitations" | matches |
| S12 | abstract | "computed post hoc inside TORUS's algebra"; 4 of 487 missed; 25 of 149 with equal rebuilt inputs; 609 of 624 | as for the D15 ledger entries N-a-*, N-B2, N-L1-609 and Sect. 6.2 | numbers unchanged from D15 |

### Removed in D16
- Remark 3 (isotope tracers) and its citation (`jazmin2013`). No other part of the manuscript referred to it.
- "selection is cheap", "more cheaply", "fast first stage" and "at low cost". The median run time of 1.3 s is kept as a recorded fact, with an explicit statement that no comparison is made.
- From the abstract, for length: the BM2-A sentence and the B1 sentence ("447 completed analyses … gave no contradiction"). Both remain in the results.

---

## Part 2. D15 ledger (unchanged entries)



13 December 2026. Every number or model identity that the D15 revision added to the TORUS manuscript, or newly labelled, traced to its source record. Each value was recomputed in this session from the staged copy of the source (sha256 below) in this session; `verify_d15_numbers.py` in this folder repeats the checks from the same records (83 checks, 0 mismatches when run on 13 December 2026). "match" means the recomputed value equals the manuscript value. Numbers carried over unchanged from the pre-edit manuscript are not re-traced here unless the revision moved them into new text.

Contracts: relaxed = census of record, initial assignments ignored; K-IA(a) = dependency-preserving, value-relaxed (primary); K-IA(b) = initial-assignment-preserving (secondary). Evidence levels: frozen production result; supplementary derivation from frozen records (D11, no new evaluation); reviewer-side supplementary evidence (D13); arithmetic.

## Sources

| Key | File (under `torus_paper/review_2026-12-11/semantic_verification/cohort_protocol/`) | SHA-256 |
|---|---|---|
| AGG | `production/AGGREGATION_OUTPUT.json` | `9d8c584c35b5e9a475cc206ed430c5429e943037b6eb6cd215b320437b09c28d` |
| REP | `production/PRODUCTION_AUDIT_REPORT_2026-12-13.md` | `174e7924c0c8fb0aece1adc50345cdcb803ec7c46658f9d38e5b38e5e14678b0` |
| E1 | `production/d10_2026-12-13/PRODUCTION_AUDIT_REPORT_2026-12-13_ERRATUM_E1.md` | `dc858d7ba49741f4cc74ef4a7e4c975a0cde0fe6d8c3969174f25b1fe27a85d5` |
| L3S | `production/d10_2026-12-13/LAYER3_REPORTING_SUPPLEMENT_D10.json` | `2f74fd087d5932cbc1487f723c7967f3e3b3bdb00d460bfb1a944bbea7380a88` |
| D10 | `production/d10_2026-12-13/TORUS_D10_INTERPRETATION_PACKET.md` | `1d5e1ef0bee938aed14b52c5791f19142f6ca597669fe668cce7581a8c2c3e7b` |
| D1R | `production/d11_2026-12-13/D1_FIXED_PARAMETER_RECONCILIATION.json` | `194ef5c524c03f850f3fa2bb4aa59acb25563ec23b32ff869e5946c94184bff2` |
| D2 | `production/d11_2026-12-13/D2_LAYER1_L3F_CORRESPONDENCE.json` | `7acda3dc0af42d6b070cbac18189e7b921b50cd451d1ca13354d6f05c26a1dea` |
| D3 | `production/d11_2026-12-13/D3_HISTORICAL_JOIN.json` | `d4838d2a764ed3daf9850ced9c5acc5b5f22aa7214395bf087648892b4b3ad7a` |
| D45 | `production/d11_2026-12-13/D4_D5_RETENTION_AND_STRATA.json` | `c515ad70fd0db5f9f4c749025c3958421837523d29518b1354858c6902399224` |
| D11 | `production/d11_2026-12-13/TORUS_D11_ADJUDICATION_PACKET.md` | `015425d05213fb2a65dfa50a183cb68423ed960468e5660392d390e67267af78` |
| CLOS | `production/d13_independent_audit_2026-12-13/D1_CLOSURE_RECORD.md` | `365d9a7deb9e1d943493341acaab1cec5b48d2a04b06f66111564f24f001fff1` |
| REV | `production/d13_independent_audit_2026-12-13/D13_INDEPENDENT_XML_RESULTS.json` | `74af99330e64f7635ab9760b73ed13147dd90fd10b3aee6553dc9b71a7038a18` |
| BREC | `production/d1_reproduction_kit_2026-12-13/inputs/torus_production/RUN/records/B.jsonl` | `e70827b33672b95484cb328a6befedec43e9e0d53e910dbf297ab6757f372814` |
| TALLY | `production/RECORD_LEVEL_L3_TALLY_2026-12-13.json` | `a4af3d21e6be8cc32e896ab38a430c17eb386f343adbcc06784a16ac51ccd981` |

The AGG, REP, L3S (via the D10 manifest), D2, D3, D45, D11, CLOS, REV and TALLY hashes equal the values in the production integrity manifest and the D10, D11 and D13 manifests, all of which were re-checked on the Mac in this session (see the revision report). BREC is `store/RUN/records/B.jsonl` as copied into the D1 reproduction kit; its hash equals the integrity-manifest value.

## Entries

| Id | Where | Claim | Manuscript | Recomputed | Check | Source and derivation | Denominator | Contract | Evidence level |
|---|---|---|---|---|---|---|---|---|---|
| N01 | Abstract; Disc. 7.1; Concl.; Table 6 | models with a parameter-acting direction, relative time courses | 582 | 582 | match | AGG: per_model v4.3, P3 O-alg/O-rel member = yes (cross-check of the census of record, Table 2, unchanged) | 626 (P1) | relaxed (initial assignments ignored) | census of record; audit reconstruction |
| N02 | Abstract; Disc. 7.1; Concl.; Table 6 | models with a parameter-acting direction, absolute concentrations | 264 | 264 | match | AGG: per_model v4.3, P3 O-abs member = yes; agrees with endpoint populations P3 yes 264 | 626 (P1) | relaxed | census of record; audit reconstruction |
| N-a-rel-P1-certain | Abstract/Sect. 5/6.5/Table 6/Disc./Concl. | K-IA(a) rel P1 certain | 562 | 562 | match | D45: D4["a\|O-alg/O-rel"]["P1_survival"] | 626 (P1) | K-IA(a) | supplementary derivation from frozen records (D11) |
| N-a-rel-P1-undecided | Table 6; Sect. 5, 6.5 | K-IA(a) rel P1 undecided | 16 | 16 | match | D45: D4["a\|O-alg/O-rel"]["P1_survival"] | 626 (P1) | K-IA(a) | supplementary derivation from frozen records (D11) |
| N-a-rel-P1-eliminated | Table 6; Sect. 5, 6.5 | K-IA(a) rel P1 eliminated | 3 | 3 | match | D45: D4["a\|O-alg/O-rel"]["P1_survival"] | 626 (P1) | K-IA(a) | supplementary derivation from frozen records (D11) |
| N-a-rel-P1-undefined | Table 6; Sect. 5, 6.5 | K-IA(a) rel P1 undefined | 44 | 44 | match | D45: D4["a\|O-alg/O-rel"]["P1_survival"] | 626 (P1) | K-IA(a) | supplementary derivation from frozen records (D11) |
| N-a-rel-P1-missing | Table 6; Sect. 5, 6.5 | K-IA(a) rel P1 missing | 1 | 1 | match | D45: D4["a\|O-alg/O-rel"]["P1_survival"] | 626 (P1) | K-IA(a) | supplementary derivation from frozen records (D11) |
| N-a-abs-P1-certain | Abstract/Sect. 5/6.5/Table 6/Disc./Concl. | K-IA(a) abs P1 certain | 254 | 254 | match | D45: D4["a\|O-abs"]["P1_survival"] | 626 (P1) | K-IA(a) | supplementary derivation from frozen records (D11) |
| N-a-abs-P1-undecided | Table 6; Sect. 5, 6.5 | K-IA(a) abs P1 undecided | 7 | 7 | match | D45: D4["a\|O-abs"]["P1_survival"] | 626 (P1) | K-IA(a) | supplementary derivation from frozen records (D11) |
| N-a-abs-P1-eliminated | Table 6; Sect. 5, 6.5 | K-IA(a) abs P1 eliminated | 3 | 3 | match | D45: D4["a\|O-abs"]["P1_survival"] | 626 (P1) | K-IA(a) | supplementary derivation from frozen records (D11) |
| N-a-abs-P1-undefined | Table 6; Sect. 5, 6.5 | K-IA(a) abs P1 undefined | 361 | 361 | match | D45: D4["a\|O-abs"]["P1_survival"] | 626 (P1) | K-IA(a) | supplementary derivation from frozen records (D11) |
| N-a-abs-P1-missing | Table 6; Sect. 5, 6.5 | K-IA(a) abs P1 missing | 1 | 1 | match | D45: D4["a\|O-abs"]["P1_survival"] | 626 (P1) | K-IA(a) | supplementary derivation from frozen records (D11) |
| N-a-rel-P4-certain | Table 6; Sect. 6.5; Disc. 7.1 | K-IA(a) rel P4 certain | 50 | 50 | match | D45: D4["a\|O-alg/O-rel"]["P4_survival"] | 69 (rel) / 37 (abs) members, +1 not established | K-IA(a) | supplementary derivation from frozen records (D11) |
| N-a-rel-P4-undecided | Table 6; Sect. 6.5; Disc. 7.1 | K-IA(a) rel P4 undecided | 16 | 16 | match | D45: D4["a\|O-alg/O-rel"]["P4_survival"] | 69 (rel) / 37 (abs) members, +1 not established | K-IA(a) | supplementary derivation from frozen records (D11) |
| N-a-rel-P4-eliminated | Table 6; Sect. 6.5; Disc. 7.1 | K-IA(a) rel P4 eliminated | 3 | 3 | match | D45: D4["a\|O-alg/O-rel"]["P4_survival"] | 69 (rel) / 37 (abs) members, +1 not established | K-IA(a) | supplementary derivation from frozen records (D11) |
| N-a-rel-P4-notest | Table 6; Sect. 6.5; Disc. 7.1 | K-IA(a) rel P4 notest | 1 | 1 | match | D45: D4["a\|O-alg/O-rel"]["P4_survival"] | 69 (rel) / 37 (abs) members, +1 not established | K-IA(a) | supplementary derivation from frozen records (D11) |
| N-a-abs-P4-certain | Table 6; Sect. 6.5; Disc. 7.1 | K-IA(a) abs P4 certain | 27 | 27 | match | D45: D4["a\|O-abs"]["P4_survival"] | 69 (rel) / 37 (abs) members, +1 not established | K-IA(a) | supplementary derivation from frozen records (D11) |
| N-a-abs-P4-undecided | Table 6; Sect. 6.5; Disc. 7.1 | K-IA(a) abs P4 undecided | 7 | 7 | match | D45: D4["a\|O-abs"]["P4_survival"] | 69 (rel) / 37 (abs) members, +1 not established | K-IA(a) | supplementary derivation from frozen records (D11) |
| N-a-abs-P4-eliminated | Table 6; Sect. 6.5; Disc. 7.1 | K-IA(a) abs P4 eliminated | 3 | 3 | match | D45: D4["a\|O-abs"]["P4_survival"] | 69 (rel) / 37 (abs) members, +1 not established | K-IA(a) | supplementary derivation from frozen records (D11) |
| N-a-abs-P4-notest | Table 6; Sect. 6.5; Disc. 7.1 | K-IA(a) abs P4 notest | 1 | 1 | match | D45: D4["a\|O-abs"]["P4_survival"] | 69 (rel) / 37 (abs) members, +1 not established | K-IA(a) | supplementary derivation from frozen records (D11) |
| N-a-rel-P1-full | Table 6 | K-IA(a) rel P1 full retention | 549 | 549 | match | D45: D4["a\|O-alg/O-rel"]["P1_full_retention"] | 626 | K-IA(a) | supplementary derivation from frozen records (D11) |
| N-a-rel-P4-full | Table 6; Sect. 6.5 | K-IA(a) rel P4 full retention | 37 | 37 | match | D45: D4["a\|O-alg/O-rel"]["P4_full_retention"] | P4 | K-IA(a) | supplementary derivation from frozen records (D11) |
| N-a-abs-P1-full | Table 6 | K-IA(a) abs P1 full retention | 245 | 245 | match | D45: D4["a\|O-abs"]["P1_full_retention"] | 626 | K-IA(a) | supplementary derivation from frozen records (D11) |
| N-a-abs-P4-full | Table 6; Sect. 6.5 | K-IA(a) abs P4 full retention | 18 | 18 | match | D45: D4["a\|O-abs"]["P4_full_retention"] | P4 | K-IA(a) | supplementary derivation from frozen records (D11) |
| N-a-rel-P4-members | Table 6; Sect. 6.5; Disc. | P4 members, K-IA(a), relative | 69 | 69 | match | AGG: per_model v4.3 P4 a O-alg/O-rel = yes | 626 | K-IA(a) | frozen production result |
| N-a-abs-P4-members | Table 6; Sect. 6.5 | P4 members, K-IA(a), absolute | 37 | 37 | match | AGG: per_model v4.3 P4 a O-abs = yes; endpoint populations P4 yes 37 | 626 | K-IA(a) | frozen production result |
| N-pct-562 | Sect. 5.3; Disc. | 562/626 as percent | 89.8 | 89.8 | match | -: arithmetic | 626 | K-IA(a) | arithmetic |
| N-pct-254 | Sect. 5.4; Disc. | 254/626 as percent | 40.6 | 40.6 | match | -: arithmetic | 626 | K-IA(a) | arithmetic |
| N-b-rel-P1-certain | Table S4 | K-IA(b) rel P1 certain | 561 | 561 | match | D45: D4["b\|O-alg/O-rel"]["P1_survival"] | 626 | K-IA(b) | supplementary derivation from frozen records (D11) |
| N-b-rel-P1-undecided | Table S4 | K-IA(b) rel P1 undecided | 17 | 17 | match | D45: D4["b\|O-alg/O-rel"]["P1_survival"] | 626 | K-IA(b) | supplementary derivation from frozen records (D11) |
| N-b-rel-P1-eliminated | Table S4 | K-IA(b) rel P1 eliminated | 3 | 3 | match | D45: D4["b\|O-alg/O-rel"]["P1_survival"] | 626 | K-IA(b) | supplementary derivation from frozen records (D11) |
| N-b-rel-P1-undefined | Table S4 | K-IA(b) rel P1 undefined | 44 | 44 | match | D45: D4["b\|O-alg/O-rel"]["P1_survival"] | 626 | K-IA(b) | supplementary derivation from frozen records (D11) |
| N-b-rel-P1-missing | Table S4 | K-IA(b) rel P1 missing | 1 | 1 | match | D45: D4["b\|O-alg/O-rel"]["P1_survival"] | 626 | K-IA(b) | supplementary derivation from frozen records (D11) |
| N-b-abs-P1-certain | Table S4 | K-IA(b) abs P1 certain | 254 | 254 | match | D45: D4["b\|O-abs"]["P1_survival"] | 626 | K-IA(b) | supplementary derivation from frozen records (D11) |
| N-b-abs-P1-undecided | Table S4 | K-IA(b) abs P1 undecided | 7 | 7 | match | D45: D4["b\|O-abs"]["P1_survival"] | 626 | K-IA(b) | supplementary derivation from frozen records (D11) |
| N-b-abs-P1-eliminated | Table S4 | K-IA(b) abs P1 eliminated | 3 | 3 | match | D45: D4["b\|O-abs"]["P1_survival"] | 626 | K-IA(b) | supplementary derivation from frozen records (D11) |
| N-b-abs-P1-undefined | Table S4 | K-IA(b) abs P1 undefined | 361 | 361 | match | D45: D4["b\|O-abs"]["P1_survival"] | 626 | K-IA(b) | supplementary derivation from frozen records (D11) |
| N-b-abs-P1-missing | Table S4 | K-IA(b) abs P1 missing | 1 | 1 | match | D45: D4["b\|O-abs"]["P1_survival"] | 626 | K-IA(b) | supplementary derivation from frozen records (D11) |
| N-b-rel-P4-certain | Table S4 | K-IA(b) rel P4 certain | 50 | 50 | match | D45: D4["b\|O-alg/O-rel"]["P4_survival"] | 71 (rel) / 38 (abs) members | K-IA(b) | supplementary derivation from frozen records (D11) |
| N-b-rel-P4-undecided | Table S4 | K-IA(b) rel P4 undecided | 17 | 17 | match | D45: D4["b\|O-alg/O-rel"]["P4_survival"] | 71 (rel) / 38 (abs) members | K-IA(b) | supplementary derivation from frozen records (D11) |
| N-b-rel-P4-eliminated | Table S4 | K-IA(b) rel P4 eliminated | 3 | 3 | match | D45: D4["b\|O-alg/O-rel"]["P4_survival"] | 71 (rel) / 38 (abs) members | K-IA(b) | supplementary derivation from frozen records (D11) |
| N-b-rel-P4-missing | Table S4 | K-IA(b) rel P4 missing | 1 | 1 | match | D45: D4["b\|O-alg/O-rel"]["P4_survival"] | 71 (rel) / 38 (abs) members | K-IA(b) | supplementary derivation from frozen records (D11) |
| N-b-abs-P4-certain | Table S4 | K-IA(b) abs P4 certain | 28 | 28 | match | D45: D4["b\|O-abs"]["P4_survival"] | 71 (rel) / 38 (abs) members | K-IA(b) | supplementary derivation from frozen records (D11) |
| N-b-abs-P4-undecided | Table S4 | K-IA(b) abs P4 undecided | 7 | 7 | match | D45: D4["b\|O-abs"]["P4_survival"] | 71 (rel) / 38 (abs) members | K-IA(b) | supplementary derivation from frozen records (D11) |
| N-b-abs-P4-eliminated | Table S4 | K-IA(b) abs P4 eliminated | 3 | 3 | match | D45: D4["b\|O-abs"]["P4_survival"] | 71 (rel) / 38 (abs) members | K-IA(b) | supplementary derivation from frozen records (D11) |
| N-b-abs-P4-notest | Table S4 | K-IA(b) abs P4 notest | 1 | 1 | match | D45: D4["b\|O-abs"]["P4_survival"] | 71 (rel) / 38 (abs) members | K-IA(b) | supplementary derivation from frozen records (D11) |
| N-b-rel-P1-full | Table S4 | K-IA(b) rel P1 full retention | 548 | 548 | match | D45: D4["b\|O-alg/O-rel"]["P1_full_retention"] | 626 | K-IA(b) | supplementary derivation from frozen records (D11) |
| N-b-rel-P4-full | Table S4 | K-IA(b) rel P4 full retention | 37 | 37 | match | D45: D4["b\|O-alg/O-rel"]["P4_full_retention"] | P4 | K-IA(b) | supplementary derivation from frozen records (D11) |
| N-b-abs-P1-full | Table S4 | K-IA(b) abs P1 full retention | 245 | 245 | match | D45: D4["b\|O-abs"]["P1_full_retention"] | 626 | K-IA(b) | supplementary derivation from frozen records (D11) |
| N-b-abs-P4-full | Table S4 | K-IA(b) abs P4 full retention | 19 | 19 | match | D45: D4["b\|O-abs"]["P4_full_retention"] | P4 | K-IA(b) | supplementary derivation from frozen records (D11) |
| N-b-rel-P4-members | Table S4 | P4 members, K-IA(b), relative | 71 | 71 | match | AGG: per_model P4 b O-alg/O-rel = yes | 626 | K-IA(b) | frozen production result |
| N-b-abs-P4-members | Table S4 | P4 members, K-IA(b), absolute | 38 | 38 | match | AGG: per_model P4 b O-abs = yes | 626 | K-IA(b) | frozen production result |
| F-784 | Sect. 6.5; Table 6 footnote; Table S4 | BIOMD 784: endpoint crashed under both contracts; P4 (a) not established both regimes; (b) member rel, not established abs | crash,crash; NE,NE; yes,NE | crash,crash; NE,NE; yes,NE | match | AGG: per_model v4.3 BIOMD 784 | - | K-IA(a), K-IA(b) | frozen production result |
| F-608 | Sect. 6.5 | BIOMD 608 in P4 only under K-IA(b) | a:no,no; b:yes,yes | a:no,no; b:yes,yes | match | AGG: per_model v4.3 BIOMD 608 | - | K-IA(a), K-IA(b) | frozen production result |
| N-steady-a | Sect. 6.5 | steady-state algebra reduced, K-IA(a) | 7 | 7 | match | AGG: steady v4.3 a | 626 | K-IA(a), steady | frozen production result |
| N-steady-b | Sect. 6.5 | steady-state algebra reduced, K-IA(b) | 9 | 9 | match | AGG: steady v4.3 b | 626 | K-IA(b), steady | frozen production result |
| N-steady-unres | Sect. 6.5 | steady-state unresolved (each contract) | 1 | 1 | match | AGG: steady v4.3 a,b | 626 | K-IA(a),(b) | frozen production result |
| N-L1H | Sect. 6.5 | L1-H partial (no constrained-configuration check formed) | 75 | 75 | match | BREC: L1-H verdict PARTIAL; PASS count 0 | 624 completed Layer 1 runs | - | frozen production result |
| N-rec-624 | Sect. 6.5 | census record reproduced | 624 | 624 | match | AGG: per_model evidence_level E3+E2 | 626 | relaxed | frozen production result |
| N-rec-470 | Sect. 6.5 | lattice hash level (E3) | 470 | 470 | match | AGG: evidence_level E3 | 626 | relaxed | frozen production result |
| N-rec-154 | Sect. 6.5 | integers and panels level (E2) | 154 | 154 | match | AGG: evidence_level E2 | 626 | relaxed | frozen production result |
| F-rec-nc | Sect. 6.5 | reconstructions not completed: 579, 723 (240 s limit) | 579,723 | 579,723; 240 s in report | match (matches; computed string adds the report check) | AGG, REP: evidence_level not computed; report Sect. 2 | 626 | relaxed | frozen production result |
| F-v45 | Sect. 6.5 | v4.5: no summary-row change; 579 outside v4.5 population | 0 changes; 579 absent | 0 changes; absent from v4.5: ['579']; erratum E1: True | match (matches; computed string adds the erratum check) | AGG, E1: per_model v4.3 vs v4.5 summary_row over 625 common | 625 common | relaxed | frozen production result (v4.5 diagnostic) |
| N-L1-done | Sect. 6.5 | Layer 1 completed | 624 | 624 | match | BREC: execution status completed | 626 | - | frozen production result |
| F-L1-crash | Sect. 6.5 | Layer 1 crashed on piecewise: 498, 739 | 498,739 | 498,739; piecewise in report | match (matches; computed string adds the report check) | BREC, REP: non-completed records | 626 | - | frozen production result |
| N-L1-609 | Abstract; Sect. 6.5; Concl. | rates and RHS agree with both simulators at every tested configuration | 609 | 609 | match | BREC: L1-C and L1-D PASS with every comparison formed and value-scaled or band-rounding | 624 completed | - | frozen production result |
| N-L1-12 | Sect. 6.5 | L1-C/L1-D PARTIAL (comparisons not formed) | 12 | 12 | match | BREC: L1-C PARTIAL; every PARTIAL has not-formed comparisons only | 624 | - | frozen production result |
| F-L1-393 | Sect. 6.5; Disc.; Concl. | rates FAIL: 393 only | 393 | 393 | match | BREC: L1-C FAIL (L1-D identical) | 624 | - | frozen production result |
| F-L1-unres | Sect. 6.5; Disc. | rates UNRESOLVED: 183, 966 | 183,966 | 183,966 | match | BREC: L1-C UNRESOLVED (L1-D identical) | 624 | - | frozen production result |
| F-L1B | Sect. 6.5; Disc.; Concl. | rule targets FAIL: 393, 584, 608 | 393,584,608 | 393,584,608 | match | BREC: L1-B FAIL | 624 | - | frozen production result |
| F-584-608 | Sect. 6.5 | 584 and 608: rates and RHS PASS | PASS,PASS;PASS,PASS | PASS,PASS;PASS,PASS | match | BREC: L1-C, L1-D verdicts | - | - | frozen production result |
| N-L1G | Sect. 6.5 | eligibility rescan: 1045 agree, 12 partial, 1 unresolved (633) | 1045,12,1 (633) | 1045,12,1 (633) | match | AGG: l1g verdicts census | 1058 files | - | frozen production result |
| N-man | Sect. 6.5 | manifest rows: 32 999 / 1475 in 292 / 346 in 110 | 32999;1475/292;346/110 | 32999;1475/292;346/110 | match | AGG: manifest v4.3 | rows / models | relaxed (census contract) | frozen production result |
| N-mech | Sect. 6.5 | mechanisms 153 / 132 / 61 | 153,132,61 | 153,132,61 | match | D1R: summary.mechanism_counts | 346 rows | - | supplementary derivation from frozen records (D11) |
| N-rev | Sect. 6.5; Disc. | exponent dependence 346, parameter itself 342, kinetic-law witness 324, inconclusive 22 | 346,342,324,22 | 346,342,324,22 | match | CLOS: D1 closure record table (author-side recount from the reviewer JSON recorded there) | 346 flagged rows | - | reviewer-side supplementary evidence (D13) |
| N-L3-inv | Sect. 6.5 | 492 inputs (BM3 450, BM2-B 42) | 492;450;42 | 492;450;42 | match | L3S: accounting | - | - | frozen production result |
| N-L3-485 | Sect. 6.5 | rebuilt 485; not run 7 (5 x 863 time limit, 2 x BIOMD 12 crash) | 485;7 | 485;7 | match | L3S: accounting.execution_by_role.historical; reconciliation_486 | 492 | - | frozen production result |
| N-L3E | Sect. 6.5; 6.4 | L3-E: 479 equal, 6 not (716, 717 BM3) | 479;6 | 479;6 | match | L3S: verdict_distributions_historical_completed | 485 | - | frozen production result |
| N-L3F | Sect. 6.5; Disc. | L3-F FAIL 44 inputs in 14 models | 44;14 | 44;14 | match | L3S, D2: verdict distributions; D2 cross_tab_L3F | 485 | - | frozen production result / supplementary derivation from frozen records (D11) |
| N-L3F-41 | Sect. 6.5; Disc. | 41 failures in 13 models with a global exponent parameter; 3 in BIOMD 966 without; no passing input has one | 41/13; 3/1; pass 0 with | 41/13; 3/1; pass key = 'PASS \| no such parameter' | match (matches; the only passing key is "no such parameter") | D2: cross_tab_L3F; unexplained_L3F_failures = ['BIOMD0000000966'] | 44 failing inputs | - | supplementary derivation from frozen records (D11) (candidate mechanism, unconfirmed) |
| N-BM2B | Sect. 6.3 | BM2-B: 38 of 42 rebuilt; 37 historical completed + BIOMD 76 abs; all 38 L3-E PASS; L3-F FAIL 2 (BIOMD 98) | 38/42; 37+1; 38; 2 (98) | 38/42; 37+1; 38; 2 (98) | match | L3S: by_family BM2-B; accounting | 42 | - | frozen production result |
| N-BM3 | Sect. 6.4; Disc. 7.3 (716, 717) | BM3: 447 of 450 rebuilt; 441 equal; 42 L3-F-only in 14 models; 3 L3-D-only (296); 6 L3-E FAIL (716, 717) | 447/450; 441; 42/14; 3 (296); 6 | 447/450; 441; 42/14; 3 (296); 6 | match | D3: bm3 instance list | 450 | - | supplementary derivation from frozen records (D11) |
| N-B2 | Sect. 6.4; Abstract; Disc.; Concl. | B2: 124 equal = 107/14/1/2; 25 exceptions all no FAIL; 1 not evaluable (863); 149 evaluable | 124=107+14+1+2; 25 no-FAIL; 1; 149 | 124=107+14+1+2; {'no FAIL block': 25}; 1; 149 | match (matches) | D3: strata.bm3_b2_by_model_stratum; b2_exception_strata | 150 models | - | supplementary derivation from frozen records (D11) |
| F-716-717 | Sect. 6.4 | 716/717 among the 124 equal in B2 | equal | equal (not among the 25 B2 exceptions) | match (matches) | D3: strata.biomd716_717 | - | - | supplementary derivation from frozen records (D11) |

## Statements checked against record text rather than recomputed

| Id | Where | Statement | Source | Status |
|---|---|---|---|---|
| T01 | Methods 4.9 | Layer 1 uses 12 random configurations at time zero, four in each of three families (factor e of unity, factor e of model values, factor e^3 of unity) | `d11_2026-12-13/SOURCE_EXCERPTS_D11.md`, frozen `sv_core.points()` lines 116-132 | match (corrected during verification; the first draft said "unit values, model values and four wide random draws") |
| T02 | Methods 4.9 | libRoadRunner 2.12.0 and COPASI 4.49.313 | `wrapper_v0.2/qualification_run/acceptance_results.json`, `ops_d9/tests/A1_final/T11_SYNTHETIC/environment.json` | qualification and ops-test environment records; the production records carry component hashes, not simulator versions. Not established from a production record — **SUPERSEDED in D16 by S07: the manuscript now states that the versions come from qualification and test records, not production records.** |
| T03 | Methods 4.9 | pass at 1e-9 relative; band to 1e-6 re-evaluated at 50 digits; FAIL only when TORUS disagrees with both references that agree; UNRESOLVED when references disagree | protocol v0.2 Sect. 9 (`bdb18bd4...`); D2 correspondence table | match — **SUPERSEDED in D16 by S06: the D15 description of the Layer 1 rule was incomplete (it omitted UNRESOLVED for a disagreement with a single simulator).** |
| T04 | Methods 4.9 | L3-F compares the rebuilt comparator system with the two simulators, without TORUS; L3-E with TORUS side T; L3-D between two readers | D10 supplement `block_definitions_from_frozen_harness` | match (corrected during verification; the first draft said L3-F compared with TORUS's system) — **Still valid; extended in D16-A1 (A1-5): present reconstructed input fidelity is kept apart from historical execution fidelity.** |
| T05 | Methods 4.9 | L3-F differs from Layer 1 in configuration draws, exponent-parameter sampling, band handling and verdict rule | D2 `correspondence` | match |
| T06 | Methods 4.1 | production run: no retry; one operational amendment (A1, charging of computing time through the chunk launcher) that changed neither task order, task content nor results | production report Sect. 2 ("Retries: none"); D10 packet Sect. 6; `ops_d9/OPS_SUPPLEMENT_D9_v1_A1.md` | match (wording corrected during verification from "to the launcher") |
| T07 | Methods 4.9 | statements S1-S6 of the endpoint checked by their author only; no independent comparator | D11 packet; D12 record | as recorded |
| T08 | Results 6.5 | D1 manuscript statement, with the owner's two adopted changes (346 rows "for parameters that TORUS fixed as exponents"; 342/346 near-automatic; weightier evidence = mechanism reconstruction and 324 witnesses) | D1 closure record (`365d9a7d...`), verbatim statement; owner D15 adoption ("with your two changes?") | as adopted — **SUPERSEDED in D16 by S11: "346 rows" replaces "346 parameters"; the D1 limitations were restored.** |
| T09 | Methods 4.6 | the modular upper bound follows Hubert and Sedoglavic 2006 (random specialisation of the linear system for scaling and translation symmetries; spurious solutions only; check on the original system) | `d11_2026-12-13/NQ1_PRIOR_ART_KILL_TEST.md` (read through an automatic summary of the arXiv full text); DOI 10.48550/arXiv.cs/0604060 checked against DataCite | as recorded; remark numbers not cited in the manuscript because they were not checked against the paper — **SUPERSEDED in D16 by S10: checked against the paper text; wording changed (generic, not random; "can only add" removed).** |
| T10 | References | welsh2023 (10.1093/bioinformatics/btac770), hoops2006 (10.1093/bioinformatics/btl485) | Crossref records fetched 13 Dec 2026 | title, authors, year match; no update notices — **Still valid; PubMed check added in D16 (REFERENCE_CHECK_D16.md).** |
| T11 | Supp. Table S5 | 18 record hashes | `shasum -a 256` on the Mac, this session | all 18 match |

## Recorded discrepancies between records (not silently resolved)

1. **D10 packet on BIOMD 584 and 608.** (D16: append-only clarification C1 written, `production/d16_2026-12-13/D10_CLARIFICATION_C1_BIOMD584_608.md`, `fb4bcd96…`.) The D10 interpretation packet (`1d5e1ef0...`, claim table) says "The census numbers of 393, 584 and 608 describe an ODE that differs from the SBML semantics at tested points." The Layer 1 records (B.jsonl) give L1-C and L1-D PASS for 584 and 608, with every comparison formed and in agreement; only their rule-target block L1-B fails. The packet's statement holds for 393 only. The manuscript says that for 584 and 608 the rates and right-hand sides agree at every tested configuration and that whether the rule-target disagreement affects their census figures is not established. The D10 packet is not edited.
2. **L3-D counts.** The record-level tally (`a4af3d21...`) gives L3-D FAIL in 9 instances in 3 models (296, 716, 717). D3 stratifies by first failing class, so 716 and 717 (L3-D and L3-E) fall in the L3-E stratum and 296 alone in the L3-D-only stratum (3 analyses). The manuscript reports the strata; the two records agree.
3. **486 versus 485 completed comparator records.** D10 `reconciliation_486`: 485 historical instances plus one hash-only runner record. The manuscript uses 485.
4. **Simulator versions** (T02): taken from qualification and test environments, not from the production records.
