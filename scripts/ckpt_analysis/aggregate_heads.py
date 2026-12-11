import argparse
import glob
import json
import math


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--num_layers", type=int, default=94)
    ap.add_argument("--num_heads", type=int, default=64)
    args = ap.parse_args()

    keys = ("net_ss", "ema_ss", "diff_ss", "dot")
    acc = {p: {k: [[0.0] * args.num_heads for _ in range(args.num_layers)] for k in keys + ("net_absmax", "ema_absmax")} for p in "qkvo"}
    seen = set()
    for path in sorted(glob.glob(args.records)):
        with open(path) as f:
            for line in f:
                row = json.loads(line)
                if row["task_id"] in seen:
                    continue
                seen.add(row["task_id"])
                for r in row["records"]:
                    a = acc[r["proj"]]
                    for i in range(len(r["net_ss"])):
                        h = r["first_head"] + i
                        for k in keys:
                            a[k][r["layer"]][h] += r[k][i]
                        for k in ("net_absmax", "ema_absmax"):
                            a[k][r["layer"]][h] = max(a[k][r["layer"]][h], r[k][i])

    out = {"num_layers": args.num_layers, "num_heads": args.num_heads, "tasks": len(seen), "proj": {}}
    for p, a in acc.items():
        net = [[math.sqrt(v) for v in row] for row in a["net_ss"]]
        ema = [[math.sqrt(v) for v in row] for row in a["ema_ss"]]
        missing = sum(1 for row in a["net_ss"] for v in row if v == 0.0)
        if missing:
            raise RuntimeError(f"{p}: {missing} (layer, head) cells have no data")
        out["proj"][p] = {
            "net": net,
            "ema": ema,
            "rel_diff": [[math.sqrt(d) / n for d, n in zip(dr, nr)] for dr, nr in zip(a["diff_ss"], net)],
            "cos": [[x / (n * e) for x, n, e in zip(xr, nr, er)] for xr, nr, er in zip(a["dot"], net, ema)],
            "net_absmax": a["net_absmax"],
            "ema_absmax": a["ema_absmax"],
        }
    with open(args.out, "w") as f:
        json.dump(out, f)
    print(f"tasks={len(seen)} written {args.out}")


if __name__ == "__main__":
    main()
