# TORUS cohort semantic audit — Erratum E1 to acceptance expectations v2

Date: 12 December 2026. Append-only. Issued on the owner's ruling of 12 December 2026 ("Acceptance Erratum and Single
Corrective Run"), after the acceptance run of wrapper v0.1 and because of it.

This erratum changes no frozen file. Freeze v1.0 (`COHORT_FREEZE_v1.0.txt`, `328dc489…`), acceptance expectations v2
(`acceptance_v2/ACCEPTANCE_EXPECTATIONS_v2.json`, `98400b3d…`), amendment A1 (`eaf18f21…`), wrapper v0.1
(`WRAPPER_v0.1.sha256`, `044aee91…`) and the records of the failed acceptance run (`DELIVERABLES_v0.1.sha256`,
`6c642297…`) stay as they are.

## 1. What was wrong

Two frozen texts, both by the same author, disagreed on one quantity.

- Amendment A1, section 3.4, defines the witness cap under absolute observations as
  `c_O = min(c, dim U_O − 1)` if the witness lies in `U_O`, and `c_O = c` otherwise.
- Acceptance expectations v1 and v2 gave `cap: null` under O-abs whenever the restricted upper algebra `U_O` is zero.
  The value comes from one constant of the script that wrote the expectations (`TRIVIAL_ABS`, `cap=None`, in
  `write_expectations_v1.py`), which was used for every model whose restricted algebra is zero, including the three
  models that have a witness and a global cap.

In three models a witness exists, the global cap `c` is a number, and `U_O = {0}`. A non-zero witness is not in the
zero space, so A1 gives `c_O = c`. The expectations said `null`. The error is in the expectations.

## 2. Owner ruling

Amendment A1, section 3.4, is kept unchanged. The global witness cap is inherited under O-abs when the witness does
not belong to the restricted upper subspace, including when that subspace is zero. The cap records evidence and is
distinct from the resulting dimension bound. The acceptance result of wrapper v0.1 remains FAIL of record.

## 3. The correction

Field `O-abs.cap` only:

| Case | Frozen value | Corrected value | Global cap `c` of the same block | `dim U_O` |
| --- | --- | --- | --- | --- |
| `FIA6_nonrational` | `null` | 1 | 1 | 0 |
| `NC08_witness_closure` | `null` | 0 | 0 | 0 |
| `NC11_mixed_rational_nonrational` | `null` | 1 | 1 | 0 |

at both SBML levels (L2V4, L3V1) and under both contracts (a, b): 3 × 2 × 2 = 12 expectation entries.

How the twelve entries are stored. The expectations file holds each case once for both levels, and for these three
cases it holds contract b as the text `"same as a"`. Twelve entries are therefore three stored values, on three lines
of the file. The corrected file differs from the frozen file in exactly those three lines:

```
1372   "cap": null,   ->   "cap": 1,      FIA6_nonrational, contract a, regime O-abs
2998   "cap": null,   ->   "cap": 0,      NC08_witness_closure, contract a, regime O-abs
3613   "cap": null,   ->   "cap": 1,      NC11_mixed_rational_nonrational, contract a, regime O-abs
```

Because each engine is compared with the same expectations, the twelve entries were twenty-four mismatched
comparisons in the failed run (12 for engine v4.3, 12 for engine v4.5).

## 4. What does not change

- No dimension, interval, ratio, parameter list, status, witness or certificate. In all three models
  `dim h_O ≤ min(dim U_O, c_O) = 0` with either value of the cap.
- No other case. The other nineteen cases have no global cap (`cap: null` in the unrestricted regime), so A1 and the
  expectations agree there: with no witness there is no cap to inherit.
- No fixture, no SBML case file, no comparison criterion, no definition of the protocol.
- The metadata fields of the JSON file (`version`, `status`, `supersedes`, …) are left byte-identical so that the
  difference is the authorised one and nothing else. The corrected set is identified by its file name and hash, not
  by those fields: the field `version` inside it still reads "acceptance expectations v2".
- The prose files `ACCEPTANCE_EXPECTATIONS_v1.md` and `ACCEPTANCE_EXPECTATIONS_v2_SUPPLEMENT.md` do not state a cap
  under O-abs for these three cases and need no correction.
- The convention line of the hand checker (`if rname == "O-abs" and not UO: cap = None` in
  `write_expectations_v1.py`) is superseded by this erratum for blocks that have a witness. The script is not edited.

## 5. Files

| File | Content |
| --- | --- |
| `acceptance_v2_E1/ACCEPTANCE_EXPECTATIONS_v2_E1.json` | corrected expectation set (machine-readable) |
| `acceptance_v2_E1/apply_erratum_E1.py` | writes the corrected set from the frozen file and refuses to write unless the difference is the authorised one |
| `acceptance_v2_E1/EXPECTATION_DIFF_E1.json` | the 12 expanded entries, the 3 stored values, the 3 text lines, and the checks |
| `acceptance_v2_E1/EXPECTATION_DIFF_E1.diff` | output of the system `diff` on the two JSON files, independent of the script |
| `wrapper_v0.1_E1/cw_accept_adapter_E1.py` | input-selection adapter: runs the unchanged driver with the path of the expectations file replaced in memory |
| `wrapper_v0.1_E1/cw_decide_E1.py` | the directive's acceptance criterion, written before the corrective run |
| `COHORT_FREEZE_v1.0_SUPPLEMENT_E1.txt` | supplementary manifest binding the files above to the frozen records they depend on |

## 6. Verification before the corrective run

Run on 12 December 2026 by `apply_erratum_E1.py`, before any corrective execution:

- the input is the frozen file (`98400b3d…`), and re-serialising it reproduces its bytes exactly;
- stored values changed: 3 of 2,349; expanded entries changed: 12 of 7,873; text lines changed: 3;
- every change is `O-abs.cap`; every frozen value was `null`; the changes equal the table of section 3;
- file metadata unchanged; the other nineteen cases identical.

The count 7,873 is the number of stored leaves expanded over case, level and contract. It is not the driver's count
of 4,688 compared values per engine: the driver compares some fields as whole objects (a basis, a list, an interval).

## 7. Scope and limits

- The erratum authorises one corrective acceptance run and nothing after it. No cohort model, no Julia extraction,
  no change to an engine, the manuscript, CA-1 or R1.
- The corrected values were written after the wrapper's output for these fields was known. They are justified by A1
  section 3.4, which was frozen before any wrapper code, not by the wrapper's output; but the corrective run cannot
  count as an independent test of these twelve entries.
- The erratum, the expectations, the protocol and the wrapper have one author.
