import argparse
import json
import os
import re
import struct
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np

from dcp_frobenius_norm import get_range, s3_client, split_s3

LAYER_RE = re.compile(r"^model\.language_model\.layers\.(\d+)\.(.+)$")
PLAIN = {
    "self_attn.q_proj.weight": "q_proj",
    "self_attn.k_proj.weight": "k_proj",
    "self_attn.v_proj.weight": "v_proj",
    "self_attn.o_proj.weight": "o_proj",
    "self_attn.q_norm.weight": "q_norm",
    "self_attn.k_norm.weight": "k_norm",
    "mlp.gate.weight": "router",
    "input_layernorm.weight": "input_ln",
    "post_attention_layernorm.weight": "post_attn_ln",
}
EXPERT = {"mlp.experts.gate_up_proj": "gate_up", "mlp.experts.down_proj": "down"}
FINAL = "model.language_model.norm.weight"


def bf16_to_f32(buf: bytes) -> np.ndarray:
    return (np.frombuffer(buf, dtype="<u2").astype(np.uint32) << 16).view(np.float32)


def read_header(client, bucket: str, key: str) -> tuple[int, dict]:
    n = struct.unpack("<Q", get_range(client, bucket, key, 0, 8))[0]
    return 8 + n, json.loads(get_range(client, bucket, key, 8, 8 + n))


def build_tasks(client, bucket: str, prefix: str) -> list[dict]:
    index = json.loads(client.get_object(Bucket=bucket, Key=prefix + "model.safetensors.index.json")["Body"].read())["weight_map"]
    files = sorted({f for k, f in index.items() if k.startswith("model.language_model.layers.") or k == FINAL})
    tasks = []
    for f in files:
        base, header = read_header(client, bucket, prefix + f)
        for name, meta in sorted(header.items()):
            if name == "__metadata__":
                continue
            if meta["dtype"] != "BF16":
                raise RuntimeError(f"{name}: dtype {meta['dtype']}")
            a, b = meta["data_offsets"]
            if name == FINAL:
                tasks.append({"file": f, "name": name, "kind": "final", "a": base + a, "b": base + b, "shape": meta["shape"]})
                continue
            m = LAYER_RE.match(name)
            if not m:
                continue
            layer, rest = int(m.group(1)), m.group(2)
            if rest in PLAIN:
                tasks.append({"file": f, "name": name, "kind": "plain", "layer": layer, "module": PLAIN[rest], "a": base + a, "b": base + b, "shape": meta["shape"]})
            elif rest in EXPERT:
                n_exp = meta["shape"][0]
                per = (b - a) // n_exp
                for e in range(n_exp):
                    tasks.append({"file": f, "name": name, "kind": EXPERT[rest], "layer": layer, "expert": e,
                                  "a": base + a + e * per, "b": base + a + (e + 1) * per, "shape": meta["shape"][1:]})
    return tasks


def run_task(client, bucket: str, prefix: str, t: dict, head_dim: int) -> dict:
    x = bf16_to_f32(get_range(client, bucket, prefix + t["file"], t["a"], t["b"])).reshape(t["shape"]).astype(np.float64)
    rec = {k: t[k] for k in ("name", "kind", "layer", "module", "expert", "shape") if k in t}
    if t["kind"] == "gate_up":
        half = x.shape[1] // 2
        rec["gate_ss"] = float(np.square(x[:, :half]).sum())
        rec["up_ss"] = float(np.square(x[:, half:]).sum())
        rec["gate_absmax"] = float(np.abs(x[:, :half]).max())
        rec["up_absmax"] = float(np.abs(x[:, half:]).max())
        return rec
    sq = np.square(x)
    rec["ss"] = float(sq.sum())
    rec["absmax"] = float(np.abs(x).max())
    rec["numel"] = int(x.size)
    module = t.get("module")
    if module in ("q_proj", "k_proj", "v_proj"):
        rec["head_ss"] = sq.reshape(-1, head_dim, x.shape[1]).sum(axis=(1, 2)).tolist()
        rec["head_absmax"] = np.abs(x).reshape(-1, head_dim, x.shape[1]).max(axis=(1, 2)).tolist()
    elif module == "o_proj":
        rec["head_ss"] = sq.reshape(x.shape[0], -1, head_dim).sum(axis=(0, 2)).tolist()
        rec["head_absmax"] = np.abs(x).reshape(x.shape[0], -1, head_dim).max(axis=(0, 2)).tolist()
    elif module == "router":
        rec["row_ss"] = sq.sum(axis=1).tolist()
    return rec


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prefix", required=True)
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--shard", type=int, required=True)
    ap.add_argument("--num_shards", type=int, required=True)
    ap.add_argument("--workers", type=int, default=32)
    ap.add_argument("--head_dim", type=int, default=128)
    args = ap.parse_args()

    bucket, prefix = split_s3(args.prefix)
    client = s3_client(args.workers)
    tasks = build_tasks(client, bucket, prefix)[args.shard :: args.num_shards]
    os.makedirs(args.out_dir, exist_ok=True)
    out_path = os.path.join(args.out_dir, f"hf_{args.shard:03d}.jsonl")
    done = set()
    if os.path.exists(out_path):
        with open(out_path) as f:
            for line in f:
                r = json.loads(line)
                done.add((r["name"], r.get("expert")))
    todo = [t for t in tasks if (t["name"], t.get("expert")) not in done]
    print(f"shard {args.shard}: {len(tasks)} tasks, {len(todo)} to do", flush=True)
    lock = threading.Lock()
    with open(out_path, "a") as out, ThreadPoolExecutor(args.workers) as pool:
        futures = [pool.submit(run_task, client, bucket, prefix, t, args.head_dim) for t in todo]
        for i, fut in enumerate(as_completed(futures), 1):
            rec = fut.result()
            with lock:
                out.write(json.dumps(rec) + "\n")
                out.flush()
            if i % 200 == 0:
                print(f"shard {args.shard}: {i}/{len(todo)}", flush=True)
    print(f"shard {args.shard}: done", flush=True)


if __name__ == "__main__":
    main()
