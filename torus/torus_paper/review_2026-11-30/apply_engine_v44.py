"""Engine v4.3 -> v4.4: a species that an active reaction changes may not appear in an exponent.
v4.3 fixed every exponent symbol at its model value, which froze such a species at its initial value in every rate
law (found by the exact census, BIOMD 225 and 236). Hash-gated, all-or-nothing.
  python3 apply_engine_v44.py REPO            in place, with a backup of the v4.3 files and a TORUS_SPEC.md entry
  python3 apply_engine_v44.py REPO --out F    write the v4.4 engine to F only (repository untouched)"""
import hashlib, os, re, sys, time
BASE = "f50f50498d4c3fc65f45007380c59e56c5b348d5e5203077a9d360c26497ad35"
SPEC_BASE = "ae91432e7b03ac25"
pat = lambda s: re.compile(r'\s+'.join(re.escape(t) for t in s.split()))
sha = lambda b: hashlib.sha256(b).hexdigest()
FIX = [
 ("version", "biomodels_torus.py (v4.3) — scaling-torus symmetries",
             "biomodels_torus.py (v4.4) — scaling-torus symmetries"),
 ("doc-step2", "Exponent parameters (Hill coefficients)\n     are fixed at their model values. This yields, for each reaction r, its weight c_r as a linear form in the",
               "Exponent parameters (Hill coefficients)\n     are fixed at their model values; (v4.4) a species that a reaction changes may not appear in an\n     exponent. This yields, for each reaction r, its weight c_r as a linear form in the"),
 ("doc-fix", "Then substitute model values for exponent parameters (Hill coefficients are dimensionless numbers).\"\"\"",
             "Then substitute model values for exponent parameters (Hill coefficients are dimensionless numbers).\n    (v4.4) A species that an active reaction changes is a state, not a constant: if one appears in an exponent the\n    model is not supported (v4.3 froze it at its initial value in every rate law).\"\"\""),
 ("guard", "ex |= {s for s in p.exp.free_symbols if s != TIME}\n    subs = {}",
           "ex |= {s for s in p.exp.free_symbols if s != TIME}\n"
           "    changing = {md['sym'][sid] for sid in md['dyn'] if any(abs(r['stoich'].get(sid, 0)) > 0 for r in md['rxns'])}\n"
           "    if ex & changing:\n"
           "        raise Unsupported(\"dynamic species in an exponent\")\n"
           "    subs = {}"),
]
SPEC_ENTRY = """
## v4.4 (2026-11-30; one scope correction, found by the exact census)
- v4.3 `fix_exponents` substituted every symbol of an exponent by its model value. In BIOMD 225 and 236 (Westermark
  2003) the dynamic species FBP appears in the Hill exponent of the PFK rate law, so FBP was frozen at its initial
  concentration in both rate laws that contain it, and the analysed ODE was not the declared one. The parse check holds
  fixed symbols at their model value and the trajectory check simulates the substituted model, so neither could see it.
- v4.4 skips a model in which a species that an active reaction changes appears in an exponent ("dynamic species in an
  exponent"). Nothing else changes. The guard fires on BIOMD 225 and 236 only (torus_paper/review_2026-11-30/
  v44_guard_scan.jsonl, all 1058 files), so for every other file v4.4 executes the v4.3 code path with the same seeds,
  and the v4.4 census results are the v4.3 results with these two records replaced
  (runs/ebi_user_full_v44_derived/).
- Exact census (torus_paper/review_2026-11-30/): the twelve integers per model were recomputed in exact rational
  arithmetic from the declared decimals and agree with v4.3 in 628/628 models.
"""
repo = sys.argv[1]
out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None
ep = os.path.join(repo, "biomodels_torus.py")
orig = open(ep, "rb").read()
if not sha(orig) == BASE:
    print("NOTHING WRITTEN: engine is not v4.3 (sha256", sha(orig)[:16] + ")"); sys.exit(1)
text = orig.decode("utf-8")
for tag, old, new in FIX:
    n_old, n_new = len(pat(old).findall(text)), len(pat(new).findall(text))
    if not (n_old == 1 and n_new == 0):
        print(f"NOTHING WRITTEN: {tag} old matches {n_old}, new matches {n_new}"); sys.exit(1)
    text = pat(old).sub(lambda m: new, text, count=1)
newb = text.encode("utf-8")
if out:
    open(out, "wb").write(newb)
    print("v4.4 written to", out, "sha256", sha(newb)); sys.exit(0)
sp_ = os.path.join(repo, "lie", "TORUS_SPEC.md")
sorig = open(sp_, "rb").read()
if not sha(sorig).startswith(SPEC_BASE):
    print("NOTHING WRITTEN: TORUS_SPEC.md is not the expected version (sha256", sha(sorig)[:16] + ")"); sys.exit(1)
B = os.path.join(repo, "torus_paper", "review_2026-11-30", "pre_v44_" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()))
os.makedirs(B)
open(os.path.join(B, "biomodels_torus.py"), "wb").write(orig)
open(os.path.join(B, "TORUS_SPEC.md"), "wb").write(sorig)
open(ep, "wb").write(newb)
snew = sorig.rstrip(b"\n") + b"\n" + SPEC_ENTRY.encode("utf-8")
open(sp_, "wb").write(snew)
print("backup:", B)
print("biomodels_torus.py", sha(orig)[:16], "->", sha(newb))
print("TORUS_SPEC.md     ", sha(sorig)[:16], "->", sha(snew))
