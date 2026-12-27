from __future__ import annotations

import argparse
import json
import re
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

import lance

from vlmdb_fragment_stats import CONV_TABLE, storage_options

TAIL = re.compile(
    r"_(v\d+(p\d+)?|\d{8}|rinsed|dedup|nosys|quality_kept|quality_failed|kept|failed|updated|new|fixed|reformat|"
    r"cleaned|clean|filtered|final|formatted|ext|full)$",
    re.I,
)
MODIFIERS = ("dedup", "nosys", "filtered", "fixed", "cleaned", "clean", "updated", "final", "reformat")


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stats_json", required=True)
    parser.add_argument("--output_json", required=True)
    parser.add_argument("--conv_table", default=CONV_TABLE)
    parser.add_argument("--aws_profile", default="gcs")
    parser.add_argument("--sample_rows", type=int, default=2000)
    parser.add_argument("--min_overlap", type=float, default=0.5)
    parser.add_argument("--workers", type=int, default=48)
    return parser.parse_args()


def family_base(name: str) -> str:
    base = name
    while True:
        shorter = TAIL.sub("", base)
        if shorter == base:
            return base
        base = shorter


def is_failed(name: str) -> bool:
    return bool(re.search(r"quality_failed$|_failed$", name, re.I))


def version_key(name: str, base: str) -> tuple:
    suffix = name[len(base):].lower()
    dates = re.findall(r"_(\d{8})", suffix)
    nums = [int(x) for x in re.findall(r"_v(\d+)", suffix)]
    return (
        not is_failed(name),
        "quality_kept" in suffix,
        max(dates, default=""),
        max(nums, default=-1),
        sum(m in suffix for m in MODIFIERS),
        -len(suffix),
    )


def fragment_ids(text: str) -> list[int]:
    out: list[int] = []
    for part in text.split(","):
        lo, _, hi = part.strip().partition("-")
        out.extend(range(int(lo), int(hi or lo) + 1))
    return out


def read_keys(ds: "lance.LanceDataset", fid: int, name: str, limit: int | None) -> set[str]:
    for attempt in range(4):
        try:
            table = ds.get_fragment(fid).to_table(columns=["media_key", "source_id"], filter=f"dataset_name = '{name}'", limit=limit)
            keys = table.column("media_key").to_pylist()
            sources = table.column("source_id").to_pylist()
            return {k or f"src:{s}" for k, s in zip(keys, sources)}
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2 + 3 * attempt)
    return set()


def full_keys(ds: "lance.LanceDataset", name: str, info: dict, pool: ThreadPoolExecutor) -> set[str]:
    out: set[str] = set()
    for part in pool.map(lambda f: read_keys(ds, f, name, None), fragment_ids(info["fragment_ids"])):
        out |= part
    return out


def main() -> None:
    args = parse_arguments()
    stats = json.load(open(args.stats_json))
    meta = {m["dataset_name"]: m for m in stats["datasets_meta"]}
    datasets = stats["dataset_to_fragments"]
    families: dict[tuple[str, str], list[str]] = defaultdict(list)
    for name in datasets:
        col = (meta.get(name) or {}).get("data_collection") or ""
        families[(col, family_base(name))].append(name)
    families = {k: v for k, v in families.items() if len(v) > 1}
    members = sorted({n for v in families.values() for n in v})
    ds = lance.dataset(args.conv_table, storage_options=storage_options(args.aws_profile))
    t0 = time.time()
    with ThreadPoolExecutor(args.workers) as pool:
        keys = dict(zip(members, pool.map(lambda n: read_keys(ds, datasets[n]["min_fragment_id"], n, args.sample_rows), members)))
    print(f"sampled {len(members)} datasets in {len(families)} families, {time.time() - t0:.0f}s", flush=True)
    kept_of = {n: max(names, key=lambda x: version_key(x, base)) for (col, base), names in families.items() for n in names}
    low = {kept_of[n] for n in members if kept_of[n] != n and not is_failed(n)
           and len(keys[n] & keys[kept_of[n]]) / max(1, len(keys[n])) < args.min_overlap}
    with ThreadPoolExecutor(args.workers) as pool:
        for name in sorted(low):
            keys[name] = keys[name] | full_keys(ds, name, datasets[name], pool)
    print(f"full key sets for {len(low)} kept datasets, {time.time() - t0:.0f}s", flush=True)
    out: dict[str, dict] = {}
    for (col, base), names in families.items():
        kept = kept_of[names[0]]
        for name in names:
            overlap = len(keys[name] & keys[kept]) / max(1, len(keys[name]))
            if name == kept:
                status = "kept"
            elif is_failed(name):
                status = "failed"
            elif overlap >= args.min_overlap:
                status = "dup"
            else:
                status = "distinct"
            out[name] = {"family": base, "collection": col, "kept": kept, "overlap": round(overlap, 4),
                         "status": status, "members": len(names)}
    json.dump(out, open(args.output_json, "w"), ensure_ascii=False, indent=None)
    counts = defaultdict(int)
    for r in out.values():
        counts[r["status"]] += 1
    print(dict(counts))


if __name__ == "__main__":
    main()
