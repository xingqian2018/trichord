import argparse
import json
import pickle

import boto3
from botocore.config import Config


def split_s3(path: str) -> tuple[str, str]:
    path = path.replace("s3://", "").rstrip("/")
    bucket, _, prefix = path.partition("/")
    return bucket, prefix + "/"


def load_metadata(model_dir: str):
    bucket, prefix = split_s3(model_dir)
    session = boto3.Session(profile_name="gcs")
    client = session.client(
        "s3",
        endpoint_url="https://storage.googleapis.com",
        config=Config(s3={"addressing_style": "path"}, request_checksum_calculation="when_required"),
    )
    body = client.get_object(Bucket=bucket, Key=prefix + ".metadata")["Body"].read()
    return pickle.loads(body)


def build_tasks(md, max_bytes: int) -> list[dict]:
    sd = md.state_dict_metadata
    net_items = {}
    ema_items = {}
    for idx, info in md.storage_data.items():
        if idx.fqn.startswith("net_ema."):
            ema_items[(idx.fqn[len("net_ema."):], tuple(idx.offset))] = info
        elif idx.fqn.startswith("net."):
            net_items[(idx.fqn[len("net."):], tuple(idx.offset))] = info
        else:
            raise RuntimeError(f"unexpected fqn {idx.fqn}")
    mismatch = set(net_items) ^ set(ema_items)
    if mismatch:
        raise RuntimeError(f"net / net_ema chunk mismatch: {list(mismatch)[:5]}")
    for fqn, meta in sd.items():
        if str(meta.properties.dtype) != "torch.float32":
            raise RuntimeError(f"{fqn} has dtype {meta.properties.dtype}; worker assumes float32")

    by_file: dict[str, list] = {}
    for key, info in net_items.items():
        by_file.setdefault(info.relative_path, []).append((info.offset, key))
    groups = []
    for _, lst in sorted(by_file.items()):
        lst.sort()
        cur, cur_bytes = [], 0
        for _, key in lst:
            length = net_items[key].length
            if cur and cur_bytes + length > max_bytes:
                groups.append(cur)
                cur, cur_bytes = [], 0
            cur.append(key)
            cur_bytes += length
        if cur:
            groups.append(cur)

    tasks = []
    for i, keys in enumerate(groups):
        items = []
        for fqn, off in keys:
            n, e = net_items[(fqn, off)], ema_items[(fqn, off)]
            meta = sd["net." + fqn]
            chunk = next(c for c in meta.chunks if tuple(c.offsets) == off)
            items.append({
                "fqn": fqn,
                "offsets": list(off),
                "sizes": list(chunk.sizes),
                "full": list(meta.size),
                "net": [n.relative_path, n.offset, n.length],
                "ema": [e.relative_path, e.offset, e.length],
            })
        tasks.append({"task_id": i, "items": items})
    return tasks


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model_dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--task_mb", type=int, default=96)
    args = ap.parse_args()
    md = load_metadata(args.model_dir)
    tasks = build_tasks(md, args.task_mb << 20)
    with open(args.out, "w") as f:
        json.dump({"model_dir": args.model_dir, "tasks": tasks}, f)
    total = sum(it["net"][2] + it["ema"][2] for t in tasks for it in t["items"])
    print(f"tasks={len(tasks)} items={sum(len(t['items']) for t in tasks)} bytes={total / 1e9:.1f} GB -> {args.out}")


if __name__ == "__main__":
    main()
