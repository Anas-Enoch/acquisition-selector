# TORUS — cohort semantic audit: protocol draft v0.2, amendment A2 (final pre-freeze amendment)

12 December 2026, in answer to the final pre-freeze review of 03:17 UTC. Append-only: draft v0.2 (`bdb18bd4…`) and
amendment A1 (`eaf18f21…`) are unchanged. Where they differ from this text, A2 governs. No wrapper code exists. No
engine, reference simulator, harness or Julia was run. No git commit.

## 1. Change ledger

| # | Passage | Change | Directive |
| --- | --- | --- | --- |
| 1 | A1 §3.2, v0.2 §6.4: rational graph conditions in `U` | Imposed as necessary only when the joint domain is established (section 2). Otherwise `U = g` | §2 |
| 2 | A1 §3.3: movement certified | Requires the joint domain to be established | §2 |
| 3 | A1 §3.2: "Constants are dropped" | Only nonzero constants are dropped. A zero restriction means an empty domain and is detected first | §3 |
| 4 | A1 §3.2: unread nodes | All transitive dependencies are included; otherwise unresolved with `L = 0` | §3 |
| 5 | A1 §4: BIOMD 12 | A construction that succeeds today says nothing about the stage of the historical error | §3 |
| 6 | A1 §7: engine v4.3 | Expected FAIL verdicts are reported as matches, apart from acceptance failures | §3 |
| 7 | v0.2 §3.3 | Restated: an E3 fingerprint does not authenticate coordinate names | §3 |
| 8 | A1 §3.5 | Pointwise movement and generic movement certification are separate statements | §3 |
| 9 | A1 §4 | Dynamic-only scope of the new quantities approved; steady-state outputs of the frozen harness kept as they are | §1 |
| 10 | A1 §7 | Expectations v2: v1 unchanged, one field and the control case NC13 added | §2 |
| 11 | A1 §6 | Erratum for the v4.4 entry of `TORUS_SPEC.md` written beside the frozen file | §1 |
| 12 | v0.2 §12 | Freeze performed in the order given (section 6) | §4 |

## 2. Safeguard for mixed constraints

**What was wrong.** A1 and v0.2 took the graph condition (G) of every explicit rational assignment as necessary for
compatibility. The proof of S2 uses a polynomial identity on a non-empty open set of the free coordinates. Another
assignment can shrink the admissible set to a set with empty interior, and then the identity need not hold.

**Counterexample** (the reviewer's; verified). Free `p1`, `p2`; `p3 = 1 + sqrt(−(p1 − p2)²)`; `p4 = p1 − p2 + 1`.
Over the reals the square root is defined only for `p1 = p2`. The admissible set is `p1 = p2`, `p3 = p4 = 1`. The
direction `w = (1, 1, 0, 0)` maps it to itself. The monomials `p1`, `p2`, `1` of the second assignment would force
`w_1 = w_2 = 0`. So (G) of `p4` is not necessary here, and a `U` built with it would not contain `h`.

**Rule.** The joint domain of a model under a contract is **established** only if all of the following hold:
1. every assignment in scope is either explicit rational in the free coordinates, or its only non-rational function
   is `exp`;
2. the arguments of every `exp` are read for restrictions like any other subexpression;
3. no restriction polynomial contains an `exp` term;
4. no restriction polynomial is identically zero.

Then the admissible set of free coordinates is `Ω_F` minus a proper algebraic set, has non-empty interior, and (G)
of each explicit rational assignment is necessary [proved: the argument of S2 applies component by component on that
open set; `exp` is defined everywhere and removes nothing].

If the joint domain is **not established**:
- `U = g`. No rational graph condition is imposed as necessary. A cap from an exact witness still applies.
- `L` is unchanged: sufficient conditions stay sufficient.
- No movement is certified: every parameter that is not certified identically zero has movement "unresolved",
  including free coordinates, because the admissible set may force any of them to zero.
- The status is "unresolved", and "joint domain not established" is added to its reason.

No domain solver is written. Functions other than `exp` are not examined, however harmless they look. The
infinitesimal conditions stay parked.

**Effect on the expectations.** None of the 21 models of expectations v1 changes: in each the joint domain is
established. Case NC11 stays as derived, because `exp` restricts nothing. The control NC13 is added (expectations
v2).

## 3. Implementation clarifications

- **Zero restrictions.** Before any factorisation or division, each restriction polynomial is tested for being the
  zero polynomial after substitution of the known and fixed values. If one is, the domain is empty and the model is
  reported as "no admissible configuration". Only nonzero constants are dropped.
- **Unread nodes.** The unknowns "below" an unread node are all unknowns it depends on, directly or through
  assignment rules, function definitions and eliminated targets. If this set cannot be enumerated completely, no
  sufficient condition is claimed for that model: `L = 0`, status unresolved, reason "dependencies not enumerated".
- **BIOMD 12.** If the two files construct today, the report says "constructed in the present environment". It does
  not say where the historical error arose. If construction fails with the historical text, the report says "same
  error text at construction". In both cases the historical stage stays unknown.
- **Expected FAIL verdicts.** The acceptance report has two columns per block, the verdict and whether it is as
  expected. Acceptance passes only if every verdict is as expected. The FAIL of L1-G on the two FG14 files under
  engine v4.3 is an expected verdict.
- **E3.** A matching fingerprint shows the same integer matrix in the same coordinate order. The names of the
  coordinates are not in the hash; they rest on E1 and on the ordering code.
- **Movement in S6.** Two statements, never merged. *Pointwise:* at an admissible configuration `c`, a retained
  direction with `w_j ≠ 0` changes parameter `j` if `c_j ≠ 0`. *Generic:* the status "movement certified", which
  needs the joint domain to be established. The `certificates` lists of the report are the generic statement.

## 4. Decisions recorded

New endpoint quantities for the dynamic regime only. Steady-state outputs of the frozen harness are reported
without extension. The twelve analytical cases of v1 are accepted. A dated erratum for the BIOMD 633 wording is
authorised; the frozen file is not altered and the manuscript needs no change. R1 stays failed. Wrapper
implementation with its acceptance run, Julia extraction and cohort execution each need their own authorisation.

## 5. Erratum for `TORUS_SPEC.md`

Written as `lie/TORUS_SPEC_ERRATUM_2026-12-12.md`, beside `lie/TORUS_SPEC.md` (`6ba777ab…`, unchanged). It corrects
one sentence of the v4.4 entry: the guard fires on three files, BIOMD 225, 236 and 633, and three records were
replaced in the derived results. The copy `torus/lie/TORUS_SPEC.md` (`164c3a48…`) in the packaged folder carries the
same sentence and was not touched; packaging is held.

## 6. Freeze

Performed in this order, recorded in `COHORT_FREEZE_v1.0.txt`:

1. Source inventory and declared symbol maps, regenerated with `cohort_inventory_v0_3.py` at freeze time and
   compared byte for byte with the files reviewed.
2. Protocol draft v0.2, amendment A1 and this amendment. The protocol of record is these three texts read together.
3. Acceptance expectations v2, with v1 kept, the 26 case files and their manifests.

The freeze fixes the texts and inputs. It authorises nothing: no wrapper, no extraction, no run.

## 7. Limits that remain

- One author wrote the protocol, the expectations and (later) the wrapper. The reviewer re-derived 12 of the 22
  models; the other 10 are listed in the v2 supplement, section 4.
- The expectation for engine v4.3 on the two FG14 files is likely, not certain.
- The E3 procedure is specified and its qualification steps are fixed (A1 §8); it has not been coded.
- The safeguard can make `U = g` in models where a sharper bound is true. That costs resolution, not correctness.
