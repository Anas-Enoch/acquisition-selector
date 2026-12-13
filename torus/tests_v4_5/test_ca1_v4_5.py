#!/usr/bin/env python3
"""Unit tests fixed with engine v4.5 (CA-1 v1.0, section 2).

usage: test_ca1_v4_5.py ENGINE_V45 [--v44 ENGINE_V44] [--cache SBML_CACHE_DIR] [--slow] [--out report.json]
  ENGINE_V45   path of biomodels_torus_v4_5.py
  --v44        path of the v4.4 engine: also checks that every v4.4 field of the toy records is unchanged
  --cache      folder with BIOMD0000000060/113/150.xml: also checks the values recorded on 11 December
  --slow       also runs the two preflight tests (60 s each, run side by side)
Fixtures are in tests_v4_5/fixtures (TOY_A..TOY_G, TOY_F_IA). Each engine call is a separate process with its own
output folder. Exit code 0 only if every test that ran passed; tests that could not run are listed as SKIPPED."""
import argparse, json, os, subprocess, sys, tempfile, itertools
from pathlib import Path
import sympy as sp

ap = argparse.ArgumentParser()
ap.add_argument("engine"); ap.add_argument("--v44"); ap.add_argument("--cache"); ap.add_argument("--slow", action="store_true")
ap.add_argument("--out")
A = ap.parse_args()
HERE = Path(__file__).resolve().parent
FIX = HERE / "fixtures"
TMP = Path(tempfile.mkdtemp(prefix="torus_v45_tests_"))
RESULTS = []


def launch(engine, files, tag, hook=None, timeout=240):
    out = TMP / tag
    env = dict(os.environ)
    env.pop("TORUS_TEST_HOOK", None)
    if hook:
        env["TORUS_TEST_HOOK"] = hook
    cmd = [sys.executable, str(engine), "--sbml", *map(str, files), "--out", str(out), "--timeout", str(timeout)]
    return out, subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)


def collect(out, proc):
    log = proc.communicate()[0]
    jl = out / "torus_results.jsonl"
    assert jl.exists(), log[-800:]
    recs = {json.loads(l)["file"]: json.loads(l) for l in jl.read_text().splitlines() if l.strip()}
    guard = [json.loads(l) for l in (out / "torus_guard.jsonl").read_text().splitlines()] if (out / "torus_guard.jsonl").exists() else []
    return recs, guard


def run(engine, files, tag, **kw):
    return collect(*launch(engine, files, tag, **kw))


def check(name, fn):
    try:
        note = fn()
        RESULTS.append(dict(test=name, outcome="PASS", note=note)); print("PASS", name, note or "", flush=True)
    except AssertionError as e:
        RESULTS.append(dict(test=name, outcome="FAIL", note=repr(e)[:500])); print("FAIL", name, repr(e)[:500], flush=True)


def skip(name, why):
    RESULTS.append(dict(test=name, outcome="SKIPPED", note=why)); print("SKIPPED", name, why, flush=True)


def ordered(r):
    t = r["guard_times_ns"]
    return t["launch"] <= t["compare_start"] <= t["ack"] and t["ordered"] is True


TOYS = [FIX / f"TOY_{c}.xml" for c in "ABCDEFG"] + [FIX / "TOY_F_IA.xml"]
recs, guard = run(A.engine, TOYS, "toys")
F_ENTRY = dict(reaction="RF", species="X")

# values recorded in the review folder on 11 December 2026 (toys_probe.jsonl, toy_e_output.txt):
# blocked set; steady parameter-acting dimension; floor after all concentrations; with all fluxes; without blocked fluxes
RECORDED = {"TOY_A.xml": (["R1"], 1, 0, 0, 0), "TOY_B.xml": (["R3"], 4, 1, 0, 0), "TOY_C.xml": (["R3"], 2, 1, 0, 1),
            "TOY_D.xml": ([], 3, 1, 0, 0), "TOY_E.xml": ([], None, 1, 0, 0)}


def t_recorded_toys():
    for f, (blocked, pdim, conc, allf, excl) in RECORDED.items():
        r = recs[f]; s = r["steady"]
        assert r["status"] == "ok" and r["guard_status"] == "completed", (f, r.get("status"), r.get("guard_status"))
        assert sorted(r["blocked_reactions"]) == blocked, (f, r["blocked_reactions"])
        assert pdim is None or s["param_acting_dim"] == pdim, (f, s["param_acting_dim"])
        got = (s["param_dim_after_all_abs_conc"], s["param_dim_after_all_conc_and_flux"], s["param_dim_after_all_conc_and_flux_excl_blocked"])
        assert got == (conc, allf, excl), (f, got)
        assert r["exact_stoichiometry_unsupported"] is False and not r["exact_zero_float_nonzero"] and not r["float_zero_exact_nonzero"], f
    return "TOY_A to TOY_E: blocked sets and floors as recorded"


def t_no_blocked_means_equal():
    n = 0
    for f, r in recs.items():
        if r["status"] == "ok" and r.get("blocked_reactions") == []:
            s = r["steady"]; n += 1
            for k in ("rank_conc_and_flux", "param_dim_after_all_conc_and_flux", "synergy_pairs"):
                assert s[k] == s[k + "_excl_blocked"], (f, k)
            assert s.get("param_selection_conc_flux") == s.get("param_selection_conc_flux_excl_blocked"), f
    assert n >= 3, n
    return f"{n} toy models without a blocked reaction"


def t_blocked_flux_not_in_reduced_panel():
    for f, r in recs.items():
        if r["status"] == "ok" and r.get("blocked_reactions"):
            sel = r["steady"].get("param_selection_conc_flux_excl_blocked")
            for k in (sel or {}).get("greedy_set", []) + ((sel or {}).get("min_set") or []):
                assert k not in {f"v({b})" for b in r["blocked_reactions"]}, (f, k)
            d = r["dynamic"]
            assert not any(k.endswith("_excl_blocked") for k in d), (f, "dynamic record must carry no new field")
    return "no blocked flux in a reduced-pool panel; dynamic records unchanged in shape"


def t_blocked_definition():
    """Independent of the engine's row-echelon criterion: r is blocked iff every kernel vector of N vanishes at r."""
    N = {"TOY_B.xml": ([[1, -1, -1], [0, 0, -1], [0, 0, 1]], ["R1", "R2", "R3"]),
         "TOY_D.xml": ([[1, -1, 0, 0], [1, -1, 1, -1]], ["R1", "R2", "R3", "R4"]),
         "TOY_C.xml": ([[-1], [-1], [1]], ["R3"]), "TOY_A.xml": ([[1]], ["R1"])}
    for f, (rows, ids) in N.items():
        ker = sp.Matrix(rows).nullspace()
        blocked = sorted(ids[j] for j in range(len(ids)) if all(v[j] == 0 for v in ker))
        assert blocked == sorted(recs[f]["blocked_reactions"]), (f, blocked)
    return "kernel definition agrees on four toys"


def t_toy_f():
    r = recs["TOY_F.xml"]
    assert r["status"] == "ok" and r["guard_status"] == "completed", r.get("guard_status")
    e = r["exact_zero_float_nonzero"]
    assert len(e) == 1 and {k: e[0][k] for k in F_ENTRY} == F_ENTRY and e[0]["exact"] == "0" and float(e[0]["float"]) != 0.0, e
    assert r["float_zero_exact_nonzero"] == [] and r["blocked_reactions"] == [], r
    assert r["n_reactions"] == 3, "the float path keeps RF; the entry survives filtering"
    return f"exact 0, float {e[0]['float']}"


def t_toy_g():
    r = recs["TOY_G.xml"]
    assert r["status"] == "ok" and r["guard_status"] == "completed"
    e = r["float_zero_exact_nonzero"]
    assert len(e) == 1 and e[0]["reaction"] == "RG" and e[0]["species"] == "X" and float(e[0]["float"]) == 0.0 and e[0]["exact"] != "0", e
    assert r["exact_zero_float_nonzero"] == []
    assert r["n_reactions"] == 2 and r["n_inactive_reactions"] == 1, "the float path dropped RG; the entry is still in the final record"
    return f"exact {e[0]['exact']}, float {e[0]['float']}"


def t_partial():
    r = recs["TOY_F_IA.xml"]
    assert r["status"] == "ok" and r["guard_status"] == "incomplete", (r["status"], r["guard_status"])
    assert r["guard_uncomparable"] == [dict(reaction="R4", species="X", reason="initial assignment")], r["guard_uncomparable"]
    e = r["exact_zero_float_nonzero"]
    assert len(e) == 1 and {k: e[0][k] for k in F_ENTRY} == F_ENTRY, e
    assert r["exact_stoichiometry_unsupported"] is True and "blocked_reactions" not in r
    assert not any(k.endswith("_excl_blocked") for k in r["steady"]), "no reduced-pool field when the exact matrix is unsupported"
    return "incomplete; R4 uncomparable; TOY_F entry kept; no reduced-pool fields"


def t_guard_file_and_clock():
    assert {g["file"] for g in guard} == set(recs), "one stored guard result per file"
    for f, r in recs.items():
        assert ordered(r), (f, r["guard_times_ns"])
        assert "test_hook" not in r
    return f"{len(guard)} stored guard results; launch <= comparison start <= acknowledgement in every record"


for name, fn in (("recorded toy values", t_recorded_toys), ("no blocked reaction: reduced pool equals formal pool", t_no_blocked_means_equal),
                 ("blocked fluxes leave the reduced pool", t_blocked_flux_not_in_reduced_panel),
                 ("blocked set against the kernel definition", t_blocked_definition), ("TOY_F guard", t_toy_f),
                 ("TOY_G guard", t_toy_g), ("partial result (initial assignment)", t_partial),
                 ("guard file and clock order", t_guard_file_and_clock)):
    check(name, fn)


# ---------------------------------------------------------------- persistence: worker stopped after the acknowledgement
def t_stop_after_ack():
    r, g = run(A.engine, [FIX / "TOY_F.xml"], "stop_after_ack", hook="stop_after_ack", timeout=8)
    r = r["TOY_F.xml"]
    assert r["status"] == "timeout" and r["timeout_phase"] == "analysis", (r["status"], r.get("timeout_phase"))
    assert r["guard_status"] == "completed" and len(r["exact_zero_float_nonzero"]) == 1, r
    assert {k: r["exact_zero_float_nonzero"][0][k] for k in F_ENTRY} == F_ENTRY and ordered(r) and r["test_hook"] == "stop_after_ack"
    return "timeout record carries the completed guard and the TOY_F entry"


check("persistence 1: stopped after acknowledgement", t_stop_after_ack)

if A.slow:
    o1, p1 = launch(A.engine, [FIX / "TOY_F.xml"], "hang_before_guard", hook="hang_before_guard")
    o2, p2 = launch(A.engine, [FIX / "TOY_F.xml"], "withhold_ack", hook="withhold_ack")
    (r1, g1), (r2, g2) = collect(o1, p1), collect(o2, p2)

    def t_hang():
        r = r1["TOY_F.xml"]
        assert r["status"] == "timeout" and r["timeout_phase"] == "preflight" and r["guard_status"] == "not_completed", r
        assert "preflight time limit" in r["guard_reason"] and g1 == [] and 59 <= r["seconds"] <= 75, (r["guard_reason"], r["seconds"])
        return f"not_completed after {r['seconds']} s; nothing stored"

    def t_withhold():
        r = r2["TOY_F.xml"]
        assert r["status"] == "timeout" and r["timeout_phase"] == "preflight", r
        assert r["guard_status"] == "completed" and len(r["exact_zero_float_nonzero"]) == 1, r
        assert {k: r["exact_zero_float_nonzero"][0][k] for k in F_ENTRY} == F_ENTRY
        assert len(g2) == 1 and g2[0]["file"] == "TOY_F.xml" and r["guard_times_ns"]["ack"] is None and 59 <= r["seconds"] <= 75
        return f"stored result kept after {r['seconds']} s without acknowledgement"

    check("persistence 2: hang before the guard result", t_hang)
    check("persistence 3: acknowledgement withheld", t_withhold)
else:
    skip("persistence 2: hang before the guard result", "needs --slow (60 s)")
    skip("persistence 3: acknowledgement withheld", "needs --slow (60 s)")

# ---------------------------------------------------------------- v4.4 fields unchanged on the toys (same machine, same seed)
if A.v44:
    old, _ = run(A.v44, TOYS, "toys_v44")

    def t_like_for_like():
        n = [0]

        def same(a, b, where):
            """Every field of the v4.4 record, at any depth, has the same value in the v4.5 record."""
            if isinstance(a, dict):
                assert isinstance(b, dict), where
                for k, v in a.items():
                    if k != "seconds":
                        assert k in b, where + (k,)
                        same(v, b[k], where + (k,))
            else:
                assert a == b, (where, a, b)
                n[0] += 1

        for f, r4 in old.items():
            same(r4, recs[f], (f,))
        return f"{n[0]} v4.4 field values identical over {len(old)} files (run time excluded)"

    check("v4.4 fields unchanged on the fixtures", t_like_for_like)
else:
    skip("v4.4 fields unchanged on the fixtures", "needs --v44")

# ---------------------------------------------------------------- BIOMD 60, 113, 150 against the values recorded on 11 December
REAL = {"BIOMD0000000060.xml": (3, 2, 3), "BIOMD0000000113.xml": (2, 0, 1), "BIOMD0000000150.xml": (1, 0, 1)}
if A.cache and all((Path(A.cache) / f).exists() for f in REAL):
    real, _ = run(A.engine, [Path(A.cache) / f for f in REAL], "real")

    def t_real():
        for f, exp in REAL.items():
            s = real[f]["steady"]
            got = (s["param_dim_after_all_abs_conc"], s["param_dim_after_all_conc_and_flux"], s["param_dim_after_all_conc_and_flux_excl_blocked"])
            assert real[f]["status"] == "ok" and real[f]["guard_status"] == "completed" and got == exp, (f, got)
            assert real[f]["blocked_reactions"], f
        return "floors after concentrations, with all fluxes, without blocked fluxes: (3,2,3), (2,0,1), (1,0,1)"

    check("BIOMD 60, 113, 150 recorded values", t_real)
else:
    skip("BIOMD 60, 113, 150 recorded values", "needs --cache with the three files")

n_fail = sum(r["outcome"] == "FAIL" for r in RESULTS)
print(f"{sum(r['outcome'] == 'PASS' for r in RESULTS)} passed, {n_fail} failed, {sum(r['outcome'] == 'SKIPPED' for r in RESULTS)} skipped")
if A.out:
    json.dump(RESULTS, open(A.out, "w"), indent=1)
sys.exit(1 if n_fail else 0)
