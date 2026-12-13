# TORUS — corrective amendment CA-1 v1.0 — erratum E1

11 December 2026. Written on the owner's instruction of that day. **The frozen file is not edited** and its freeze
record still verifies (`TORUS_CORRECTIVE_AMENDMENT_CA1_v1.0.md`, SHA-256 `4620fff1e70fc4115becec4a0c54694d8ce35c931660f4a6643a91d441c7ea9b`).
This note corrects two references in it. It changes no specification, no acceptance check, no owner choice and no
audit action. It does not reopen the amendment.

## E1.1 Title line

Line 1 of the frozen file ends "— DRAFT v0.8". The status line (line 3) governs: the text is **CA-1 v1.0, frozen on
11 December 2026**. The title line is a leftover of the draft from which v1.0 was frozen; v1.0 differs from draft
v0.8 in the status line only.

## E1.2 Table references in the audit (Section 4)

In the post-patch-10 manuscript the tables are, in order:

| Number | Label | Content | File |
|---|---|---|---|
| Table 1 | `tab:functionals` | linear functionals imposed by typed measurements | `torus_methods.tex` |
| Table 2 | `tab:exclusions` | models not analysed in the EBI cohort | `torus_methods.tex` |
| Table 3 | `tab:ladder` | census of 626 curated BioModels | `torus_results.tex` |
| Table 4 | `tab:bm2a` | exception audit of the 12 models | `torus_results.tex` |
| Table 5 | `tab:bm2b` | completeness against StructuralIdentifiability.jl | `torus_results.tex` |

Five audit rows cite "Table 2" where the census table, **Table 3 (`tab:ladder`)**, is meant:

| Row | Frozen wording | Read as |
|---|---|---|
| 6 | "Table 2, steady, rows 1–2 (622; 608)" | Table 3, steady column, rows 1–2 |
| 7 | "Table 2, steady, row 3 (264)" | Table 3, steady column, row 3 |
| 8 | "Table 2, steady, row 4 (600, 95.8%) and row 5 (18, 2.9%)" | Table 3, steady column, rows 4 and 5 |
| 19 | "Table 2, last row (5; IQR 3–12)" | Table 3, last row |
| 22 | "Table 2 caption" | Table 3 caption |

The figures quoted in those rows (622, 608, 264, 600, 18, the median of 5) are census figures, so the intended
table is not in doubt. Table 2, the exclusions table, is not touched by any audit row. The references to Table 1
(Section 1 and audit row 4) are correct. Patch 11 should address tables by label, not by number.

## E1.3 Scope

Nothing else in CA-1 v1.0 is corrected here. Readings made while implementing Section 2 are listed separately in
`ENGINE_v4_5_IMPLEMENTATION_NOTE.md`; they are for the owner's review and are not errata.
