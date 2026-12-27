#!/usr/bin/env python3
"""dump_plan.py: the full notes of the ladder plan rows (lp/stack/plan_cal.json), read only.
Prints one line per row: rung <TAB> arm <TAB> name <TAB> seed_from <TAB> other plan fields <TAB> note.
Writes nothing."""
import json
import sys

PLAN = "/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx/lp/stack/plan_cal.json"


def main():
    plan = json.load(open(PLAN))
    rungs = sys.argv[1:] or sorted({r["rung"] for r in plan})
    keys = sorted({k for r in plan for k in r})
    print("# plan keys:", " ".join(keys))
    for rung in rungs:
        for r in plan:
            if r["rung"] != rung:
                continue
            other = {k: v for k, v in r.items() if k not in ("rung", "arm", "name", "note", "seed_from")}
            small = {k: (v if len(str(v)) < 200 else str(v)[:200] + "...") for k, v in other.items()}
            print("\t".join([rung, str(r.get("arm")), str(r.get("name")), str(r.get("seed_from")), json.dumps(small), r.get("note", "")]))


if __name__ == "__main__":
    main()
