# TORUS manuscript, patch 12: report

11 December 2026. Applies the owner's decisions of 20:35 on patch 11. No commit, no push, no package.

One hash-gated script, 15 replacements in four TeX files and the bibliography, from the post-patch-11 sources.
`torus_intro.tex` and `torus_supplement.tex` are unchanged.

| Decision | Applied |
| --- | --- |
| Proposition 2 | Sect. 3.3: "gives no bound on the rank that the measurements support" replaced by the owner's two sentences, verbatim. One sentence before them defines "observational rank" (the rank of a panel's observational constraints). |
| BIOMD 579 | Sect. 4.2: "This omission is not neutral." deleted. The measured facts (timeout under v4.5, 97 of 167 blocked in the exploratory run, maximum 74 among the 625) are unchanged. |
| 323 count | Table 3 cell is "323 of 625 (51.7%)"; footnote 2 and Sect. 5.5 state that it is the exact count under the reduced formal constraints and, read observationally and conditional on existence, a lower bound. |
| Abstract | "full calibration identified 97 additional parameter instances across the other 25 models". To stay at 242 words: "recurring design question" became "recurring question" and "its selection is myopic" became "selection is myopic". |
| Tanburn et al. | New paragraph in Sect. 7.2; one sentence in Sect. 2.4; bibliography entry `tanburn2025` (arXiv:2512.13455, version 1). |

## Three things in this patch that go beyond the literal instruction

1. **608 is worded like 323.** Table 3 cell "608 (97.1%)" without "≥"; footnote 1 and Sect. 5.5 say it is the count
   under the formal concentration constraints and an observational lower bound. Leaving "≥ 608" next to a bare "323"
   would have read as if only one of the two were a bound.
2. **Sect. 2.4 now attributes the observation.** Two accounts of the preprint by a fetch tool say that it states, in
   its Introduction and Section 2.1 and with the example of Section 4.6, that a model can have more scaling symmetries
   than fundamental physical units. Sect. 2.4 therefore says the observation is not new here and cites the preprint;
   Sect. 7.2 says the same and keeps the repository-scale count as what this paper adds.
3. **The desr run.** Sect. 7.2 states that the desr lattices were computed with version 0.1 (commit cbebb5db, 2018),
   ported to Python 3, and not with a later release. This matches the existing `desr` bibliography entry.

## Limits of the check on Tanburn et al.

- Title, six authors, arXiv identifier and version come from two accounts of the arXiv PDF given by a fetch tool and
  from one search listing. One web search found no journal version.
- The content statements (units and scaling symmetries; more symmetries than units; initial conditions; prescribed
  invariants; rational first-order systems) rest on those accounts and on the owner's reading of Sections 2.1 and
  3.3–3.5. The PDF text itself was not read in this session. The sentence "note that a model can have more independent
  scaling symmetries than fundamental units" should be checked against the preprint's Introduction before submission.
- According to the same account, the preprint attributes that observation to an earlier author (Meinsma). That source
  was not read and is not cited.

## Verification

Compilation: main text 33 pages, supplement 5 pages, no undefined citation or reference, no overfull box.
`check_patch12_numbers.py`: 94 checks pass (the 68 record facts of patch 11 with updated phrases, 8 phrases that must
be present, 17 that must be absent, the abstract length of 242 words).
