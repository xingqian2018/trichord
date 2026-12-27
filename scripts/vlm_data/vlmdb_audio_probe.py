from __future__ import annotations

import argparse
import json
import os
import subprocess
import tempfile
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

os.environ.setdefault("AWS_RESPONSE_CHECKSUM_VALIDATION", "when_required")
os.environ.setdefault("AWS_REQUEST_CHECKSUM_CALCULATION", "when_required")

import boto3
import lance

from vlmdb_bench_overlap import BUCKET, SHARD_ROOT
from vlmdb_fragment_stats import CONV_TABLE, storage_options
from vlmdb_version_dups import fragment_ids


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stats_json", required=True)
    parser.add_argument("--media_json", required=True)
    parser.add_argument("--output_json", required=True)
    parser.add_argument("--conv_table", default=CONV_TABLE)
    parser.add_argument("--aws_profile", default="gcs")
    parser.add_argument("--rows_per_fragment", type=int, default=20)
    parser.add_argument("--videos_per_dataset", type=int, default=4)
    parser.add_argument("--max_bytes", type=int, default=256 * 1024 * 1024)
    parser.add_argument("--head_bytes", type=int, default=2 * 1024 * 1024)
    parser.add_argument("--tail_bytes", type=int, default=6 * 1024 * 1024)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--names", nargs="*", default=None)
    parser.add_argument("--workers", type=int, default=48)
    return parser.parse_args()


def streams(path: str) -> list[str]:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", path],
                         capture_output=True, text=True, timeout=60)
    return [s.strip() for s in out.stdout.split() if s.strip()]


def main() -> None:
    args = parse_arguments()
    stats = json.load(open(args.stats_json))
    media = json.load(open(args.media_json))
    so = storage_options(args.aws_profile)
    conv = lance.dataset(args.conv_table, storage_options=so)
    s3 = boto3.Session(profile_name=args.aws_profile).client("s3", endpoint_url=so["aws_endpoint"], region_name=so.get("aws_region", "us-east4"))
    names = [n for n, v in media.items() if v["vid"]]
    names = [n for n in names if n in args.names] if args.names else names
    names = names[:args.limit] if args.limit else names

    def read(name: str, fid: int) -> list[str | None]:
        for attempt in range(4):
            try:
                return conv.get_fragment(fid).to_table(columns=["media_files"], filter=f"dataset_name = '{name}'", limit=args.rows_per_fragment).column("media_files").to_pylist()
            except Exception:
                time.sleep(2 + 3 * attempt)
        return []

    def get(bucket: str, key: str, a: int, b: int) -> bytes:
        for attempt in range(3):
            try:
                return s3.get_object(Bucket=bucket, Key=key, Range=f"bytes={a}-{b}")["Body"].read()
            except Exception:
                time.sleep(2 + 3 * attempt)
        raise RuntimeError("read_error")

    def locate(m: dict) -> tuple[str, str, int, int]:
        if m.get("shard_path"):
            return BUCKET, SHARD_ROOT + m["shard_path"], m["shard_offset"], m["shard_length"]
        bucket, key = m["object_uri"].split("://", 1)[1].split("/", 1)
        return bucket, key, 0, m["size_bytes"]

    def kinds_of(m: dict, full: bool) -> list[str]:
        bucket, key, start, n = locate(m)
        suffix = os.path.splitext(m.get("relative_path") or "")[1] or ".mp4"
        with tempfile.NamedTemporaryFile(suffix=suffix) as f:
            if full or n <= args.head_bytes + args.tail_bytes:
                f.write(get(bucket, key, start, start + n - 1))
            else:
                f.write(get(bucket, key, start, start + args.head_bytes - 1))
                f.seek(n - args.tail_bytes)
                f.write(get(bucket, key, start + n - args.tail_bytes, start + n - 1))
            f.flush()
            return streams(f.name)

    def check(m: dict) -> str:
        try:
            kinds = kinds_of(m, False)
            if not kinds and locate(m)[3] <= args.max_bytes:
                kinds = kinds_of(m, True)
        except Exception:
            return "error"
        if not kinds:
            return "error"
        return "audio" if "audio" in kinds else "silent"

    def probe(name: str) -> tuple[str, dict]:
        fids = fragment_ids(stats["dataset_to_fragments"][name]["fragment_ids"])
        files = []
        mimes: Counter = Counter()
        for fid in sorted({fids[0], fids[-1]}):
            for t in read(name, fid):
                try:
                    items = json.loads(t or "[]") or []
                except json.JSONDecodeError:
                    items = []
                for m in items:
                    if isinstance(m, dict):
                        mimes[str(m.get("mime_type"))] += 1
                        if str(m.get("mime_type") or "").startswith("video/"):
                            files.append(m)
        step = max(1, len(files) // args.videos_per_dataset)
        picked = files[::step][:args.videos_per_dataset]
        res = Counter(check(m) for m in picked)
        return name, {"checked": len(picked), "res": dict(res), "mimes": dict(mimes),
                      "codec": Counter(str(m.get("codec")) for m in files).most_common(3)}

    with ThreadPoolExecutor(args.workers) as ex:
        out = dict(ex.map(probe, names))
    if args.names and os.path.exists(args.output_json):
        out = {**json.load(open(args.output_json)), **out}
    json.dump(out, open(args.output_json, "w"), ensure_ascii=False, separators=(",", ":"))
    total = Counter()
    for v in out.values():
        total.update(v["res"])
    print("datasets", len(out), dict(total))


if __name__ == "__main__":
    main()
