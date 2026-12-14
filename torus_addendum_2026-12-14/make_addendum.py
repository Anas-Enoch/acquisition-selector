"""Build torus_addendum_2026-12-14: records added beside the frozen TORUS package 2.0.0.

Run from anywhere, with the research repository as REPO:
    python3 make_addendum.py collect REPO OUT     # copy the added files, write MANIFEST.csv and NOT_INCLUDED.tsv
    python3 make_addendum.py finalize OUT         # write SHA256SUMS.txt over every file of OUT

The package itself (torus/, SHA256SUMS.txt 722ccc9e...) is read from its release archive and never modified.
Every added file keeps its path in the research repository under files/.
"""
import csv, fnmatch, hashlib, io, os, re, shutil, sys, tarfile, zipfile

PKG_ARCHIVE = 'torus_paper/review_2026-12-13_final/package/torus-reproduction-2.0.0.tar.gz'
PKG_SUMS_SHA256 = '722ccc9ef527826ba9070a6d78eb41eeeb268712e8f06148ab2da737f321f703'
SELF_DIR = 'torus_paper/review_2026-12-14_addendum'

# (group, path in the research repository, description)
A = 'A: evidence the paper relies on'
B = 'B: how the package was built and checked'
C = 'C: records of 29-30 November 2026'
D = 'D: lost code rebuilt byte for byte'
REC = SELF_DIR + '/recovered/'
ADD = [
    (D, REC + 'biomodels_torus_v4_2.py', 'engine v4.2, rebuilt; SHA-256 equals lie/TORUS_FREEZE_v4_2.sha256 (8032cd1b...)'),
    (D, REC + 'biomodels_torus_v4_1.py', 'engine v4.1, rebuilt; SHA-256 equals lie/TORUS_FREEZE_v4_1.sha256 (420fd40b...)'),
    (D, REC + 'ode_scaling_v0.3.py', 'ode_scaling.py v0.3, rebuilt; SHA-256 equals the A1-revision line of FREEZE_ITEM3_A1.txt (516bc505...)'),
    (D, REC + 'reconstruct_lost_code.py', 'rebuilds the three files above from the packaged later versions and checks their hashes'),
    (D, REC + 'RECOVERY_RECORD.md', 'how the three files were rebuilt, how to check them, and what could not be rebuilt'),
] + [
    (A, 'BM2B_STATUS.md', 'final BM2-B status, 14 Oct 2026 (amendments 1-3, closed); the package holds the 13 Oct state at lie/bm2/BM2B_STATUS.md'),
    (A, 'torus_bm2a_report.md', 'BM2-A report, 14 Oct 2026, with the BIOMD 863 invariant corrected to alpha*U^2; the package holds the 12 Oct state at lie/bm2/BM2A_REPORT.md'),
    (A, 'TORUS_REPRO_RUN_2026-12-02.md', 'record of the default re-execution run of package 1.1.0, 2 Dec 2026 (8 of 8 checks passed)'),
    (A, 'lie/torus_selector_theory.md', 'selector theory note, 13 Oct 2026; named as a source of the Methods'),
    (A, 'torus_selector_theory.md', 'selector theory note, 14 Oct 2026 version'),
    (A, 'lie/torus_selector.py', 'early selector code, 11 Oct 2026'),
    (A, 'lie/verify_torus.py', 'early verification code, 11 Oct 2026'),
    (A, 'torus_selector.py', 'copy of lie/torus_selector.py'),
    (A, 'verify_torus.py', 'copy of lie/verify_torus.py'),
] + [(A, 'lie/runs/v1_biomd_1_100/' + f, 'engine v1 run on BIOMD 1-100, 11 Oct 2026; the engine code of that version is in the research repository only')
     for f in ['run.log', 'torus_results.json', 'torus_summary.json']] + [
    (A, 'lie/runs/ebi_user_v41/' + f, 'engine v4.1 run, 12 Oct 2026; the engine code was not kept') for f in ['torus_results.jsonl', 'torus_summary.json']] + [
    (A, 'lie/runs/ebi_user_v42/' + f, 'engine v4.2 run, 12 Oct 2026; the engine code was not kept') for f in ['torus_results.jsonl', 'torus_summary.json']] + [
    (A, 'lie/runs/ebi_user_full_v42/' + f, 'engine v4.2 run on all files, 12 Oct 2026; the engine code was not kept')
     for f in ['provenance.json', 'torus_results.jsonl', 'torus_summary.json']] + [
    (A, 'torus_out_ebi/torus_results.json', 'JSON form of the engine v4.1 run results'),
    (A, 'torus_out_ebi_v42/torus_results.json', 'JSON form of the engine v4.2 run results'),
    (A, 'torus_out_ebi_full_v42/torus_results.json', 'JSON form of the engine v4.2 full-run results'),
    (A, 'torus_out_ebi_full_v43/torus_results.json', 'JSON form of the census run of record (v4.3, 12 Oct 2026); its JSONL and summary are in the package'),
    (A, 'torus_paper/review_2026-11-30/pre_v44_20261130T012400Z/TORUS_SPEC.md',
     'specification lie/TORUS_SPEC.md exactly as frozen with engine v4.3 (hash in lie/TORUS_FREEZE_v4_3.sha256); a prefix of the packaged log'),
    (A, 'torus_paper/review_2026-10-15/census_numbers.out', 'census figures as computed on 15 Oct 2026'),
    (A, 'torus_paper/review_2026-10-15/check_manuscript_numbers.out', 'number check of the October manuscript state, 15 Oct 2026'),
    (A, 'torus_paper/review_2026-10-15/HASHES.txt', 'hash record of the 15 Oct 2026 review'),
] + [(B, 'torus_paper/review_2026-12-13_d17/tools/' + f, d) for f, d in [
    ('build_rc.py', 'build script of release candidate 2.0.0-rc1'),
    ('gen_meta.py', 'writes EXCLUDED.tsv, MANIFEST.csv and SHA256SUMS.txt; used for rc1 and 2.0.0'),
    ('scan_rc.py', 'privacy and licence scan; used for rc1 and 2.0.0'),
    ('make_archive.sh', 'byte-reproducible archive; used for rc1 and 2.0.0'),
    ('tar_dupcheck.py', 'checks that transfer archives duplicate included files')]] + [
    (B, SELF_DIR + '/build_2.0.0/build_rc.py', 'build script of package 2.0.0, preserved from a temporary working folder on 14 Dec 2026'),
] + [(B, 'torus_paper/review_2026-12-13_d17/qualification/' + f, d) for f, d in [
    ('PRIVACY_LICENCE_SCAN_SUMMARY.txt', 'privacy and licence scan summary (rc1)'),
    ('TAR_DUPLICATE_CHECK.json', 'transfer-archive duplicate check'),
    ('D17_QUALIFICATION_RUN.log', 'qualification run of rc1'),
    ('POST_D17_STATE_CHECK.txt', 'state check after the rc1 build')]] + [
    (B, 'torus_paper/review_2026-12-13_d17/D17_QUALIFICATION_REPORT.md', 'qualification report of rc1 (superseded by 2.0.0; findings carried into it)'),
] + [(B, 'torus_paper/review_2026-12-13_final/qualification/' + f, d) for f, d in [
    ('QUALIFICATION_RUN_2.0.0.log', 'log of the 2.0.0 checks reported in torus/README.md Section 8'),
    ('reader/summary.json', 'outcome of the reader run (no manuscript, no reviewer file)'),
    ('author/summary.json', "outcome of the author's run (manuscript sources and reviewer results file)"),
    ('author/audit_numbers.txt', "the author's run: 93 audit-ledger totals, each matched"),
    ('author/manuscript_hashes.json', "the author's run: where each SHA-256 value printed in the paper resolves")]] + [
    (C, 'torus_paper/review_2026-11-29/' + f, d) for f, d in [
    ('TORUS_ENHANCEMENT_RECORD_2026-11-29.md', 'enhancement record, 29 Nov 2026'),
    ('TORUS_ENHANCEMENT_RECORD_2026-11-29_A1.md', 'addendum A1 to the enhancement record'),
    ('BM2C_PROTOCOL_DRAFT_v0.1.md', 'BM2-C protocol draft (never run)'),
    ('HASHES_2026-11-29.txt', 'hash record, 29 Nov 2026'),
    ('iso_check.py', 'isomorphism check used in the 29 Nov review'),
    ('iso_check2.py', 'second isomorphism check'),
    ('units_vs_g.csv', 'units comparison on the 628 models of the v4.3 run (superseded by the v4.4 version in the package)'),
    ('units_vs_g_summary.txt', 'summary of the superseded units comparison')]] + [
    (C, 'torus_paper/review_2026-11-30/' + f, d) for f, d in [
    ('PATCH5_RECORD_2026-11-30.md', 'record of manuscript patch 5'),
    ('PATCH6_RECORD_2026-11-30.md', 'record of manuscript patch 6'),
    ('HASHES_PATCH5_2026-11-30.txt', 'hash record of patch 5')]]

# folders the package draws on, and TORUS material it does not draw on (scanned for NOT_INCLUDED.tsv)
DRAWN = ['torus_paper/analysis', 'torus_paper/review_2026-11-29', 'torus_paper/review_2026-11-30', 'torus_paper/review_2026-12-01',
         'torus_paper/review_2026-12-11', 'torus_paper/review_2026-12-13_d15', 'torus_paper/review_2026-12-13_d16',
         'torus_paper/review_2026-12-13_d16a1', 'bm3_sijl', 'bm2b_sijl', 'lie', 'tests_v4_5', 'biomodels_torus.py', 'biomodels_torus_v4_5.py']
OTHER = ['torus_paper/handoff_2026-12-11', 'torus_paper/review_2026-10-15', 'torus_paper/review_2026-12-13_d17',
         'torus_paper/review_2026-12-13_final', 'torus_paper/update_2026-12-11', 'torus', 'torus_release', 'torus_out_ebi',
         'torus_out_ebi_v42', 'torus_out_ebi_full_v42', 'torus_out_ebi_full_v43', 'torus_paradigm', 'torus_research']
COPY_FOLDERS = ['torus', 'torus_paper/review_2026-12-13_d17/staging/torus-reproduction-2.0.0-rc1']  # reported as one row when every file is a copy
LOOSE = re.compile(r'(?i)torus|^BM2|^BM3|^EXACT_CENSUS|bm2b|^run_bm2b|ca1|sens_audit_biomd27')
SKIP_DIRS = {'venv', '.venv', 'reproduce_out', 'reconstruct_out', '.git'}

MS = 'manuscript text, a manuscript backup or build output; the manuscript is not distributed before journal submission'
RULES = [  # (regex on the research-repository path, reason); first match wins
    (r'(^|/)\.DS_Store$|__pycache__|\.pyc$', 'system or cache file'),
    (r'CORRECTIVE_AMENDMENT_CA1_DRAFT|HASHES_CA1_DRAFT|build_ca1_v0', 'CA-1 draft; superseded by the frozen CA-1 v1.0 in the package'),
    (r'qualification/author/(census_text|patch13_text|odelevel_text|bm3_text)\.txt$', "phrase-level output of the author's text checks; quotes unpublished manuscript wording"),
    (r'DECLARATIONS', 'draft of the declarations (manuscript text)'),
    (r'review_2026-12-13_(d17|final)/(staging|trial|package)/', 'the 2.0.0 package or a release-candidate build; published as torus/'),
    (r'(^|/)pre_fix\w*/|\.tex$|\.bib$|\.bbl$|\.pdf$|apply_fixes|latexmk\.out|D16A1_TO_FINAL|/final_sources/|/compiled/|transfer_parts|torus_paper_full_draft|FINAL_CHANGE_REPORT', MS),
    (r'(^|/)sn-jnl\.cls$|sn-mathphys-num\.bst$', 'journal class files (LPPL; distributable only with LaTeX)'),
    (r'^torus_research/|^torus_paradigm/|^TORUS_(ADVANCEMENT|ALGORITHM_SPEC|BM4|COUNTEREXAMPLES|FALSIFICATION|MATHEMATICAL_DEVELOPMENT|PILOT|PRIOR_ART)|^torus_advancement|^torus_paradigm_scripts|sens_audit_biomd27',
     'separate research line, not part of the paper (advancement and BM4 drafts, NQ3, October paradigm scripts)'),
    (r'handoff|update_2026-12-11|TORUS_SCIENTIFIC_UPDATE|TORUS_HANDOFF', 'working notes, handoff and update material; not drawn on'),
    (r'review_2026-12-13_(d17|final)/[^/]*(MANIFEST|HASHES)[^/]*$', 'hash manifest of a review folder'),
    (r'^torus_(consistency_review|graded_identifiability)\.md$', 'October 2026 working note; not drawn on'),
    (r'^torus_paper/README\.md$', 'working notes on the manuscript folder; not drawn on'),
]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for blk in iter(lambda: f.read(1 << 20), b''):
            h.update(blk)
    return h.hexdigest()


def walk(repo, rel):
    p = os.path.join(repo, rel)
    if os.path.isfile(p):
        yield rel
        return
    for d, ds, fs in os.walk(p):
        ds[:] = sorted(x for x in ds if x not in SKIP_DIRS)
        for f in sorted(fs):
            yield os.path.relpath(os.path.join(d, f), repo)


def load_package(repo):
    with tarfile.open(os.path.join(repo, PKG_ARCHIVE), 'r:gz') as t:
        get = lambda n: t.extractfile('torus-reproduction-2.0.0/' + n).read()
        sums_b, excl_b, xz = get('SHA256SUMS.txt'), get('EXCLUDED.tsv'), get('biomodels_cache_ebi_full.tar.xz')
    assert sha(sums_b) == PKG_SUMS_SHA256, 'not the published 2.0.0 package'
    pkg, paths = {}, set()
    for line in sums_b.decode().splitlines():
        h, p = line.split('  ', 1)
        p = p[2:] if p.startswith('./') else p
        pkg.setdefault(h, p)
        paths.add(p)
    excl = {}
    for line in excl_b.decode().splitlines():
        if line.startswith('#') or line.startswith('sha256\t') or not line.strip():
            continue
        s, _, p, _ = line.split('\t', 3)
        excl.setdefault(s, p)
        paths.add(p)
    sbml = set()
    with tarfile.open(fileobj=io.BytesIO(xz), mode='r:xz') as t:
        for m in t:
            if m.isfile():
                sbml.add(sha(t.extractfile(m).read()))
    return pkg, excl, sbml, paths


def members(path):
    out = []
    if path.endswith('.zip'):
        with zipfile.ZipFile(path) as z:
            for n in z.namelist():
                if not n.endswith('/'):
                    out.append((n, sha(z.read(n))))
    else:
        with tarfile.open(path) as t:
            for m in t:
                if m.isfile():
                    out.append((m.name, sha(t.extractfile(m).read())))
    return out


def collect(repo, out):
    pkg, excl, sbml, listed = load_package(repo)  # listed: every path in SHA256SUMS.txt or EXCLUDED.tsv
    os.makedirs(os.path.join(out, 'files'), exist_ok=True)
    added, manifest = {}, []
    for group, rel, desc in ADD:
        src = os.path.join(repo, rel)
        h = sha_file(src)
        if h in pkg:
            raise SystemExit(f'{rel} is already in the package as {pkg[h]}')
        if h in added:
            continue  # identical to an earlier added file; listed in NOT_INCLUDED.tsv as a copy
        dst = os.path.join(out, 'files', rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(src, dst)
        added[h] = 'files/' + rel
        manifest.append(('files/' + rel, os.path.getsize(dst), h, group, rel, desc))
    with open(os.path.join(out, 'MANIFEST.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['path', 'bytes', 'sha256', 'group', 'path_in_research_repository', 'description'])
        w.writerows(manifest)

    rows, unclassified = [], []
    def classify(rel, h, size):
        if h in pkg:
            return f'copy of a file in the package: torus/{pkg[h]}'
        if h in added:
            return f'copy of a file in this addendum: {added[h]}'
        if h in excl:
            return f'copy of a file listed in torus/EXCLUDED.tsv: {excl[h]}'
        if h in sbml:
            return 'copy of an SBML file in torus/biomodels_cache_ebi_full.tar.xz'
        for rx, why in RULES:
            if re.search(rx, rel):
                return why
        if rel.endswith(('.tar.gz', '.tgz', '.tar', '.tar.xz', '.zip')):
            ms = members(os.path.join(repo, rel))
            rest = [n for n, mh in ms if mh not in pkg and mh not in added and mh not in excl and mh not in sbml
                    and not re.search(r'\.DS_Store$|__pycache__', n)]
            if not rest:
                return f'archive; all {len(ms)} members are in the package or this addendum'
            return f'archive; {len(ms) - len(rest)} of {len(ms)} members are in the package or this addendum; not elsewhere: ' + ', '.join(rest[:6]) + (' ...' if len(rest) > 6 else '')
        if rel.endswith('TORUS_SPEC.md') and '/pre_v44_' in rel:
            return 'earlier state of the append-only specification lie/TORUS_SPEC.md'
        return None

    seen = set()
    def consider(rel):
        if rel in seen or rel.startswith(SELF_DIR):
            return
        seen.add(rel)
        p = os.path.join(repo, rel)
        if rel in listed:
            return  # in the package, or listed in torus/EXCLUDED.tsv, at this path
        h = sha_file(p)
        if h in added and added[h] == 'files/' + rel:
            return  # added in this addendum
        why = classify(rel, h, os.path.getsize(p))
        if why is None:
            unclassified.append(rel)
            why = 'UNCLASSIFIED'
        rows.append((h, os.path.getsize(p), rel, why))

    for top in COPY_FOLDERS:  # one row for the copies; any other file of the folder gets its own row below
        files = list(walk(repo, top))
        copies = [r for r in files if sha_file(os.path.join(repo, r)) in pkg]
        rows.append(('-', sum(os.path.getsize(os.path.join(repo, r)) for r in copies), top + '/',
                     f'folder; {len(copies)} of its {len(files)} files are copies of files in the package'
                     + ('' if len(copies) == len(files) else '; the others are listed separately')))
        seen.update(copies)
    for top in DRAWN + OTHER:
        for rel in walk(repo, top):
            consider(rel)
    for f in sorted(os.listdir(os.path.join(repo, 'torus_paper'))):
        if os.path.isfile(os.path.join(repo, 'torus_paper', f)):
            consider('torus_paper/' + f)
    for f in sorted(os.listdir(repo)):
        if os.path.isfile(os.path.join(repo, f)) and LOOSE.search(f):
            consider(f)
    with open(os.path.join(out, 'NOT_INCLUDED.tsv'), 'w') as f:
        f.write('# TORUS material in the research repository that is neither in torus/ (package 2.0.0), nor listed in\n'
                '# torus/EXCLUDED.tsv, nor added in this addendum. Columns: SHA-256 (or - for a folder), size in bytes,\n'
                '# path in the research repository, reason.\n')
        f.write('sha256\tbytes\tpath\treason\n')
        for r in sorted(rows, key=lambda r: r[2]):
            f.write('\t'.join(map(str, r)) + '\n')
    print(f'added {len(manifest)} files ({sum(m[1] for m in manifest)} bytes); NOT_INCLUDED rows {len(rows)}; unclassified {len(unclassified)}')
    for u in unclassified:
        print('UNCLASSIFIED', u)
    reasons = {}
    for r in rows:
        key = re.sub(r':.*', '', r[3])
        reasons[key] = reasons.get(key, 0) + 1
    for k, v in sorted(reasons.items(), key=lambda kv: -kv[1]):
        print(f'{v:>5}  {k}')


def finalize(out):
    lines = []
    for d, ds, fs in os.walk(out):
        ds.sort()
        for f in sorted(fs):
            rel = os.path.relpath(os.path.join(d, f), out)
            if rel != 'SHA256SUMS.txt':
                lines.append(f'{sha_file(os.path.join(d, f))}  ./{rel}')
    lines.sort(key=lambda l: l.split('  ', 1)[1])
    with open(os.path.join(out, 'SHA256SUMS.txt'), 'w') as f:
        f.write('\n'.join(lines) + '\n')
    print(len(lines), 'files listed; SHA256SUMS.txt', sha_file(os.path.join(out, 'SHA256SUMS.txt')))


if __name__ == '__main__':
    if sys.argv[1] == 'collect':
        collect(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == 'finalize':
        finalize(sys.argv[2])
