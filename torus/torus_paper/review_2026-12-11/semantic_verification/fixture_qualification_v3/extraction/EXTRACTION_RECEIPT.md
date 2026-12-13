# Julia extraction: receipt (A3, section 4)

12 December 2026. Made by the owner on his Mac at 01:40 UTC, with `~/.juliaup/bin/julia --startup-file=no
julia/extract_models.jl julia_extraction_v3.jsonl fixtures/files/*.jl` from `fixture_qualification_v3`.

| Field | Value |
| --- | --- |
| file | `julia_extraction_v3.jsonl`, 13 lines, SHA-256 `c6b61d3dc569fba2d75a9559904ee0d011a588b475b450f5c1ef8ecdece361c3` |
| Julia | 1.13.1 |
| active project | `/Users/nour/.julia/environments/v1.13/Project.toml` (the environment of the BM2-B runs) |
| Project.toml | `8051cf63ef0a6c80e84d20083c66e143e02df2c901811f915722f4da8f1ff654` |
| Manifest.toml | `e6f3fd8b9246876d4b24506201f9922c461569fcb7a84743dfa982bd238625e1` |
| StructuralIdentifiability / AbstractAlgebra / Nemo | 0.5.34 / 0.50.3 / 0.56.2 |
| script | `72d3cdc5b5483b6601a5e55b475791b2e822f0684b96bee2e29074115c032976` (= extraction script v3) |
| records | 12 of 12 with status ok; each file hash equals the fixture file's hash |

Reader check before the harness hash: every record was read by `sv_export.julia_view` without change. Exponent
vectors arrive as integers (the development emulation wrote strings); the reader converts with `int()` and needs no
correction. No change to the script or to the reader.

Owner's decision before the hash (01:4x UTC): A3 section 1.2 kept (`U_r` from the SBML file alone).
