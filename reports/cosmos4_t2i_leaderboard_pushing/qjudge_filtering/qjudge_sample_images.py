import argparse
import bisect
import io
import json
import random
import sys
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import lance
import numpy as np
from cosmos_data.gcs_utils import setup_gcs_auth
from cosmos_sila.core.utils import LANCE_STORAGE_OPTIONS
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

from qjudge_filter_stats import (
    AR_LABELS,
    HIST_EDGES,
    MIDTRAIN_FRAGMENT_IDS,
    MIDTRAIN_SOURCE_DATASETS,
    OVERALL,
    SCORE_COLUMN,
    ar_res_codes,
    flatten,
    hist_labels,
    parse_fragment_ids,
)
from build_qjudge_stats_html import EB_HIST_EDGES, eb_labels
from qjudge_eb_stats import ITEMS, group_arrays, parse_block, scores
from utils.image_io import read_url_bytes

L1_NAMES = ["Quality", "Aesthetics", "Creative Generation"]


def make_thumb(data, size, quality):
    image = Image.open(io.BytesIO(data))
    image.draft("RGB", (size * 2, size * 2))
    image = image.convert("RGB")
    image.thumbnail((size, size), Image.LANCZOS)
    out = io.BytesIO()
    image.save(out, format="JPEG", quality=quality, optimize=True)
    return out.getvalue()


def add_large(args):
    out_dir = Path(args.output_dir)
    meta_path = out_dir.parent / f"{out_dir.name}.json"
    meta = json.loads(meta_path.read_text())
    records = [r for bins in meta["samples"].values() for b in bins.values() for r in b["images"]]
    setup_gcs_auth()
    dataset = lance.dataset(args.input_lancedb_path, version=meta["table_version"], storage_options=LANCE_STORAGE_OPTIONS)
    existing = {f.fragment_id for f in dataset.get_fragments()}
    fragment_ids = sorted(i for i in parse_fragment_ids(args.fragment_id or MIDTRAIN_FRAGMENT_IDS) if i in existing)
    quoted = ", ".join("'" + r["uuid"] + "'" for r in records)
    start = time.time()
    table = dataset.scanner(
        columns=["uuid", "image_s3_range"],
        filter=f"uuid IN ({quoted})",
        fragments=[dataset.get_fragment(i) for i in fragment_ids],
    ).to_table()
    uris = dict(zip(table.column("uuid").to_pylist(), table.column("image_s3_range").to_pylist()))
    print(f"lookup found={len(uris)}/{len(records)} elapsed={time.time() - start:.0f}s", flush=True)
    large_dir = out_dir / "large"
    large_dir.mkdir(parents=True, exist_ok=True)

    def fetch(uuid):
        target = large_dir / f"{uuid}.jpg"
        if not target.exists():
            target.write_bytes(make_thumb(read_url_bytes(uris[uuid]), args.large_size, args.large_quality))
        return uuid

    done = set()
    with ThreadPoolExecutor(args.workers) as pool:
        futures = {pool.submit(fetch, u): u for u in uris}
        for n, (future, uuid) in enumerate(futures.items(), 1):
            try:
                done.add(future.result())
            except Exception as e:
                print(f"fetch failed {uuid}: {e}", flush=True)
            if n % 100 == 0:
                print(f"fetched {n}/{len(uris)} elapsed={time.time() - start:.0f}s", flush=True)
    for r in records:
        if r["uuid"] in done:
            r["large"] = f"{out_dir.name}/large/{r['uuid']}.jpg"
    meta_path.write_text(json.dumps(meta, ensure_ascii=False))
    print(f"done large={len(done)} missing={len(records) - len(done)} elapsed={time.time() - start:.0f}s")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input_lancedb_path", default="gs://nv-00-10206-lancedb/prod/image/image_meta_table_full.lance")
    parser.add_argument("--output_dir", required=True)
    parser.add_argument("--per_bucket", type=int, default=24)
    parser.add_argument("--version", type=int, default=None)
    parser.add_argument("--ars", default="1:1,16:9,9:16")
    parser.add_argument("--bins", default="60.5-65,65-70.5,>=70.5")
    parser.add_argument("--thumb_size", type=int, default=384)
    parser.add_argument("--thumb_quality", type=int, default=80)
    parser.add_argument("--workers", type=int, default=32)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--fragment_id", default=None)
    parser.add_argument("--large_size", type=int, default=1536)
    parser.add_argument("--large_quality", type=int, default=88)
    parser.add_argument("--add_large_only", action="store_true")
    parser.add_argument("--eb_json", default=None)
    args = parser.parse_args()
    if args.add_large_only:
        add_large(args)
        return

    rng = random.Random(args.seed)
    setup_gcs_auth()
    dataset = lance.dataset(args.input_lancedb_path, version=args.version, storage_options=LANCE_STORAGE_OPTIONS)
    existing = {f.fragment_id for f in dataset.get_fragments()}
    fragment_ids = sorted(i for i in parse_fragment_ids(args.fragment_id or MIDTRAIN_FRAGMENT_IDS) if i in existing)
    quoted = ", ".join("'" + n + "'" for n in MIDTRAIN_SOURCE_DATASETS)
    wanted_ars = set(args.ars.split(","))
    eb = None
    if args.eb_json:
        eb_meta = json.load(open(args.eb_json))
        mu = np.array([eb_meta["items"][p]["mu"] for p in ITEMS])
        k = eb_meta["estimate"]["pooled"]["k"]
        edges = EB_HIST_EDGES
        labels = eb_labels()
        wanted_bins = set(range(len(labels)))
        eb = {"mu": mu, "k": k, "edges": edges}
    else:
        edges = HIST_EDGES
        labels = hist_labels()
        wanted_bins = {labels.index(b) for b in args.bins.split(",")}
    columns = ["uuid", "source_dataset", "width", "height", "image_s3_range", "original_data_path", SCORE_COLUMN]
    scanner = dataset.scanner(
        columns=columns,
        filter=f"{SCORE_COLUMN} IS NOT NULL AND source_dataset IN ({quoted})",
        fragments=[dataset.get_fragment(i) for i in fragment_ids],
        batch_size=16384,
        batch_readahead=32,
    )

    seen = defaultdict(int)
    picked = defaultdict(list)
    rows = 0
    start = time.time()
    for batch in scanner.to_batches():
        ar_codes, unused = ar_res_codes(batch.column("width"), batch.column("height"))
        cols = {name: batch.column(name).to_pylist() for name in columns}
        if eb:
            block, keep, unused_bad = parse_block(cols[SCORE_COLUMN], {})
            raw_s, eb_s = scores(group_arrays(block, eb["mu"]), eb["k"])
        for i, text in enumerate(cols[SCORE_COLUMN]):
            if not cols["image_s3_range"][i]:
                continue
            try:
                nodes, flags = flatten(json.loads(text))
            except (json.JSONDecodeError, AttributeError):
                continue
            total = nodes.get(OVERALL)
            if total is None:
                continue
            score = float(eb_s[OVERALL][i]) if eb else total
            key = (AR_LABELS[int(ar_codes[i])], bisect.bisect_right(edges, score))
            if key[0] not in wanted_ars or key[1] not in wanted_bins:
                continue
            seen[key] += 1
            record = {
                "uuid": cols["uuid"][i],
                "source": cols["source_dataset"][i],
                "width": cols["width"][i],
                "height": cols["height"][i],
                "uri": cols["image_s3_range"][i],
                "original": cols["original_data_path"][i],
                "total": round(score, 2),
                "raw_total": round(total, 2),
                "upright": flags.get("Quality/Orientation/upright_orientation"),
                "l1": {name: (round(nodes[name], 2) if name in nodes else None) for name in L1_NAMES},
            }
            if eb:
                record["eb_total"] = round(score, 2)
                record["eb_l1"] = {name: round(float(eb_s[name][i]), 2) for name in L1_NAMES}
                record["items"] = [None if np.isnan(v) else int(v) for v in block[i]]
            bucket = picked[key]
            if len(bucket) < args.per_bucket:
                bucket.append(record)
            else:
                j = rng.randrange(seen[key])
                if j < args.per_bucket:
                    bucket[j] = record
        rows += batch.num_rows
        if rows % (16384 * 40) < 16384:
            print(f"scan rows={rows} elapsed={time.time() - start:.0f}s", flush=True)
    print(f"scan done rows={rows} buckets={len(picked)} elapsed={time.time() - start:.0f}s", flush=True)

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    records = [r for bucket in picked.values() for r in bucket]

    (out_dir / "large").mkdir(exist_ok=True)

    def fetch(record):
        target = out_dir / f"{record['uuid']}.jpg"
        large = out_dir / "large" / f"{record['uuid']}.jpg"
        if not target.exists() or not large.exists():
            data = read_url_bytes(record["uri"])
            target.write_bytes(make_thumb(data, args.thumb_size, args.thumb_quality))
            large.write_bytes(make_thumb(data, args.large_size, args.large_quality))
        return record["uuid"]

    failed = set()
    with ThreadPoolExecutor(args.workers) as pool:
        futures = {pool.submit(fetch, r): r["uuid"] for r in records}
        for n, (future, uuid) in enumerate(futures.items(), 1):
            try:
                future.result()
            except Exception as e:
                failed.add(uuid)
                print(f"fetch failed {uuid}: {e}", flush=True)
            if n % 100 == 0:
                print(f"fetched {n}/{len(records)} elapsed={time.time() - start:.0f}s", flush=True)

    samples = {}
    for (ar, bin_index), bucket in picked.items():
        kept = [dict(r, file=f"{out_dir.name}/{r['uuid']}.jpg", large=f"{out_dir.name}/large/{r['uuid']}.jpg") for r in bucket if r["uuid"] not in failed]
        samples.setdefault(ar, {})[labels[bin_index]] = {"count": seen[(ar, bin_index)], "images": kept}
    meta = {
        "table_version": dataset.version,
        "rows_scanned": rows,
        "per_bucket": args.per_bucket,
        "seed": args.seed,
        "hist_labels": labels,
        "score": "eb" if eb else "raw",
        "eb_k": eb["k"] if eb else None,
        "items": ITEMS if eb else None,
        "samples": samples,
    }
    with open(out_dir.parent / f"{out_dir.name}.json", "w") as f:
        json.dump(meta, f, ensure_ascii=False)
    print(f"done images={len(records) - len(failed)} failed={len(failed)} elapsed={time.time() - start:.0f}s")


if __name__ == "__main__":
    main()
