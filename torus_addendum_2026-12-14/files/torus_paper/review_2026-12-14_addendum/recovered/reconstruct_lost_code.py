"""Rebuild, byte for byte, three TORUS code states that the freeze records name but that were not kept.

Each state is derived from a later version in the package by reversing the changes that the later version's own
notes document. A state is accepted only if its SHA-256 equals the hash in the freeze record. For SHA-256, equal
hashes mean identical bytes, so an accepted file is the frozen original, not an approximation.

usage:  python3 reconstruct_lost_code.py TORUS_DIR OUT_DIR
        TORUS_DIR is the torus/ package folder (version 2.0.0); OUT_DIR receives the rebuilt files.
"""
import hashlib, os, sys

V43 = 'f50f50498d4c3fc65f45007380c59e56c5b348d5e5203077a9d360c26497ad35'    # lie/biomodels_torus.py, engine v4.3
OS031 = '94003284d48bbd424ceca37b6375b02c5513293498e8c23413814d179b88709d'  # review_2026-12-01/ode_scaling.py, v0.3.1
TARGETS = {
    'biomodels_torus_v4_2.py': ('8032cd1b8c4ee0cd1e12cb0d54e4cd193b7b398de087c58bd3cd785ad1be745a', 'lie/TORUS_FREEZE_v4_2.sha256'),
    'biomodels_torus_v4_1.py': ('420fd40b7b20491cb5db354f436842d5980abce723c72fffa99e2a8791853cad', 'lie/TORUS_FREEZE_v4_1.sha256'),
    'ode_scaling_v0.3.py': ('516bc505dd8a2ff30dead372617400fcf7129cc2255c136ca28ec3388bd26c6c',
                            'torus_paper/review_2026-12-01/FREEZE_ITEM3_A1.txt (A1 revision v0.3)'),
}


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def read(path, expect):
    with open(path, encoding='utf-8', newline='') as f:
        text = f.read()
    if sha(text) != expect:
        sys.exit(f'{path} is not the packaged file (SHA-256 mismatch)')
    return text


def cut(text, start, end):
    """Remove text[start:end), located by the two marker strings; each marker must occur once."""
    assert text.count(start) == 1 and text.count(end) == 1
    return text[:text.index(start)] + text[text.index(end):]


def rebuild(torus):
    # Engine v4.3 -> v4.2. lie/TORUS_SPEC.md, "v4.3 (2026-10-12; robustness and download only, no analysis change)":
    # (1) the SVD falls back to LAPACK gesvd when numpy's gesdd does not converge; (2) the EBI downloader asks the
    # files API when {ID}_url.xml is absent. Reversed: drop _svd() and call numpy's SVD directly; drop the files-API
    # block and the urllib.parse import it needs; the version in the header goes back to v4.2.
    v43 = read(os.path.join(torus, 'lie/biomodels_torus.py'), V43)
    s = v43.replace('biomodels_torus.py (v4.3)', 'biomodels_torus.py (v4.2)', 1)
    s = cut(s, 'def _svd(', 'def download(')
    s = cut(s, '        if got is None and source in ("ebi", "both"):', '        if got is None and source in ("mirror", "both"):')
    s = s.replace('time, urllib.parse, urllib.request', 'time, urllib.request', 1)
    for new, old in [('U, s, Vt = _svd(A)', 'U, s, Vt = np.linalg.svd(A)'),
                     ('s = _svd(M, compute_uv=False)', 's = np.linalg.svd(M, compute_uv=False)'),
                     ('u_, sv, _ = _svd(P @ H)', 'u_, sv, _ = np.linalg.svd(P @ H)')]:
        assert s.count(new) == 1
        s = s.replace(new, old)
    v42 = s

    # Engine v4.2 -> v4.1. lie/TORUS_SPEC.md, "v4.2": nullspace() had used a purely relative rank tolerance
    # (tol x sigma_max); v4.2 gave it the same absolute floor as nrank(). Reversed, with the version in the header.
    line42 = '    r = int((s > tol * max(1.0, smax)).sum())     # v4.2: same absolute floor as nrank (tiny rows are not constraints)\n'
    assert v42.count(line42) == 1
    v41 = v42.replace('biomodels_torus.py (v4.2)', 'biomodels_torus.py (v4.1)', 1).replace(line42, '    r = int((s > tol * smax).sum())\n')

    # ode_scaling.py v0.3.1 -> v0.3. Its own docstring: "v0.3.1: the non-rationality reason is chosen
    # deterministically", by sorting the atoms that were iterated in set order. Reversed.
    o = read(os.path.join(torus, 'torus_paper/review_2026-12-01/ode_scaling.py'), OS031)
    for new, old in [('v0.3.1: the non-rationality reason is chosen deterministically.\n', ''),
                     ('    for p in sorted(f.atoms(sp.Pow), key=str):        # sorted: set order varies between runs (v0.3.1)\n',
                      '    for p in f.atoms(sp.Pow):\n'),
                     ('    for g in sorted(f.atoms(sp.Function), key=str):\n', '    for g in f.atoms(sp.Function):\n')]:
        assert o.count(new) == 1
        o = o.replace(new, old)
    return {'biomodels_torus_v4_2.py': v42, 'biomodels_torus_v4_1.py': v41, 'ode_scaling_v0.3.py': o}


def main(torus, out):
    os.makedirs(out, exist_ok=True)
    ok = True
    for name, text in rebuild(torus).items():
        want, where = TARGETS[name]
        got = sha(text)
        status = 'IDENTICAL to the frozen file' if got == want else 'NOT identical (rejected)'
        print(f'{name:<26} {got}  {status}; hash named in {where}')
        if got == want:
            with open(os.path.join(out, name), 'w', encoding='utf-8', newline='') as f:
                f.write(text)
        ok &= got == want
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
