from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import time
from concurrent.futures import ThreadPoolExecutor

os.environ.setdefault("AWS_RESPONSE_CHECKSUM_VALIDATION", "when_required")
os.environ.setdefault("AWS_REQUEST_CHECKSUM_CALCULATION", "when_required")

import boto3
import lance

from vlmdb_fragment_stats import CONV_TABLE, storage_options
from vlmdb_version_dups import fragment_ids

BENCH_TABLE = "s3://nv-00-10206-vlm/vlm-db/v1.1/benchmarks.lance"
BUCKET = "nv-00-10206-vlm"
SHARD_ROOT = "vlm-db/v1.1/media.shards/"


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pairs_json", required=True)
    parser.add_argument("--stats_json", required=True)
    parser.add_argument("--output_json", required=True)
    parser.add_argument("--aws_profile", default="gcs")
    parser.add_argument("--max_hash", type=int, default=60)
    parser.add_argument("--workers", type=int, default=48)
    return parser.parse_args()


def fingerprint(m: dict) -> tuple:
    return (m.get("size_bytes"), m.get("width"), m.get("height"), m.get("duration_sec"), m.get("fps"), m.get("codec"))


def media_list(text: str | None) -> list[dict]:
    return [m for m in json.loads(text or "[]") if m.get("size_bytes")]


def main() -> None:
    args = parse_arguments()
    pairs = json.load(open(args.pairs_json))
    stats = json.load(open(args.stats_json))
    so = storage_options(args.aws_profile)
    conv = lance.dataset(CONV_TABLE, storage_options=so)
    bench = lance.dataset(BENCH_TABLE, storage_options=so)
    s3 = boto3.Session(profile_name=args.aws_profile).client("s3", endpoint_url=so["aws_endpoint"], region_name=so.get("aws_region", "us-east4"))
    pool = ThreadPoolExecutor(args.workers)

    def sha(m: dict) -> str:
        start = m["shard_offset"]
        body = s3.get_object(Bucket=BUCKET, Key=SHARD_ROOT + m["shard_path"], Range=f"bytes={start}-{start + m['shard_length'] - 1}")["Body"].read()
        return hashlib.sha256(body).hexdigest()

    def read(name: str, fid: int) -> list[str]:
        for attempt in range(4):
            try:
                return conv.get_fragment(fid).to_table(columns=["media_files"], filter=f"dataset_name = '{name}'").column("media_files").to_pylist()
            except Exception:
                if attempt == 3:
                    raise
                time.sleep(2 + 3 * attempt)
        return []

    records = []
    for bench_name, train_names in pairs.items():
        rows = bench.to_table(columns=["media_files", "media_key"], filter=f"dataset_name = '{bench_name}'").to_pylist()
        keys = {(r["media_key"] or "").split(":")[-1] for r in rows}
        prints = {fingerprint(m) for r in rows for m in media_list(r["media_files"])}
        for name in train_names:
            fids = fragment_ids(stats["dataset_to_fragments"][name]["fragment_ids"])
            matched, total = {}, 0
            for part in pool.map(lambda f: read(name, f), fids):
                for text in part:
                    for m in media_list(text):
                        total += 1
                        if fingerprint(m) in prints:
                            matched.setdefault(fingerprint(m), m)
            sample = list(matched.values())
            random.Random(0).shuffle(sample)
            sample = sample[: args.max_hash]
            confirmed = sum(h in keys for h in pool.map(sha, sample))
            estimate = round(len(matched) * confirmed / len(sample)) if sample else 0
            rec = {"dataset": name, "benchmark": bench_name, "train_media": total, "bench_media": len(keys),
                   "fingerprint_match": len(matched), "hashed": len(sample), "sha256_match": confirmed, "estimate": estimate}
            records.append(rec)
            print(json.dumps(rec), flush=True)
    json.dump(records, open(args.output_json, "w"), indent=1)


if __name__ == "__main__":
    main()
