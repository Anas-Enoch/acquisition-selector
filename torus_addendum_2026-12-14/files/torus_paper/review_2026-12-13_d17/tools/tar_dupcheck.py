import tarfile, hashlib, os, sys, json
base = sys.argv[1]
repo = sys.argv[2]
out = {}
for root, ds, fs in os.walk(base):
    for f in fs:
        if not f.endswith('.tar.gz'): continue
        p = os.path.join(root, f)
        rel = os.path.relpath(p, repo)
        n = same = diff = missing = 0
        ex = []
        try:
            with tarfile.open(p) as t:
                for m in t.getmembers():
                    if not m.isfile(): continue
                    n += 1
                    data = t.extractfile(m).read()
                    h = hashlib.sha256(data).hexdigest()
                    name = m.name.lstrip('./')
                    cands = [os.path.join(root, name), os.path.join(repo, name), os.path.join(repo, 'torus_paper/review_2026-12-11/semantic_verification/cohort_protocol', name), os.path.join(repo,'torus_paper/review_2026-12-11/semantic_verification', name), os.path.join(repo,'torus_paper/review_2026-12-11', name)]
                    # also strip first component
                    parts = name.split('/',1)
                    if len(parts)==2:
                        cands += [os.path.join(root, parts[1]), os.path.join(repo, parts[1]), os.path.join(repo,'torus_paper/review_2026-12-11/semantic_verification/cohort_protocol', parts[1])]
                    found = None
                    for c in cands:
                        if os.path.isfile(c):
                            found = c
                            if hashlib.sha256(open(c,'rb').read()).hexdigest()==h: break
                            found = ('DIFF', c)
                    if found is None: missing += 1; ex.append(name)
                    elif isinstance(found, tuple): diff += 1; ex.append('DIFF:'+name)
                    else: same += 1
        except Exception as e:
            out[rel] = {'error': str(e)}; continue
        out[rel] = dict(size=os.path.getsize(p), members=n, same=same, diff=diff, missing=missing, examples=ex[:6])
json.dump(out, open(sys.argv[3],'w'), indent=1)
for k,v in out.items(): print(k, {a:b for a,b in v.items() if a!='examples'}, v.get('examples',[])[:3])
