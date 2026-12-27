#!/usr/bin/env python3
"""dump_plan2.py [<rung> ...]: compact view of the ladder plan rows (lp/stack/plan_cal.json), read only.
Per row that has a run directory under lp/ladder/runs: rung, arm, L, h, steps, tokens_b, seqs, nodes, peak_lr, seed_from,
seed_step, kd_alpha, ref, stack, the row's option string from lp/stack/arms.tsv, and the FULL note. Writes nothing."""
import json
import os
import sys

U = "/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx"
PLAN = f"{U}/lp/stack/plan_cal.json"
ARMS = f"{U}/lp/stack/arms.tsv"
ROOT = f"{U}/lp/ladder"


def main():
    plan = json.load(open(PLAN))
    opts = {}
    for line in open(ARMS).read().splitlines():
        c = line.split("\t")
        if len(c) >= 2:
            opts[(c[1], c[0])] = c[2] if len(c) > 2 else ""
    rungs = sys.argv[1:] or ["q0", "q1", "q2", "q3"]
    for rung in rungs:
        print(f"===== {rung}")
        for r in plan:
            if r["rung"] != rung:
                continue
            has_dir = os.path.isdir(f"{ROOT}/runs/{r['name']}_qbk3")
            if not has_dir:
                continue
            f = {k: r.get(k) for k in ("L", "h", "steps", "tokens_b", "seqs", "nodes", "peak_lr", "seed_from", "seed_step",
                                       "kd_alpha", "ref", "stack", "pack_plan")}
            print(f"--- {rung} {r['arm']}")
            print("  fields:", json.dumps(f))
            print("  options:", opts.get((rung, r["arm"]), "<not in arms.tsv>"))
            print("  note:", r.get("note", ""))


if __name__ == "__main__":
    main()
