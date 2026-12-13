#!/usr/bin/env python3
"""TORUS exact census v0.2, part R3: the set B of stoichiometrically blocked reactions, recomputed from the SBML XML in
exact arithmetic and compared with `blocked_reactions` of the completed v4.5 records.

Implements EXACT_CENSUS_v0_2_R3_SPEC.md (SHA-256 b7f11f0717d8f6ac3ec47b81da58d7495e7ae8e97571aeeb2a9229125f269347).
Shares no code with the TORUS engine, the 11 December probe or census v0.1. Needs python-flint.

usage:
  exact_census_v0_2_r3.py toy   FIXTURE_DIR OUT.json
  exact_census_v0_2_r3.py run   RECORDS.jsonl SBML_DIR OUT_DIR
"""
import hashlib, json, platform, signal, sys, time
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from math import lcm
from xml.dom import minidom
import pyexpat
import flint

SPEC_SHA256 = "b7f11f0717d8f6ac3ec47b81da58d7495e7ae8e97571aeeb2a9229125f269347"
L2_PREFIX = "http://www.sbml.org/sbml/level2"
L3_CORE = ("http://www.sbml.org/sbml/level3/version1/core", "http://www.sbml.org/sbml/level3/version2/core")
TIME_LIMIT_S = 600
# Blocked sets recorded for the fixtures in tests_v4_5/test_ca1_v4_5.py (RECORDED, first entry of each tuple)
TOY_EXPECTED = {"TOY_A.xml": ["R1"], "TOY_B.xml": ["R3"], "TOY_C.xml": ["R3"], "TOY_D.xml": [], "TOY_E.xml": []}


class Unevaluable(Exception):
    def __init__(self, code, reason):
        super().__init__(f"{code}: {reason}")
        self.code, self.reason = code, reason


# ------------------------------------------------------------------ reading the XML (spec rules 1 to 5)
def _core(node):
    ns = node.namespaceURI or ""
    return ns.startswith(L2_PREFIX) or ns in L3_CORE


def _children(node, local):
    return [c for c in node.childNodes if c.nodeType == c.ELEMENT_NODE and c.localName == local and _core(c)]


def _attr(node, name):
    return node.getAttribute(name) if node.hasAttribute(name) else None


def _boolean(text, level, what):
    if text is None:
        if level == 2:
            return False
        raise Unevaluable("U4", f"{what} absent in Level 3")
    t = text.strip()
    if t in ("true", "1"):
        return True
    if t in ("false", "0"):
        return False
    raise Unevaluable("U4", f"{what} = {text!r} is not a boolean")


def _coefficient(sref, level, targets, where):
    if _children(sref, "stoichiometryMath"):
        raise Unevaluable("U3", f"{where}: stoichiometryMath")
    sid = _attr(sref, "id")
    if sid is not None and sid in targets:
        raise Unevaluable("U3", f"{where}: species reference id {sid!r} is the target of {targets[sid]}")
    text = _attr(sref, "stoichiometry")
    if text is None:
        if level == 2:
            return Fraction(1)
        raise Unevaluable("U3", f"{where}: stoichiometry absent in Level 3")
    try:
        d = Decimal(text.strip())
    except InvalidOperation:
        raise Unevaluable("U3", f"{where}: stoichiometry {text!r} is not a decimal")
    if not d.is_finite():
        raise Unevaluable("U3", f"{where}: stoichiometry {text!r} is not finite")
    return Fraction(d)


def read_model(data):
    """Returns (species in document order: list of (id, free)), (reactions in document order: list of (id, net))."""
    try:
        doc = minidom.parseString(data)
    except Exception as e:
        raise Unevaluable("U2", f"XML not parseable: {type(e).__name__}")
    root = doc.documentElement
    if root.localName != "sbml" or not _core(root):
        raise Unevaluable("U2", "root is not an SBML core sbml element")
    try:
        level = int((_attr(root, "level") or "").strip())
    except ValueError:
        raise Unevaluable("U2", "level attribute missing or not an integer")
    if level not in (2, 3):
        raise Unevaluable("U2", f"level {level}")
    models = _children(root, "model")
    if len(models) != 1:
        raise Unevaluable("U2", f"{len(models)} model elements")
    model = models[0]

    targets = {}
    for lst in _children(model, "listOfInitialAssignments"):
        for ia in _children(lst, "initialAssignment"):
            if _attr(ia, "symbol") is not None:
                targets[_attr(ia, "symbol")] = "an initial assignment"
    for lst in _children(model, "listOfRules"):
        for ru in (c for c in lst.childNodes if c.nodeType == c.ELEMENT_NODE and _core(c)):
            if _attr(ru, "variable") is not None:
                targets.setdefault(_attr(ru, "variable"), f"a rule ({ru.localName})")

    species, seen = [], set()
    for lst in _children(model, "listOfSpecies"):
        for s in _children(lst, "species"):
            sid = _attr(s, "id")
            if sid is None or sid in seen:
                raise Unevaluable("U2", f"species without id or repeated id {sid!r}")
            seen.add(sid)
            boundary = _boolean(_attr(s, "boundaryCondition"), level, f"species {sid} boundaryCondition")
            constant = _boolean(_attr(s, "constant"), level, f"species {sid} constant")
            species.append((sid, not boundary and not constant))

    reactions, rseen = [], set()
    for lst in _children(model, "listOfReactions"):
        for rx in _children(lst, "reaction"):
            rid = _attr(rx, "id")
            if rid is None or rid in rseen:
                raise Unevaluable("U2", f"reaction without id or repeated id {rid!r}")
            rseen.add(rid)
            net = {}
            for listname, sign in (("listOfReactants", -1), ("listOfProducts", 1)):
                for part in _children(rx, listname):
                    for sref in _children(part, "speciesReference"):
                        sp = _attr(sref, "species")
                        if sp is None or sp not in seen:
                            raise Unevaluable("U2", f"reaction {rid}: species reference to undeclared species {sp!r}")
                        c = _coefficient(sref, level, targets, f"reaction {rid}, species {sp}")
                        net[sp] = net.get(sp, Fraction(0)) + sign * c
            reactions.append((rid, net))
    return level, species, reactions


# ------------------------------------------------------------------ N and B (spec rules 6 to 8)
def blocked_set(species, reactions):
    free = {sid for sid, f in species if f}
    cols = [(rid, net) for rid, net in reactions if any(c != 0 and sp in free for sp, c in net.items())]
    rows = [sid for sid, f in species if f and any(net.get(sid, 0) != 0 for _r, net in cols)]
    info = dict(rows=len(rows), cols=len(cols))
    if not cols:
        return [], dict(info, rank=0)
    ints = []
    for sid in rows:
        vals = [net.get(sid, Fraction(0)) for _r, net in cols]
        m = lcm(*(v.denominator for v in vals))
        ints.append([int(v * m) for v in vals])
    nr, nc = len(rows), len(cols)
    N = flint.fmpz_mat(nr, nc, [x for row in ints for x in row])
    rank = N.rank()
    # method 1: rank(N without column j) = rank(N) - 1
    b1 = []
    for j in range(nc):
        if nc == 1:
            rj = 0
        else:
            rj = flint.fmpz_mat(nr, nc - 1, [x for row in ints for k, x in enumerate(row) if k != j]).rank()
        if rj == rank - 1:
            b1.append(cols[j][0])
        elif rj != rank:
            raise Unevaluable("U5", f"rank after deleting column {cols[j][0]} is {rj}, rank of N is {rank}")
    # method 2: every vector of an integer basis of ker N vanishes at j
    X, nullity = N.nullspace()
    if nullity != nc - rank:
        raise Unevaluable("U5", f"nullity {nullity} but columns - rank = {nc - rank}")
    if nullity:
        K = flint.fmpz_mat(nc, nullity, [X[i, k] for i in range(nc) for k in range(nullity)])
        P = N * K
        if any(P[i, k] != 0 for i in range(nr) for k in range(nullity)):
            raise Unevaluable("U5", "nullspace basis does not satisfy N K = 0")
        b2 = [cols[j][0] for j in range(nc) if all(K[j, k] == 0 for k in range(nullity))]
    else:
        b2 = [rid for rid, _n in cols]
    if sorted(b1) != sorted(b2):
        raise Unevaluable("U5", f"internal methods disagree: rank deletion {sorted(b1)}, nullspace {sorted(b2)}")
    return sorted(b1), dict(info, rank=rank)


def _alarm(signum, frame):
    raise Unevaluable("U5", f"more than {TIME_LIMIT_S} s")


def census_bytes(data):
    level, species, reactions = read_model(data)
    b, info = blocked_set(species, reactions)
    return b, dict(info, level=level)


# ------------------------------------------------------------------ modes
def self_sha256():
    return hashlib.sha256(open(__file__, "rb").read()).hexdigest()


def environment():
    return dict(python=platform.python_version(), flint=flint.__version__, expat=pyexpat.EXPAT_VERSION,
                platform=platform.platform(), script_sha256=self_sha256(), spec_sha256=SPEC_SHA256)


def toy(fixture_dir, out):
    res, ok = {}, True
    for f, expected in TOY_EXPECTED.items():
        try:
            b, info = census_bytes(open(f"{fixture_dir}/{f}", "rb").read())
            res[f] = dict(census=b, expected=sorted(expected), equal=b == sorted(expected), **info)
        except Unevaluable as e:
            res[f] = dict(error=str(e), equal=False)
        ok &= res[f]["equal"]
    R = dict(mode="toy check (not part of R3)", all_equal=ok, fixtures=res, environment=environment())
    json.dump(R, open(out, "w"), indent=1)
    print(json.dumps(R, indent=1))


def run(records_path, sbml_dir, out_dir):
    signal.signal(signal.SIGALRM, _alarm)
    recs = [r for r in map(json.loads, open(records_path)) if r.get("status") == "ok"]
    rec_sha = hashlib.sha256(open(records_path, "rb").read()).hexdigest()
    lines, t_start = [], time.time()
    for rec in recs:
        f, t0 = rec["file"], time.time()
        row = dict(file=f, status=None, code=None, reason=None, census_blocked=None,
                   record_blocked=rec.get("blocked_reactions"), n_reactions_record=rec.get("n_reactions"))
        try:
            rb = rec.get("blocked_reactions")
            if not isinstance(rb, list) or not all(isinstance(x, str) for x in rb) or len(set(rb)) != len(rb):
                raise Unevaluable("U6", "record blocked_reactions missing, not a list of strings, or repeated id")
            try:
                data = open(f"{sbml_dir}/{f}", "rb").read()
            except OSError as e:
                raise Unevaluable("U1", f"file not readable: {type(e).__name__}")
            if hashlib.sha256(data).hexdigest() != rec.get("sha256"):
                raise Unevaluable("U1", "file SHA-256 differs from the record")
            signal.alarm(TIME_LIMIT_S)
            try:
                b, info = census_bytes(data)
            finally:
                signal.alarm(0)
            row.update(info, census_blocked=b)
            cs, es = set(b), set(rb)
            row["only_census"], row["only_engine"] = sorted(cs - es), sorted(es - cs)
            row["status"] = "match" if cs == es else "mismatch"
            row["columns_equal_n_reactions"] = info["cols"] == rec.get("n_reactions")
        except Unevaluable as e:
            row.update(status="unevaluable", code=e.code, reason=e.reason)
        except Exception as e:
            row.update(status="unevaluable", code="U5", reason=f"exception {type(e).__name__}: {e}"[:300])
        row["seconds"] = round(time.time() - t0, 3)
        lines.append(row)
        print(f"[{len(lines)}/{len(recs)}] {f} {row['status']}" + (f" {row['code']} {row['reason']}" if row["code"] else ""),
              flush=True)
    with open(f"{out_dir}/exact_census_v0_2_r3_results.jsonl", "w") as fh:
        for row in lines:
            fh.write(json.dumps(row) + "\n")
    st = {}
    for row in lines:
        st[row["status"]] = st.get(row["status"], 0) + 1
    mism = [r for r in lines if r["status"] == "mismatch"]
    unev = [r for r in lines if r["status"] == "unevaluable"]
    verdict = "PASSES" if (st.get("match", 0) == len(recs) == 625) else ("FAILS" if mism else "NOT ESTABLISHED")
    S = dict(check="CA-1 v1.0 R3", verdict=verdict, records=len(recs), counts=st,
             mismatches=[{k: r[k] for k in ("file", "only_census", "only_engine", "rows", "cols", "rank")} for r in mism],
             unevaluable=[{k: r[k] for k in ("file", "code", "reason")} for r in unev],
             models_with_blocked_census=sum(1 for r in lines if r.get("census_blocked")),
             blocked_reactions_census=sum(len(r["census_blocked"]) for r in lines if r.get("census_blocked")),
             secondary_columns_differ_from_n_reactions=[
                 dict(file=r["file"], cols=r["cols"], n_reactions_record=r["n_reactions_record"])
                 for r in lines if r["status"] in ("match", "mismatch") and not r["columns_equal_n_reactions"]],
             largest_N=max(((r["rows"], r["cols"], r["file"]) for r in lines if r.get("cols") is not None), default=None),
             max_seconds=max((r["seconds"], r["file"]) for r in lines), total_seconds=round(time.time() - t_start, 1),
             records_sha256=rec_sha, environment=environment())
    json.dump(S, open(f"{out_dir}/exact_census_v0_2_r3_summary.json", "w"), indent=1)
    print(json.dumps(S, indent=1))


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "toy":
        toy(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 5 and sys.argv[1] == "run":
        run(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        sys.exit(__doc__)
