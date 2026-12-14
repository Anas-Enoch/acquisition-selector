"""Writes EXCLUDED.tsv, MANIFEST.csv and SHA256SUMS.txt into the stage from inventory.json and excluded.json."""
import os, sys, json, csv, hashlib, fnmatch
STAGE, OUTDIR = sys.argv[1], sys.argv[2]
inv = json.load(open(os.path.join(OUTDIR, 'inventory.json'))); exc = json.load(open(os.path.join(OUTDIR, 'excluded.json')))
with open(os.path.join(STAGE, 'EXCLUDED.tsv'), 'w') as f:
    f.write('# Files left out of this package from inside the research-repository folders it draws on. Columns: SHA-256, size in bytes,\n')
    f.write('# path in the research repository (also the path the file would have in this package), reason. Whole groups of material that\n')
    f.write('# were not drawn on at all (README.md, Section 7) are not listed here.\n')
    f.write('sha256\tbytes\tpath\treason\n')
    for x in sorted(exc, key=lambda x: (not x['reason'].startswith('WITHHELD'), x['source'])):
        f.write(f"{x['sha256']}\t{x['size']}\t{x['source']}\t{x['reason']}\n")
MAN_EXT = ('.tex', '.bib', '.pdf', '.diff', '.patch')
def licence(p):
    if p.startswith('torus_paper/review_2026-12-01/desr_py3/'):
        return 'MIT (Copyright 2015 Thomas G. Close)' if p.endswith('diophantine.py') else 'Apache-2.0 (desr, R. Tanburn)'
    if p == 'biomodels_cache_ebi_full.tar.xz': return 'CC0-1.0 (BioModels SBML); provenance.json CC-BY-4.0'
    if p.endswith('D1_REPRODUCTION_KIT_2026-12-13.tar.gz'): return 'mixed: SBML CC0-1.0; code MIT; records CC-BY-4.0'
    if p.startswith('torus_paper/') and (p.endswith(MAN_EXT) or 'WORD_DIFF' in p) and not p.endswith('.sha256'):
        return 'manuscript: no licence granted in this candidate'
    if p.endswith(('.py', '.jl', '.sh', '.zsh')): return 'MIT'
    return 'CC-BY-4.0'
ROLE = {'B1': 'original analyses (census, exact recomputation, units, ODE-level, BM2, BM3)', 'B2': 'engines v4.3-v4.5, specifications, amendments, freeze records',
        'B3': 'CA-1 corrective recomputation, acceptance, reduced pool', 'B4': 'semantic audit: protocol, qualification, execution records, aggregation',
        'B5': 'D10-D13 derivations, clarifications, D1 verification', 'B6': 'manuscript D16-A1 and revision records', 'B7': 'environment, provenance, instructions, integrity, documentation'}
with open(os.path.join(STAGE, 'MANIFEST.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['path', 'bytes', 'sha256', 'd17_item', 'role', 'origin', 'licence'])
    for x in inv:
        w.writerow([x['path'], x['size'], x['sha256'], x['item'], ROLE[x['item']], {'A': 'version 1.2.0', 'B': 'added in 2.0.0', 'docs': 'written for 2.0.0'}[x['layer']], licence(x['path'])])
# SHA256SUMS over every file in the stage except itself
files = []
for root, ds, fs in os.walk(STAGE):
    for fn in fs:
        files.append(os.path.relpath(os.path.join(root, fn), STAGE))
files = sorted(f for f in files if f != 'SHA256SUMS.txt')
with open(os.path.join(STAGE, 'SHA256SUMS.txt'), 'w') as f:
    for p in files:
        f.write(hashlib.sha256(open(os.path.join(STAGE, p), 'rb').read()).hexdigest() + '  ' + p + '\n')
listed = {x['path'] for x in inv} | {'EXCLUDED.tsv', 'MANIFEST.csv'}
assert set(files) == listed, (set(files) ^ listed)
print('EXCLUDED', len(exc), 'MANIFEST', len(inv), 'SHA256SUMS', len(files))
