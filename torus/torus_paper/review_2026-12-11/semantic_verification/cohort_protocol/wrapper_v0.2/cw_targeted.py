"""TORUS cohort wrapper v0.2 — comparison of endpoint outputs with the frozen branch expectations v1.

Pure comparison code: it computes nothing about a model. Subspaces are compared independently of the basis; lists that
the expectations declare unordered are compared sorted; every other value is compared exactly."""
import sympy as sp

LISTS = ("retained", "lost", "unresolved", "certificates")


def _rk(M):
    return 0 if M.shape[1] == 0 else M.rank()


def vecs(basis, names):
    return sp.Matrix([[sp.Rational(str(b.get(n, 0))) for b in basis] for n in names]) if basis else sp.zeros(len(names), 0)


def same_space(A, B):
    ra, rb = _rk(A), _rk(B)
    return ra == rb and (ra == 0 or sp.Matrix.hstack(A, B).rank() == ra)


def in_space(v, B):
    return _rk(B) > 0 and sp.Matrix.hstack(B, v).rank() == _rk(B) and any(not x == 0 for x in v)


def same_number(a, b):
    try:
        return sp.simplify(sp.sympify(str(a)) - sp.sympify(str(b))) == 0
    except Exception:
        return False


def compare_block(name, case, level, key, want, got, tags=True):
    rows = []

    def add(field, w, g, ok):
        rows.append(dict(model=name, branch=case["branch"], level=level, contract=key, field=field, expected=w, actual=g, ok=bool(ok)))
    add("status", want["status"], got.get("status"), want["status"] == got.get("status"))
    if tags:
        have = got.get("branches") or []
        for b in want["branches_required"]:
            add(f"branch reached: {b}", "present", "present" if b in have else "absent", b in have)
        for b in want["branches_forbidden"]:
            add(f"branch not reached: {b}", "absent", "present" if b in have else "absent", b not in have)
    if "absent" in want:
        add("reason", want["reason"], got.get("reason"), want["reason"] == got.get("reason"))
        for k in want["absent"]:
            add(f"absent: {k}", "absent", "present" if k in got else "absent", k not in got)
        if tags:
            add("interval_defined", False, got.get("interval_defined"), got.get("interval_defined") is False)
        return rows
    gp = got["coordinates"]["parameters"]
    names = sorted(set(gp) | set(got["coordinates"]["states"]) | set(case["parameters"]) | {k for b in case["g"] for k in b})
    add("coordinates.parameters", sorted(case["parameters"]), sorted(gp), sorted(case["parameters"]) == sorted(gp))
    add("g", case["g"], got["g"], same_space(vecs(case["g"], names), vecs(got["g"], names)))
    if "reason_contains" in want:
        add("reason contains", want["reason_contains"], got.get("reason"), all(s in (got.get("reason") or "") for s in want["reason_contains"]))
    else:
        add("reason", want["reason"], got.get("reason"), want["reason"] == got.get("reason"))
    add("joint_domain", want["joint_domain"], got.get("joint_domain"), want["joint_domain"] == got.get("joint_domain"))
    add("in_scope", want["in_scope"], sorted(got.get("in_scope", [])), want["in_scope"] == sorted(got.get("in_scope", [])))
    for f in ("U", "L"):
        add(f, want[f], got.get(f), f in got and same_space(vecs(want[f], names), vecs(got[f], names)))
    for f in ("cap", "closure", "dim_h"):
        add(f, want[f], got.get(f), f in got and want[f] == got[f] and type(want[f]) is type(got[f]))
    if want["witness"] is None:
        add("witness", None, got.get("witness"), got.get("witness") is None)
    else:
        gw, rec = got.get("witness"), got.get("witness_record") or {}
        ok = bool(gw) and in_space(vecs([gw], names), vecs(want["witness"]["in_span"], names)) and rec.get("member_of_subspace") is True
        add("witness in span, member of U", want["witness"], gw, ok)
    add("movement", want["movement"], got.get("movement"), want["movement"] == got.get("movement"))
    for rname, wr in want["regimes"].items():
        gr = got.get("regimes", {}).get(rname, {})
        for f, w in wr.items():
            g = sorted(gr[f]) if (f in LISTS and f in gr) else gr.get(f)
            add(f"{rname}.{f}", w, g, f in gr and w == g and type(w) is type(g))
    if tags and "cap_trace_O_abs" in case:
        g = got.get("regimes", {}).get("O-abs", {}).get("cap_trace")
        add("O-abs.cap_trace", case["cap_trace_O_abs"], g, case["cap_trace_O_abs"] == g)
    return rows


def compare_verification(name, case, level, key, spec, got):
    rows, e = [], spec["expect"]

    def add(field, w, g, ok):
        rows.append(dict(model=name, branch=case["branch"], level=level, contract=key, field=f"verification [{spec['name']}]: {field}",
                         expected=w, actual=g, ok=bool(ok)))
    ver, rec = got.get("witness_verification") or {}, got.get("witness_record") or {}
    ab = got.get("regimes", {}).get("O-abs", {})
    add("supplied witness path reached", "present", "present" if "witness:supplied" in (got.get("branches") or []) else "absent",
        "witness:supplied" in (got.get("branches") or []))
    add("verified", e["verified"], ver.get("verified"), e["verified"] is ver.get("verified"))
    add("point is the admissible point", True, ver.get("point_is_the_admissible_point"), ver.get("point_is_the_admissible_point") is True)
    if e["verified"]:
        for f in ("member_of_U", "member_of_restricted_upper"):
            add(f, e[f], ver.get(f), e[f] is ver.get(f))
        add("violated_relation_target", e["violated_relation_target"], rec.get("violated_relation_target"), e["violated_relation_target"] == rec.get("violated_relation_target"))
        add("scaled_target_value", e["scaled_target_value"], rec.get("scaled_target_value"), same_number(e["scaled_target_value"], rec.get("scaled_target_value")))
        req = (rec.get("value_the_relation_requires_at_the_image") or {}).get(e["violated_relation_target"])
        add("value_the_relation_requires", e["value_the_relation_requires"], req, same_number(e["value_the_relation_requires"], req))
        add("closure", e["closure"], got.get("closure"), e["closure"] is got.get("closure"))
        add("O-abs cap branch", e["O_abs_cap_branch"], (ab.get("cap_trace") or {}).get("branch"), e["O_abs_cap_branch"] == (ab.get("cap_trace") or {}).get("branch"))
    else:
        add("no witness is used", None, got.get("witness"), got.get("witness") is None)
    add("cap", e["cap"], got.get("cap"), "cap" in got and e["cap"] == got["cap"] and type(e["cap"]) is type(got["cap"]))
    add("dim_h", e["dim_h"], got.get("dim_h"), e["dim_h"] == got.get("dim_h"))
    add("O-abs.cap", e["O_abs_cap"], ab.get("cap"), "cap" in ab and e["O_abs_cap"] == ab["cap"] and type(e["O_abs_cap"]) is type(ab["cap"]))
    add("O-abs.dim_h", e["O_abs_dim_h"], ab.get("dim_h"), e["O_abs_dim_h"] == ab.get("dim_h"))
    return rows
