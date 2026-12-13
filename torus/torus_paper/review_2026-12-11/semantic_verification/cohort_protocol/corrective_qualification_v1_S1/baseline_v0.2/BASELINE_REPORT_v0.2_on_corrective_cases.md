# Baseline: unchanged wrapper v0.2 on the frozen corrective cases

12 December 2026, 17:09 UTC. Informative; not an acceptance run. Wrapper v0.2 as hashed (`cw_endpoint.py`
`5f84cd53…`, checked by the script before it ran). 22 files, engines v4.3 and v4.5, both contracts: 88 blocks, no
execution error. Complete outputs, with the witness-verification runs of C2d and C2e, are in
`BASELINE_v02_on_corrective_cases.json` (`e0b70a05…`). Values compared with corrective expectations v1: 3,228
compared, 684 different. Tags that v0.2 cannot write are listed apart in the file and are not counted here. The two
engines and the two SBML levels agree in every block.

| Case | Contract | v0.2 | Expected | Values differing | Prediction of the specification, section 5 |
| --- | --- | --- | --- | --- | --- |
| C1a | a, b | certified compatible `[1, 1]` | unresolved `[0, 1]` (fallback) | 12 | holds: false retention |
| C1b | a, b | certified compatible `[1, 1]` | unresolved `[0, 1]` (fallback) | 12 | holds: unsupported certificate |
| C1c | a, b | demonstrated reduction `[1, 1]` | the same | 0 | holds |
| C1d | a | demonstrated reduction `[1, 1]` | certified compatible `[2, 2]` | 11 | holds: false elimination from the attribute value |
| C1d | b | demonstrated reduction `[1, 1]` | certified compatible `[2, 2]` | 10 | holds |
| C2a | a, b | demonstrated reduction `[0, 0]` | demonstrated reduction `[1, 1]` | 10 | holds: false elimination |
| C2b | a, b | demonstrated reduction `[1, 1]` | no admissible configuration | 8 | holds: certificate for an undefined expression |
| C2c | a | demonstrated reduction `[0, 0]` | the same | 0 | holds |
| C2c | b | demonstrated reduction `[0, 0]` | demonstrated reduction `[1, 1]` | 10 | holds: false elimination |
| C2d | a, b | demonstrated reduction `[1, 1]`, witness record in floating point | the same dimensions, exact record | 12 (all in the verification of the supplied exact witness) | holds |
| **C2e** | a, b | unresolved `[1, 2]`, joint domain **not established**, `p1` unresolved | unresolved `[1, 2]`, joint domain established, `p1` free | 4 | **fails** |
| C2f | a, b | unresolved `[0, 2]`, `p2` in scope, reason "auxiliary symbol" | unresolved `[0, 2]`, nothing in scope, reason "exact value" | 2 | not predicted |
| C2g | a, b | demonstrated reduction `[1, 1]` | demonstrated reduction `[0, 0]` | 10 | holds: false retention |

Predictions: 72 blocks hold, 8 fail, 8 not predicted. The 8 failures are the 8 blocks of C2e.

**The failed prediction.** I predicted that v0.2 gives the expected result on C2e. Dimensions and status are as
expected; three values and one verification row are not. v0.2's walker lists `<pi/>` as a node it does not read, so
the joint domain is "not established", `p1` is "unresolved", the reason gains "joint domain not established", and
the supplied witness is not examined. My reading of the v0.2 source was wrong on this point. Consequence for v0.3:
safeguard clarification S1, section 3.

**Two observations the baseline adds.**

- C2g in v0.2 shows no floating-point number anywhere in its output. libSBML prints the assignment as
  `p1 + (0.1 − 0.1)` and the difference evaluates to nothing. A test for floating-point numbers on the evaluated
  expression would pass this block. Provenance has to be established on the leaves (S1.5).
- C2f reaches the right interval in v0.2 for a wrong reason: `NaN` is read as the name of an unknown quantity.

The frozen L2-C block of the harness, recorded beside each output, gives the same interval as v0.2 in C1a, C1b,
C1d, C2a, C2b, C2c and C2g, the seven cases where v0.2 is wrong in at least one contract. It is a historical
comparison and is not changed.
