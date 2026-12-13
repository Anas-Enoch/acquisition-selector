"""TORUS cohort wrapper v0.2 — minimal tally over endpoint outputs (branch B3 of the owner directive of 2026-12-12).

A block without an interval ("no admissible configuration") is counted under its status and listed. It enters no sum and
no ratio, and no zero is written in its place. This is NOT the cohort aggregation of the protocol, which does not exist yet."""


def tally(blocks):
    """blocks: dict key -> endpoint output."""
    by, rows, without = {}, [], []
    sums = dict(sum_dim_g=0, sum_dim_h_low=0, sum_dim_h_high=0)
    for k in sorted(blocks):
        o = blocks[k]
        by[o["status"]] = by.get(o["status"], 0) + 1
        if o.get("interval_defined") is False or "dim_h" not in o or "regimes" not in o:
            without.append(k); rows.append(dict(key=k, status=o["status"], interval=None, R=None)); continue
        sums["sum_dim_g"] += len(o["g"]); sums["sum_dim_h_low"] += o["dim_h"][0]; sums["sum_dim_h_high"] += o["dim_h"][1]
        rows.append(dict(key=k, status=o["status"], interval=list(o["dim_h"]), R=o["regimes"]["O-alg/O-rel"]["R"]))
    return dict(blocks=len(blocks), by_status=by, with_interval=len(blocks) - len(without), without_interval=without, rows=rows, **sums)
