import argparse
import json
import math

LAYER_MODULES = [
    "q_proj", "k_proj", "v_proj", "o_proj", "router",
    "shared_gate", "shared_up", "shared_down",
    "experts_gate", "experts_up", "experts_down",
    "q_norm", "k_norm", "input_ln", "post_attn_ln",
]
EXPERT_MODULES = ["experts_gate", "experts_up", "experts_down"]
SHAPE_MODULES = ["q_proj", "k_proj", "v_proj", "o_proj", "shared_gate_up", "shared_down", "experts_gate_up", "experts_down"]
FINAL_NORM = "language_model.model.norm_moe_gen.weight"


def sig(x, n: int = 5):
    if isinstance(x, float):
        if x == 0 or not math.isfinite(x):
            return x
        return float(f"{x:.{n}g}")
    if isinstance(x, list):
        return [sig(v, n) for v in x]
    if isinstance(x, dict):
        return {k: sig(v, n) for k, v in x.items()}
    return x


def checkpoint_view(label: str, summary_path: str, heads_path: str | None) -> dict:
    with open(summary_path) as f:
        summary = json.load(f)
    heads = None
    if heads_path:
        with open(heads_path) as f:
            heads = json.load(f)
        if heads["num_layers"] != len(summary["layers"]):
            raise RuntimeError(f"{heads_path} has {heads['num_layers']} layers, {summary_path} has {len(summary['layers'])}")
    return {
        "label": label,
        "checkpoint": summary["checkpoint"],
        "note": summary.get("note", ""),
        "layers": [{m: {"net": layer[m]["net"]["norm"], "ema": layer[m]["ema"]["norm"]} for m in LAYER_MODULES} for layer in summary["layers"]],
        "experts": {m: {"net": summary["experts"][m]["net"], "ema": summary["experts"][m]["ema"]} for m in EXPERT_MODULES},
        "heads": {"num_heads": heads["num_heads"], "proj": heads["proj"]} if heads else None,
        "final_norm": {b: summary["others"][FINAL_NORM][b]["norm"] for b in ("net", "ema")},
        "shapes": {m: summary["layers"][0][m].get("shape") for m in SHAPE_MODULES},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", action="append", required=True, help="key,label,summary.json[,heads.json]")
    ap.add_argument("--template", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--subtitle", required=True)
    ap.add_argument("--baseline", action="append", default=[], help="key,label,target_key[,target_key...]; repeatable")
    args = ap.parse_args()

    order, ckpts = [], {}
    for spec in args.ckpt:
        key, label, summary_path, *rest = spec.split(",")
        order.append(key)
        ckpts[key] = checkpoint_view(label, summary_path, rest[0] if rest else None)
    data = {"order": order, "ckpts": ckpts, "baselines": []}
    for spec in args.baseline:
        base_key, base_label, *targets = spec.split(",")
        unknown = [k for k in [base_key, *targets] if k not in ckpts]
        if unknown or not targets or base_key in targets:
            raise RuntimeError(f"--baseline needs known keys and at least one other target, got key={base_key} unknown={unknown} targets={targets}")
        if any(b["key"] == base_key for b in data["baselines"]):
            raise RuntimeError(f"--baseline {base_key} given twice")
        data["baselines"].append({"key": base_key, "label": base_label, "for": targets})
    with open(args.template) as f:
        html = f.read()
    html = (
        html.replace("__TITLE__", args.title)
        .replace("__SUBTITLE__", args.subtitle)
        .replace("__DATA__", json.dumps(sig(data), ensure_ascii=False, separators=(",", ":")))
    )
    with open(args.out, "w") as f:
        f.write(html)
    print(f"wrote {args.out} ({len(html) / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
