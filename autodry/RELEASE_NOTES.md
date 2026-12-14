# Release notes

## 1.0.0 (14 December 2026; not tagged, not released)

No tag, GitHub release or DOI exists. The author decides whether and when to create them.

Fixed:

- **Integrity check.** 1.0.0-rc1 listed `recomputation_21/code/__pycache__/model_py.cpython-313.pyc` in `SHA256SUMS.txt` and
  `MANIFEST.csv`. That compiled cache file was never committed and is not in any archive, so the check failed for every copy
  of rc1, including the rc1 zip. The entry is removed. `reproduce/verify_integrity.py` checks every file without external
  tools and also reports files that are not listed.
- **Absolute sandbox paths.** The archived scripts still load one another from `/home/claude/p3/code` and use
  `/tmp/_a09_scratch`; they stay byte-identical so that they match their logs, their `MANIFEST.txt` files and their
  archives. `reproduce/run_pipeline.py` copies them into a work directory, replaces the two prefixes in the copies only,
  records each replacement in `staging.csv`, runs every step in the recorded order and compares every output with the
  archived file.
- **Missing licence texts.** `LICENSE.md` referred to `../LICENSE_MIT.txt` and `../LICENSE_CC_BY_4.0.txt`, which were removed
  from this branch when it was separated from the acquisition paper. Both texts are now inside `autodry/`. The author
  confirmed the licence terms; `LICENSE.md` carries the corrected deposit statement (Dryad, CC0).
- **Citation metadata.** `CITATION.cff` gives version 1.0.0 and points to this package on branch `autodry`, not to the
  root of `acquisition-selector`, which holds the acquisition paper. `ZENODO_METADATA_DRAFT.json` is replaced by
  `.zenodo.json` at the root of the branch.
- **Fig 4 and the claim matrix.** `figures/Fig4.tif` is the Fig 4 of the submitted manuscript (18-ranking angles and the
  17-case TORC1 runs), built by `figures/make_fig4_r2.py` from two tables now in `figures/source/`. The rc1 Fig 4 and its
  PDF master are removed. `FINAL_CLAIM_EVIDENCE_MATRIX.csv` is the 38-row matrix of the submitted manuscript.
- **Environments.** `requirements.txt` adds openpyxl. `reproduce/environment-r.yml` and `reproduce/r-env-explicit-linux-64.txt`
  describe the R environment; `reproduce/python-freeze.txt` lists the Python packages of the replay.

Replayed: see README section 5 and `reproduce/replay_2026-12-14/`.

History: the four commits of this branch made before 14 December were rewritten with the author as author and committer.
Their trees are unchanged. Former identifiers: `5a92c0c` is now `e19dc1d`, `e38f68c` is now `51dfda4`, `bb8e82b` is now
`5aa380b`, `315a435` is now `901bd9c`. The tree of `901bd9c` is the rc1 package, file for file.

## 1.0.0-rc1 (release candidate, 8 December 2026; not tagged, not released)

This is the state proposed for a first release. No tag, GitHub release or DOI has been created.

Added since the first commit of this package:

- `archives/Paper_III_v0.6_review_evidence.zip`: solver tables, the archived replay log, and the rankings, results and
  logs of the six TORC1 runs. SHA-256 `cfada622de9648e3d1161a245c390a78a249a0715ce63200b9097aaa91604d74`, as listed in
  the release's own checksum file.
- `archives/paper3_bio_B3_2026-12-04.zip`: the annotation-version audit.
- `archives/autodry_kinetic_reproduction_v1.1_2026-12-03.zip`: the control reproduction. Its input folders hold
  placeholders only; no third-party file is included.
- `release_v0.6_records/`: README, human verification checklist and checksum file of the v0.6 compute release.
- `figures/`: Figs 1–4 rebuilt by one script from tables inside the package, with PDF masters.
- `FINAL_CLAIM_EVIDENCE_MATRIX.csv`: five claims now point to files in the package. Two remain untraced.

Before a release, the author decides: whether the repository becomes public, the licence terms in `LICENSE.md`, how
the 180 MB compute release is made available, and whether an archive with a DOI is created.
