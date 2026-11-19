"""Checks the NHANES 2013-14 evaluation result against the public protocol inputs. Reads aggregate JSON only.
  python3 -I h_result_check.py RESULT.json AUTHORISATION.json ATTEMPT.json REPO_DIR [S3_Table.csv]"""
import hashlib, json, sys
from datetime import datetime
import numpy as np
from scipy.stats import spearmanr, t as tdist
res, auth, att = (json.load(open(p)) for p in sys.argv[1:4]); repo = sys.argv[4]
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
ok = lambda b: "OK" if b else "MISMATCH"
print("== chain ==")
print(" protocol hash   ", ok(sha(f"{repo}/NHANES_FA_ADJACENT_CYCLE_PROTOCOL_v0.1.md") == auth["protocol_sha256"] == att["protocol_sha256"]))
print(" runner hash     ", ok(sha(f"{repo}/nhanes_fa_adjacent_cycle.py") == auth["runner_sha256"] == att["runner_sha256"] == res["runner_sha256"]))
print(" receipt hash    ", ok(sha(f"{repo}/NHANES_FA_ADJACENT_CYCLE_TIMESTAMP_v0.1.tsr") == auth["timestamp_receipt_sha256"] == att["timestamp_receipt_sha256"]))
print(" authorisation   ", ok(sha(sys.argv[2]) == att["authorisation_sha256"]))
print(" download hashes ", ok(all(res["input_sha256"][k] == v["sha256"] for k, v in auth["downloads"].items())))
print(" pinned inputs   ", ok(all(sha(f"{repo}/{k}") == v for k, v in res["pinned_sha256"].items())))
T = lambda s: datetime.fromisoformat(s)
seq = [("timestamp", auth["timestamp_utc"]), ("authorised", auth["authorised_utc"]), ("FAS_H start", auth["downloads"]["FAS_H.xpt"]["download_started_utc"]),
       ("DEMO_H start", auth["downloads"]["DEMO_H.xpt"]["download_started_utc"]), ("hashes recorded", auth["hashes_recorded_utc"]), ("attempt started", att["started_utc"])]
print(" chronology      ", ok(all(T(a[1]) <= T(b[1]) for a, b in zip(seq, seq[1:])) and T(seq[0][1]) < T(seq[2][1])), "|", " < ".join(f"{n} {t[11:19]}" for n, t in seq))
df = res["design"]["df"]; q = tdist.ppf(.975, df)
def ci_ok(o): return np.allclose([o["estimate"] - q*o["se"], o["estimate"] + q*o["se"]], o["ci95"], rtol=0, atol=1e-12)
print("== design ==", {k: res["design"][k] for k in ("eligible", "full_design_rows", "domain_strata", "domain_psus", "df")},
      "| df = PSUs - strata:", ok(df == res["design"]["domain_psus"] - res["design"]["domain_strata"]))
e = res["E1"]; cls = "exceeded" if e["ci95"][0] > e["benchmark"] else "missed" if e["ci95"][1] < e["benchmark"] else "unresolved"
print(f"== E1 == {100*e['estimate']:.2f}% se {100*e['se']:.3f} pp CI [{100*e['ci95'][0]:.2f}, {100*e['ci95'][1]:.2f}] | interval {ok(ci_ok(e))} | benchmark {ok(e['benchmark'] == 0.11828095881172637)} | class recomputed: {cls} ({ok(cls == e['class'])})")
b = res["bounded_loss_sensitivity"]; print(f"== bounded == {100*b['estimate']:.2f}% CI [{100*b['ci95'][0]:.2f}, {100*b['ci95'][1]:.2f}] | interval {ok(ci_ok(b))}")
fit = json.load(open(f"{repo}/nhanes_fa_stab_out/dev_fit.json")); blocks = json.load(open(f"{repo}/nhanes_fa_blocks_v0.4.json"))["blocks"]
print("== blocks, E2, E3 ==")
rho = []; top = 0; win_pos = win_n = 0; adj = {"above0": 0, "below0": 0, "cross": 0}; allci = True; diff_ok = True; order_ok = True
for k, (pb, eb, tb) in enumerate(zip(res["per_block_squared_gain"], res["E2"]["blocks"], res["E3"]["blocks"])):
    cand = [c["candidate"] for c in eb["candidate_gains"]]; g = np.array([c["gain"] for c in eb["candidate_gains"]]); s = np.array(fit["full_fit_scores"][k], float)
    assert cand == blocks[k]["P"], "candidate order differs from the frozen block file"
    r = spearmanr(s, g)[0]; rho.append(r); lead = cand[int(np.argmax(s))]; gd = dict(zip(cand, g)); rank = [cand[i] for i in np.argsort(-s, kind="stable")]
    top += int(cand[int(np.argmax(g))] == pb["choice"]); allci &= ci_ok(pb)
    for c in tb["adjacent"] + tb["winner_vs_others"]:
        allci &= ci_ok(c); diff_ok &= abs(c["estimate"] - (gd[c["higher_rank"]] - gd[c["lower_rank"]])) < 1e-9
    order_ok &= [(c["higher_rank"], c["lower_rank"]) for c in tb["adjacent"]] == list(zip(rank, rank[1:])) and all(c["higher_rank"] == rank[0] for c in tb["winner_vs_others"])
    for c in tb["winner_vs_others"]: win_n += 1; win_pos += int(c["ci95"][0] > 0)
    for c in tb["adjacent"]: adj["above0" if c["ci95"][0] > 0 else "below0" if c["ci95"][1] < 0 else "cross"] += 1
    print(f" block {k+1}: choice {pb['choice']} (dev leader {lead}: {ok(lead == pb['choice'])}) gain {100*pb['estimate']:.1f}% [{100*pb['ci95'][0]:.1f}, {100*pb['ci95'][1]:.1f}]"
          f" | choice gain = E2 gain {ok(abs(pb['estimate'] - gd[pb['choice']]) < 1e-9)} | Spearman {r:.4f} ({ok(abs(r - eb['spearman']) < 1e-9)}) | runner-up gain {100*np.sort(g)[-2]:.1f}%")
print(f" mean within-block Spearman {np.mean(rho):.4f} ({ok(abs(np.mean(rho) - res['E2']['mean_within_block_spearman']) < 1e-9)}) | range {res['E2']['conditional_percentile_range']} | replicates {res['E2']['defined_replicates']}/{res['E2']['total_replicates']}")
print(f" all intervals = estimate +/- t({df}) x se: {ok(allci)} | E3 estimates = gain differences: {ok(diff_ok)} | E3 pair order = development ranks: {ok(order_ok)}")
print(f" fixed choice has the largest realised gain in {top}/5 blocks | leader-vs-alternative intervals above zero: {win_pos}/{win_n} | adjacent: {adj}")
print("== refit disagreement ==", res["observed_refit_disagreement"]["total"], "of", res["observed_refit_disagreement"]["pairs"])
closed = {"status", "cycle", "input_sha256", "runner_sha256", "pinned_sha256", "software", "design", "E1", "per_block_squared_gain", "bounded_loss_sensitivity", "E2", "E3", "observed_refit_disagreement"}
print("== closed list == extra fields:", sorted(set(res) - closed), "| missing:", sorted(closed - set(res)))
if len(sys.argv) > 5:
    import pandas as pd
    s3 = pd.read_csv(sys.argv[5]); n = res["design"]["eligible"]
    for m in ("MG", "ME"):
        r = s3[(s3.model == m) & (s3.n == n)].iloc[0]; print(f" saved {m} prediction at n = {n}: C = 0 in {int(r.count_C_eq_0)}/2000 cycles; integer interval [{int(r.integer_lower)}, {int(r.integer_upper)}]")
