import argparse
import io
import json
import os
import threading
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed

import boto3
import numpy as np
from botocore.config import Config
from botocore.exceptions import ConnectionClosedError, ReadTimeoutError, ResponseStreamingError


def s3_client(workers: int):
    session = boto3.Session(profile_name="gcs")
    cfg = Config(
        s3={"addressing_style": "path"},
        request_checksum_calculation="when_required",
        response_checksum_validation="when_required",
        max_pool_connections=workers * 2,
        retries={"max_attempts": 10, "mode": "adaptive"},
    )
    return session.client("s3", endpoint_url="https://storage.googleapis.com", config=cfg)


def split_s3(path: str) -> tuple[str, str]:
    path = path.replace("s3://", "").rstrip("/")
    bucket, _, prefix = path.partition("/")
    return bucket, prefix + "/"


def tensor_stats(x: np.ndarray) -> dict:
    if x.size == 0:
        return {"numel": 0, "sumsq": 0.0, "sum": 0.0, "min": float("inf"), "max": float("-inf"), "absmax": 0.0}
    x64 = x.astype(np.float64)
    return {
        "numel": int(x.size),
        "sumsq": float(np.dot(x64.ravel(), x64.ravel())),
        "sum": float(x64.sum()),
        "min": float(x.min()),
        "max": float(x.max()),
        "absmax": float(np.abs(x).max()),
    }


def pair_stats(a: np.ndarray, b: np.ndarray) -> dict:
    a64, b64 = a.astype(np.float64).ravel(), b.astype(np.float64).ravel()
    d = a64 - b64
    return {"diff_sumsq": float(np.dot(d, d)), "dot": float(np.dot(a64, b64))}


def gate_up_split(fqn: str, offsets: list[int], sizes: list[int], full: list[int]) -> tuple[int, int] | None:
    if not fqn.endswith("gate_up_proj") and not fqn.endswith("gate_up_proj.weight"):
        return None
    row_dim = len(full) - 2
    half = full[row_dim] // 2
    start = offsets[row_dim]
    n_gate = min(max(half - start, 0), sizes[row_dim])
    return row_dim, n_gate


def item_record(it: dict, a: np.ndarray, b: np.ndarray) -> dict:
    rec = {"fqn": it["fqn"], "offsets": it["offsets"], "sizes": it["sizes"], "full": it["full"]}
    rec["net"] = tensor_stats(a)
    rec["ema"] = tensor_stats(b)
    rec.update(pair_stats(a, b))
    split = gate_up_split(it["fqn"], it["offsets"], it["sizes"], it["full"])
    if split is not None:
        row_dim, n_gate = split
        n_rows = it["sizes"][row_dim]
        for name, sl in (("gate", slice(0, n_gate)), ("up", slice(n_gate, n_rows))):
            if sl.stop > sl.start:
                idx = [slice(None)] * a.ndim
                idx[row_dim] = sl
                sa, sb = a[tuple(idx)], b[tuple(idx)]
                rec[name] = {"net": tensor_stats(sa), "ema": tensor_stats(sb), **pair_stats(sa, sb)}
    return rec


def load_item(buf: bytes, sizes: list[int]) -> np.ndarray:
    with zipfile.ZipFile(io.BytesIO(buf)) as zf:
        data = [n for n in zf.namelist() if "/data/" in n and not n.endswith("/")]
        if len(data) != 1:
            raise RuntimeError(f"expected one storage in torch.save archive, got {data}")
        raw = zf.read(data[0])
    numel = int(np.prod(sizes))
    if len(raw) != numel * 4:
        raise RuntimeError(f"storage has {len(raw)} bytes, expected {numel * 4} for float32 {sizes}")
    return np.frombuffer(raw, dtype="<f4").reshape(sizes)


def ranges_for(items: list[dict], which: str, max_gap: int) -> list[tuple[str, int, int, list[int]]]:
    spans = sorted((it[which][0], it[which][1], it[which][1] + it[which][2], j) for j, it in enumerate(items))
    groups: list[tuple[str, int, int, list[int]]] = []
    for path, a, b, j in spans:
        if groups and groups[-1][0] == path and a - groups[-1][2] <= max_gap:
            g = groups[-1]
            groups[-1] = (path, g[1], max(g[2], b), g[3] + [j])
        else:
            groups.append((path, a, b, [j]))
    return groups


def get_range(client, bucket: str, key: str, a: int, b: int, attempts: int = 8) -> bytes:
    for k in range(attempts):
        try:
            body = client.get_object(Bucket=bucket, Key=key, Range=f"bytes={a}-{b - 1}")["Body"].read()
            if len(body) == b - a:
                return body
            err = RuntimeError(f"short read {key} [{a},{b}): {len(body)}")
        except (ReadTimeoutError, ConnectionClosedError, ResponseStreamingError) as e:
            err = e
        time.sleep(min(2 ** k, 30))
    raise err


def fetch(client, bucket: str, prefix: str, items: list[dict], which: str) -> dict[int, bytes]:
    out = {}
    for path, a, b, js in ranges_for(items, which, max_gap=1 << 20):
        body = get_range(client, bucket, prefix + path, a, b)
        for j in js:
            _, off, length = items[j][which]
            out[j] = body[off - a: off - a + length]
    return out


def run_task(client, bucket: str, prefix: str, task: dict) -> list[dict]:
    items = task["items"]
    net_bufs = fetch(client, bucket, prefix, items, "net")
    ema_bufs = fetch(client, bucket, prefix, items, "ema")
    recs = []
    for j, it in enumerate(items):
        a = load_item(net_bufs.pop(j), it["sizes"])
        b = load_item(ema_bufs.pop(j), it["sizes"])
        recs.append(item_record(it, a, b))
    return recs


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--num_shards", type=int, default=1)
    ap.add_argument("--workers", type=int, default=48)
    ap.add_argument("--limit_tasks", type=int, default=0)
    args = ap.parse_args()

    with open(args.tasks) as f:
        spec = json.load(f)
    bucket, prefix = split_s3(spec["model_dir"])
    tasks = [t for t in spec["tasks"] if t["task_id"] % args.num_shards == args.shard]
    if args.limit_tasks:
        tasks = tasks[: args.limit_tasks]
    os.makedirs(args.out_dir, exist_ok=True)
    rec_path = os.path.join(args.out_dir, f"records_{args.shard:03d}.jsonl")
    done = set()
    if os.path.exists(rec_path):
        with open(rec_path) as f:
            for line in f:
                done.add(json.loads(line)["task_id"])
    todo = [t for t in tasks if t["task_id"] not in done]
    total_bytes = sum(it["net"][2] + it["ema"][2] for t in todo for it in t["items"])
    print(f"shard {args.shard}/{args.num_shards}: tasks={len(tasks)} done={len(done)} todo={len(todo)} bytes={total_bytes / 1e9:.1f} GB", flush=True)

    client = s3_client(args.workers)
    lock = threading.Lock()
    t0 = time.time()
    done_bytes = 0
    with open(rec_path, "a") as fout, ThreadPoolExecutor(args.workers) as ex:
        futs = {ex.submit(run_task, client, bucket, prefix, t): t for t in todo}
        for k, fut in enumerate(as_completed(futs), 1):
            t = futs[fut]
            recs = fut.result()
            with lock:
                fout.write(json.dumps({"task_id": t["task_id"], "records": recs}) + "\n")
                fout.flush()
            done_bytes += sum(it["net"][2] + it["ema"][2] for it in t["items"])
            if k % 50 == 0 or k == len(todo):
                dt = time.time() - t0
                rate = done_bytes / dt / 1e6
                eta = (total_bytes - done_bytes) / max(rate, 1e-9) / 1e6 / 60
                print(f"{k}/{len(todo)} tasks, {done_bytes / 1e9:.1f} GB, {rate:.0f} MB/s, eta {eta:.1f} min", flush=True)
    print(f"shard {args.shard} finished in {(time.time() - t0) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
