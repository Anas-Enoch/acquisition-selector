#!/usr/bin/env python3
"""Builds biomodels_torus_v4_5.py from the verified v4.4 source by exact, single-occurrence replacements (CA-1 v1.0).
usage: build_v4_5.py V44_SOURCE OUT
Every anchor must occur exactly once in v4.4; otherwise the build stops. The v4.4 file is only read."""
import hashlib, sys

src_path, out_path = sys.argv[1:3]
s = open(src_path).read()
assert hashlib.sha256(s.encode()).hexdigest().startswith("21131e7bd5b1992c"), "not the v4.4 source"


def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:70])
    s = s.replace(old, new)


# ---------------------------------------------------------------- header, imports, constants
rep('biomodels_torus.py (v4.4) — scaling-torus symmetries and symmetry-breaking measurement selection on curated SBML models.',
    'biomodels_torus_v4_5.py (v4.5) — scaling-torus symmetries and symmetry-breaking measurement selection on curated SBML models.\n\n'
    'v4.5 implements corrective amendment CA-1 v1.0 (11 December 2026). Every v4.4 field keeps its v4.4 meaning. Added:\n'
    '  - a stoichiometry guard, the worker\'s first action on a file: exact net coefficients (attribute decimals of the\n'
    '    raw XML, summed as fractions) against the float sums of the v4.4 path, for every (reaction, species) pair; the\n'
    '    parent stores the result in torus_guard.jsonl before it lets the worker go on, and merges it into the final\n'
    '    record whatever the status (guard_status: completed / incomplete / not_completed);\n'
    '  - a 60 s preflight limit from launch to acknowledgement; the 240 s limit charges elapsed time from launch minus\n'
    '    the interval from the start of the comparison to the acknowledgement (time.monotonic_ns);\n'
    '  - steady regime: the set B of stoichiometrically blocked reactions, from the exact matrix, and the\n'
    '    concentration-plus-flux quantities on the pool without B, in new fields with the suffix _excl_blocked.\n'
    'Known incompleteness (CA-1, section 2, item 5): B does not contain every flux that vanishes at every steady state.')
rep('import argparse, hashlib, itertools, json, math, re, sys, time, urllib.parse, urllib.request\nfrom pathlib import Path\n',
    'import argparse, hashlib, itertools, json, math, os, re, sys, time, urllib.parse, urllib.request\n'
    'import xml.etree.ElementTree as ET\nfrom fractions import Fraction\nfrom pathlib import Path\n')
rep('CONTROL_MIN = 1e-3        # negative control must exceed this\n',
    'CONTROL_MIN = 1e-3        # negative control must exceed this\n'
    'VERSION = "4.5"\n'
    'PREFLIGHT_S = 60          # v4.5 (CA-1, item 1b): launch to acknowledgement\n'
    'TEST_HOOK = os.environ.get("TORUS_TEST_HOOK", "")   # tests only: hang_before_guard | stop_after_ack | withhold_ack\n')

# ---------------------------------------------------------------- guard and blocked reactions (new functions)
NEW = r'''# ---------------------------------------------------------------- v4.5 (CA-1): exact stoichiometry, guard, blocked reactions
def _lname(el):
    return el.tag.rsplit("}", 1)[-1]


def exact_references(path):
    """Raw XML, no libSBML: for every reaction, its species references with the stoichiometry attribute as written.
    Also the ids that an initial assignment or a rule targets."""
    root = ET.parse(str(path)).getroot()
    try:
        level = int(root.get("level", "0"))
    except ValueError:
        level = 0
    model = next((c for c in root if _lname(c) == "model"), None)
    reactions, targeted = [], {}
    if model is None:
        return level, reactions, targeted
    for lst in model:
        if _lname(lst) == "listOfInitialAssignments":
            for ia in lst:
                if ia.get("symbol"):
                    targeted[ia.get("symbol")] = "initial assignment"
    for lst in model:
        if _lname(lst) == "listOfRules":
            for ru in lst:
                if ru.get("variable"):
                    targeted.setdefault(ru.get("variable"), "rule")
    for lst in model:
        if _lname(lst) != "listOfReactions":
            continue
        for rx in lst:
            if _lname(rx) != "reaction":
                continue
            refs = []
            for sub in rx:
                sign = {"listOfReactants": -1, "listOfProducts": 1}.get(_lname(sub))
                if sign is None:
                    continue
                for sr in sub:
                    if _lname(sr) == "speciesReference" and sr.get("species") is not None:
                        refs.append(dict(species=sr.get("species"), sign=sign, text=sr.get("stoichiometry"), id=sr.get("id"),
                                         math=any(_lname(c) == "stoichiometryMath" for c in sr)))
            reactions.append((rx.get("id"), refs))
    return level, reactions, targeted


def _exact_coefficient(ref, level, targeted):
    """The attribute decimal as an exact fraction, or (None, reason) when the attribute is not the coefficient."""
    if ref["id"] is not None and ref["id"] in targeted:
        return None, targeted[ref["id"]]
    if ref["math"]:
        return None, "stoichiometryMath"
    if ref["text"] is None:
        return (Fraction(1), None) if level < 3 else (None, "unset")
    try:
        return Fraction(ref["text"].strip()), None
    except (ValueError, ZeroDivisionError):
        return None, "not a finite decimal"


def float_references(path):
    """libSBML's values as the v4.4 path reads them (same two conversions, reactants then products)."""
    doc = libsbml.readSBMLFromFile(str(path))
    if doc.getModel() is None or doc.getNumErrors(libsbml.LIBSBML_SEV_FATAL):
        return None
    for conv in ("expandFunctionDefinitions", "expandInitialAssignments"):
        props = libsbml.ConversionProperties(); props.addOption(conv, True); doc.convert(props)
    m = doc.getModel()
    out = {}
    for r in m.getListOfReactions():
        refs = []
        for sign, lst in ((-1, r.getListOfReactants()), (1, r.getListOfProducts())):
            for sr in lst:
                st = sr.getStoichiometry()
                bad = "stoichiometryMath" if (m.getLevel() < 3 and sr.isSetStoichiometryMath()) else \
                      (None if math.isfinite(st) else "unset")
                refs.append((sr.getSpecies(), sign, st, bad))
        out[r.getId()] = refs
    return out


def stoich_guard(path):
    """CA-1 item 1b. For every reaction and every species it references: the exact net coefficient against the float
    sum of the v4.4 path. Draws no random numbers. Returns (guard record, exact net coefficients of the compared pairs)."""
    level, reactions, targeted = exact_references(path)
    flo = float_references(path)
    ezfn, fzen, unc, net, pairs = [], [], [], {}, 0
    for rid, refs in reactions:
        net[rid] = {}
        for sid in dict.fromkeys(x["species"] for x in refs):
            pairs += 1
            reason, exact = None, Fraction(0)
            for x in refs:
                if x["species"] == sid:
                    c, why = _exact_coefficient(x, level, targeted)
                    if why:
                        reason = why; break
                    exact += x["sign"] * c
            fl = None
            if flo is None:
                reason = reason or "libSBML returned no model"
            elif rid not in flo:
                reason = reason or "reaction not found by libSBML"
            else:
                fs = [f for f in flo[rid] if f[0] == sid]
                if len(fs) != sum(1 for x in refs if x["species"] == sid):
                    reason = reason or "reference lists differ"
                else:
                    acc = None
                    for _s, sign, st, bad in fs:                 # legacy order and legacy start value
                        if bad:
                            reason = reason or bad; break
                        acc = (0.0 if acc is None else acc) + sign * st
                    fl = acc
            if reason:
                unc.append(dict(reaction=rid, species=sid, reason=reason)); continue
            net[rid][sid] = exact
            if exact == 0 and fl != 0.0:
                ezfn.append(dict(reaction=rid, species=sid, exact=str(exact), float=repr(fl)))
            if exact != 0 and fl == 0.0:
                fzen.append(dict(reaction=rid, species=sid, exact=str(exact), float=repr(fl)))
    g = dict(guard_status="incomplete" if unc else "completed", exact_zero_float_nonzero=ezfn,
             float_zero_exact_nonzero=fzen, guard_uncomparable=unc, guard_pairs=pairs)
    return g, dict(net=net, ok=not unc)


def blocked_reactions(md, net):
    """CA-1 item 1. Reactions r with v_r = 0 for every v in ker N_exact. Rows: species that are neither boundary nor
    constant and have a nonzero exact net coefficient in at least one reaction. Columns: reactions with a nonzero exact
    net coefficient on at least one such species. Exact rational arithmetic (SymPy). r is blocked iff the unit vector
    e_r lies in the row space, i.e. iff r is a pivot column of the reduced row echelon form whose pivot row has no
    other entry."""
    d0 = {sid for sid, sp_ in md['species'].items() if not sp_.getBoundaryCondition() and not sp_.getConstant()}
    cols = [rid for rid, cs in net.items() if any(c != 0 and sid in d0 for sid, c in cs.items())]
    rows = [sid for sid in md['species'] if sid in d0 and any(net[rid].get(sid, 0) != 0 for rid in cols)]
    if not cols or not rows:
        return []
    M = sp.Matrix(len(rows), len(cols), lambda i, j: sp.Rational(net[cols[j]].get(rows[i], Fraction(0)).numerator,
                                                                  net[cols[j]].get(rows[i], Fraction(0)).denominator))
    R, pivots = M.rref()
    return [cols[pj] for i, pj in enumerate(pivots) if sum(1 for j in range(len(cols)) if R[i, j] != 0) == 1]


# ---------------------------------------------------------------- one model
def analyze(path, rng, budget=20000, exact=None):
    md = load(path); fix_exponents(md)
    if exact is None:                                 # direct call, outside the worker
        exact = stoich_guard(path)[1]
    exact_ok, exact_error, blocked = bool(exact and exact['ok']), None, None
    if exact_ok:
        try:
            blocked = blocked_reactions(md, exact['net'])
        except Exception as e:                        # recorded; the v4.4 fields are computed as before
            exact_ok, exact_error = False, f"{type(e).__name__}: {e}"[:200]
'''
rep('# ---------------------------------------------------------------- one model\ndef analyze(path, rng, budget=20000):\n    md = load(path); fix_exponents(md)\n', NEW)

rep("        rec['synergy_pairs'] = syn\n",
    "        rec['synergy_pairs'] = syn\n"
    "        if mode == \"steady\" and exact_ok:           # v4.5 (CA-1 item 2): the flux candidates are the reactions not in B\n"
    "            bset = set(blocked)\n"
    "            flux_x = {k: v for (k, v), r in zip(flux.items(), md['rxns']) if r['id'] not in bset}\n"
    "            both_x = {**conc, **flux_x}\n"
    "            floor_x = residual_param_dim(G, list(both_x.values()), prow)\n"
    "            rec['rank_conc_and_flux_excl_blocked'] = nrank(np.vstack(list(both_x.values()))) if both_x else 0\n"
    "            rec['param_dim_after_all_conc_and_flux_excl_blocked'] = floor_x\n"
    "            if pdim > floor_x:\n"
    "                rec['param_selection_conc_flux_excl_blocked'] = param_selection(G, both_x, prow, floor_x, budget)\n"
    "            syn_x = None\n"
    "            if dimg and pdim and len(both_x) <= 60:\n"
    "                single = {k: residual_param_dim(G, [v], prow) for k, v in both_x.items()}\n"
    "                syn_x = sum(1 for a, b in itertools.combinations(both_x, 2)\n"
    "                            if single[a] == pdim and single[b] == pdim and residual_param_dim(G, [both_x[a], both_x[b]], prow) < pdim)\n"
    "            rec['synergy_pairs_excl_blocked'] = syn_x\n")
rep("        out[mode] = rec\n    return out\n",
    "        out[mode] = rec\n"
    "    out['exact_stoichiometry_unsupported'] = not exact_ok\n"
    "    if exact_error:\n"
    "        out['exact_stoichiometry_error'] = exact_error\n"
    "    if exact_ok:\n"
    "        out['blocked_reactions'] = blocked\n"
    "    return out\n")

# ---------------------------------------------------------------- worker
rep('''def _worker(path, seed, q):
    """One model in its own process (v4): a crash, hang or memory blow-up in libsbml/LAPACK cannot take the run down."""
    p = Path(path)
    rng = np.random.default_rng([seed, int(hashlib.sha256(p.name.encode()).hexdigest()[:8], 16)])
    try:
        r = analyze(p, rng); r['status'] = "ok"
''', '''def _worker(path, seed, q, ack):
    """One model in its own process (v4): a crash, hang or memory blow-up in libsbml/LAPACK cannot take the run down.
    v4.5: the guard is the first action on the file; its result goes to the parent as a separate first message and the
    worker waits for the acknowledgement before any support check."""
    p = Path(path)
    if TEST_HOOK == "hang_before_guard":
        time.sleep(10 ** 6)
    t_cmp = time.monotonic_ns()
    exact = dict(net={}, ok=False)                    # a failed comparison leaves the v4.4 analysis untouched
    try:
        g, exact = stoich_guard(p)
    except Exception as e:
        g = dict(guard_error=f"{type(e).__name__}: {e}"[:200])
    g['t_compare_start_ns'] = t_cmp
    q.put(dict(type="guard", guard=json.loads(json.dumps(g, default=_dflt))))
    ack.wait()
    if TEST_HOOK == "stop_after_ack":
        time.sleep(10 ** 6)
    rng = np.random.default_rng([seed, int(hashlib.sha256(p.name.encode()).hexdigest()[:8], 16)])
    try:
        r = analyze(p, rng, exact=exact); r['status'] = "ok"
''')
rep("    q.put(json.loads(json.dumps(r, default=_dflt)))\n",
    "    q.put(dict(type=\"result\", record=json.loads(json.dumps(r, default=_dflt))))\n")

# ---------------------------------------------------------------- parent loop
rep('''    active = []                                        # (process, queue, path, t0)

    def finish(r, p, t0):
        r['sha256'] = hashlib.sha256(p.read_bytes()).hexdigest()
''', '''    active = []                                        # one dict per running worker
    gl = out / "torus_guard.jsonl"                     # v4.5: guard results, stored before the worker may go on
    if TEST_HOOK:
        print(f"TEST HOOK ACTIVE: {TEST_HOOK} -- not a production run", flush=True)

    def guard_fields(e, phase, died=None):
        """The stored guard result, or an explicit not_completed outcome (CA-1 item 1b, outcome)."""
        g = e['guard']
        times = dict(launch=e['t_launch'], compare_start=None if g is None else g.get('t_compare_start_ns'), ack=e['t_ack'],
                     ordered=e.get('clock_ordered'))
        if g is None:
            why = died if died else "preflight time limit reached with no stored result"
            return dict(guard_status="not_completed", guard_reason=why, guard_phase=phase, guard_times_ns=times)
        if 'guard_error' in g:
            return dict(guard_status="not_completed", guard_reason="error: " + g['guard_error'], guard_phase="comparison",
                        guard_times_ns=times)
        return dict(guard_status=g['guard_status'], exact_zero_float_nonzero=g['exact_zero_float_nonzero'],
                    float_zero_exact_nonzero=g['float_zero_exact_nonzero'], guard_uncomparable=g['guard_uncomparable'],
                    guard_pairs=g['guard_pairs'], guard_times_ns=times)

    def finish(r, p, t0):
        if TEST_HOOK:
            r['test_hook'] = TEST_HOOK
        r['sha256'] = hashlib.sha256(p.read_bytes()).hexdigest()
''')
rep('''        while pending and len(active) < a.jobs:
            p = pending.pop(0); q = ctx.Queue()
            proc = ctx.Process(target=_worker, args=(str(p), a.seed, q), daemon=True); proc.start()
            active.append((proc, q, p, time.time()))
        still = []
        for proc, q, p, t0 in active:
            try:
                r = q.get(timeout=0.05)
            except _queue.Empty:
                r = None
            if r is not None:
                proc.join(10)
                if proc.is_alive():
                    proc.kill()
                finish(r, p, t0)
            elif not proc.is_alive():
                try:
                    r = q.get(timeout=1.0)
                except _queue.Empty:
                    r = dict(file=p.name, status="crash", reason=f"worker died (exit code {proc.exitcode})")
                finish(r, p, t0)
            elif time.time() - t0 > a.timeout:
                proc.kill(); proc.join()
                finish(dict(file=p.name, status="timeout", reason=f"timeout {a.timeout}s"), p, t0)
            else:
                still.append((proc, q, p, t0))
        active = still
''', '''        while pending and len(active) < a.jobs:
            p = pending.pop(0); q = ctx.Queue(); ack = ctx.Event()
            proc = ctx.Process(target=_worker, args=(str(p), a.seed, q, ack), daemon=True)
            t_launch = time.monotonic_ns(); proc.start()
            active.append(dict(proc=proc, q=q, ack=ack, p=p, t0=time.time(), t_launch=t_launch, guard=None, t_ack=None))
        still = []
        for e in active:
            proc, q, p, t0 = e['proc'], e['q'], e['p'], e['t0']

            def store_guard(msg):
                """Append the guard result, flush it to disk, and only then acknowledge."""
                e['guard'] = msg['guard']
                with gl.open("a") as fh:
                    fh.write(json.dumps(dict(file=p.name, **msg['guard'])) + "\\n"); fh.flush(); os.fsync(fh.fileno())
                if TEST_HOOK != "withhold_ack":
                    e['t_ack'] = time.monotonic_ns(); e['ack'].set()
                    t_cmp = msg['guard'].get('t_compare_start_ns')
                    ordered = t_cmp is not None and e['t_launch'] <= t_cmp <= e['t_ack']
                    e['refund_ns'] = e['t_ack'] - t_cmp if ordered else 0      # launch <= comparison start <= acknowledgement
                    e['clock_ordered'] = ordered

            def phase():
                return "analysis" if e['t_ack'] is not None else "preflight"

            try:
                msg = q.get(timeout=0.05)
            except _queue.Empty:
                msg = None
            if msg is not None and msg['type'] == "guard":
                store_guard(msg); still.append(e); continue
            if msg is not None:
                proc.join(10)
                if proc.is_alive():
                    proc.kill()
                r = msg['record']; r.update(guard_fields(e, phase())); finish(r, p, t0)
            elif not proc.is_alive():
                r = None
                for _ in range(2):                             # a guard message and a result may both be waiting
                    try:
                        msg = q.get(timeout=1.0)
                    except _queue.Empty:
                        break
                    if msg['type'] == "guard":
                        e['guard'] = msg['guard']
                        with gl.open("a") as fh:
                            fh.write(json.dumps(dict(file=p.name, **msg['guard'])) + "\\n"); fh.flush(); os.fsync(fh.fileno())
                    else:
                        r = msg['record']; break
                if r is None:
                    r = dict(file=p.name, status="crash", reason=f"worker died (exit code {proc.exitcode})")
                r.update(guard_fields(e, phase(), died=f"worker died (exit code {proc.exitcode})")); finish(r, p, t0)
            elif e['t_ack'] is None and time.monotonic_ns() - e['t_launch'] > PREFLIGHT_S * 10 ** 9:
                proc.kill(); proc.join()
                r = dict(file=p.name, status="timeout", reason=f"preflight timeout {PREFLIGHT_S}s", timeout_phase="preflight")
                r.update(guard_fields(e, "preflight")); finish(r, p, t0)
            elif e['t_ack'] is not None and (time.monotonic_ns() - e['t_launch']) - e['refund_ns'] > a.timeout * 10 ** 9:
                proc.kill(); proc.join()
                r = dict(file=p.name, status="timeout", reason=f"timeout {a.timeout}s", timeout_phase="analysis")
                r.update(guard_fields(e, "analysis")); finish(r, p, t0)
            else:
                still.append(e)
        active = still
''')
rep("    summ = summarize(results); summ['code_sha256'] = code_sha; summ['seed'] = a.seed\n",
    "    summ = summarize(results); summ['code_sha256'] = code_sha; summ['seed'] = a.seed\n"
    "    summ['engine_version'] = VERSION; summ['test_hook'] = TEST_HOOK or None\n"
    "    summ['guard'] = dict(\n"
    "        status={k: sum(1 for r in results if r.get('guard_status') == k) for k in (\"completed\", \"incomplete\", \"not_completed\")},\n"
    "        records_without_guard_status=sum(1 for r in results if 'guard_status' not in r),\n"
    "        files_with_guard_entries=[r['file'] for r in results\n"
    "                                  if r.get('exact_zero_float_nonzero') or r.get('float_zero_exact_nonzero')],\n"
    "        exact_stoichiometry_unsupported=[r['file'] for r in results if r.get('exact_stoichiometry_unsupported')])\n")

open(out_path, "w").write(s)
print("written", out_path, hashlib.sha256(s.encode()).hexdigest())
