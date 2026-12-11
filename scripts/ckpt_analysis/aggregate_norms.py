import argparse
import json
import math
import re
from collections import defaultdict

LAYER_RE = re.compile(r"^language_model\.model\.layers\.(\d+)\.(.+)$")

MODULE_NAMES = {
    "self_attn.q_proj_moe_gen.weight": "q_proj",
    "self_attn.k_proj_moe_gen.weight": "k_proj",
    "self_attn.v_proj_moe_gen.weight": "v_proj",
    "self_attn.o_proj_moe_gen.weight": "o_proj",
    "self_attn.q_norm_moe_gen.weight": "q_norm",
    "self_attn.k_norm_moe_gen.weight": "k_norm",
    "mlp_moe_gen.gate.weight": "router",
    "mlp_moe_gen.expert_bias": "expert_bias",
    "mlp_moe_gen.shared_expert.gate_up_proj.weight": "shared_gate_up",
    "mlp_moe_gen.shared_expert.down_proj.weight": "shared_down",
    "mlp_moe_gen.experts.gate_up_proj": "experts_gate_up",
    "mlp_moe_gen.experts.down_proj": "experts_down",
    "input_layernorm_moe_gen.weight": "input_ln",
    "post_attention_layernorm_moe_gen.weight": "post_attn_ln",
}


def new_acc() -> dict:
    return {"numel": 0, "sumsq": 0.0, "sum": 0.0, "min": math.inf, "max": -math.inf, "absmax": 0.0}


def add(acc: dict, s: dict) -> None:
    acc["numel"] += s["numel"]
    acc["sumsq"] += s["sumsq"]
    acc["sum"] += s["sum"]
    acc["min"] = min(acc["min"], s["min"])
    acc["max"] = max(acc["max"], s["max"])
    acc["absmax"] = max(acc["absmax"], s["absmax"])


def new_pair() -> dict:
    return {"net": new_acc(), "ema": new_acc(), "diff_sumsq": 0.0, "dot": 0.0}


def add_pair(p: dict, r: dict) -> None:
    add(p["net"], r["net"])
    add(p["ema"], r["ema"])
    p["diff_sumsq"] += r["diff_sumsq"]
    p["dot"] += r["dot"]


def finish_acc(a: dict) -> dict:
    n = a["numel"]
    return {
        "numel": n,
        "norm": math.sqrt(a["sumsq"]),
        "rms": math.sqrt(a["sumsq"] / n) if n else 0.0,
        "mean": a["sum"] / n if n else 0.0,
        "min": a["min"],
        "max": a["max"],
        "absmax": a["absmax"],
    }


def finish_pair(p: dict) -> dict:
    net, ema = finish_acc(p["net"]), finish_acc(p["ema"])
    denom = net["norm"] * ema["norm"]
    return {
        "net": net,
        "ema": ema,
        "diff_norm": math.sqrt(p["diff_sumsq"]),
        "rel_diff": math.sqrt(p["diff_sumsq"]) / net["norm"] if net["norm"] else 0.0,
        "cos": p["dot"] / denom if denom else 0.0,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--records", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--checkpoint", required=True)
    args = ap.parse_args()

    tensors: dict[str, dict] = defaultdict(new_pair)
    parts: dict[tuple[str, str], dict] = defaultdict(new_pair)
    experts: dict[tuple[int, str, int], dict] = defaultdict(new_pair)
    full_shape: dict[str, list[int]] = {}
    chunks: dict[str, int] = defaultdict(int)
    n_tasks = 0
    with open(args.records) as f:
        for line in f:
            n_tasks += 1
            for r in json.loads(line)["records"]:
                fqn = r["fqn"]
                full_shape[fqn] = r["full"]
                chunks[fqn] += 1
                add_pair(tensors[fqn], r)
                for part in ("gate", "up"):
                    if part in r:
                        add_pair(parts[(fqn, part)], r[part])
                m = LAYER_RE.match(fqn)
                if m and MODULE_NAMES.get(m.group(2), "").startswith("experts_"):
                    layer, mod = int(m.group(1)), MODULE_NAMES[m.group(2)]
                    if r["sizes"][0] != 1:
                        raise RuntimeError(f"expert chunk spans {r['sizes'][0]} experts: {fqn}")
                    e = r["offsets"][0]
                    add_pair(experts[(layer, mod, e)], r)
                    for part in ("gate", "up"):
                        if part in r:
                            add_pair(experts[(layer, f"experts_{part}", e)], r[part])

    out_tensors = {}
    layers: dict[int, dict] = defaultdict(dict)
    others = {}
    for fqn, p in tensors.items():
        fin = finish_pair(p)
        fin["shape"] = full_shape[fqn]
        fin["chunks"] = chunks[fqn]
        for part in ("gate", "up"):
            if (fqn, part) in parts:
                fin[part] = finish_pair(parts[(fqn, part)])
        out_tensors[fqn] = fin
        m = LAYER_RE.match(fqn)
        if m:
            mod = MODULE_NAMES.get(m.group(2))
            if mod is None:
                raise RuntimeError(f"unknown layer module {fqn}")
            layers[int(m.group(1))][mod] = fin
            for part in ("gate", "up"):
                if part in fin:
                    layers[int(m.group(1))][f"{mod.replace('_gate_up', '')}_{part}"] = fin[part]
        else:
            others[fqn] = fin

    expert_table: dict[str, dict[str, list[list[float]]]] = {}
    n_layers = max(layers) + 1 if layers else 0
    for (layer, mod, e), p in experts.items():
        fin = finish_pair(p)
        t = expert_table.setdefault(mod, {"net": [[None] * 128 for _ in range(n_layers)], "ema": [[None] * 128 for _ in range(n_layers)], "rel_diff": [[None] * 128 for _ in range(n_layers)]})
        t["net"][layer][e] = fin["net"]["norm"]
        t["ema"][layer][e] = fin["ema"]["norm"]
        t["rel_diff"][layer][e] = fin["rel_diff"]

    total = new_pair()
    for p in tensors.values():
        add_pair(total, p)
    summary = {
        "checkpoint": args.checkpoint,
        "n_tasks": n_tasks,
        "n_tensors": len(out_tensors),
        "total": finish_pair(total),
        "layers": [layers[i] for i in range(n_layers)],
        "others": others,
        "experts": expert_table,
    }
    with open(args.out, "w") as f:
        json.dump(summary, f)
    print(f"tasks={n_tasks} tensors={len(out_tensors)} layers={n_layers} params={summary['total']['net']['numel']:,} total_norm={summary['total']['net']['norm']:.2f}")


if __name__ == "__main__":
    main()
