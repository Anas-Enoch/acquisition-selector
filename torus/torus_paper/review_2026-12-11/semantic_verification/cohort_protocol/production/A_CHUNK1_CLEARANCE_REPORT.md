# TORUS production audit — pass A, chunk 1: clearance report (D9 §C)

**Run:** driver v1.1 through `ops_d9/run_chunk_a1.py`: the frozen supervisor, a 2,400 s window, and clearance before
and after under operational supplement D9 v1 with amendment A1.
**Chunk:** launched 01:30:53Z; the window ended 02:10:53Z, after which no task started; the driver's end and the
checkpoint came at 02:11:25Z; clearance after the chunk at 02:11:27Z. Supervisor exit 0.
**Source:** the clearance report after the chunk, `A_chunk1_clearance_post.json`.

| D9 §C item | Result |
| --- | --- |
| Terminal records by kind and status (pass A) | 1,843 of 3,756, all `completed`: reconstruction 308, manifest 307, endpoint 614, steady 614 |
| Time limits, crashes | none. Component crashes 0, lost processes 0; no preflight or analysis time limits. |
| Open claims; quarantine | 0; 0 |
| Session inactivity | the chunk's session is empty on boot `0259426d…`; no unidentified process touching the audit |
| Execution ledger | 1 execution, closed by its own end line; 1 supervisor launch, paired; no malformed line |
| Cumulative charged time | 2,430.3 s, exact (conservative and supervisor estimates equal) |
| Remaining conservative budget | 83,969.7 s of 86,400 s |
| Bindings | hash `11e9abfb…` equals the pin; `verify` exit 0; driver v1.1 files equal their pre-run hashes; no mock variable |
| Checkpoint | the store and its evidence match the checkpoint written at 02:11:25Z |

The second chunk of pass A was launched at 02:17:26Z after a clear check before it. The audit continues through the
frozen sequence A → B → C → D without further approval while every check passes.

All scientific outcomes are kept as they come. This report gives counts only; no endpoint result is read or
interpreted at this stage.
