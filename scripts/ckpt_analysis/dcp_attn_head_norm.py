import argparse
import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np

from dcp_frobenius_norm import fetch, load_item, s3_client, split_s3

ATTN_RE = re.compile(r"layers\.(\d+)\.self_attn\.([qkvo])_proj_moe_gen\.weight$")


def per_head(lines: np.ndarray, start: int, head_dim: int, reduce: str) -> list[float]:
    idx = (np.arange(lines.shape[0]) + start) // head_dim - start // head_dim
    out = np.zeros(idx[-1] + 1)
    (np.maximum if reduce == "max" else np.add).at(out, idx, lines)
    return out.tolist()


def item_record(it: dict, a: np.ndarray, b: np.ndarray, head_dim: int) -> dict:
    m = ATTN_RE.search(it["fqn"])
    layer, proj = int(m.group(1)), m.group(2)
    head_axis = 1 if proj == "o" else 0
    other = 1 - head_axis
    start = it["offsets"][head_axis]
    a64, b64 = a.astype(np.float64), b.astype(np.float64)
    d = a64 - b64
    return {
        "layer": layer,
        "proj": proj,
        "first_head": start // head_dim,
        "net_ss": per_head((a64 * a64).sum(axis=other), start, head_dim, "sum"),
        "ema_ss": per_head((b64 * b64).sum(axis=other), start, head_dim, "sum"),
        "diff_ss": per_head((d * d).sum(axis=other), start, head_dim, "sum"),
        "dot": per_head((a64 * b64).sum(axis=other), start, head_dim, "sum"),
        "net_absmax": per_head(np.abs(a64).max(axis=other), start, head_dim, "max"),
        "ema_absmax": per_head(np.abs(b64).max(axis=other), start, head_dim, "max"),
    }


def run_task(client, bucket: str, prefix: str, items: list[dict], head_dim: int) -> list[dict]:
    net_bufs = fetch(client, bucket, prefix, items, "net")
    ema_bufs = fetch(client, bucket, prefix, items, "ema")
    recs = []
    for j, it in enumerate(items):
        a = load_item(net_bufs.pop(j), it["sizes"])
        b = load_item(ema_bufs.pop(j), it["sizes"])
        recs.append(item_record(it, a, b, head_dim))
    return recs


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--num_shards", type=int, default=1)
    ap.add_argument("--workers", type=int, default=48)
    ap.add_argument("--head_dim", type=int, default=128)
    args = ap.parse_args()

    with open(args.tasks) as f:
        spec = json.load(f)
    bucket, prefix = split_s3(spec["model_dir"])
    tasks = []
    for t in spec["tasks"]:
        items = [it for it in t["items"] if ATTN_RE.search(it["fqn"])]
        if items and t["task_id"] % args.num_shards == args.shard:
            tasks.append({"task_id": t["task_id"], "items": items})
    os.makedirs(args.out_dir, exist_ok=True)
    rec_path = os.path.join(args.out_dir, f"heads_{args.shard:03d}.jsonl")
    done = set()
    if os.path.exists(rec_path):
        with open(rec_path) as f:
            for line in f:
                done.add(json.loads(line)["task_id"])
    todo = [t for t in tasks if t["task_id"] not in done]
    total = sum(it["net"][2] + it["ema"][2] for t in todo for it in t["items"])
    print(f"shard {args.shard}/{args.num_shards}: tasks={len(tasks)} done={len(done)} todo={len(todo)} bytes={total / 1e9:.1f} GB", flush=True)

    client = s3_client(args.workers)
    t0 = time.time()
    with open(rec_path, "a") as fout, ThreadPoolExecutor(args.workers) as ex:
        futs = {ex.submit(run_task, client, bucket, prefix, t["items"], args.head_dim): t for t in todo}
        for k, fut in enumerate(as_completed(futs), 1):
            t = futs[fut]
            fout.write(json.dumps({"task_id": t["task_id"], "records": fut.result()}) + "\n")
            fout.flush()
            if k % 50 == 0 or k == len(todo):
                print(f"{k}/{len(todo)} tasks, {(time.time() - t0) / 60:.1f} min", flush=True)
    print(f"shard {args.shard} finished in {(time.time() - t0) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
