"""Check every file of the package against SHA256SUMS.txt, on any platform, without external tools.

Usage (from anywhere):  python3 -I autodry/reproduce/verify_integrity.py
Exit status 0 when every listed file is present with the listed hash and no file outside the list is present
(SHA256SUMS.txt itself excepted); 1 otherwise.
"""
import hashlib, os, sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main():
    listed = {}
    with open(os.path.join(PKG, "SHA256SUMS.txt"), "rb") as f:
        for n, raw in enumerate(f, 1):
            line = raw.decode("utf-8").rstrip("\n")
            if line.endswith("\r"):
                print(f"SHA256SUMS.txt line {n} ends in CR: line endings were converted on checkout")
                return 1
            digest, name = line[:64], line[66:]
            if len(digest) != 64 or line[64:66] not in ("  ", " *"):
                print(f"SHA256SUMS.txt line {n} is malformed")
                return 1
            listed[name] = digest
    present = set()
    for root, dirs, files in os.walk(PKG):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for fn in files:
            rel = os.path.relpath(os.path.join(root, fn), PKG).replace(os.sep, "/")
            if rel != "SHA256SUMS.txt":
                present.add(rel)
    ok = bad = missing = 0
    for name, digest in sorted(listed.items()):
        path = os.path.join(PKG, *name.split("/"))
        if not os.path.isfile(path):
            print(f"MISSING  {name}")
            missing += 1
        elif sha256(path) != digest:
            print(f"FAILED   {name}")
            bad += 1
        else:
            ok += 1
    unlisted = sorted(present - set(listed))
    for name in unlisted:
        print(f"UNLISTED {name}")
    print(f"{ok} OK, {bad} failed, {missing} missing, {len(unlisted)} unlisted (of {len(listed)} listed files)")
    return 0 if bad == missing == len(unlisted) == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
