# TORUS patch 6 (declarations) and reproduction package — record (2026-11-30)

## Patch 6 (`apply_fixes_6.py`, sha256 `73847f40…`)
- Applied at 01:41 UTC. `torus_main.tex` went from `d0347d9e…` to `163e1e0c…`; the original is in
  `pre_fix6_20261130T014138Z/`.
- Changes:
  - Funding: none.
  - Competing interests: none.
  - Data availability: BioModels, the cohort range, the CC0 release, and where the files and results are.
  - Code availability: the repository URL with folder `torus`, the README, and the v4.4 and v4.3 hashes.
  - Author contribution: a statement including the disclosure of AI assistance.
- Build: 24 pages, 0 errors, 0 undefined references, 0 overfull boxes, 0 BibTeX warnings. The output is
  `torus_full_2026-11-30_patch6.pdf`.

## Reproduction package
- **Location:** `torus/` in Anas-Enoch/acquisition-selector, which is a private repository.
  - Branch `torus`, commit `c9a1bde2…`: its parent is `main` (`ae1c71fc…`); the author is Anas Enoch and the committer is
    Claude; the commit is signed and verified; its tree is `75f37ce4…`. The message has no session link.
  - Pull request #2 (open, from `torus` into `main`, not merged). Its description has no session link.
- **History:**
  - The first branch, `torus-reproduction-package` (commit `808f564f…`, the same tree, whose message has the session
    link), was the head of pull request #1, now closed.
  - That branch was deleted and then restored on GitHub. Deleting it again is refused through Claude's GitHub access,
    so it has to be deleted on GitHub.
  - The intermediate commits `9d37e3a4…` and `eaf80744…` (the latter without a parent) are no longer on any branch.
- **Contents:** 128 files, 22 MB. `torus/MANIFEST.csv` gives the role, SHA-256 and licence of each file, and
  `torus/SHA256SUMS.txt` lists checksums.
- **Source:** built from `torus_package_src.tar.gz` (this folder), which has the files at their research-repository
  paths and the SBML archive `biomodels_cache_ebi_full.tar.xz` (sha256 `f683b137…`).
- **Checks:** see `torus/README.md`, Section 5. They ran in a fresh Linux environment with Python 3.13 and the
  pinned requirements.
