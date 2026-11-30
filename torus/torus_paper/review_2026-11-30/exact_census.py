#!/usr/bin/env python3
"""TORUS exact-arithmetic census, v0.1. Specification: EXACT_CENSUS_SPEC_v0.1.md (same folder).

Recomputes, over Q, the twelve algebraic integers of the v4.3 census for every model with status "ok", under two
model interpretations (declared decimals as exact rationals; the v4.3 engine's own parsing), and compares them with
the v4.3 results. Read-only for every existing file; writes only the output files named on the command line.

usage:
  python3 exact_census.py --repo REPO --out OUT.jsonl [--only F1,F2,...] [--resume] [--max-seconds S]
  python3 exact_census.py --repo REPO --summarize OUT.jsonl
"""
import argparse, hashlib, importlib.util, json, math, multiprocessing as mp, os, re, sys, time
from fractions import Fraction
import xml.etree.ElementTree as ET

import flint
import sympy as sp

ENGINE_SHA = "f50f50498d4c3fc65f45007380c59e56c5b348d5e5203077a9d360c26497ad35"
RESULTS = "lie/runs/ebi_user_full_v43/torus_results.jsonl"
RESULTS_SHA_PREFIX = "2069cf2e9ed43e40"
CACHE = "biomodels_cache_ebi_full"
FIELDS = ("dim_g", "param_acting_dim", "rank_abs_conc", "rank_conc_and_flux",
          "param_dim_after_all_abs_conc", "param_dim_after_all_conc_and_flux")
MODES = ("dynamic", "steady")
LIM = 2 ** 63 - 1
TIMEOUT = 900


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load_engine(repo):
    path = os.path.join(repo, "biomodels_torus.py")
    if not sha_file(path) == ENGINE_SHA:
        sys.exit("engine hash mismatch: " + path)
    spec = importlib.util.spec_from_file_location("torus_engine_v43", path)
    E = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(E)
    return E


# ------------------------------------------------------------------ declared interpretation: exact literals
CN = re.compile(rb"<cn(\s[^>]*)?>(.*?)</cn>", re.S)
TYPE = re.compile(rb'\s*type\s*=\s*"([^"]*)"')
SEP = re.compile(rb"<sep\s*/>")


def literal_value(kind, body):
    try:
        if kind == "real":
            return Fraction(body.decode("ascii").strip())
        if kind == "e-notation":
            parts = SEP.split(body)
            if not len(parts) == 2:
                return None
            return Fraction(parts[0].decode("ascii").strip()) * Fraction(10) ** int(parts[1].decode("ascii").strip())
    except (ValueError, UnicodeDecodeError):
        return None
    return None


def rewrite_literals(raw):
    """Every real or e-notation <cn> becomes <cn type="rational"> p <sep/> q </cn> with the exact value of its text."""
    st = dict(rewritten=0, kept_overflow=0, kept_unparsed=0, kept_other_type=0)

    def sub(m):
        attrs, body = m.group(1) or b"", m.group(2)
        t = TYPE.search(attrs)
        kind = t.group(1).decode("ascii").strip() if t else "real"
        if kind in ("integer", "rational"):
            return m.group(0)
        if kind not in ("real", "e-notation"):
            st["kept_other_type"] += 1
            return m.group(0)
        v = literal_value(kind, body)
        if v is None:
            st["kept_unparsed"] += 1
            return m.group(0)
        if abs(v.numerator) > LIM or v.denominator > LIM:
            st["kept_overflow"] += 1
            return m.group(0)
        st["rewritten"] += 1
        other = TYPE.sub(b"", attrs)
        return b"<cn" + other + b' type="rational"> ' + str(v.numerator).encode() + b" <sep/> " + \
               str(v.denominator).encode() + b" </cn>"

    return CN.sub(sub, raw), st


def xml_parameter_values(path):
    """Declared value strings of global and kinetic-law parameters, keyed as the engine keys them, and the set of
    symbols targeted by initial assignments."""
    loc = lambda t: t.rsplit("}", 1)[-1]
    root = ET.parse(path).getroot()
    model = next(e for e in root if loc(e.tag) == "model")
    vals, ia = {}, set()
    for ch in model:
        tag = loc(ch.tag)
        if tag == "listOfParameters":
            for p in ch:
                if loc(p.tag) == "parameter" and "value" in p.attrib and "id" in p.attrib:
                    vals[p.attrib["id"]] = p.attrib["value"]
        elif tag == "listOfInitialAssignments":
            for a in ch:
                if "symbol" in a.attrib:
                    ia.add(a.attrib["symbol"])
        elif tag == "listOfReactions":
            for r in ch:
                rid = r.attrib.get("id")
                for kl in r:
                    if not loc(kl.tag) == "kineticLaw":
                        continue
                    for lst in kl:
                        if loc(lst.tag) in ("listOfParameters", "listOfLocalParameters"):
                            for p in lst:
                                if loc(p.tag) in ("parameter", "localParameter") and "value" in p.attrib:
                                    vals[f"{rid}::{p.attrib['id']}"] = p.attrib["value"]
    return vals, ia


# ------------------------------------------------------------------ exact constraint system (mirrors algebra())
def exact_system(E, md, mode):
    used = sorted(md['used'], key=lambda s: int(str(s)[1:]))
    states = [md['sym'][s] for s in md['dyn']]
    unk_syms = [s for s in used if not md['kinds'][md['names'][s]] == "compartment"]
    unk_syms += [x for x in states if x not in unk_syms]
    wv = {s: sp.Symbol(f"w_{s}") for s in unk_syms}
    W = dict(wv); W[E.TIME] = sp.Integer(0)
    for s in used:
        if s not in W:
            W[s] = sp.Integer(0)
    cons, rw = [], []
    for r in md['rxns']:
        rw.append(sp.expand(E.weight(r['expr'], W, cons)))
    touched = [sid for sid in md['dyn'] if any(abs(r['stoich'].get(sid, 0)) > 0 for r in md['rxns'])]
    svars = {sid: sp.Symbol(f"s_{i}") for i, sid in enumerate(touched)} if mode == "steady" else {}
    for r, c_r in zip(md['rxns'], rw):
        for sid, n in r['stoich'].items():
            if sid in md['dyn'] and not n == 0:
                lhs = wv[md['sym'][sid]] if mode == "dynamic" else svars[sid]
                cons.append(sp.expand(lhs - c_r))
    unknowns = [wv[s] for s in unk_syms] + list(svars.values())
    idx = {u: i for i, u in enumerate(unknowns)}
    cons = [c for c in cons if not c == 0]
    nonrational = []

    def row(expr, strict):
        d = {}
        for term, coef in sp.expand(expr).as_coefficients_dict().items():
            if term in idx:
                if not coef.is_Rational:
                    nonrational.append(str(coef)); continue
                d[idx[term]] = d.get(idx[term], Fraction(0)) + Fraction(int(coef.p), int(coef.q))
            elif strict and (not term == 1 or not coef == 0):
                raise E.Unsupported("non-linear weight constraint")
        return {k: v for k, v in d.items() if not v == 0}

    A = [row(c, True) for c in cons]
    Lc = [row(wv[md['sym'][sid]], False) for sid in md['dyn']]
    Lf = [row(c, False) for c in rw]
    prow = [idx[wv[s]] for s in unk_syms if md['kinds'][md['names'][s]] in ("parameter", "local", "boundary")]
    names = [md['names'][s] for s in unk_syms] + [f"s:{sid}" for sid in svars]
    return dict(A=A, Lc=Lc, Lf=Lf, prow=prow, N=len(unknowns), names=names, nonrational=nonrational,
                n_constraints=len(cons))


def int_row(d):
    l = 1
    for v in d.values():
        l = math.lcm(l, v.denominator)
    r = {k: int(v * l) for k, v in d.items()}
    g = 0
    for v in r.values():
        g = math.gcd(g, v)
    r = {k: v // g for k, v in r.items()}
    if r[min(r)] < 0:
        r = {k: -v for k, v in r.items()}
    return tuple(sorted(r.items()))


def qrank(rows):
    """Exact rank over Q of a list of dense rows with Fraction or int entries."""
    M = []
    for r in rows:
        if not any(r):
            continue
        l = 1
        for v in r:
            if v:
                l = math.lcm(l, Fraction(v).denominator)
        M.append([int(Fraction(v) * l) for v in r])
    return flint.fmpz_mat(M).rank() if M else 0


def exact_counts(sysm):
    N = sysm['N']
    uniq = sorted({int_row(d) for d in sysm['A'] if d})
    if uniq:
        M = flint.fmpz_mat([[0] * N for _ in uniq])
        for i, r in enumerate(uniq):
            for k, v in r:
                M[i, k] = v
        X, nul = M.nullspace()
        K = [[int(X[i, j]) for j in range(nul)] for i in range(N)]
    else:
        nul = N
        K = [[1 if i == j else 0 for j in range(N)] for i in range(N)]
    dimg = nul
    proj = lambda d: [sum(v * K[k][j] for k, v in d.items()) for j in range(dimg)]
    LcK = [proj(d) for d in sysm['Lc']]
    LfK = [proj(d) for d in sysm['Lf']]
    PK = [K[k] for k in sysm['prow']]
    if dimg == 0:
        res = {f: 0 for f in FIELDS}
    else:
        rc, rb = qrank(LcK), qrank(LcK + LfK)
        res = dict(dim_g=dimg, param_acting_dim=qrank(PK), rank_abs_conc=rc, rank_conc_and_flux=rb,
                   param_dim_after_all_abs_conc=qrank(LcK + PK) - rc,
                   param_dim_after_all_conc_and_flux=qrank(LcK + LfK + PK) - rb)
    res.update(N=N, n_constraints=sysm['n_constraints'], n_unique_rows=len(uniq), rank_A=N - nul)
    return res


def canon(sysm):
    nm = sysm['names']
    f = lambda d: tuple(sorted((nm[k], str(v)) for k, v in d.items()))
    return dict(names=tuple(nm), A=tuple(f(d) for d in sysm['A']), Lf=tuple(f(d) for d in sysm['Lf']),
                prow=tuple(nm[k] for k in sysm['prow']))


def float_diag(md):
    n_float = sum(len(r['expr'].atoms(sp.Float)) for r in md['rxns'])
    n_float_exp = sum(1 for r in md['rxns'] for p in r['expr'].atoms(sp.Pow)
                      if not p.base.is_number and p.exp.is_number and p.exp.has(sp.Float))
    return dict(n_float_atoms=n_float, n_float_exponents=n_float_exp)


# ------------------------------------------------------------------ one model
def run_model(E, repo, fname, v43, tmpdir):
    path = os.path.join(repo, CACHE, fname)
    out = dict(file=fname, sha256=sha_file(path))
    out['sha256_matches_v43'] = (out['sha256'] == v43.get('sha256'))
    t0 = time.time()
    # engine interpretation
    md_e = E.load(path); E.fix_exponents(md_e)
    # declared interpretation
    raw = open(path, "rb").read()
    new, st = rewrite_literals(raw)
    tmp = os.path.join(tmpdir, f"{os.getpid()}_{fname}")
    with open(tmp, "wb") as f:
        f.write(new)
    try:
        md_d = E.load(tmp)
    finally:
        os.remove(tmp)
    vals, ia = xml_parameter_values(path)
    overridden = 0
    for key, s in vals.items():
        if key in ia or key not in md_d['values']:
            continue
        try:
            q = Fraction(s.strip())
        except ValueError:
            continue
        md_d['values'][key] = sp.Rational(q.numerator, q.denominator); overridden += 1
    E.fix_exponents(md_d)
    exps = md_d['fixed_exponent_params']
    exp_diff, exp_not_exact = [], []
    for k in exps:
        if k in ia or k not in vals:
            exp_not_exact.append(k); continue
        ve = sp.nsimplify(md_e['values'][k], rational=True)
        vd = md_d['values'][k]
        if not sp.Rational(ve) == vd or abs(vd) >= 1e6:
            exp_diff.append([k, vals[k], str(ve)])
    out['declared'] = dict(literals=st, n_values_overridden=overridden, fixed_exponent_params=len(exps),
                           exponent_values_differing=exp_diff, exponent_values_not_exact=exp_not_exact,
                           **float_diag(md_d))
    out['engine_interp'] = dict(fixed_exponent_params=len(md_e['fixed_exponent_params']), **float_diag(md_e))
    out['same_reactions'] = [r['id'] for r in md_e['rxns']] == [r['id'] for r in md_d['rxns']]
    for mode in MODES:
        se, sd = exact_system(E, md_e, mode), exact_system(E, md_d, mode)
        ce, cd = exact_counts(se), exact_counts(sd)
        rec = dict(engine_interp=ce, declared=cd, system_equal=(canon(se) == canon(sd)),
                   nonrational_engine=se['nonrational'][:5], nonrational_declared=sd['nonrational'][:5])
        old = v43[mode]
        rec['v43'] = {f: old[f] for f in FIELDS}
        rec['v43_n_constraints'] = old.get('n_constraints')
        rec['v43_gap'] = old.get('gap')
        rec['agree_engine_v43'] = {f: ce[f] == old[f] for f in FIELDS}
        rec['agree_declared_v43'] = {f: cd[f] == old[f] for f in FIELDS}
        rec['agree_declared_engine'] = {f: cd[f] == ce[f] for f in FIELDS}
        rec['n_constraints_match'] = (ce['n_constraints'] == old.get('n_constraints'))
        if se['nonrational'] or sd['nonrational']:
            rec['status'] = "nonrational"
        out[mode] = rec
    out['seconds'] = round(time.time() - t0, 2)
    out['status'] = "ok"
    return out


def _child(repo, fname, v43, tmpdir, q):
    try:
        E = load_engine(repo)
        r = run_model(E, repo, fname, v43, tmpdir)
    except Exception as e:
        r = dict(file=fname, status="error", reason=f"{type(e).__name__}: {e}"[:300])
    q.put(json.dumps(r, default=str))


def run(args):
    repo = args.repo
    rp = os.path.join(repo, RESULTS)
    if not sha_file(rp).startswith(RESULTS_SHA_PREFIX):
        sys.exit("results hash mismatch: " + rp)
    load_engine(repo)
    v43 = {}
    for line in open(rp, encoding="utf-8"):
        r = json.loads(line)
        if r.get('status') == "ok":
            v43[r['file']] = r
    files = list(v43)
    if args.only:
        want = args.only.split(",")
        files = [f for f in files if f in want]
        missing = [f for f in want if f not in v43]
        if missing:
            sys.exit("not in the v4.3 ok set: " + ",".join(missing))
    done = set()
    if args.resume and os.path.exists(args.out):
        done = {json.loads(l)['file'] for l in open(args.out, encoding="utf-8") if l.strip()}
    os.makedirs(args.tmp, exist_ok=True)
    ctx = mp.get_context("fork")
    t_start = time.time()
    n = 0
    with open(args.out, "a", encoding="utf-8") as fo:
        for fname in files:
            if fname in done:
                continue
            if args.max_seconds and time.time() - t_start > args.max_seconds:
                break
            q = ctx.Queue()
            p = ctx.Process(target=_child, args=(repo, fname, v43[fname], args.tmp, q))
            t0 = time.time(); p.start()
            line = None
            while time.time() - t0 < TIMEOUT:
                try:
                    line = q.get(timeout=1); break
                except Exception:
                    if not p.is_alive():
                        try:
                            line = q.get(timeout=2)
                        except Exception:
                            line = json.dumps(dict(file=fname, status="error", reason=f"process exit {p.exitcode}"))
                        break
            if line is None:
                line = json.dumps(dict(file=fname, status="timeout", seconds=TIMEOUT))
            p.join(5)
            if p.is_alive():
                p.kill(); p.join()
            fo.write(line + "\n"); fo.flush()
            n += 1
            r = json.loads(line)
            print(f"{fname} {r['status']} {r.get('seconds', round(time.time() - t0, 2))}s", flush=True)
    left = len([f for f in files if f not in done]) - n
    print(f"processed {n}, remaining {left}", flush=True)


def summarize(args):
    R = [json.loads(l) for l in open(args.summarize, encoding="utf-8") if l.strip()]
    L = []
    P = lambda s="": L.append(s)
    ok = [r for r in R if r['status'] == "ok"]
    P(f"records {len(R)}; ok {len(ok)}; " + ", ".join(f"{s} {sum(1 for r in R if r['status'] == s)}"
                                                   for s in sorted({r['status'] for r in R}) if not s == "ok"))
    for r in R:
        if not r['status'] == "ok":
            P(f"  {r['file']}: {r['status']} {r.get('reason', '')}")
    P(f"SBML sha256 equal to v4.3 record: {sum(1 for r in ok if r['sha256_matches_v43'])} of {len(ok)}")
    P(f"same active reactions in both interpretations: {sum(1 for r in ok if r['same_reactions'])} of {len(ok)}")
    lit = {k: sum(r['declared']['literals'][k] for r in ok) for k in ok[0]['declared']['literals']} if ok else {}
    P(f"decimal literals: {lit}")
    P(f"declared path: models with Float atoms left {sum(1 for r in ok if r['declared']['n_float_atoms'])}, "
      f"with Float exponents left {sum(1 for r in ok if r['declared']['n_float_exponents'])}")
    P(f"engine path: models with Float exponents {sum(1 for r in ok if r['engine_interp']['n_float_exponents'])}")
    P(f"fixed exponent parameters: {sum(r['declared']['fixed_exponent_params'] for r in ok)}; "
      f"values differing {sum(len(r['declared']['exponent_values_differing']) for r in ok)}; "
      f"not exactly recoverable {sum(len(r['declared']['exponent_values_not_exact']) for r in ok)}")
    for r in ok:
        for x in r['declared']['exponent_values_differing']:
            P(f"  exponent differs: {r['file']} {x}")
        for x in r['declared']['exponent_values_not_exact']:
            P(f"  exponent not exact: {r['file']} {x}")
    for mode in MODES:
        P(); P(f"== {mode} regime")
        P(f"constraint systems identical (declared vs engine interpretation): "
          f"{sum(1 for r in ok if r[mode]['system_equal'])} of {len(ok)}")
        P(f"n_constraints equal to v4.3: {sum(1 for r in ok if r[mode]['n_constraints_match'])} of {len(ok)}")
        P(f"nonrational coefficients: {sum(1 for r in ok if r[mode].get('status') == 'nonrational')}")
        for key, lab in (("agree_engine_v43", "exact (engine interpretation) = v4.3"),
                         ("agree_declared_v43", "exact (declared) = v4.3"),
                         ("agree_declared_engine", "declared = engine interpretation")):
            P(f"{lab}:")
            for f in FIELDS:
                P(f"  {f:<36} {sum(1 for r in ok if r[mode][key][f])} of {len(ok)}")
        for r in ok:
            rec = r[mode]
            bad = [f for f in FIELDS if not rec['agree_declared_v43'][f] or not rec['agree_engine_v43'][f]]
            if bad or not rec['system_equal']:
                P(f"  {r['file']}: system_equal={rec['system_equal']} gap={rec['v43_gap']}")
                for f in bad:
                    P(f"     {f}: v4.3 {rec['v43'][f]}, exact engine {rec['engine_interp'][f]}, "
                      f"exact declared {rec['declared'][f]}")
    secs = sorted(r['seconds'] for r in ok)
    if secs:
        P(); P(f"seconds per model: median {secs[len(secs) // 2]}, max {secs[-1]}, total {round(sum(secs), 1)}")
    text = "\n".join(L) + "\n"
    print(text, end="")
    if args.summary_out:
        open(args.summary_out, "w", encoding="utf-8").write(text)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--out")
    ap.add_argument("--only")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--max-seconds", type=float, default=0)
    ap.add_argument("--tmp", default=os.path.join(os.path.expanduser("~"), "tmp_exact"))
    ap.add_argument("--summarize")
    ap.add_argument("--summary-out")
    a = ap.parse_args()
    if a.summarize:
        summarize(a)
    elif a.out:
        run(a)
    else:
        ap.error("--out or --summarize required")
