# TORUS manuscript, D16-A1 final clarification: report

13 December 2026. Done under the owner's adoption of D16-A1, as written, which authorised six corrections to the D16 manuscript sources and ledger.

**Scope.** Nothing was executed except read-only recounts from frozen records and LaTeX builds. No engine or harness change, benchmark, release, submission, commit or push. R1 and B2 remain failed. D1 and NQ1 remain closed. NQ2 remains parked. Preparing the reproduction package needs separate authorisation. Work stops here.

**Folder.** `torus_paper/review_2026-12-13_d16a1/`.

- **D16 baseline.** `d16_sources/` holds the seven D16 sources, which match the D16 post-edit hashes (7/7). The D16 PDFs stay in `review_2026-12-13_d16/revised_compiled/`.
- **Changed sources.** Three: `torus_methods.tex`, `torus_results.tex` and `torus_discussion.tex`. The abstract, introduction, supplement and bibliography are unchanged.

## Corrections

| # | D16-A1 item | Change | Frozen source |
|---|---|---|---|
| 1 | Cap formula (Sect. 4.9) | Replaced "lowered by any witness". A witness caps $\dim\mathfrak h(C)$: $c=\dim U-1$ if a witness lies in $U$, else $c=\dim U$. Several witnesses give one reduction only. Closure applies when $c=\dim L$. In each regime, $c_O=\min(c,\dim U_O-1)$ if a witness lies in $U_O$, else $c$, and $\dim\pi(L_O)\le\dim\pi(\mathfrak h\cap\mathfrak g_O)\le\min\{\dim\pi(U_O),c_O\}$. A state-only witness need not lower the projected bound. | v0.2 S4(c), S4(e), Sect. 6.4; A1 Sect. 3.4 |
| 2 | C3 uniqueness (Sect. 3.2) | "exist and are unique on the observed time interval" | A1 Sect. 3.5(c) |
| 3 | A2 safeguards (Sect. 4.9) | Restored: exponential arguments are read for restrictions; an identically zero restriction means an empty admissible set ("no admissible configuration", no endpoint); every unknown an unread construct depends on, directly or through other definitions, gets weight zero in $L$; if those dependencies cannot be listed completely, $L=\{0\}$ and the model is unresolved; the four conditions for an established joint domain. If the joint domain is not established, $U=\mathfrak g$, no movement is certified, and the model is unresolved whatever $L$ and $U$ are; this overrides the status rule. This also corrects the D16 sentence "certified compatible if $L=\mathfrak g$", which lacked the joint-domain condition. | A2 Sect. 2–3; A1 Sect. 3.2 |
| 4 | Gate 1 (Sect. 4.4) | "a candidate missed symmetry; a finite numerical test cannot establish that it is exact". The gate itself is unchanged. | frozen gate |
| 5 | Input fidelity (Sect. 4.9 Layer 3, 6.3, 6.4, 7.3) | Present reconstructed input fidelity (frozen hash, rebuilt system) is now kept apart from historical execution fidelity, which was not established because the historical construction was not reproduced. The BM2-B sentence "shows which equations the comparison was given" was removed. BIOMD 716 and 717 "cannot be counted as validated tests"; both their L3-E and L3-D checks fail. For the 25 B2 exceptions, no rebuilt input mismatch explains them, and the historical outcomes were not reproduced. All historical verdicts are unchanged. | D10 Layer 3 supplement; D3 |
| 6 | Ledger | `CLAIM_EVIDENCE_LEDGER_D16A1.md`. Locations corrected: N-L1-609 is now in the abstract, and N-BM3 is no longer there. Marked superseded: T02, T03, T08, T09, S02, S09. Marked amended: S01, S03. Marked extended: T04, T10. Part 0 records these six changes. | — |

**Check.** No number was added or changed; only symbolic ones were added ($\dim U-1$, $L=\{0\}$). `verify_d16_numbers.py` was rerun: 93 checks, 0 mismatches.

## Compilation

- Main text: 44 pages (D16: 43). Supplement: 6 pages.
- No undefined references or citations, and no overfull boxes.
- The main log has the same 26 warning lines as D16: font substitutions, one float specifier, breakurl and nine hyperref bookmark notes.
- The supplement has no warnings.
- The bibliography is unchanged.

## Frozen artifacts and earlier rounds: unchanged

Checked on the Mac after the D16-A1 files were written.

**Production records**
- Integrity manifest:
  - 21 files: OK.
  - 14 store files, via the final archive: OK.
  - `B_PROD.json`, via its pinned copy: OK.
- D10: 8/8 OK.
- D11: 8/8 OK.
- D12: 1/1 OK.
- D12-A1: 1/1 OK.
- D13: 4/4 OK.
- D1 kit: OK.
- D10 clarification C1: unchanged (`fb4bcd96…`).

**Earlier rounds**
- D16 folder manifest: 16/16 OK.
- D15 sources inside the D16 folder: 7/7 OK.
- D15 folder: 11/11 OK, baseline PDFs 3/3 OK, pre-edit baseline 8/8 OK.

**Git:** HEAD is 5f0123b, with the same five pre-existing tracked changes. Nothing was committed.

## Hashes

`PRE_D16A1_HASHES.sha256` and `POST_D16A1_HASHES.sha256`. Applying `D16_TO_D16A1_DIFF.patch` to `d16_sources/` reproduces the D16-A1 sources exactly; this was checked for all seven files.

| File | D16 | D16-A1 |
|---|---|---|
| torus_methods.tex | `c26dcb7c…` | `be64f726…` |
| torus_results.tex | `9dedab3a…` | `5929eb7f…` |
| torus_discussion.tex | `34926d8a…` | `c3c1c698…` |
| main PDF | `d8ea1a9d…` | `050022d8…` |
| supplement PDF | `85d65ad0…` | `d6df4edd…` |

The other four sources are unchanged: main `e054561c…`, intro `62c2e842…`, supplement `b8e95ce4…`, bib `3ca49da3…`.

## Disagreements with the review

None remain. All six D16-A1 items were valid. Items 1 to 3 corrected errors I introduced in D16.

## Open, unchanged

- The L3-F explanation remains unconfirmed.
- BIOMD 966 and 183 remain unresolved.
- 22 kinetic-law checks are inconclusive, and two rows lack a positive-base witness.
- L1-H was never formed.
- The initial-assignment endpoint has no independent comparator.
- The effect of the BIOMD 584/608 rule-target disagreement on census quantities is not established.
- The code-availability statement still has a placeholder; the reproduction package needs separate authorisation.
- Final acceptance, journal choice and submission are the owner's.
