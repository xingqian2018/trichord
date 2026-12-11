import argparse
import glob
import json
import math

FINAL_NORM_KEY = "language_model.model.norm_moe_gen.weight"
PLAIN_MODULES = ["q_proj", "k_proj", "v_proj", "o_proj", "router", "q_norm", "k_norm", "input_ln", "post_attn_ln"]


def stat(ss: float | None, absmax: float | None = None, numel: int | None = None) -> dict:
    s = {"norm": None if ss is None else math.sqrt(ss), "absmax": absmax, "numel": numel}
    return {"net": s, "ema": s}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", required=True)
    ap.add_argument("--checkpoint", required=True)
    ap.add_argument("--note", default="")
    ap.add_argument("--num_layers", type=int, default=94)
    ap.add_argument("--num_heads", type=int, default=64)
    ap.add_argument("--num_experts", type=int, default=128)
    ap.add_argument("--summary_out", required=True)
    ap.add_argument("--heads_out", required=True)
    args = ap.parse_args()

    L, NH, E = args.num_layers, args.num_heads, args.num_experts
    plain: dict[tuple[int, str], dict] = {}
    expert = {k: [[None] * E for _ in range(L)] for k in ("experts_gate", "experts_up", "experts_down")}
    final = None
    gate_up_shape: tuple[int, int] = (0, 0)
    seen = set()
    for path in sorted(glob.glob(args.records)):
        with open(path) as f:
            for line in f:
                r = json.loads(line)
                key = (r["name"], r.get("expert"))
                if key in seen:
                    continue
                seen.add(key)
                if r["kind"] == "final":
                    final = r
                elif r["kind"] == "plain":
                    plain[(r["layer"], r["module"])] = r
                elif r["kind"] == "gate_up":
                    gate_up_shape = tuple(r["shape"])
                    expert["experts_gate"][r["layer"]][r["expert"]] = r["gate_ss"]
                    expert["experts_up"][r["layer"]][r["expert"]] = r["up_ss"]
                elif r["kind"] == "down":
                    expert["experts_down"][r["layer"]][r["expert"]] = r["ss"]

    missing = [(l, m) for l in range(L) for m in PLAIN_MODULES if (l, m) not in plain]
    missing += [(l, k, e) for k, g in expert.items() for l in range(L) for e in range(E) if g[l][e] is None]
    if final is None:
        missing.append("final_norm")
    if missing:
        raise RuntimeError(f"{len(missing)} missing records, first: {missing[:5]}")

    head_dim = plain[(0, "q_proj")]["shape"][0] // NH
    layers, heads = [], {p: {"net": [], "net_absmax": []} for p in "qkvo"}
    for l in range(L):
        layer = {}
        for m in PLAIN_MODULES:
            r = plain[(l, m)]
            ss, shape = r["ss"], list(r["shape"])
            if m in ("k_proj", "v_proj"):
                n_rep = NH // len(r["head_ss"])
                ss *= n_rep
                shape[0] *= n_rep
            layer[m] = {**stat(ss, r["absmax"], r["numel"]), "shape": shape}
        for p in "qkvo":
            r = plain[(l, f"{p}_proj")]
            n_rep = NH // len(r["head_ss"])
            heads[p]["net"].append([math.sqrt(r["head_ss"][h // n_rep]) for h in range(NH)])
            heads[p]["net_absmax"].append([r["head_absmax"][h // n_rep] for h in range(NH)])
        for k in ("shared_gate", "shared_up", "shared_down"):
            layer[k] = stat(None)
        layer["shared_gate_up"] = {**stat(None), "shape": None}
        for k, g in expert.items():
            layer[k] = stat(sum(g[l]))
        hidden, two_inter = gate_up_shape
        layer["experts_gate_up"] = {**stat(None), "shape": [E, two_inter, hidden]}
        layer["experts_down"]["shape"] = [E, hidden, two_inter // 2]
        layer["router"]["row_norm"] = [math.sqrt(v) for v in plain[(l, "router")]["row_ss"]]
        layers.append(layer)

    experts_out = {k: {"net": [[math.sqrt(v) for v in row] for row in g], "ema": None} for k, g in expert.items()}
    for v in experts_out.values():
        v["ema"] = v["net"]
    summary = {
        "checkpoint": args.checkpoint,
        "note": args.note,
        "layers": layers,
        "experts": experts_out,
        "others": {FINAL_NORM_KEY: stat(final["ss"], final["absmax"], final["numel"])},
    }
    for p in "qkvo":
        heads[p]["ema"] = heads[p]["net"]
        heads[p]["ema_absmax"] = heads[p]["net_absmax"]
    with open(args.summary_out, "w") as f:
        json.dump(summary, f)
    with open(args.heads_out, "w") as f:
        json.dump({"num_layers": L, "num_heads": NH, "head_dim": head_dim, "proj": heads}, f)
    print(f"wrote {args.summary_out} and {args.heads_out}")


if __name__ == "__main__":
    main()
