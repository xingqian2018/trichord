"""Partial sums of squares for the weight_norm record, computed from DCP byte ranges (numpy + boto3 only).

Each shard writes ``part_{shard:03d}.npz``; summing the parts and applying ``build_record.py`` gives the record
that WeightNormCallback writes during training.

Usage:
    python dcp_weight_norm.py --tasks tasks.json --out_dir parts --shard 0 --num_shards 8 --workers 64
"""

import argparse
import io
import json
import os
import re
import threading
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed

import boto3
import numpy as np
from botocore.config import Config
from botocore.exceptions import ConnectionClosedError, ReadTimeoutError, ResponseStreamingError

LAYER = re.compile(r"^language_model\.model\.layers\.(\d+)\.(.+)$")
ROW_SUMSQ = {"self_attn.q_proj_moe_gen.weight": "q_rows", "self_attn.k_proj_moe_gen.weight": "k_rows",
             "self_attn.v_proj_moe_gen.weight": "v_rows", "mlp_moe_gen.gate.weight": "router_rows"}
GAINS = {"self_attn.q_norm_moe_gen.weight": "q_norm_weight", "self_attn.k_norm_moe_gen.weight": "k_norm_weight",
         "input_layernorm_moe_gen.weight": "input_layernorm_weight",
         "post_attention_layernorm_moe_gen.weight": "post_attention_layernorm_weight"}


def s3_client(workers: int):
    cfg = Config(
        s3={"addressing_style": "path"},
        request_checksum_calculation="when_required",
        response_checksum_validation="when_required",
        max_pool_connections=workers * 2,
        retries={"max_attempts": 10, "mode": "adaptive"},
    )
    return boto3.Session(profile_name="gcs").client("s3", endpoint_url="https://storage.googleapis.com", config=cfg)


def get_range(client, bucket: str, key: str, a: int, b: int, attempts: int = 8) -> bytes:
    err: Exception = RuntimeError("no attempt")
    for k in range(attempts):
        try:
            body = client.get_object(Bucket=bucket, Key=key, Range=f"bytes={a}-{b - 1}")["Body"].read()
            if len(body) == b - a:
                return body
            err = RuntimeError(f"short read {key} [{a},{b}): {len(body)}")
        except (ReadTimeoutError, ConnectionClosedError, ResponseStreamingError) as e:
            err = e
        time.sleep(min(2**k, 30))
    raise err


def load_item(buf: bytes, sizes: list[int]) -> np.ndarray:
    with zipfile.ZipFile(io.BytesIO(buf)) as zf:
        data = [n for n in zf.namelist() if "/data/" in n and not n.endswith("/")]
        if len(data) != 1:
            raise RuntimeError(f"expected one storage in torch.save archive, got {data}")
        raw = zf.read(data[0])
    numel = int(np.prod(sizes)) if sizes else 1
    if len(raw) != numel * 4:
        raise RuntimeError(f"storage has {len(raw)} bytes, expected {numel * 4} for float32 {sizes}")
    return np.frombuffer(raw, dtype="<f4").reshape(sizes).astype(np.float64)


class Accumulator:
    def __init__(self) -> None:
        self.arrays: dict[str, np.ndarray] = {}
        self.lock = threading.Lock()

    def add(self, key: str, shape: tuple[int, ...], index: tuple, value: np.ndarray | float) -> None:
        with self.lock:
            if key not in self.arrays:
                self.arrays[key] = np.zeros(shape, dtype=np.float64)
            self.arrays[key][index] += value


def accumulate(acc: Accumulator, item: dict, x: np.ndarray, num_layers: int) -> None:
    fqn, off, full = item["fqn"], item["offsets"], item["full"]
    match = LAYER.match(fqn)
    if match is None:
        acc.add(f"other::{fqn}", (), (), float(np.dot(x.ravel(), x.ravel())))
        return
    layer, rest = int(match.group(1)), match.group(2)
    n0 = x.shape[0]
    rows = slice(off[0], off[0] + n0)
    if rest in ROW_SUMSQ:
        acc.add(ROW_SUMSQ[rest], (num_layers, full[0]), (layer, rows), np.square(x).sum(axis=1))
    elif rest == "self_attn.o_proj_moe_gen.weight":
        cols = slice(off[1], off[1] + x.shape[1])
        acc.add("o_cols", (num_layers, full[1]), (layer, cols), np.square(x).sum(axis=0))
    elif rest in GAINS:
        acc.add(GAINS[rest], (num_layers, full[0]), (layer, rows), x)
    elif rest == "mlp_moe_gen.experts.gate_up_proj":
        half = full[1] // 2
        row_sq = np.square(x).sum(axis=2)
        global_rows = np.arange(off[1], off[1] + x.shape[1])
        gate = row_sq[:, global_rows < half].sum(axis=1)
        up = row_sq[:, global_rows >= half].sum(axis=1)
        acc.add("expert_gate", (num_layers, full[0]), (layer, rows), gate)
        acc.add("expert_up", (num_layers, full[0]), (layer, rows), up)
    elif rest == "mlp_moe_gen.experts.down_proj":
        acc.add("expert_down", (num_layers, full[0]), (layer, rows), np.square(x).sum(axis=(1, 2)))
    elif rest == "mlp_moe_gen.shared_expert.gate_up_proj.weight":
        half = full[0] // 2
        row_sq = np.square(x).sum(axis=1)
        global_rows = np.arange(off[0], off[0] + n0)
        acc.add("shared_gate", (num_layers,), (layer,), float(row_sq[global_rows < half].sum()))
        acc.add("shared_up", (num_layers,), (layer,), float(row_sq[global_rows >= half].sum()))
    elif rest == "mlp_moe_gen.shared_expert.down_proj.weight":
        acc.add("shared_down", (num_layers,), (layer,), float(np.dot(x.ravel(), x.ravel())))


def run_task(client, bucket: str, prefix: str, task: dict, acc: Accumulator, num_layers: int) -> int:
    items = sorted(task["items"], key=lambda it: it["offset"])
    a, b = items[0]["offset"], max(it["offset"] + it["length"] for it in items)
    body = get_range(client, bucket, f"{prefix}/{items[0]['file']}", a, b)
    for it in items:
        x = load_item(body[it["offset"] - a : it["offset"] - a + it["length"]], it["sizes"])
        accumulate(acc, it, x, num_layers)
    return b - a


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tasks", required=True)
    parser.add_argument("--out_dir", required=True)
    parser.add_argument("--shard", type=int, default=0)
    parser.add_argument("--num_shards", type=int, default=1)
    parser.add_argument("--workers", type=int, default=48)
    args = parser.parse_args()

    with open(args.tasks) as f:
        spec = json.load(f)
    bucket, _, prefix = spec["model_dir"].replace("s3://", "").partition("/")
    all_items = [it for t in spec["tasks"] for it in t["items"]]
    num_layers = 1 + max(int(m.group(1)) for it in all_items if (m := LAYER.match(it["fqn"])))
    tasks = [t for t in spec["tasks"] if t["task_id"] % args.num_shards == args.shard]
    total = sum(it["length"] for t in tasks for it in t["items"])
    print(f"shard {args.shard}/{args.num_shards}: {len(tasks)} tasks, {total / 1e9:.1f} GB, layers={num_layers}", flush=True)

    client = s3_client(args.workers)
    acc = Accumulator()
    t0, done = time.time(), 0
    with ThreadPoolExecutor(args.workers) as ex:
        futs = [ex.submit(run_task, client, bucket, prefix, t, acc, num_layers) for t in tasks]
        for k, fut in enumerate(as_completed(futs), 1):
            done += fut.result()
            if k % 50 == 0 or k == len(futs):
                rate = done / (time.time() - t0) / 1e6
                print(f"{k}/{len(futs)} tasks, {done / 1e9:.1f} GB, {rate:.0f} MB/s", flush=True)
    os.makedirs(args.out_dir, exist_ok=True)
    out = os.path.join(args.out_dir, f"part_{args.shard:03d}.npz")
    np.savez(out, **acc.arrays)
    print(f"shard {args.shard} finished in {(time.time() - t0) / 60:.1f} min -> {out}", flush=True)


if __name__ == "__main__":
    main()
