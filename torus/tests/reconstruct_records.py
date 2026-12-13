#!/usr/bin/env python3
"""Record-level reconstruction checks of TORUS reproduction package 2.0.0 (prepared under owner decision D17).

None of these checks re-executes a computation of the manuscript: no census engine, simulator, identifiability
tool, exact recomputation or numerical audit is run on the SBML files. Each check reads frozen records that are
already in this package and either verifies their integrity or recomputes manuscript quantities from them and
compares the result with the recorded value or with the frozen manuscript text. Passing these checks shows that the
package's records are intact and that the manuscript's numbers follow from them. It does not show that the
computations that produced the records would give the same records if run again (see REPRODUCIBILITY.md).

Run from the package folder in the pinned environment (reconstruct.sh creates it and runs this script):
    python3 tests/reconstruct_records.py [--only CHECK1,CHECK2] [--rev PATH] [--tex DIR]

--tex DIR   folder holding the manuscript sources (torus_main.tex, torus_intro.tex, torus_methods.tex,
            torus_results.tex, torus_discussion.tex, torus_supplement.tex). Default: torus_paper/ in this package.
            The manuscript is not distributed with the package, so without its sources the five checks that read
            the manuscript text (manuscript_hashes and the four *_text checks) are reported as SKIPPED.

--rev PATH  the withheld reviewer file D13_INDEPENDENT_XML_RESULTS.json (SHA-256 74af9933...). Only the check
            audit_numbers reads it; without it that check is reported as SKIPPED, not as passed.

Checks (in order):
  package            every file listed in SHA256SUMS.txt is present with that hash, and no other file is present
  manifests          every frozen hash manifest inside the package, line by line. A path is looked up in the
                     manifest's folder, each folder above it and the package root. A line is OK (file at its path
                     with that hash), OK_AS_PREFIX (the hash is that of an earlier, line-ending prefix of the file:
                     an earlier state of an append-only log), OK_COMPOSITE (one of two freeze lines that hash a set of
                     Julia files by the rule stated in the line, recomputed), PATH_UPDATED_CONTENT_KEPT (the path
                     holds a later version; the hashed bytes are elsewhere in the package), MOVED_OR_ARCHIVED (the
                     hashed bytes are at another path or inside an included archive, the SBML archive included),
                     EXCLUDED (listed with that hash in EXCLUDED.tsv), MISMATCH or ABSENT. MISMATCH and ABSENT
                     lines fail the check: the hashed bytes are not in the package in any form.
  manuscript_hashes  every SHA-256 value printed in the manuscript sources resolves to a file of the package
  v120_records       the record-level checks of the version 1.2.0 suite (tests/reproduce.py --only
                     sbml,census_numbers,derived,bm2b,bm3)
  census_text        torus_paper/analysis/check_manuscript_numbers.py against the manuscript sources
  odelevel_text      torus_paper/analysis/check_odelevel_numbers.py against the manuscript sources
  bm3_text           torus_paper/analysis/check_bm3_numbers.py against the manuscript sources
  patch13_text       torus_paper/review_2026-12-11/patch13/check_patch13_numbers.py against the manuscript sources
  audit_numbers      torus_paper/review_2026-12-13_d16a1/verify_d16_numbers.py on the frozen audit records

The four *_text checkers were written for earlier states of the manuscript (patches 5, 7, 9 and 13). They search the
text for phrases as written at that time, so a phrase that a later revision reworded is reported as not found even
when the number behind it is unchanged. Their failures are listed, not interpreted, here; the qualification report
adjudicates each one.

Writes only into reconstruct_out/ and, through tests/reproduce.py, into reproduce_out/ and biomodels_cache_ebi_full/.
Exit status 0 if no check FAILED. A SKIPPED check is not a pass."""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, tarfile, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "reconstruct_out")
PY = sys.executable
GENERATED = ("venv/", "reproduce_out/", "reconstruct_out/", "biomodels_cache_ebi_full/")
TEX = ["torus_main.tex", "torus_intro.tex", "torus_methods.tex", "torus_results.tex", "torus_discussion.tex",
       "torus_supplement.tex"]
TEXDIR = "torus_paper"          # set from --tex in __main__
TEXP = [os.path.join(TEXDIR, f) for f in TEX]


def have_tex():
    return all(os.path.isfile(os.path.join(HERE, p)) for p in TEXP)


NO_TEX = ("the manuscript sources are not in this package; rerun with --tex DIR pointing to a folder that holds "
          "torus_main.tex and the five other source files")
PROD = "torus_paper/review_2026-12-11/semantic_verification/cohort_protocol/production"
KIT = PROD + "/D1_REPRODUCTION_KIT_2026-12-13.tar.gz"
REV_SHA = "74af99330e64f7635ab9760b73ed13147dd90fd10b3aee6553dc9b71a7038a18"
results = []


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def run(args, log, cwd=HERE):
    with open(os.path.join(OUT, log), "w") as fh:
        p = subprocess.run([PY, "-W", "ignore"] + args, cwd=cwd, stdout=fh, stderr=subprocess.STDOUT)
    return p.returncode, open(os.path.join(OUT, log)).read()


def check(name):
    def deco(fn):
        def wrapped(*a):
            t0 = time.time()
            try:
                status, msg = fn(*a)
            except Exception as e:
                status, msg = "FAIL", f"{type(e).__name__}: {e}"
            results.append(dict(check=name, status=status, message=msg, seconds=round(time.time() - t0, 1)))
            print(f"{status:7s} {name}  ({round(time.time() - t0)} s)  {msg}", flush=True)
        return wrapped
    return deco


def package_files():
    out = []
    for root, ds, fs in os.walk(HERE):
        rel_root = os.path.relpath(root, HERE)
        if rel_root != "." and any((rel_root + "/").startswith(g) for g in GENERATED):
            ds[:] = []
            continue
        ds[:] = [d for d in ds if d != "__pycache__"]
        for f in fs:
            out.append(os.path.normpath(os.path.join(rel_root, f)))
    return sorted(out)


def excluded_register():
    reg = {}
    p = os.path.join(HERE, "EXCLUDED.tsv")
    for line in open(p):
        if line.startswith("#") or line.startswith("sha256\t"):
            continue
        h, size, src, reason = line.rstrip("\n").split("\t", 3)
        reg.setdefault(h, []).append((src, reason))
    return reg


_INDEX = {}


def hash_index():
    """sha256 -> list of locations: package files, and members of the .tar.gz archives the package contains."""
    if _INDEX:
        return _INDEX
    for p in package_files():
        _INDEX.setdefault(sha(os.path.join(HERE, p)), []).append(p)
        if p.endswith((".tar.gz", ".tar.xz")):
            with tarfile.open(os.path.join(HERE, p)) as t:
                for m in t.getmembers():
                    if m.isfile():
                        h = hashlib.sha256(t.extractfile(m).read()).hexdigest()
                        _INDEX.setdefault(h, []).append(p + "::" + m.name)
    return _INDEX


@check("package checksums (SHA256SUMS.txt) and no unlisted files")
def c_package():
    listed, bad = {}, []
    for line in open(os.path.join(HERE, "SHA256SUMS.txt")):
        h, p = line.rstrip("\n").split("  ", 1)
        listed[p] = h
    for p, h in listed.items():
        q = os.path.join(HERE, p)
        if not os.path.isfile(q) or sha(q) != h:
            bad.append(p)
    present = set(package_files()) - {"SHA256SUMS.txt"}
    unlisted = sorted(present - set(listed))
    ok = not bad and not unlisted
    return ("PASS" if ok else "FAIL"), (f"{len(listed) - len(bad)} of {len(listed)} files match; "
                                        f"{len(unlisted)} unlisted" + (f"; differ: {bad[:5]}" if bad else "")
                                        + (f"; unlisted: {unlisted[:5]}" if unlisted else ""))


MANIFEST_NAME = re.compile(r"(\.sha256$|^HASHES.*\.txt$|FREEZE.*\.txt$|^SHA256SUMS\.txt$)")
LINE1 = re.compile(r"^([0-9a-f]{64})\s+\*?(\S.*?)\s*$")


def _bm3_julia_listing():
    fs = sorted(f for f in os.listdir(os.path.join(HERE, "bm3_sijl")) if f.endswith(".jl"))
    return hashlib.sha256("".join(f"{sha(os.path.join(HERE, 'bm3_sijl', f))}  {f}\n" for f in fs).encode()).hexdigest()


def _bm2b_julia_concat():
    fs = sorted(f for f in os.listdir(os.path.join(HERE, "bm2b_sijl")) if f.endswith(".jl"))
    return hashlib.sha256(b"".join(open(os.path.join(HERE, "bm2b_sijl", f), "rb").read() for f in fs)).hexdigest()


# Two freeze lines hash a set of files rather than one file. Their rules, as stated in the lines themselves:
# BM3: sha256sum-style listing ("<sha256>  <name>\n") of the 450 Julia files in name order; BM2-B: the .jl files
# concatenated in name order.
COMPOSITE = {("lie/bm3/BM3_FREEZE_B.sha256", "all 450 Julia files (sha256 of their sorted sha256 list)"): _bm3_julia_listing,
             ("lie/bm2/BM2B_FREEZE_amend1.sha256", "all .jl files (concatenated)"): _bm2b_julia_concat}


def is_prefix_version(path, h):
    """True if the file's first k bytes, for some k ending a line, hash to h: an earlier state of an append-only file."""
    run_h = hashlib.sha256()
    with open(path, "rb") as f:
        for line in f:
            run_h.update(line)
            if line.endswith(b"\n") and run_h.copy().hexdigest() == h:
                return True
    return False


@check("frozen hash manifests inside the package, line by line")
def c_manifests():
    reg, idx = excluded_register(), hash_index()
    report, counts = [], {}
    for m in package_files():
        base = os.path.basename(m)
        if m in ("SHA256SUMS.txt", "checksums/sbml_sha256.txt") or not MANIFEST_NAME.search(base):
            continue
        mdir = os.path.dirname(m)
        for n, line in enumerate(open(os.path.join(HERE, m), errors="replace"), 1):
            g = LINE1.match(line.strip())
            if not g:
                continue
            h, ref = g.group(1), g.group(2)
            if os.path.isabs(ref) or ref.startswith("~"):
                cands = []
            elif m.startswith("docs/v1.2.0/"):
                cands = [os.path.normpath(ref)]
            else:
                # the manifest's folder, each folder above it, then the package root
                parts = mdir.split("/") if mdir else []
                cands = [os.path.normpath(os.path.join(*(parts[:k] + [ref]))) for k in range(len(parts), -1, -1)]
            # outputs of earlier runs (venv/, reproduce_out/, reconstruct_out/, the extracted SBML folder) are not
            # package files, so a line resolves the same way on a first run and on later ones
            found = [c for c in dict.fromkeys(cands) if not c.startswith("..") and not (c + "/").startswith(GENERATED)
                     and os.path.isfile(os.path.join(HERE, c))]
            if (m, ref) in COMPOSITE:
                st = "OK_COMPOSITE" if COMPOSITE[(m, ref)]() == h else "MISMATCH"
            elif found and any(sha(os.path.join(HERE, c)) == h for c in found):
                st = "OK"
            elif found and any(is_prefix_version(os.path.join(HERE, c), h) for c in found):
                st = "OK_AS_PREFIX"                # an earlier state of an append-only file (specification logs)
            elif found and h in idx:
                st = "PATH_UPDATED_CONTENT_KEPT"   # the path now holds a later version; the hashed bytes are elsewhere
            elif h in reg:
                st = "EXCLUDED"                    # deliberately left out, with this hash, in EXCLUDED.tsv
            elif found:
                st = "MISMATCH"
            elif h in idx:
                st = "MOVED_OR_ARCHIVED"
            else:
                st = "ABSENT"
            counts[st] = counts.get(st, 0) + 1
            if st != "OK":
                report.append(dict(manifest=m, line=n, sha256=h, ref=ref, status=st,
                                   where=(idx.get(h, []) or found or [s for s, _ in reg.get(h, [])])[:3],
                                   reason=(reg.get(h, [("", "")])[0][1] if st == "EXCLUDED" else "")))
    json.dump(dict(counts=counts, non_ok=report), open(os.path.join(OUT, "manifests.json"), "w"), indent=1)
    bad = counts.get("MISMATCH", 0) + counts.get("ABSENT", 0)
    return ("PASS" if not bad else "FAIL"), f"line statuses {counts}; details in reconstruct_out/manifests.json"


@check("SHA-256 values printed in the manuscript resolve to package files")
def c_manuscript_hashes():
    if not have_tex():
        return "SKIPPED", NO_TEX
    reg, idx = excluded_register(), hash_index()
    text = " ".join(open(os.path.join(HERE, p)).read() for p in TEXP)
    text = re.sub(r"\\allowbreak\s*", "", text)
    full = sorted(set(re.findall(r"(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])", text)))
    short = sorted(set(re.findall(r"(?<![0-9a-f])([0-9a-f]{8,16})(?:\\ldots|\u2026)", text)) - {h[:8] for h in full})
    rows = []
    for h in full + short:
        if len(h) == 64:
            hits = idx.get(h, [])
            withheld = reg.get(h, [])
        else:
            hits = sorted({loc for k, v in idx.items() if k.startswith(h) for loc in v})
            withheld = [x for k, v in reg.items() if k.startswith(h) for x in v]
        st = "RESOLVED" if hits else ("WITHHELD" if withheld else "UNRESOLVED")
        rows.append(dict(value=h, status=st, where=hits[:3], withheld=withheld[:1]))
    json.dump(rows, open(os.path.join(OUT, "manuscript_hashes.json"), "w"), indent=1)
    c = {s: sum(r["status"] == s for r in rows) for s in ("RESOLVED", "WITHHELD", "UNRESOLVED")}
    return ("PASS" if not c["UNRESOLVED"] else "FAIL"), \
        f"{len(full)} full and {len(short)} abbreviated values: {c}; details in reconstruct_out/manuscript_hashes.json"


@check("version 1.2.0 record-level checks (tests/reproduce.py)")
def c_v120():
    rc, out = run(["tests/reproduce.py", "--only", "sbml,census_numbers,derived,bm2b,bm3"], "v120_records.log")
    tail = [l for l in out.splitlines() if l.startswith(("PASS", "FAIL"))]
    return ("PASS" if rc == 0 else "FAIL"), "; ".join(l.split("  (")[0] for l in tail)


def text_check(name, args, log, failed):
    if not have_tex():
        return "SKIPPED", NO_TEX
    rc, out = run(args, log)
    bad = failed(out)
    return ("PASS" if rc == 0 and not bad else "FAIL"), (f"exit {rc}; {len(bad)} item(s) not matched in the text"
                                                       + (f": {bad[:8]}" if bad else "") + f"; full output in reconstruct_out/{log}")


DERIVED = "lie/runs/ebi_user_full_v44_derived/torus_results.jsonl"
R4 = "torus_paper/review_2026-12-01"


@check("census numbers vs manuscript text (check_manuscript_numbers.py, written for patch 5)")
def c_census_text():
    def failed(out):
        m = re.search(r"^BAD: (.*)$", out, re.M)
        return [] if m and m.group(1).strip() in ("[]", "") else [m.group(1) if m else "no BAD line"]
    return text_check("census", ["torus_paper/analysis/check_manuscript_numbers.py", DERIVED] + TEXP, "census_text.txt", failed)


@check("ODE-level numbers vs manuscript text (check_odelevel_numbers.py, written for patch 7)")
def c_odelevel_text():
    return text_check("ode", ["torus_paper/analysis/check_odelevel_numbers.py", R4 + "/ode_scaling_results.jsonl", DERIVED,
                              R4 + "/desr_check.jsonl"] + TEXP, "odelevel_text.txt",
                      lambda out: [l.split()[0] for l in out.splitlines() if " not found " in l])


@check("BM3 numbers vs manuscript text (check_bm3_numbers.py, written for patch 9)")
def c_bm3_text():
    return text_check("bm3", ["torus_paper/analysis/check_bm3_numbers.py", "lie/bm3/bm3_A.jsonl", "bm3_sijl"] + TEXP,
                      "bm3_text.txt", lambda out: [l[:40].strip() for l in out.splitlines() if " not found " in l])


@check("CA-1, v4.5, exact census v0.2 and reduced-pool numbers vs manuscript text (check_patch13_numbers.py)")
def c_patch13_text():
    return text_check("p13", ["torus_paper/review_2026-12-11/patch13/check_patch13_numbers.py", ".", "--tex", TEXDIR],
                      "patch13_text.txt", lambda out: [l[5:60].strip() for l in out.splitlines() if l.startswith("FAIL")])


@check("audit numbers from the frozen audit records (verify_d16_numbers.py, 93 entries)")
def c_audit(rev):
    if not rev:
        return "SKIPPED", ("needs the withheld reviewer file D13_INDEPENDENT_XML_RESULTS.json (sha256 74af9933...); "
                           "rerun with --rev PATH to run it")
    if sha(rev) != REV_SHA:
        return "FAIL", "the file given with --rev does not have the recorded SHA-256"
    kit_sha = open(os.path.join(HERE, KIT + ".sha256")).read().split()[0]
    if sha(os.path.join(HERE, KIT)) != kit_sha:
        return "FAIL", "D1 reproduction kit archive does not match its .sha256"
    tmp = os.path.join(OUT, "audit_tree")
    if os.path.isdir(tmp):
        shutil.rmtree(tmp)
    for rel in ["AGGREGATION_OUTPUT.json", "PRODUCTION_AUDIT_REPORT_2026-12-13.md",
                "d10_2026-12-13/PRODUCTION_AUDIT_REPORT_2026-12-13_ERRATUM_E1.md",
                "d10_2026-12-13/LAYER3_REPORTING_SUPPLEMENT_D10.json", "d11_2026-12-13/D1_FIXED_PARAMETER_RECONCILIATION.json",
                "d11_2026-12-13/D2_LAYER1_L3F_CORRESPONDENCE.json", "d11_2026-12-13/D3_HISTORICAL_JOIN.json",
                "d11_2026-12-13/D4_D5_RETENTION_AND_STRATA.json", "d13_independent_audit_2026-12-13/D1_CLOSURE_RECORD.md"]:
        os.makedirs(os.path.dirname(os.path.join(tmp, rel)), exist_ok=True)
        shutil.copyfile(os.path.join(HERE, PROD, rel), os.path.join(tmp, rel))
    shutil.copyfile(rev, os.path.join(tmp, "d13_independent_audit_2026-12-13/D13_INDEPENDENT_XML_RESULTS.json"))
    with tarfile.open(os.path.join(HERE, KIT)) as t:
        t.extractall(tmp, filter="data")
    rc, out = run(["torus_paper/review_2026-12-13_d16a1/verify_d16_numbers.py", tmp,
                   os.path.join(OUT, "audit_numbers.json")], "audit_numbers.txt")
    mism = [l for l in out.splitlines() if l.startswith("MISMATCH")]
    last = [l for l in out.splitlines() if "entries," in l]
    return ("PASS" if rc == 0 and not mism and last else "FAIL"), (last[-1] if last else "no summary line") + \
        (f"; {mism[:5]}" if mism else "")


CHECKS = dict(package=c_package, manifests=c_manifests, manuscript_hashes=c_manuscript_hashes, v120_records=c_v120,
              census_text=c_census_text, odelevel_text=c_odelevel_text, bm3_text=c_bm3_text,
              patch13_text=c_patch13_text, audit_numbers=c_audit)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="comma-separated subset of: " + ",".join(CHECKS))
    ap.add_argument("--rev", help="path to the withheld reviewer file D13_INDEPENDENT_XML_RESULTS.json")
    ap.add_argument("--tex", help="folder with the manuscript sources (default: torus_paper/ in this package)")
    a = ap.parse_args()
    if a.tex:
        TEXDIR = os.path.abspath(a.tex)
        TEXP[:] = [os.path.join(TEXDIR, f) for f in TEX]
    if a.rev:
        a.rev = os.path.abspath(a.rev)
    os.makedirs(OUT, exist_ok=True)
    for k in (a.only.split(",") if a.only else list(CHECKS)):
        CHECKS[k](a.rev) if k == "audit_numbers" else CHECKS[k]()
    json.dump(dict(python=sys.version, results=results), open(os.path.join(OUT, "summary.json"), "w"), indent=1)
    n = {s: sum(r["status"] == s for r in results) for s in ("PASS", "FAIL", "SKIPPED")}
    print(f"\n{n['PASS']} passed, {n['FAIL']} failed, {n['SKIPPED']} skipped; outputs in reconstruct_out/")
    sys.exit(1 if n["FAIL"] else 0)
