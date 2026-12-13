# D16 reference check: the three references added in D15

13 December 2026, under D16 item A. Each attributed statement was checked against the original publication. For Hubert and Sedoglavic this check used the paper's own text, not a summary.

## Hubert and Sedoglavic 2006 (`hubert2006`)

**Record**
- Title: "Polynomial time nondimensionalisation of ordinary differential equations via their Lie point symmetries".
- DOI 10.48550/arXiv.cs/0604060. The DataCite record matches on title, authors and year. It is an arXiv preprint, and no published version is linked.

**What was read**
- The full text of the arXiv PDF (17 pages, dated February 2006), obtained as text from `https://arxiv.org/pdf/cs/0604060`.
- SHA-256 of the extracted text used for this check: `bf8c469d516e0034eaaad113ddcde78c9d0a9b39ae76e91ffea9c452054c2a8b`. The text is not redistributed here.

| Statement in the manuscript (Sect. 4.6) | Where the paper supports it | Status |
|---|---|---|
| Hubert and Sedoglavic compute the infinitesimal generators of scaling and translation symmetries as the kernel of a linear system. | Sect. 4.1, opening paragraph: computing the symmetry groups reduces to the kernel of an n × (n + ℓ + 1) matrix over K(t, X, Θ). Sect. 1.2, Theorem 1: dilatations and translations. | supported |
| The system is specialised at generic values of the coordinates. | Remark 9: the vector space is defined over a constant field, so t, X and Θ can be specialised to generic values. Repeated specialisation gives a square system, whose kernel is found by Gaussian elimination (paragraph after Remark 9; proof sketch of Proposition 1). | supported. The paper says "generic"; "random" appears in its Remark 15. |
| An unfortunate specialisation can yield spurious symmetries. | Remark 10. | supported |
| Computed symmetries are tested on the original system. | Remark 10: evaluating the computed symmetries on the original system shows whether each is an artefact. | supported |
| A specialisation can only enlarge the kernel; reduction modulo a prime; comparison with a known subspace. | Not in the paper. The manuscript now marks these as standard linear algebra, not taken from it. | marked as not attributed |

**Change made**
- Sect. 4.6 now cites `\cite[Sect.~4.1, Remarks~9 and~10]{hubert2006}`.
- The wording was aligned with the paper: "generic values" replaces "random specialisations", and the D15 phrase "a poor choice can only add spurious solutions" was removed.
- The bibliography comment records this check.

## Welsh et al. 2023 (`welsh2023`) and Hoops et al. 2006 (`hoops2006`)

**What the manuscript says.** Both are cited only to identify the reference simulators of the audit's Layer 1.

**Check against PubMed:**
- PMID 36478036 (https://doi.org/10.1093/bioinformatics/btac770): libRoadRunner 2.0, a library for simulating SBML models.
- PMID 17032683 (https://doi.org/10.1093/bioinformatics/btl485): COPASI, a biochemical simulator.

**What the papers do not support**
- Neither paper documents the versions used by the audit, libRoadRunner 2.12.0 and COPASI 4.49.313.
- The manuscript takes those versions from the audit's qualification and test environment records. It says that the production records do not record them.
