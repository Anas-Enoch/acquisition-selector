"""Privacy, credential, unrelated-content and third-party-licence scan of the staged tree, including members of
included .tar.gz archives (the SBML archive biomodels_cache_ebi_full.tar.xz is skipped: unmodified BioModels files)."""
import os, re, sys, json, tarfile, io, collections
ROOT = sys.argv[1]; OUT = sys.argv[2]
PAT = {
 'credential': re.compile(rb'(ghp_[A-Za-z0-9]{20,}|github_pat_|\bsk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|(?i:passw(or)?d\s*[:=])|(?i:api[_-]?key\s*[:=])|(?i:secret\s*[:=])|(?i:bearer\s+[A-Za-z0-9._-]{20,}))'),
 'abs_path': re.compile(rb'(/Users/[A-Za-z0-9._-]+|/home/[A-Za-z0-9._-]+|/sessions/[A-Za-z0-9._-]+|/mnt/user-data[^\s"\']*|/private/var/folders/[^\s"\']*|/var/folders/[^\s"\']*|[A-Z]:\\\\Users\\\\[A-Za-z0-9._-]+|/tmp/[A-Za-z0-9._-]+|/root/[A-Za-z0-9._-]*)'),
 'email': re.compile(rb'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'),
 'unrelated': re.compile(rb'(?i)(acquisition|NHANES|metabolit|\bRRT\b|regret|\bG1\b|SSFA|AutoDRY|GECKO|min-plus|minplus|\bHDOV\b|NFBC|AusDiab)'),
 'licence': re.compile(rb'(?i)(copyright|licen[cs]e|\bGPL\b|LGPL|Apache|\bMIT\b|LPPL|BSD)'),
}
SKIP = {'biomodels_cache_ebi_full.tar.xz'}
hits = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
def scan(name, data):
    if b'\x00' in data[:4096] and not name.endswith(('.json', '.jsonl')): return
    for k, p in PAT.items():
        for m in p.findall(data):
            v = m if isinstance(m, bytes) else m[0]
            hits[k][name][v.decode('utf-8', 'replace')[:80]] += 1
for root, ds, fs in os.walk(ROOT):
    for f in fs:
        p = os.path.join(root, f); r = os.path.relpath(p, ROOT)
        if r in SKIP: continue
        if f.endswith('.tar.gz'):
            with tarfile.open(p) as t:
                for m in t.getmembers():
                    if m.isfile() and not m.name.endswith('.xml'):
                        scan(r + '::' + m.name, t.extractfile(m).read())
            continue
        if f.endswith(('.pdf', '.xz', '.gz', '.png')): continue
        scan(r, open(p, 'rb').read())
out = {k: {f: dict(c) for f, c in v.items()} for k, v in hits.items()}
json.dump(out, open(OUT, 'w'), indent=1)
for k in PAT:
    tot = collections.Counter()
    for f, c in out.get(k, {}).items():
        for v, n in c.items(): tot[v] += n
    print('==', k, 'files', len(out.get(k, {})), 'distinct', len(tot))
    for v, n in tot.most_common(25): print('  ', n, repr(v))
