# Clarification C1 to the D10 interpretation packet: BIOMD 584 and 608

13 December 2026, written under owner decision D16 (item B12).

This record is append-only. It changes nothing in:
- the D10 interpretation packet (`TORUS_D10_INTERPRETATION_PACKET.md`, SHA-256 `1d5e1ef0bee938aed14b52c5791f19142f6ca597669fe668cce7581a8c2c3e7b`);
- its manifest;
- any production record, aggregation output or frozen classification.

## Statement clarified

The D10 claim table (row "TORUS's reading of each SBML model … matches SBML semantics") says that the census numbers of 393, 584 and 608 describe an ODE that differs from the SBML semantics at tested points.

## What the frozen records show

Source: the Layer 1 production records `store/RUN/records/B.jsonl` (SHA-256 `e70827b33672b95484cb328a6befedec43e9e0d53e910dbf297ab6757f372814`). This hash equals the value in `PRODUCTION_INTEGRITY_2026-12-13.sha256`.

| Model | L1-B (assignment-rule targets) | L1-C (reaction rates) | L1-D (right-hand sides) |
|---|---|---|---|
| BIOMD 393 | FAIL | FAIL | FAIL |
| BIOMD 584 | FAIL | PASS | PASS |
| BIOMD 608 | FAIL | PASS | PASS |

For BIOMD 584 and 608, every L1-C and L1-D comparison was formed and agreed under the value scale at all 12 tested configurations.

## Clarified reading

- **BIOMD 393.** The statement holds: TORUS's rates and right-hand sides disagree with both reference simulators, and the simulators agree with each other.
- **BIOMD 584 and 608.** The records do not support the statement. TORUS's values for assignment-rule targets disagree with both simulators. Its reaction rates and right-hand sides agree with both at every tested configuration, and the right-hand sides define the ODE that the census analyses.
- **What remains open.** It is not established whether the rule-target disagreement affects any census quantity of these two models. That question is left open. Agreement at 12 configurations is not a proof that the two systems are equal.

## What is unchanged

- All three models stay in summary row 4 (confirmed semantic discrepancy). Its definition, "a Layer 1 block FAIL with the two references agreeing, or a manifest row INCONSISTENT", is met by L1-B for 584 and 608.
- All three stay in the census of record, reported as frozen.
- The D10 packet, its manifest and every classification are unchanged.

The manuscript (D15 and D16 revisions, Section 6.5) already states the clarified reading.
