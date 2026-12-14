# Search for lost TORUS code and records, 14 December 2026

Before records were added to the TORUS repository, the author's Mac was searched for two things:

1. the 11 code and specification states that the freeze records of package 2.0.0 name, but that exist nowhere in the
   package (the 11 `MISMATCH` lines of its manifest check);
2. any record of amendment 3 of the BM2-B benchmark.

None was found. This file records what was searched, how and with what limits, so that "not found" can be checked.

## What was sought

**By SHA-256: the 11 lost states.**

| SHA-256 | File | Named in |
|---|---|---|
| `a37289ae18e3256b5ec2b89ece8a06c6020a78d47e96b9dd74471f82b64f52c4` | `biomodels_torus.py` (engine v2) | `lie/TORUS_FREEZE_v2.sha256` |
| `458c3a2326c41d682c3a8742c5c3cf58391b3594a409c33776dc3ee9087fa01b` | `biomodels_torus.py` (engine v3) | `lie/TORUS_FREEZE_v3.sha256` |
| `6d88e16c0ddd9150f8f8853a8a725c66ba17a8c7c92161a24d4f25151f3e7daa` | `biomodels_torus.py` (engine v3.1) | `lie/TORUS_FREEZE_v3_1.sha256` |
| `5697a32905f09691e18b317ec4c284358203603860d911807ab2b138983cb5a6` | `biomodels_torus.py` (engine v3.2) | `lie/TORUS_FREEZE_v3_2.sha256` |
| `2e230810dc5ce8e8b56a2a4847558305e8272e1d57b63fdc015c6229d75ad4f5` | `biomodels_torus.py` (engine v4) | `lie/TORUS_FREEZE_v4.sha256` |
| `420fd40b7b20491cb5db354f436842d5980abce723c72fffa99e2a8791853cad` | `biomodels_torus.py` (engine v4.1) | `lie/TORUS_FREEZE_v4_1.sha256` |
| `8032cd1b8c4ee0cd1e12cb0d54e4cd193b7b398de087c58bd3cd785ad1be745a` | `biomodels_torus.py` (engine v4.2) | `lie/TORUS_FREEZE_v4_2.sha256` |
| `0529aa759a830e2bd5c5378a7c4ba266c991565277ec39d0f39dd654091a530b` | `ode_scaling.py` | `torus_paper/review_2026-12-01/FREEZE_ITEM3_A1.txt` |
| `71e94ac46a87370e036763071737fecd7a239fba348419cbb60907f51f966170` | `ode_scaling.py` | `torus_paper/review_2026-12-01/FREEZE_ITEM3_A1.txt` |
| `516bc505dd8a2ff30dead372617400fcf7129cc2255c136ca28ec3388bd26c6c` | `ode_scaling.py` | `torus_paper/review_2026-12-01/FREEZE_ITEM3_A1.txt` |
| `a3cc49b1a85aeb9186ebd9fdd6aff9f7f3fefe1d6c2aea58c18479a3e565b11d` | `ODE_SCALING_SPEC_v0.1.md` | `torus_paper/review_2026-12-01/FREEZE_ITEM3_A1.txt` |

The freeze records also name 13 earlier states of the append-only specifications. These are not lost: each survives
as a line-boundary prefix of a packaged specification. One of them also survives as a file.
`TORUS_SPEC.md` as frozen with engine v4.3 is kept at `torus_paper/review_2026-11-30/pre_v44_20261130T012400Z/`, and
this addendum adds it. The freeze records further name two composite hashes, of the BM2-B and BM3 Julia input sets.
The manifest check recomputes these from the packaged files.

**By file name: any record of BM2-B amendment 3.** This means a BM2-B specification or freeze record that mentions
amendment 3. It also means the terminal record that the 14 October 2026 BM2-B status cites,
`sijl_user_local863/terminal_2026-10-13.txt`.

## Where and how

The search ran on 14 December 2026, between about 02:20 and 02:31 UTC. It used Python `hashlib` in the virtual
machine of the Claude desktop app on the author's Mac, with read-only access. Claude (Anthropic) carried it out at
the author's request.

Every `.py`, `.md`, `.txt`, `.sha256`, `.jl` and `.json` file under 5 MB was hashed. Every `.tar.gz`, `.tgz`, `.tar`,
`.tar.xz` and `.zip` archive under 500 MB was opened, and its `.py` and `.md` members were hashed. Virtual
environments, `.git` folders and the SBML cache folder were skipped.

| Location | Files hashed |
|---|---|
| `github.pathway` (the research repository) | 56,540 |
| `Documents` | 8,713 |
| `Desktop`, outside `github.pathway` | 6,975 |
| `Downloads` | 157 |
| `iCloud Drive (Archive)` | 19 |
| **All locations: 369 archives, 3,542 members** | **72,404** |

Files were also searched by name: `biomodels_torus*.py`, `ode_scaling*.py`, `ODE_SCALING_SPEC*.md`, `TORUS_SPEC*.md`,
`BM2B_*`, `*amend3*`, `terminal_2026-10-13*` and `sijl_user_local863`.

## Result

- None of the 11 lost states was found.
- No BM2-B amendment-3 specification, freeze record or terminal record was found.
- The BM2-B records that survive name amendments 1 and 2 only: `lie/bm2/BM2B_SPEC.md`, `BM2B_FREEZE.sha256`,
  `BM2B_FREEZE_amend1.sha256` and `BM2B_FREEZE_amend2.sha256`.
- Amendment 3 is described only in the final BM2-B status of 14 October 2026, which this addendum adds, and in the
  manuscript.

## What was not searched

- **The Trash.** macOS denied access.
- **Time Machine backups, external drives and other computers.** None was reachable.
- **The temporary cloud workspaces of earlier sessions.** These are not kept.

"Not found" therefore means not found in the places listed above.

## Preserved during this search

The build script of package 2.0.0, `build_rc.py` (SHA-256 `27bb1644…`), existed only in a temporary working folder of
the desktop app's virtual machine. It is now kept at
`torus_paper/review_2026-12-14_addendum/build_2.0.0/build_rc.py`, and this addendum adds it. The copy in
`torus_paper/review_2026-12-13_d17/tools/` is the release-candidate version (`38bc1f6a…`).

## Afterwards: three states rebuilt

After this search, three of the 11 states were rebuilt byte for byte from the packaged later versions:
- engine v4.2;
- engine v4.1;
- `ode_scaling.py` v0.3.

Each rebuilt file's SHA-256 equals its freeze-record hash. See
`files/torus_paper/review_2026-12-14_addendum/recovered/RECOVERY_RECORD.md` in this addendum. Eight states remain
lost.
