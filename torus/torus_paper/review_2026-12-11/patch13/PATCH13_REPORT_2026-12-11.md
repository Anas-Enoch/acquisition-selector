# TORUS manuscript, patch 13: report

11 December 2026. Applies the owner's citation refinement of 20:49. No commit, no push, no package.

Five replacements in `torus_methods.tex`, `torus_discussion.tex` and `torus_references.bib`, hash-gated from the
post-patch-12 sources. Main file, introduction, results and supplement are unchanged.

| Item | Applied |
| --- | --- |
| Sect. 2.4, Meinsma | Cited as `\cite[Sect.~5 and Example~5.5]{meinsma2019}` for the distinction between scalings read from a mathematical relation and scalings induced by prescribed units. |
| Sect. 2.4, Tanburn et al. | Cited for the explicit statement, for rational ODE systems and with a worked example, that a model can have more independent scaling symmetries than fundamental physical units. |
| Empirical contribution | Sect. 2.4 and Sect. 7.2 describe the BioModels counts as the empirical contribution and claim no priority over earlier repository-scale studies. |
| Bibliography | `meinsma2019`: G. Meinsma, Dimensional and scaling analysis, SIAM Review 61(1), 159-184 (2019), DOI 10.1137/16M1107127. |
| Kept from patch 12 | 608 and 323 as exact formal counts with their footnotes; desr version 0.1, commit cbebb5db, Python 3 port. |

## Check on the Meinsma reference

- Crossref record of the DOI: title, author, journal, volume, issue, pages and year agree; no correction or
  retraction entry.
- Content: two accounts of the author's PDF by a fetch tool, plus the owner's reading. By those accounts Section 5
  contrasts the physical approach with the scaling approach, and Example 5.5 assigns dimensions to match the scaling
  properties of a relation. The accounts found no sentence in the paper stating that scalings can outnumber
  fundamental units. The manuscript therefore cites Meinsma for the distinction only and Tanburn et al. for the
  statement about numbers.

## Verification

Compilation: main text 33 pages, supplement 5 pages, no undefined citation or reference, no overfull box.
`check_patch13_numbers.py`: 99 checks pass (68 record facts, 13 phrases that must be present, 17 that must be absent,
abstract length 242 words).
