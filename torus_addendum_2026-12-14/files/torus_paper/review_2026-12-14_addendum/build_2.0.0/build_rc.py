"""D17 staging build: copies selected TORUS artifacts from the research repository into a new package tree.
Copies only (never moves or edits sources). Writes inventory.json and excluded.json next to the stage."""
import os, sys, json, hashlib, shutil, fnmatch
REPO, STAGE, OUTDIR = sys.argv[1], sys.argv[2], sys.argv[3]
PKG = os.path.join(REPO, 'torus')            # version 1.2.0 package folder
RV = 'torus_paper/review_2026-12-11'
SV = RV + '/semantic_verification'
CP = SV + '/cohort_protocol'
PR = CP + '/production'
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
inv, exc = [], []
DROP_NAMES = {'.DS_Store', '__pycache__'}

def put(src_abs, rel, layer, item, note=''):
    dst = os.path.join(STAGE, rel)
    assert not os.path.exists(dst), ('duplicate destination', rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src_abs, dst)
    h = sha(dst); hs = sha(src_abs)
    assert h == hs, ('copy hash mismatch', rel)
    inv.append(dict(path=rel, source=os.path.relpath(src_abs, REPO), size=os.path.getsize(dst), sha256=h, layer=layer, item=item, note=note))

def excl(src_abs, reason, item):
    exc.append(dict(source=os.path.relpath(src_abs, REPO), size=os.path.getsize(src_abs), sha256=sha(src_abs), reason=reason, item=item))

# ---- Layer A: version 1.2.0, verified against its own SHA256SUMS.txt
REPLACED = {'README.md', 'RELEASE_NOTES.md', 'CITATION.cff', 'MANIFEST.csv'}
sums = [l.rstrip('\n').split('  ', 1) for l in open(os.path.join(PKG, 'SHA256SUMS.txt')) if l.strip()]
ITEM_A = lambda p: ('B7' if p in ('requirements.txt','reproduce.sh','LICENSE_MIT.txt','LICENSE_CC_BY_4.0.txt') or p.startswith(('checksums/','tests/')) else
                    'B2' if p in ('biomodels_torus.py','lie/biomodels_torus.py') or p.startswith('lie/TORUS_FREEZE') or p=='lie/TORUS_SPEC.md' else 'B1')
for h, p in sums:
    src = os.path.join(PKG, p)
    assert sha(src) == h, ('1.2.0 file does not match its SHA256SUMS', p)
    if p in REPLACED:
        put(src, 'docs/v1.2.0/' + p, 'A', 'B7', 'version 1.2.0 metadata, kept unchanged for lineage')
    elif p == 'lie/TORUS_SPEC.md':
        put(src, 'docs/v1.2.0/lie/TORUS_SPEC.md', 'A', 'B2', 'version 1.2.0 copy; superseded by the append-only update at lie/TORUS_SPEC.md')
    else:
        put(src, p, 'A', ITEM_A(p))
put(os.path.join(PKG, 'SHA256SUMS.txt'), 'docs/v1.2.0/SHA256SUMS.txt', 'A', 'B7', 'version 1.2.0 checksums, paths relative to the 1.2.0 root')
put(os.path.join(REPO, 'torus_release/torus-reproduction-1.2.0.tar.gz.sha256'), 'docs/v1.2.0/torus-reproduction-1.2.0.tar.gz.sha256', 'A', 'B7', 'hash of the unpublished 1.2.0 release archive')
put(os.path.join(REPO, 'torus_release/make_release.sh'), 'tools/make_release.sh', 'A', 'B7', 'byte-reproducible archive builder used for 1.2.0')

# TORUS_SPEC.md: repo version must extend the 1.2.0 version (append-only log)
old = open(os.path.join(PKG, 'lie/TORUS_SPEC.md'), 'rb').read(); new = open(os.path.join(REPO, 'lie/TORUS_SPEC.md'), 'rb').read()
assert new.startswith(old.rstrip(b'\n')), 'TORUS_SPEC.md is not an append-only extension of the 1.2.0 copy'
put(os.path.join(REPO, 'lie/TORUS_SPEC.md'), 'lie/TORUS_SPEC.md', 'B', 'B2', 'append-only extension of the 1.2.0 copy (v4.5 entry added)')

# ---- Layer B: new material, at repository paths
def add_tree(rel, item, excl_rules=(), file_filter=None):
    base = os.path.join(REPO, rel)
    if os.path.isfile(base):
        put(base, rel, 'B', item); return
    for root, ds, fs in os.walk(base):
        ds[:] = sorted(d for d in ds if d not in DROP_NAMES)
        for f in sorted(fs):
            if f in DROP_NAMES: continue
            src = os.path.join(root, f); r = os.path.relpath(src, REPO)
            reason = None
            for pat, why in excl_rules:
                if fnmatch.fnmatch(r, pat): reason = why; break
            if reason is None and file_filter and not file_filter(r): reason = 'outside the selected file set'
            if reason: excl(src, reason, item)
            else: put(src, r, 'B', item)

for f in ['biomodels_torus_v4_5.py', 'lie/TORUS_FREEZE_v4_5.sha256', 'lie/TORUS_SPEC_ERRATUM_2026-12-12.md', RV + '/ENGINE_v4_5_IMPLEMENTATION_NOTE.md']:
    add_tree(f, 'B2')
add_tree('tests_v4_5', 'B2')
for d in ['lie/runs/ebi_user_full_v45', 'lie/runs/diag_579_v45_alone', 'lie/runs/diag_003_v45_alone', 'lie/runs/diag_579_v44_alone',
          RV + '/exact_census_v0_2', RV + '/bm3_partA_reduced']:
    add_tree(d, 'B3')
CA1 = ['CA1_FREEZE_v1.0.sha256', 'HASHES_ADDENDUM_A1.txt', 'TORUS_CORRECTIVE_AMENDMENT_CA1_v1.0.md', 'TORUS_CORRECTIVE_AMENDMENT_CA1_v1.0_ERRATUM_E1.md',
       'TORUS_V4_5_ACCEPTANCE_REPORT_2026-12-11.md', 'TORUS_V4_5_ACCEPTANCE_REPORT_2026-12-11_ADDENDUM_A1.md', 'TORUS_V4_5_ACCEPTANCE_REPORT_2026-12-11_ADDENDUM_A2.md',
       'TORUS_REVIEW_CHECK_2026-12-11.md', 'TORUS_REVIEW_CHECK_2026-12-11_ADDENDUM_A1.md', 'HASHES_REVIEW_CHECK.txt', 'TORUS_PATCH11_HELD_ITEMS_2026-12-11.md',
       'biomd150_matrix.py', 'biomd150_raw_sbml.py', 'biomd150_raw_sbml_output.txt', 'census_probe.jsonl', 'check_relations_symbolic.py',
       'check_relations_symbolic_output.txt', 'dynamic_inputs_probe.json', 'dynamic_inputs_probe.py', 'kinetic_linear_probe.jsonl', 'kinetic_linear_probe.py',
       'kinetic_linear_probe_summary.json', 'make_toys.py', 'probe_lists.json', 'real_model_check.py', 'real_model_check_output.txt', 'run_toys.py',
       'steady_probe.py', 'stoich_exactness_output.txt', 'stoich_exactness_probe.json', 'stoich_exactness_probe.py', 'stoich_prefilter_output.txt',
       'stoich_prefilter_probe.json', 'stoich_prefilter_probe.py', 'stoich_reference_ids_output.txt', 'summarize_probe.py', 'toy_e.py', 'toy_e_output.txt',
       'toys_probe.jsonl', 'verify_probe.json', 'verify_probe.py', 'verify_toys_exact.py']
for f in CA1: add_tree(RV + '/' + f, 'B3')
for f in ['check_bm3_numbers.py', 'check_manuscript_numbers.py', 'check_odelevel_numbers.py']:
    add_tree('torus_paper/analysis/' + f, 'B1')
add_tree('bm3_sijl/logs', 'B1')

dup = json.load(open(os.path.join(OUTDIR, 'tar_dupcheck.json')))
DUP_TARS = {k for k, v in dup.items() if 'error' not in v and v['members'] == v['same'] and not k.startswith(PR + '/')}
sv_rules = [(PR + '/d1_reproduction_kit_2026-12-13/*', 'extracted copy of D1_REPRODUCTION_KIT_2026-12-13.tar.gz (byte-identical to its 171 members); the frozen archive is included'),
            (PR + '/d1_kit_transfer_parts/*', 'transfer split of the D1 kit archive; the archive itself is included'),
            (PR + '/d13_independent_audit_2026-12-13/D13_INDEPENDENT_REPRODUCTION_AUDIT.txt', 'WITHHELD: reviewer-authored; redistribution permission not established'),
            (PR + '/d13_independent_audit_2026-12-13/D13_INDEPENDENT_XML_CHECK.py', 'WITHHELD: reviewer-authored; redistribution permission not established'),
            (PR + '/d13_independent_audit_2026-12-13/D13_INDEPENDENT_XML_RESULTS.json', 'WITHHELD: reviewer-authored; redistribution permission not established')]
sv_rules += [(t, 'transfer archive; every member is byte-identical to a file included at its folder path') for t in sorted(DUP_TARS)]
def sv_item(r):
    if r.startswith(PR + '/d10_') or r.startswith(PR + '/d11_') or r.startswith(PR + '/d13_') or r.startswith(PR + '/d16_') or 'D1_REPRODUCTION_KIT' in r: return 'B5'
    return 'B4'
base = os.path.join(REPO, SV)
for root, ds, fs in os.walk(base):
    ds[:] = sorted(d for d in ds if d not in DROP_NAMES)
    for f in sorted(fs):
        if f in DROP_NAMES: continue
        src = os.path.join(root, f); r = os.path.relpath(src, REPO); it = sv_item(r)
        reason = next((why for pat, why in sv_rules if fnmatch.fnmatch(r, pat)), None)
        if reason: excl(src, reason, it)
        else: put(src, r, 'B', it)

# manuscript and revision records. The manuscript is not distributed before journal submission (owner, 13 Dec 2026):
# sources, PDFs, LaTeX intermediates, snapshots, diffs and edit scripts are excluded; ledgers, reports, manifests and
# number checkers are kept.
MS = 'manuscript text; the manuscript is not distributed before journal submission (owner decision, 13 December 2026)'
def excl_tree(rel, why, item):
    for root, ds, fs in os.walk(os.path.join(REPO, rel)):
        ds[:] = sorted(d for d in ds if d not in DROP_NAMES)
        for f in sorted(fs):
            if f not in DROP_NAMES: excl(os.path.join(root, f), why, item)
for f in ['torus_main.tex', 'torus_intro.tex', 'torus_methods.tex', 'torus_results.tex', 'torus_discussion.tex', 'torus_supplement.tex', 'torus_references.bib']:
    excl(os.path.join(REPO, 'torus_paper', f), MS + ' (D16-A1 state)', 'B6')
for p in ['pre_fix11_20261211T202807Z', 'pre_fix12_20261211T204251Z', 'pre_fix13_20261211T210443Z']:
    excl_tree(RV + '/' + p, MS, 'B6')
excl(os.path.join(REPO, 'torus_release/torus-reproduction-1.2.0.tar.gz'), 'unpublished 1.2.0 release archive; its 627 files are included at their paths (verified against the 1.2.0 SHA256SUMS.txt)', 'B7')
excl(os.path.join(REPO, 'lie/biomodels_torus_v1.py'), 'engine version 1 (superseded; engine versions before v4.3 are not included)', 'B2')
for p in ['patch11', 'patch12', 'patch13']:
    add_tree(RV + '/' + p, 'B6', [('*.pdf', MS), ('*.diff', MS), ('*.tex', MS), ('*/apply_fixes_*.py', MS)])
MS_RULES = [('*/transfer_parts/*', 'transfer split of a PDF'), ('*.pdf', MS), ('*.tex', MS), ('*.bib', MS), ('*.bbl', MS),
            ('*/latexmk.out', MS), ('*.patch', MS), ('*WORD_DIFF*', MS), ('*.tex.txt', MS),
            ('*/revised_compiled/*.log', MS), ('*/baseline_compiled/*.log', MS),
            ('*/PRE_EDIT_GIT_STATUS.txt', 'git status snapshot listing unrelated repository files')]
for d in ['torus_paper/review_2026-12-13_d15', 'torus_paper/review_2026-12-13_d16', 'torus_paper/review_2026-12-13_d16a1']:
    add_tree(d, 'B6', MS_RULES)

# package documentation and new checks, written for 2.0.0
BI = os.path.join(REPO, 'torus_paper/review_2026-12-13_d17/build_inputs')
for root, ds, fs in os.walk(BI):
    for f in sorted(fs):
        src = os.path.join(root, f); r = os.path.relpath(src, BI)
        put(src, r, 'docs', 'B7', 'written for 2.0.0')
inv.sort(key=lambda x: x['path']); exc.sort(key=lambda x: x['source'])
json.dump(inv, open(os.path.join(OUTDIR, 'inventory.json'), 'w'), indent=0)
json.dump(exc, open(os.path.join(OUTDIR, 'excluded.json'), 'w'), indent=0)
from collections import Counter
print('files', len(inv), 'bytes', sum(x['size'] for x in inv))
print('by layer', Counter(x['layer'] for x in inv)); print('by item', Counter(x['item'] for x in inv))
print('excluded', len(exc), 'bytes', sum(x['size'] for x in exc)); print(Counter(x['reason'][:60] for x in exc))
