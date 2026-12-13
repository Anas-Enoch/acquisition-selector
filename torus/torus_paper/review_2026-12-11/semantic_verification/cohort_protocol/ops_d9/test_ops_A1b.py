#!/usr/bin/env python3
"""test_ops_A1b.py — test T11 of amendment A1, run against clearance_a1.py (note N1) (OPS_SUPPLEMENT_D9_v1_A1.md). usage: test_ops_A1.py SOURCE_STORE OUT. Synthetic copy only."""
import json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import test_ops as t                                                    # noqa: E402
import clearance_a1 as cla                                              # noqa: E402
cl = cla


def check(out, ops):
    p = subprocess.run([t.PY, "-I", "-B", f"{HERE}/clearance_a1.py", "check", "--out", out, "--bindings", t.BQ, "--pin", t.PIN, "--ops", ops], cwd=t.SETUP, capture_output=True, text=True, env=t.env())
    return p.returncode, json.loads(p.stdout)


def main(src, OUT):
    OUT = os.path.abspath(OUT); os.makedirs(OUT, exist_ok=True); s = f"{OUT}/T11_SYNTHETIC"; ops = f"{OUT}/T11_ops"; t.synth(src, s)
    sl = subprocess.Popen(["setsid", "sleep", "120"]); time.sleep(0.5); sid = cl.proc_info(sl.pid)["sid"]
    E = cl.strict_jsonl(f"{s}.exec/executions.jsonl")[0]; first = [x for x in E if x["event"] == "start"][0]
    with open(f"{s}.exec/executions.jsonl", "w") as fh:
        for o in E:
            fh.write(json.dumps(dict(o, sid=sid, synthetic="sid replaced by a live session for test T11") if o is first else o) + "\n")
    t.recheckpoint(s); rc1, r1 = check(s, ops)
    k = subprocess.run([t.PY, "-I", "-B", f"{HERE}/clearance_a1.py", "contain", "--out", s, "--ops", ops], cwd=t.SETUP, capture_output=True, text=True, env=t.env())
    kc = json.loads(k.stdout); sl.wait(timeout=10)
    tc = [o["t"] for o in cl.strict_jsonl(f"{ops}/ops_ledger.jsonl")[0] if o.get("event") == "confirmed inactive" and o.get("exec_id") == first["exec_id"]]
    rc2, r2 = check(s, ops); row = [x for x in r2["budget"]["executions"] if x["exec_id"] == first["exec_id"]][0]
    ended = any(c["event"] == "end" for c in E if c.get("exec_id") == first["exec_id"])
    R = dict(first_rc=rc1, first_stop=r1["stop"], contain_rc=k.returncode, contained=kc.get("contained"), had_end_line=ended, row=row,
             t_containment_minus_start=round(tc[-1] - first["t"], 3) if tc else None, second_rc=rc2, second_stop=r2["stop"])
    R["ok"] = (rc1 == 12 and any("live processes in recorded sessions" in x for x in r1["stop"]) and k.returncode == 0 and kc["contained"] and ended
               and bool(tc) and row["charged_s"] >= tc[-1] - first["t"] - 0.01 and "through containment" in row["kind"])
    json.dump(R, open(f"{OUT}/OPS_TEST_T11.json", "w"), indent=1, default=str); print(json.dumps(R, default=str))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
