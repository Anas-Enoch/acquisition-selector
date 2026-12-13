#!/usr/bin/env python3
"""preflight_plan.py — D7 preflight, steps 5–9: plan, applicability, the driver's own data check, extraction of record,
mock exclusion and environment, on the production bindings. Reads files and plans only: no component is loaded or called.
usage: preflight_plan.py B_PROD QUALIFIED_ENVIRONMENT_JSON OUT_JSON"""
import collections, hashlib, json, os, platform, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__)); IMPL = os.path.join(os.path.dirname(HERE), "impl"); sys.path.insert(0, IMPL)
from cohort_driver import Driver                                        # noqa: E402

sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
PY = sys.executable


def cli(*args, env=None):
    e = dict(os.environ); e.pop("TORUS_DRIVER_QUAL_MOCKS", None)
    if env:
        e.update(env)
    p = subprocess.run([PY, "-I", "-B", os.path.join(IMPL, "cohort_driver.py"), *args], capture_output=True, text=True, env=e)
    return p.returncode, p.stdout.strip()[-600:]


def main(BP, QENV, OUT):
    R = dict(bindings=dict(path=BP, sha256=sha(BP)))
    D = Driver(BP); B = D.B; inv = D.inv
    R["bindings"].update(mode=B["mode"], files=len(B["files"]), maps=sum(1 for r in B["files"] if r.startswith("map:")),
                         all_absolute=all(os.path.isabs(v["path"]) for v in B["files"].values()) and all(os.path.isabs(v) for k, v in B["dirs"].items() if k != "note" and v),
                         mock_flags=sorted(r for r, v in B["files"].items() if v.get("mock")), limits=B["limits"], seed=B["seed"])
    T = {p: D.plan(p) for p in "ABCD"}
    kinds = {p: dict(collections.Counter(t[0] for t in T[p])) for p in "ABCD"}
    f579 = "BIOMD0000000579.xml"
    order = all([t[2] for t in T[p]] == sorted([t[2] for t in T[p]], key=lambda s: s.encode()) for p in "ABD") and \
        all((lambda s: s == sorted(s, key=lambda x: x.encode()))([t[2] for t in T["C"] if t[0] == k]) for k in ("l1g", "comparator"))
    R["plan"] = dict(tasks={p: len(T[p]) for p in "ABCD"}, total=sum(len(T[p]) for p in "ABCD"), kinds=kinds,
                     biomd579={p: any(t[2] == f579 for t in T[p]) for p in "ABCD"},
                     biomd12_in_C=sorted(t[2] for t in T["C"] if t[0] == "comparator" and "BIOMD0000000012" in t[2]),
                     biomd12_historical={p: c["historical_record"] for p, c in inv["comparator"].items() if "BIOMD0000000012" in p},
                     byte_order=order)
    pop = lambda e: sorted(f for f, m in inv["models"].items() if m["in_engine"].get(e))
    R["applicability"] = {e: dict(members=len(pop(e)), e3_applicable=sum(1 for f in pop(e) if inv["models"][f]["e3_applicable"]),
                                  initialAssignment=sum(1 for f in pop(e) if inv["models"][f]["ia_elements"])) for e in ("v4.3", "v4.5")}
    R["comparator_roles"] = dict(collections.Counter(c["role"] for c in inv["comparator"].values()))
    R["comparator_families"] = dict(collections.Counter(c.get("family") for c in inv["comparator"].values()))
    D.cases = json.load(open(B["files"]["case_table"]["path"]))["cases"]
    bad = {p: D._verify_data(T[p]) for p in "ABCD"}
    R["driver_data_check"] = dict(bad={p: v[:5] for p, v in bad.items()}, ok=not any(bad.values()))
    sys.path.insert(0, os.path.dirname(B["files"]["harness_sv_export"]["path"]))
    import sv_export as sx
    ext = {}
    for fam in ("BM3", "BM2-B"):
        env, recs = sx.read_extraction(B["files"][f"extraction_{fam}"]["path"])
        of_record = bool(env) and env.get("julia") != "EMULATED" and env.get("script_sha256") == inv["extraction_script_sha256"] and env.get("active_project") not in (None, "none")
        cases = [c for p, c in D.cases.items() if inv["comparator"][p].get("family") == fam]
        ext[fam] = dict(of_record=of_record, julia=env.get("julia") if env else None, records=len(recs), cases=len(cases),
                        cases_without_record=sorted(c["file"] for c in cases if os.path.basename(c["file"]) not in recs)[:10],
                        n_without_record=sum(1 for c in cases if os.path.basename(c["file"]) not in recs),
                        side_t=B["side_t"][fam])
    R["extraction"] = ext
    dummy = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False); json.dump(dict(mocks=[]), dummy); dummy.close()
    rc, out = cli("plan", "--bindings", BP, "--pass", "A", env={"TORUS_DRIVER_QUAL_MOCKS": dummy.name})
    R["mock_exclusion"] = dict(plan_with_mock_variable_rc=rc, output=out, refused=rc == 2 and "mocks are refused" in out, bindings_mock_flags=R["bindings"]["mock_flags"])
    q = json.load(open(QENV)); pk = {}
    for name, mod in (("sympy", "sympy"), ("numpy", "numpy"), ("scipy", "scipy"), ("libsbml", "libsbml"), ("roadrunner", "roadrunner"),
                      ("COPASI", "COPASI"), ("python-flint", "flint")):
        try:
            m = __import__(mod); pk[name] = str(getattr(m, "__version__", None) or getattr(m, "getLibSBMLDottedVersion", lambda: None)() or "present")
        except Exception as e:
            pk[name] = f"unavailable: {type(e).__name__}"
    now = dict(python=sys.version.split()[0], platform=platform.platform(), packages=pk, executable=sys.executable, cpus=os.cpu_count())
    R["environment"] = dict(production=now, qualified={k: q[k] for k in ("python", "platform", "packages")},
                            same_python=now["python"] == q["python"], same_packages=now["packages"] == q["packages"], same_platform=now["platform"] == q["platform"])
    st = os.statvfs(os.path.dirname(BP)); R["disk_free_gb"] = round(st.f_bavail * st.f_frsize / 1e9, 1)
    R["ok"] = (R["plan"]["tasks"] == dict(A=3756, B=626, C=1553, D=4375) and R["plan"]["total"] == 10310 and R["plan"]["byte_order"]
               and R["plan"]["biomd579"] == dict(A=True, B=True, C=True, D=False)
               and R["applicability"]["v4.3"]["initialAssignment"] == 76 and len(R["plan"]["biomd12_in_C"]) == 2
               and R["driver_data_check"]["ok"] and all(v["of_record"] for v in ext.values()) and R["mock_exclusion"]["refused"]
               and not R["bindings"]["mock_flags"] and R["bindings"]["all_absolute"] and R["environment"]["same_python"] and R["environment"]["same_packages"])
    json.dump(R, open(OUT, "w"), indent=1, default=str)
    print(json.dumps({k: R[k] for k in ("plan", "applicability", "comparator_roles", "driver_data_check", "extraction", "mock_exclusion", "environment", "disk_free_gb", "ok")}, indent=1, default=str)[:6000])


if __name__ == "__main__":
    main(*sys.argv[1:4])
