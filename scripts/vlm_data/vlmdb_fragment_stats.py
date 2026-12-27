from __future__ import annotations

import argparse
import json
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import boto3
import lance
import pyarrow.compute as pc

DB_ROOT = "s3://nv-00-10206-vlm/vlm-db/v1.1"
CONV_TABLE = f"{DB_ROOT}/conversations.lance"
DATASETS_TABLE = f"{DB_ROOT}/datasets.lance"
META_COLUMNS = [
    "dataset_name", "data_collection", "media_type", "conv_type", "conv_subtype", "ingestion_status",
    "license", "num_conversations", "num_media", "media_size_bytes", "ingested_timestamp", "ingested_by",
]


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--conv_table", default=CONV_TABLE)
    parser.add_argument("--datasets_table", default=DATASETS_TABLE)
    parser.add_argument("--output_json", required=True)
    parser.add_argument("--resume_json", default=None)
    parser.add_argument("--group_column", default="dataset_name")
    parser.add_argument("--aws_profile", default="gcs")
    parser.add_argument("--workers", type=int, default=96)
    parser.add_argument("--max_fragments", type=int, default=0)
    return parser.parse_args()


def storage_options(profile: str) -> dict[str, str]:
    cred = boto3.Session(profile_name=profile).get_credentials()
    return {
        "aws_access_key_id": cred.access_key,
        "aws_secret_access_key": cred.secret_key,
        "aws_endpoint": "https://storage.googleapis.com",
        "aws_region": "us-east4",
        "virtual_hosted_style_request": "false",
    }


def fingerprint(fragment: "lance.LanceFragment") -> str:
    meta = fragment.metadata
    deletion = meta.deletion_file
    tag = "-" if deletion is None else f"{deletion.read_version}.{deletion.id}.{deletion.num_deleted_rows}"
    return f"{meta.physical_rows}:{tag}"


def compress_ranges(ids: list[int]) -> list[str]:
    ids = sorted(ids)
    out: list[str] = []
    start = prev = ids[0]
    for x in ids[1:]:
        if x == prev + 1:
            prev = x
            continue
        out.append(f"{start}" if start == prev else f"{start}-{prev}")
        start = prev = x
    out.append(f"{start}" if start == prev else f"{start}-{prev}")
    return out


def count_fragment(fragment: "lance.LanceFragment", column: str) -> tuple[int, dict[str, int]]:
    err = ""
    for attempt in range(4):
        try:
            col = fragment.to_table(columns=[column]).column(0)
            counts = pc.value_counts(col).to_pylist()
            return fragment.fragment_id, {str(d["values"]): d["counts"] for d in counts}
        except Exception as e:
            err = str(e)
            time.sleep(2 + 3 * attempt)
    raise RuntimeError(f"fragment {fragment.fragment_id}: {err}")


def load_previous(path: str | None) -> dict[int, dict]:
    if not path or not Path(path).exists():
        return {}
    prev = json.load(open(path))
    return {int(k): v for k, v in prev.get("fragments", {}).items()}


def read_datasets_meta(uri: str, so: dict[str, str]) -> list[dict]:
    rows = lance.dataset(uri, storage_options=so).to_table(columns=META_COLUMNS).to_pylist()
    for r in rows:
        r["ingested_timestamp"] = None if r["ingested_timestamp"] is None else str(r["ingested_timestamp"])
    return rows


def build_mapping(fragments: dict[int, dict]) -> dict[str, dict]:
    frag_ids: dict[str, list[int]] = {}
    rows: Counter = Counter()
    for fid, rec in fragments.items():
        for name, n in rec["counts"].items():
            frag_ids.setdefault(name, []).append(fid)
            rows[name] += n
    out = {}
    for name, fids in frag_ids.items():
        segs = compress_ranges(fids)
        out[name] = {
            "num_rows": rows[name],
            "num_fragments": len(fids),
            "min_fragment_id": min(fids),
            "max_fragment_id": max(fids),
            "num_segments": len(segs),
            "contiguous": len(segs) == 1,
            "fragment_ids": ", ".join(segs),
        }
    return out


def main() -> None:
    args = parse_arguments()
    so = storage_options(args.aws_profile)
    table = lance.dataset(args.conv_table, storage_options=so)
    frags = table.get_fragments()
    if args.max_fragments:
        frags = frags[: args.max_fragments]
    previous = load_previous(args.resume_json)
    fingerprints = {f.fragment_id: fingerprint(f) for f in frags}
    reused = {fid: previous[fid] for fid, fp in fingerprints.items() if fid in previous and previous[fid]["fp"] == fp}
    todo = [f for f in frags if f.fragment_id not in reused]
    print(f"table version {table.version}, fragments {len(frags)}, reused {len(reused)}, to scan {len(todo)}", flush=True)

    fragments = dict(reused)
    start = time.time()
    with ThreadPoolExecutor(args.workers) as pool:
        for i, (fid, counts) in enumerate(pool.map(lambda f: count_fragment(f, args.group_column), todo)):
            fragments[fid] = {"fp": fingerprints[fid], "counts": counts}
            if i % 2000 == 0:
                print(f"  {i}/{len(todo)} {time.time() - start:.0f}s", flush=True)

    multi = {str(fid): sorted(rec["counts"]) for fid, rec in sorted(fragments.items()) if len(rec["counts"]) > 1}
    result = {
        "conv_table": args.conv_table,
        "datasets_table": args.datasets_table,
        "table_version": table.version,
        "group_column": args.group_column,
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "num_fragments": len(fragments),
        "latest_fragment_id": max(fragments),
        "num_rows": sum(sum(r["counts"].values()) for r in fragments.values()),
        "rescanned_fragments": len(todo),
        "dataset_to_fragments": build_mapping(fragments),
        "multi_dataset_fragments": multi,
        "datasets_meta": read_datasets_meta(args.datasets_table, so),
        "fragments": {str(fid): rec for fid, rec in sorted(fragments.items())},
    }
    Path(args.output_json).parent.mkdir(parents=True, exist_ok=True)
    json.dump(result, open(args.output_json, "w"), ensure_ascii=False)
    print(f"done in {time.time() - start:.0f}s: {result['num_rows']:,} rows, {len(result['dataset_to_fragments'])} datasets -> {args.output_json}")


if __name__ == "__main__":
    main()
